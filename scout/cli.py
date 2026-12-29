"""매물 시장 정찰기.

사용법:
  python3 -m scout.cli collect     # 마켓플레이스 매물 수집
  python3 -m scout.cli mine        # 커뮤니티에서 판매 발언 채굴
  python3 -m scout.cli confirm     # 사라진 매물의 판매 여부를 상세 페이지에서 확인
  python3 -m scout.cli approve-explicit  # 제목에 금액이 명시된 건은 규칙 통과
  python3 -m scout.cli review      # 나머지는 사람이 승인/거절
  python3 -m scout.cli site        # 정적 사이트 생성 → site/index.html
  python3 -m scout.cli report      # 저장된 데이터로 리포트
"""
import sys
import time

from . import (analyze, calc_site, confirm, fetch, hn, parse, seo, site,
               speed_page, status_page, store)

# 한 마켓플레이스가 여러 페이지에 걸쳐 있어도 source 는 하나로 둔다.
# 나누면 같은 매물이 두 행으로 들어온다 (UNIQUE 가 source 를 포함하므로).
SOURCES = {
    "microns": (
        [
            "https://www.microns.io/",                   # 부르는 값(현재 매물)
            "https://www.microns.io/sell-your-startup",  # 실제 체결가(판매 완료)
        ],
        parse.parse_microns,
    ),
    # 브로커 중개 체결 거래. 금액대가 커서 중·대형 구간을 채운다.
    "flippa": (
        ["https://flippa.com/lps/closed-deals"],
        parse.parse_flippa_closed,
    ),
    # 플리파가 막힌 뒤 중·대형 구간을 메우는 쪽. 여기가 공개하는 금액은
    # 중개사 게시가라서 체결가와 섞지 않는다 (parse.parse_empireflippers 설명 참고).
    "empireflippers": (
        [f"https://empireflippers.com/marketplace/page/{n}/" if n > 1
         else "https://empireflippers.com/marketplace/"
         for n in range(1, parse.EF_PAGES + 1)],
        parse.parse_empireflippers,
    ),
}

# 한 수집원에서 여러 쪽을 연달아 받을 때 쪽 사이에 두는 간격(초).
# 플리파는 같은 날 반복 요청으로 막혔다. 같은 일을 또 만들지 않는다.
PAGE_PAUSE = 2.5


def collect() -> None:
    conn = store.connect()
    started = store.now()
    total = 0
    for name, (urls, parser) in SOURCES.items():
        seen: set[int] = set()
        records: list[dict] = []
        n_warn = 0
        reached = 0                 # 실제로 응답을 받아온 URL 수
        for n, url in enumerate(urls):
            if n and len(urls) > 2:
                time.sleep(PAGE_PAUSE)
            print(f"[{name}] 수집 중 … {url}")
            try:
                page = fetch.get(url)
            except RuntimeError as e:
                print(f"[{name}] 가져오기 실패: {e}")
                continue
            reached += 1
            page_records, warnings = parser(page)
            n_warn += len(warnings)
            for w in warnings:
                print(f"  ! {w}")
            records.extend(page_records)

        for rec in records:
            rec["source"] = name
            seen.add(store.upsert(conn, rec))

        # 한 페이지도 못 받았으면 "매물이 사라진 것"이 아니라 "우리가 못 본 것"이다.
        # 그걸 구분하지 않으면 차단 한 번에 가짜 판매 기록이 무더기로 생긴다.
        if reached == 0:
            print(f"[{name}] 응답 없음 — 기존 {name} 데이터는 그대로 두고 넘어갑니다")
            store.record_run(conn, started=started, source=name, fetched=0,
                             added=0, gone=0, warnings=n_warn, ok=False)
            conn.commit()
            continue

        gone = store.mark_absent(conn, name, seen)
        before = conn.execute(
            "SELECT COUNT(*) c FROM listings WHERE source=?", (name,)).fetchone()["c"]
        store.record_run(conn, started=started, source=name,
                         fetched=len(records), added=before, gone=gone,
                         warnings=n_warn, ok=bool(records))
        conn.commit()
        total += len(records)
        print(f"[{name}] 매물 {len(records)}건 저장, 목록에서 사라진 것 {gone}건")
    conn.close()
    print(f"\n합계 {total}건. DB: {store.DB_PATH}")


def mine() -> None:
    """커뮤니티 글에서 '얼마에 팔았다' 발언을 캐내 검토 대기열에 넣는다."""
    conn = store.connect()
    print("Hacker News 채굴 중 …")
    records = hn.mine()
    added = sum(1 for r in records if store.upsert_claim(conn, r))
    conn.commit()
    pending = conn.execute(
        "SELECT COUNT(*) c FROM claims WHERE status='pending'").fetchone()["c"]
    conn.close()
    print(f"후보 {len(records)}건 발견, 새로 추가 {added}건. 검토 대기 {pending}건.")
    if pending:
        print("검토:  python3 -m scout.cli review")


