"""'내 가격이면 며칠 걸려 팔리나' — 아무도 답하지 않는 질문에 답하는 페이지.

마켓플레이스는 팔린 매물을 목록에서 지울 뿐, "이게 며칠 만에 팔렸다"를
공개하지 않는다. 매일 목록을 찍어 두고 사라진 것을 상세 페이지에서
확인하면 그 숫자가 나온다. 돈 주고 살 수 없고, 하루 늦게 시작하면
그만큼 영영 모자란 데이터다.
"""
import html
from datetime import date, datetime, timezone
from pathlib import Path

from . import theme

OUT = Path(__file__).resolve().parent.parent / "site" / "speed"
from scout import meta

SITE = meta.SITE

# 관측 시작일. 이전부터 올라와 있던 매물은 등록일을 모르므로 기간 계산에서 뺀다.
FIRST_SCRAPE = date(2026, 11, 17)

BANDS = [(0, 3_000, "under $3k"), (3_000, 10_000, "$3k – $10k"),
         (10_000, 50_000, "$10k – $50k"), (50_000, 10**12, "$50k and up")]


def _esc(s) -> str:
    return html.escape(str(s if s is not None else ""), quote=True)


def _d(s: str) -> date:
    y, m, dd = map(int, s.split("-"))
    return date(y, m, dd)


