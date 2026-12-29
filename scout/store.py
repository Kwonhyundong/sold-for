"""SQLite 저장소 — 매물 데이터를 쌓아두고 시간에 따른 변화를 본다."""
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "listings.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS listings (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    source          TEXT    NOT NULL,   -- microns | sideprojectors | ...
    external_key    TEXT    NOT NULL,   -- 사이트 내 식별자(없으면 제목 슬러그)
    title           TEXT    NOT NULL,
    category        TEXT,
    description     TEXT,
    url             TEXT,
    asking_price    INTEGER,            -- USD (부르는 값)
    exit_price      INTEGER,            -- USD (실제 체결가. 팔린 매물만)
    revenue_amount  INTEGER,            -- USD
    revenue_period  TEXT,               -- ttm | annual | monthly | unknown
    sold_on         TEXT,               -- 체결 시점 (알 수 있을 때만)
    delisted_on     TEXT,               -- 목록에서 사라진 날
    sold_confirmed  INTEGER,            -- 1=상세 페이지에서 판매 확인, 0=확인했으나 아님, NULL=미확인
    confirmed_at    TEXT,               -- 확인한 시각
    first_seen      TEXT    NOT NULL,
    last_seen       TEXT    NOT NULL,
    raw             TEXT,
    UNIQUE(source, external_key)
);

CREATE TABLE IF NOT EXISTS snapshots (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    listing_id  INTEGER NOT NULL REFERENCES listings(id),
    seen_at     TEXT    NOT NULL,
    asking_price INTEGER,
    revenue_amount INTEGER,
    present     INTEGER NOT NULL DEFAULT 1   -- 0 이면 그날 목록에서 사라짐(= 팔렸을 가능성)
);

CREATE INDEX IF NOT EXISTS idx_snap_listing ON snapshots(listing_id, seen_at);

-- 커뮤니티에 공개된 "얼마에 팔았다" 발언.
-- 마켓플레이스 매물(listings)과 성격이 달라 테이블을 나눈다:
-- 이쪽은 사람이 한 주장이라 사람의 승인을 거쳐야 공개할 수 있다.
CREATE TABLE IF NOT EXISTS claims (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    source       TEXT    NOT NULL,          -- hn | reddit | ...
    external_key TEXT    NOT NULL,          -- 원글 id
    url          TEXT    NOT NULL,          -- 출처 링크 (반드시 보존)
    title        TEXT    NOT NULL,
    price        INTEGER,                   -- 추출값 (환산하지 않음)
    currency     TEXT,                      -- USD | GBP | EUR | ... (원 통화 그대로)
    direction    TEXT,                      -- sold | acquired | unknown
    scale        TEXT,                      -- micro | small | mid | large
    corporate    INTEGER DEFAULT 0,         -- 대기업 M&A 신호 (버리지 않고 표시만)
    points       INTEGER,
    posted_at    TEXT,
    status       TEXT    NOT NULL DEFAULT 'pending',  -- pending | approved | rejected
    note         TEXT,
    found_at     TEXT    NOT NULL,
    UNIQUE(source, external_key)
);

CREATE INDEX IF NOT EXISTS idx_claims_status ON claims(status, price);

-- 수집이 언제 돌았고 각 소스가 뭘 돌려줬는지.
-- 이게 없으면 "어제도 돌긴 했나"를 알 방법이 없다.
CREATE TABLE IF NOT EXISTS runs (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    started_at  TEXT NOT NULL,
    finished_at TEXT,
    source      TEXT NOT NULL,
    fetched     INTEGER DEFAULT 0,   -- 파싱된 레코드 수
    added       INTEGER DEFAULT 0,   -- 새로 들어온 수
    gone        INTEGER DEFAULT 0,   -- 목록에서 사라진 수
    warnings    INTEGER DEFAULT 0,
    ok          INTEGER DEFAULT 1
);