def review() -> None:
    """사람의 승인 게이트. 기계가 고르고 사람이 판정한다."""
    conn = store.connect()
    rows = conn.execute(
        """SELECT id, title, price, direction, url, points, posted_at
           FROM claims WHERE status='pending' ORDER BY price""").fetchall()
    if not rows:
        print("검토할 항목 없음.")
        conn.close()
        return
    print(f"검토 대기 {len(rows)}건.  y=승인  n=거절  s=건너뜀  q=종료\n")
    for r in rows:
        print("-" * 78)
        print(f"  {r['title']}")
        print(f"  ${r['price']:,}  ·  {r['direction']}  ·  {r['points'] or 0}pt  ·  {r['posted_at'] or '?'}")
        print(f"  {r['url']}")
        try:
            ans = input("  > ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\n중단.")
            break
        if ans == "q":
            break
        if ans in ("y", "n"):
            conn.execute("UPDATE claims SET status=? WHERE id=?",
                         ("approved" if ans == "y" else "rejected", r["id"]))
            conn.commit()
    left = conn.execute("SELECT COUNT(*) c FROM claims WHERE status='pending'").fetchone()["c"]
    ok = conn.execute("SELECT COUNT(*) c FROM claims WHERE status='approved'").fetchone()["c"]
    conn.close()
    print(f"\n승인 {ok}건, 남은 대기 {left}건.")


def approve_explicit() -> None:
    """제목이 금액을 직접 말하는 건은 규칙으로 통과시킨다.

    "I sold my side project for $30k" 같은 제목은 해석의 여지가 없다.
    판단이 필요한 건 금액이 빠진 글이고, 그건 사람에게 남긴다.
    통과 사유를 note 에 남겨 나중에 되짚을 수 있게 한다.
    """
    conn = store.connect()
    rows = conn.execute(
        """SELECT id, title, price FROM claims
           WHERE status='pending' AND price IS NOT NULL""").fetchall()
    n = 0
    n_off = 0
    for r in rows:
        got = hn.extract(r["title"])
        # 추출기를 다시 돌려 같은 금액이 나올 때만 인정한다
        if not (got and got.get("price") == r["price"]):
            continue
        # 금액이 맞아도 '무엇을' 팔았는지가 분명해야 자동 통과다
        ok, why = hn.subject_ok(r["title"])
        if not ok:
            if hn.clearly_off_topic(r["title"]):
                conn.execute(
                    "UPDATE claims SET status='rejected', note=? WHERE id=?",
                    (why, r["id"]))
                n_off += 1
            continue
        conn.execute(
            "UPDATE claims SET status='approved', note=? WHERE id=?",
            ("제목이 금액과 대상을 둘 다 명시함", r["id"]))
        n += 1
    conn.commit()
    left = conn.execute(
        "SELECT COUNT(*) c FROM claims WHERE status='pending'").fetchone()["c"]
    conn.close()
    print(f"규칙 통과 {n}건, 주제가 아니라 거른 것 {n_off}건. "
          f"사람이 볼 것 {left}건 남음.")
    if left:
        print("  python3 -m scout.cli review")


def build_site() -> None:
    conn = store.connect()
    a = site.build(conn)          # 제품 #1 — 체결가 데이터베이스
    b = calc_site.build(conn)     # 제품 #2 — 가격 적정성 계산기
    stats = seo.build(conn)       # 거래별·구간별·업종별 개별 페이지 + 사이트맵
    sp = speed_page.build(conn)   # 제품 #3 — 얼마나 빨리 팔리는가
    st = status_page.build(conn)  # 수집이 제대로 도는지 보는 운영 페이지
    conn.close()
    print(f"사이트 생성:\n  {a}\n  {b}")
    print(f"  개별 페이지 {stats['deals']}개 · 금액대 {stats['bands']}개 · "
          f"업종 {stats['categories']}개 → 사이트맵 {stats['urls']}개 URL")
    print(f"  판매속도 페이지: {sp}")
    print(f"  상태 페이지: {st}")
    if stats.get("static"):
        print(f"  static 파일 {stats['static']}개 복사")


def confirm_sales() -> None:
    """사라진 매물이 팔린 건지 내린 건지 상세 페이지에서 확인한다."""
    conn = store.connect()
    r = confirm.run(conn)
    conn.close()
    if not r["checked"]:
        print("확인할 매물 없음.")
        return
    print(f"확인 {r['checked']}건 → 팔림 {r['sold']} · 내림 {r['withdrawn']} · "
          f"확인실패 {r['unknown']} · 체결가 확보 {r['exit_price_found']}")


def report() -> None:
    conn = store.connect()
    rows = analyze.load(conn)
    if not rows:
        print("데이터 없음. 먼저 'collect' 를 돌리세요.")
        return
    print(analyze.report(rows))
    conn.close()


def main() -> int:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "report"
    if cmd == "collect":
        collect()
    elif cmd == "mine":
        mine()
    elif cmd == "review":
        review()
    elif cmd == "confirm":
        confirm_sales()
    elif cmd == "approve-explicit":
        approve_explicit()
    elif cmd == "site":
        build_site()
    elif cmd == "report":
        report()
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
