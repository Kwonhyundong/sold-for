"""Empire Flippers 파서 회귀 테스트.

아래 조각은 실제 마켓플레이스 목록에서 카드 두 개를 떼어낸 것이다.
제일 중요한 검사는 마지막 것 — **exit_price 가 절대 채워지지 않는 것**이다.
여기가 공개하는 금액은 중개사 게시가라서, 체결가 칸에 들어가는 순간
"부르는 값이 아니라 실제 체결가" 라는 이 사이트의 한 문장이 거짓이 된다.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scout.parse import parse_empireflippers  # noqa: E402

FIXTURE = """
<div class="ti-left-inner">
  <div class="listing-number">#99215</div>
  <div class="listing-status">New Listing</div>
</div>
<div class="niches">Home, Hobbies, Agriculture</div>
<div class="monetization"><div class="label">Monetization</div>
  <div class="value">Display Advertising</div></div>
<a href="/listing/99215/" class="btn">View Listing</a>
<div class="top-info-niches"><span class="listing-price">$3,387,886</span></div>
<div class="bottom-info"><div class="metrics-wrapper">
  <div class="metric-item price"><div class="label">Price</div>
    <div class="value">$3,387,886</div></div>
  <div class="metric-item profit"><div class="label">Net Profit</div>
    <div class="value">$1,303,034</div></div>
  <div class="metric-item revenue"><div class="label">Revenue</div>
    <div class="value">$1,856,582</div></div>
  <div class="metric-item monetization"><div class="label">Monetization</div>
    <div class="value"><span class="tooltip-question" title="Display Advertising">
      Display Advertising</span></div></div>
  <div class="metric-item multiple"><div class="label">Multiple</div>
    <div class="value">2.6x</div></div>
</div></div>

<div class="ti-left-inner">
  <div class="listing-number">#88177</div>
  <div class="listing-status">Pending Sold</div>
</div>
<div class="niches">Home</div>
<div class="bottom-info"><div class="metrics-wrapper">
  <div class="metric-item price"><div class="label">Price</div>
    <div class="value">$7,171,129</div></div>
  <div class="metric-item profit"><div class="label">Net Profit</div>
    <div class="value">$1,886,613</div></div>
  <div class="metric-item revenue"><div class="label">Revenue</div>
    <div class="value">$8,101,133</div></div>
  <div class="metric-item monetization"><div class="label">Monetization</div>
    <div class="value">Amazon FBA, eCommerce</div></div>
</div></div>
"""


def main() -> int:
    failed = 0

    def check(cond, msg):
        nonlocal failed
        if not cond:
            failed += 1
            print(f"FAIL  {msg}")

    recs, warns = parse_empireflippers(FIXTURE)

    check(len(recs) == 2, f"카드 2개를 읽어야 하는데 {len(recs)}개")
    check(not warns, f"경고가 없어야 하는데 {warns}")

    if len(recs) == 2:
        a, b = recs
        check(a["external_key"] == "99215", f"번호 99215 가 아니라 {a['external_key']}")
        check(a["asking_price"] == 3_387_886, f"게시가가 {a['asking_price']}")
        check(a["revenue_amount"] == 1_856_582, f"매출이 {a['revenue_amount']}")
        check(a["revenue_period"] == "ttm", f"매출 기간이 {a['revenue_period']}")
        check(a["broker_status"] == "New Listing", f"상태가 {a['broker_status']}")
        check(a["category"] == "Display Advertising", f"분류가 {a['category']}")
        check(a["url"].endswith("/listing/99215/"), f"주소가 {a['url']}")

        check(b["broker_status"] == "Pending Sold", f"상태가 {b['broker_status']}")
        check(b["asking_price"] == 7_171_129, f"게시가가 {b['asking_price']}")
        # 여러 개가 와도 분류는 첫 번째 하나만
        check(b["category"] == "Amazon FBA", f"분류가 {b['category']}")

    # 이 검사를 지우지 말 것 — 상품 전체가 여기 걸려 있다
    for r in recs:
        check(r.get("exit_price") is None,
              f"#{r['external_key']}: 게시가가 체결가(exit_price) 칸에 들어갔다")

    # 마크업이 바뀌어 카드를 못 찾으면, 조용히 0건이 아니라 경고가 나와야 한다
    none, warns2 = parse_empireflippers("<html><body>개편됨</body></html>")
    check(none == [], "카드가 없으면 빈 목록이어야 함")
    check(any("카드를" in w for w in warns2), "마크업이 바뀌면 경고를 내야 함")

    # 쪽수가 늘면 알려 줘야 한다
    _, warns3 = parse_empireflippers(
        FIXTURE + '<a href="/marketplace/page/99/">99</a>')
    check(any("쪽으로 늘었다" in w for w in warns3), "쪽수가 늘면 경고를 내야 함")

    print(("실패 %d건" % failed) if failed else "Empire Flippers 파서 통과 ✓")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