CREATE INDEX IF NOT EXISTS idx_runs_time ON runs(started_at);
"""


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# 이미 만들어진 테이블에 나중에 추가한 컬럼들.
# CREATE TABLE IF NOT EXISTS 는 기존 테이블을 바꾸지 않으므로,
# 쌓인 데이터를 가진 DB 에는 이쪽으로 붙여야 한다.
MIGRATIONS = [
    ("listings", "url", "TEXT"),
    ("listings", "exit_price", "INTEGER"),
    ("listings", "sold_on", "TEXT"),
    ("listings", "delisted_on", "TEXT"),
    ("listings", "sold_confirmed", "INTEGER"),
    ("listings", "confirmed_at", "TEXT"),
    ("listings", "broker_status", "TEXT"),   # 중개사가 붙인 상태 (For Sale / Pending Sold / …)
    ("claims", "currency", "TEXT"),
    ("claims", "scale", "TEXT"),
    ("claims", "corporate", "INTEGER DEFAULT 0"),
]


def _migrate(conn: sqlite3.Connection) -> None:
    for table, column, decl in MIGRATIONS:
        cols = {r[1] for r in conn.execute(f"PRAGMA table_info({table})")}
        if not cols:            # 테이블 자체가 아직 없으면 SCHEMA 가 만든다
            continue
        if column not in cols:
            conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {decl}")
    conn.commit()


def connect(path: Path = DB_PATH) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    _migrate(conn)
    return conn


def upsert(conn: sqlite3.Connection, rec: dict) -> int:
    """매물 1건 저장. 이미 있으면 last_seen 갱신하고 스냅샷을 하나 더 쌓는다."""
    ts = now()
    cur = conn.execute(
        "SELECT id FROM listings WHERE source=? AND external_key=?",
        (rec["source"], rec["external_key"]),
    )
    row = cur.fetchone()
    if row:
        listing_id = row["id"]
        conn.execute(
            """UPDATE listings SET title=?, category=?, description=?,
               url=COALESCE(?, url),
               asking_price=COALESCE(?, asking_price),
               exit_price=COALESCE(?, exit_price),
               revenue_amount=?, revenue_period=?, sold_on=COALESCE(?, sold_on),
               broker_status=COALESCE(?, broker_status),
               last_seen=?, raw=?
               WHERE id=?""",
            (rec["title"], rec.get("category"), rec.get("description"), rec.get("url"),
             rec.get("asking_price"), rec.get("exit_price"), rec.get("revenue_amount"),
             rec.get("revenue_period", "unknown"), rec.get("sold_on"),
             rec.get("broker_status"),
             ts, rec.get("raw"), listing_id),
        )
    else:
        cur = conn.execute(
            """INSERT INTO listings
               (source, external_key, title, category, description, url,
                asking_price, exit_price, revenue_amount, revenue_period, sold_on,
                broker_status, first_seen, last_seen, raw)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (rec["source"], rec["external_key"], rec["title"], rec.get("category"),
             rec.get("description"), rec.get("url"),
             rec.get("asking_price"), rec.get("exit_price"),
             rec.get("revenue_amount"),
             rec.get("revenue_period", "unknown"), rec.get("sold_on"),
             rec.get("broker_status"), ts, ts, rec.get("raw")),
        )
        listing_id = cur.lastrowid

    conn.execute(
        "INSERT INTO snapshots (listing_id, seen_at, asking_price, revenue_amount, present) VALUES (?,?,?,?,1)",
        (listing_id, ts, rec.get("asking_price"), rec.get("revenue_amount")),
    )
    return listing_id


def mark_absent(conn: sqlite3.Connection, source: str, seen_ids: set[int]) -> int:
    """이번 수집에서 안 보인 매물에 present=0 스냅샷을 남긴다 (사라짐 = 팔렸을 가능성)."""
    ts = now()
    rows = conn.execute("SELECT id FROM listings WHERE source=?", (source,)).fetchall()
    missing = [r["id"] for r in rows if r["id"] not in seen_ids]
    for lid in missing:
        conn.execute(
            "INSERT INTO snapshots (listing_id, seen_at, asking_price, revenue_amount, present) VALUES (?,?,NULL,NULL,0)",
            (lid, ts),
        )
    return len(missing)


def upsert_claim(conn: sqlite3.Connection, rec: dict) -> bool:
    """판매 주장 1건 저장. 이미 있으면 건드리지 않는다 —
    사람이 이미 승인/거절한 판정을 재수집이 덮어쓰면 안 되기 때문이다."""
    cur = conn.execute(
        "SELECT 1 FROM claims WHERE source=? AND external_key=?",
        (rec["source"], rec["external_key"]),
    )
    if cur.fetchone():
        return False
    conn.execute(
        """INSERT INTO claims
           (source, external_key, url, title, price, currency, direction, scale,
            corporate, points, posted_at, found_at)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
        (rec["source"], rec["external_key"], rec["url"], rec["title"], rec.get("price"),
         rec.get("currency"), rec.get("direction"), rec.get("scale"),
         1 if rec.get("corporate") else 0, rec.get("points"), rec.get("posted_at"), now()),
    )
    return True


def record_run(conn: sqlite3.Connection, *, started: str, source: str,
               fetched: int, added: int, gone: int, warnings: int, ok: bool) -> None:
    """수집 1회·소스 1개의 결과를 남긴다."""
    conn.execute(
        """INSERT INTO runs
           (started_at, finished_at, source, fetched, added, gone, warnings, ok)
           VALUES (?,?,?,?,?,?,?,?)""",
        (started, now(), source, fetched, added, gone, warnings, 1 if ok else 0),
    )


def mark_sold(conn: sqlite3.Connection, listing_id: int, *, confirmed: bool,
              delisted_on: str | None = None) -> None:
    """상세 페이지에서 판매 여부를 확인한 결과를 기록한다.

    목록에서 사라졌다는 사실만으로는 팔린 건지 내린 건지 모른다.
    상세 페이지에는 그게 적혀 있으므로, 추측 대신 그걸 읽어서 넣는다.
    """
    conn.execute(
        """UPDATE listings
           SET sold_confirmed=?, confirmed_at=?, delisted_on=COALESCE(?, delisted_on)
           WHERE id=?""",
        (1 if confirmed else 0, now(), delisted_on, listing_id),
    )


def delisted_without_check(conn: sqlite3.Connection, source: str) -> list[sqlite3.Row]:
    """목록에서 사라졌는데 아직 상세 확인을 안 한 매물."""
    return conn.execute(
        """SELECT l.id, l.external_key, l.title, l.asking_price,
                  MIN(substr(s.seen_at,1,10)) AS gone_on
           FROM listings l JOIN snapshots s ON s.listing_id = l.id
           WHERE s.present = 0 AND l.source = ? AND l.sold_confirmed IS NULL
           GROUP BY l.id""",
        (source,),
    ).fetchall()
