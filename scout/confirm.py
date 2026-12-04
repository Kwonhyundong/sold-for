"""사라진 매물이 정말 팔렸는지 상세 페이지에서 확인한다.

목록에서 사라지는 데는 두 가지 이유가 있다 — 팔렸거나, 판매자가 내렸거나.
둘을 섞으면 "팔림" 통계가 통계가 아니게 된다.

다행히 상세 페이지에는 판매 여부가 적혀 있다. 그래서 추측하지 않고 읽는다.
36건을 수동으로 돌려본 결과 전부 판매였지만, 그건 지금까지의 얘기일 뿐이라
앞으로도 매번 확인한다.
"""
import re
import time

from . import fetch, store

DETAIL = "https://www.microns.io/startup-listings/{slug}"

# 상세 페이지의 판매 표시. 사이트가 문구를 바꾸면 여기만 고친다.
SOLD_MARK = re.compile(r"Already\s+Sold", re.I)
# 일부 매물은 체결가도 공개한다
EXIT_PRICE = re.compile(
    r"<h5[^>]*>\s*\$([\d,]+)\s*</h5>\s*<div[^>]*>\s*Exit\s+Price", re.I | re.S)

DELAY_SECONDS = 0.8          # 남의 서버다. 급할 일 없다.


def check_one(slug: str) -> tuple[bool | None, int | None]:
    """(팔렸나, 체결가). 페이지를 못 읽으면 (None, None)."""
    try:
        page = fetch.get(DETAIL.format(slug=slug))
    except RuntimeError:
        return None, None
    if not page:
        return None, None
    sold = bool(SOLD_MARK.search(page))
    m = EXIT_PRICE.search(page)
    price = int(m.group(1).replace(",", "")) if m else None
    return sold, price


def run(conn, *, limit: int = 40) -> dict:
    """미확인 매물을 확인해 결과를 저장한다."""
    pending = store.delisted_without_check(conn, "microns")[:limit]
    sold = withdrawn = unknown = priced = 0

    for row in pending:
        is_sold, exit_price = check_one(row["external_key"])
        if is_sold is None:
            unknown += 1
        else:
            store.mark_sold(conn, row["id"], confirmed=is_sold,
                            delisted_on=row["gone_on"])
            if is_sold:
                sold += 1
                if exit_price:
                    conn.execute(
                        "UPDATE listings SET exit_price=COALESCE(exit_price,?) WHERE id=?",
                        (exit_price, row["id"]))
                    priced += 1
            else:
                withdrawn += 1
        conn.commit()
        time.sleep(DELAY_SECONDS)

    return {"checked": len(pending), "sold": sold, "withdrawn": withdrawn,
            "unknown": unknown, "exit_price_found": priced}