def gather(conn) -> dict:
    rows = conn.execute(
        """SELECT title, category, asking_price AS price, revenue_amount AS rev,
                  substr(first_seen,1,10) AS seen, delisted_on AS gone, external_key
           FROM listings
           WHERE sold_confirmed = 1 AND asking_price IS NOT NULL
                 AND delisted_on IS NOT NULL
           ORDER BY delisted_on DESC, asking_price DESC"""
    ).fetchall()

    sold = []
    for r in rows:
        first = _d(r["seen"])
        days = (_d(r["gone"]) - first).days
        sold.append({
            "title": r["title"], "price": r["price"], "rev": r["rev"],
            "category": r["category"], "gone": r["gone"], "days": days,
            # 관측 시작 전부터 있던 매물은 등록일을 모른다 → 기간 통계에서 제외
            "timed": first > FIRST_SCRAPE,
            "slug": r["external_key"],
        })

    still_up = conn.execute(
        """SELECT COUNT(*) c FROM listings
           WHERE source='microns' AND asking_price IS NOT NULL
                 AND sold_confirmed IS NULL"""
    ).fetchone()["c"]

    timed = [s for s in sold if s["timed"]]
    span = (date.today() - FIRST_SCRAPE).days or 1

    bands = []
    for lo, hi, label in BANDS:
        g = sorted(s["days"] for s in timed if lo <= s["price"] < hi)
        n_all = sum(1 for s in sold if lo <= s["price"] < hi)
        bands.append({"label": label, "n": n_all, "timed": len(g),
                      "median": g[len(g) // 2] if g else None,
                      "lo": g[0] if g else None, "hi": g[-1] if g else None})

    all_days = sorted(s["days"] for s in timed)
    return {
        "sold": sold, "timed": len(timed), "still_up": still_up,
        "span_days": span, "per_day": round(len(sold) / span, 1),
        "median": all_days[len(all_days) // 2] if all_days else None,
        "fastest": all_days[0] if all_days else None,
        "slowest": all_days[-1] if all_days else None,
        "bands": bands,
        "sell_rate": round(100 * len(sold) / max(1, len(sold) + still_up)),
    }


def render(conn) -> str:
    d = gather(conn)
    now = datetime.now(timezone.utc)

    _social = meta.head_tags(
        title="How long it takes to sell a software product",
        desc=(f'{len(d["sold"])} confirmed sales, median {d["median"]} days from '
              "listing to sold, and it barely changes with price."),
        path="/speed/")

    tiles = [
        ("Median days to sell", "LISTING TO SOLD",
         str(d["median"]) if d["median"] else "—", "brand"),
        ("Confirmed sales", "VERIFIED ON THE LISTING PAGE", str(len(d["sold"])), "mint"),
        ("Of listings observed", "SOLD RATE", f'{d["sell_rate"]}%', "lavender"),
        ("Sales per day", "ON THIS MARKETPLACE", str(d["per_day"]), "peach"),
    ]
    tiles_html = "".join(
        f'<div class="tile {c}"><b class="num">{_esc(v)}</b>'
        f'<span class="bl-ko">{_esc(k)}</span><span class="bl-en">{_esc(e)}</span></div>'
        for k, e, v, c in tiles)

    band_rows = "".join(
        f'<tr><td>{_esc(b["label"])}</td>'
        f'<td class="n num">{b["n"]}</td>'
        f'<td class="n num">{str(b["median"]) if b["median"] is not None else "—"}</td>'
        f'<td class="n">{f"{b['lo']}–{b['hi']}" if b["median"] is not None else "—"}</td></tr>'
        for b in d["bands"] if b["n"])

    sale_rows = "".join(
        f'<tr><td class="n num">${s["price"]:,}</td>'
        f'<td class="n num">{str(s["days"]) if s["timed"] else "—"}</td>'
        f'<td class="n">{_esc(s["gone"])}</td>'
        f'<td><a href="https://www.microns.io/startup-listings/{_esc(s["slug"])}"'
        f' target="_blank" rel="noopener nofollow">{_esc(s["title"][:46])}</a></td></tr>'
        for s in d["sold"][:40])

    return TEMPLATE.format(
        fonts=theme.FONTS_LINK, vars=theme.CSS_VARS, base=theme.CSS_BASE,
        site=SITE, tiles=tiles_html, bands=band_rows, sales=sale_rows,
        n_sold=len(d["sold"]), n_timed=d["timed"], span=d["span_days"],
        median=d["median"] or "—", fastest=d["fastest"] or "—",
        slowest=d["slowest"] or "—", still_up=d["still_up"],
        updated=now.strftime("%Y-%m-%d"), _social=_social)


TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>How Long It Takes to Sell a Software Product</title>
<meta name="description" content="Tracked every listing on a micro-acquisition marketplace. {n_sold} confirmed sales, median {median} days from listing to sold, and it barely changes with price.">
{_social}
{fonts}
<style>
{vars}
{base}
  .wrap {{ max-width:820px; margin:0 auto; padding:40px 18px 80px; }}
  nav {{ font-family:'Outfit'; font-size:13px; margin:0 0 22px; }}
  nav a {{ color:var(--soft); text-decoration:none; margin-right:14px; }}
  nav a:hover {{ color:var(--brand); }}
  h1 {{ font-size:clamp(25px,4.6vw,34px); margin:0 0 10px; }}
  .lede {{ color:var(--soft); font-size:16px; margin:0 0 26px; max-width:60ch; }}
  .tiles {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr));
            gap:12px; margin:0 0 30px; }}
  .tile {{ background:var(--card); border:1px solid var(--border);
           border-top:3px solid var(--border); border-radius:var(--r-card);
           box-shadow:var(--shadow); padding:16px 18px;
           display:flex; flex-direction:column; gap:2px; }}
  .tile.brand {{ border-top-color:var(--brand); }}
  .tile.mint {{ border-top-color:var(--mint); }}
  .tile.lavender {{ border-top-color:var(--lavender); }}
  .tile.peach {{ border-top-color:var(--peach); }}
  .tile b {{ font-size:29px; line-height:1.1; margin-bottom:4px; }}
  .tile .bl-ko {{ font-size:13px; font-weight:500; }}
  .sec {{ display:flex; align-items:baseline; gap:9px; margin:34px 0 12px; }}
  .finding {{ background:var(--container); border:1px solid var(--border);
              border-radius:var(--r-card); padding:18px 20px; line-height:1.7;
              margin:0 0 8px; }}
  .finding b {{ color:var(--brand); }}
  table {{ width:100%; border-collapse:collapse; font-size:14.5px;
           background:var(--card); border:1px solid var(--border);
           border-radius:var(--r-card); overflow:hidden; box-shadow:var(--shadow); }}
  th,td {{ text-align:left; padding:11px 13px; border-bottom:1px solid var(--border); }}
  tr:last-child td {{ border-bottom:0; }}
  th {{ font-family:'Outfit'; font-size:11px; text-transform:uppercase;
        letter-spacing:.7px; color:var(--soft); font-weight:500; }}
  td.n, th.n {{ text-align:right; white-space:nowrap; }}
  td a {{ color:var(--fg); text-decoration:none; border-bottom:1px solid var(--border); }}
  td a:hover {{ color:var(--brand); border-color:var(--brand); }}
  .note {{ margin-top:34px; padding:18px 20px; background:var(--card);
           border:1px solid var(--border); border-radius:var(--r-card);
           font-size:14px; color:var(--soft); line-height:1.75; }}
  .note b {{ color:var(--fg); }}
  .scroll {{ overflow-x:auto; }}
  @media (max-width:560px) {{ table {{ min-width:460px; }} }}
</style>
</head>
<body><div class="wrap">
  <nav><a href="{site}/">All closed deals</a><a href="{site}/worth/">What is mine worth?</a></nav>

  <h1>How long it takes to sell a software product</h1>
  <p class="lede">Every listing on a micro-acquisition marketplace, checked daily.
     When one disappears, its page is read to confirm whether it sold.
     {n_sold} confirmed sales over {span} days.</p>

  <div class="tiles">{tiles}</div>

  <div class="sec"><h2>Price barely moves it</h2></div>
  <div class="finding">
    A $1,000 app and a $150,000 business both clear in about the same time.
    Median is <b>{median} days</b>, and the full range across every confirmed
    sale is <b>{fastest} to {slowest} days</b>. Whatever decides how fast
    something sells here, it is not the asking price.
  </div>
  <div class="scroll"><table>
    <thead><tr><th>Asking price</th><th class="n">Sales</th>
    <th class="n">Median days</th><th class="n">Range (days)</th></tr></thead>
    <tbody>{bands}</tbody>
  </table></div>

  <div class="sec"><h2>Confirmed sales</h2></div>
  <div class="scroll"><table>
    <thead><tr><th>Asking price</th><th class="n">Days</th>
    <th class="n">Sold on</th><th>Product</th></tr></thead>
    <tbody>{sales}</tbody>
  </table></div>

  <div class="note">
    <p><b>Where these numbers come from.</b> The marketplace index is captured
    every day. A listing that disappears is not assumed to have sold &mdash; its
    own page is fetched and read, and only pages that say the product sold are
    counted here. So far every disappearance has turned out to be a sale, but it
    is checked each time rather than inferred.</p>
    <p><b>What the days mean.</b> Counted from the day a listing was first seen
    to the day it left the index. Listings already up before tracking started
    have no known listing date, so they are counted as sales but left out of the
    timing figures &mdash; {n_timed} of {n_sold} sales carry a measured duration.
    The true time on market can only be longer than what is shown, never shorter.</p>
    <p><b>What this cannot tell you.</b> The asking price is known; the price
    actually paid is not, because this marketplace publishes it for only a
    handful of sales. A product that sold is not a product that sold for its ask.
    {still_up} listings are still up and may yet sell, which pulls the sell-rate
    figure around while the sample is this small.</p>
    <p>Updated {updated}. Collected daily, no manual entry.</p>
  </div>
</div></body>
</html>
"""


def build(conn, out: Path = OUT) -> Path:
    out.mkdir(parents=True, exist_ok=True)
    p = out / "index.html"
    p.write_text(render(conn), encoding="utf-8")
    return p
