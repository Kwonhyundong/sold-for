xValue 등록 (세 번째 매장, 2026-12-29 초대 메일 받음)
https://xvaluespace.com  → Sign in / Create free account → Sell

초대 메일: brokerage@xospace.co, 제목 "Invitation to List Sold For on XValue"
         (eyeouting@gmail.com 으로 수신)

════════════════════════════════════════════════════════════════
확인한 것 — 가도 되는 곳인가
════════════════════════════════════════════════════════════════
운영 주체  XOSpace (사우디). xospace.co 자사 사이트에 XValue 제품 섹션이
          그대로 들어 있음 → 보낸 도메인과 서비스 도메인이 다른 건 설명됨.
          (전 주소 xvalue.space → 현재 xvaluespace.com 으로 이전)
성격      MENA(중동·북아프리카) 중심 디지털 자산 거래소. 영어/아랍어 병행.
인증      사우디 Maroof 인증번호 364312 — 자사 사이트 자기 기재.
          maroof.sa 를 직접 못 열어서 교차확인 불가 → 확인불가
거래보호  $100 초과 거래는 에스크로. 자산 이전 확인 후 대금 지급.

수수료 (약관 10.1~10.3 원문 확인)
  ≤ $1,000          5%
  $1,000 ~ $10,000  3%
  > $10,000         1%
  ※ 이 성공수수료는 **구매자가 냅니다.** 약관 10.3:
     "The Seller receives the full final agreed asset sale price
      without deductions for XValue Platform success fees or
      payment and escrow-provider charges."
     $3,000 에 팔리면 우리 수령액 $3,000, 구매자가 약 $90 추가 부담.

독점 여부 (약관 8.4)
  "Listings are non-exclusive. A Seller may also market an asset
   elsewhere and may request removal of a listing at any time,
   without a removal penalty."
  → SideProjectors / PreRevMarket 와 동시에 올려도 됩니다.
  → 등록 유효기간 12개월, 정보가 그대로면 갱신 무료.

확인불가 / 주의
  · 실제 등록 매물 수와 구매자 유입량은 확인 못 했습니다. 목록 페이지가
    브라우저에서 그려져서 HTML에 안 들어옵니다. "$20M+ assets listed"
    는 자사 주장입니다.
  · 무료 플랜에 활성 매물 수 제한이 있는 것으로 보입니다(도움말에 "plan
    does not allow another active listing" 안내가 있음). 1건이면 무관.
  · 약관 10.4 — 중개인(broker)을 끼면 그 수수료는 별도이고 **판매자
    부담**입니다. 중개 계약은 하지 마세요.
  · 메일 링크를 누르지 말고 주소창에 xvaluespace.com 을 직접 치세요.
  · 에스크로 열리기 전에는 저장소 접근권도, 돈도 주지 마세요.

════════════════════════════════════════════════════════════════
칸별로 넣을 내용  (Quick listing 으로 시작하면 가장 빠릅니다)
════════════════════════════════════════════════════════════════

── Asset type ─────────────────────────────────────────────────
Online business  (없으면 Website / SaaS)

── Asset name ─────────────────────────────────────────────────
Sold For

── URL ────────────────────────────────────────────────────────
https://kwonhyundong.github.io/sold-for/

── Price (USD) ────────────────────────────────────────────────
3000
※ 세 곳 전부 $3,000 으로 통일. 다르면 신뢰를 잃습니다.

── Monthly revenue ────────────────────────────────────────────
0  (pre-revenue)

── Short description ──────────────────────────────────────────
A daily-updated database of what software businesses actually sold
for — closed prices, not asking prices.

── Description (본문) ─────────────────────────────────────────
Marketplaces publish what sellers ask. What a software business
actually sold for is either unpublished or scattered across sources,
so I built a collector that captures every listing daily and then
reads each individual listing page to confirm whether it sold.

209 closed deals with prices on record — 192 confirmed by reading the
marketplace listing page itself, 17 from founders' own public accounts.
499 listings are tracked daily in total; the rest are still open.

Checking daily for 42 days produced a figure no marketplace publishes:
the median listing clears in 3 days, 88% of listings sell rather than
expire, and price barely moves the timeline — a $1,000 app and a
$153,000 business take about the same time.

What is live:
 · the closed-deal database, 209 deals with the price they closed at
 · a time-to-sale page built from 119 tracked sales
 · a valuation tool that answers "what is mine worth" using
   comparable closed deals, not a multiple formula
 · an operator status page showing the collection health each day
210 pages in total, regenerated and redeployed every day by a
scheduled job.

How it runs: Python 3 standard library only — no dependencies, no
framework, no build step. SQLite for storage, GitHub Actions for the
daily job, GitHub Pages for hosting. $0/month, and that is not a
promotional tier: there is no database server, no paid API and no
third-party service in the stack.

What the buyer gets: the repository, the full historical database
(every daily snapshot since day one — this is the part that cannot be
recreated by starting over), and the generator that turns it into the
site. The daily job keeps running the moment the repository changes
hands; nothing needs to be rebuilt.

What it does not have: revenue, ads, signups or a mailing list. The
asking price reflects that. The finished part is the collection
pipeline and the dataset it has accumulated.

One thing you should know before you ask: Flippa supplied 178 of the
192 marketplace prices, and on 14 December it put its entire site
behind a bot challenge. It has refused every request since, and I have
not tried to get around it. Empire Flippers was added in its place on
29 December and now contributes 179 listings watched daily, 25 of them
already marked sold by the broker.

Empire Flippers publishes the price a business was listed at rather
than what it closed at, so those rows are labelled separately, sit
behind their own filter, and are excluded from the closing-price
count, median and range. The headline figure still describes closing
prices alone. The front page says all of this in a paragraph generated
from the collection log rather than written by hand, so it corrects
itself either way.

What that means for a buyer: swapping in Empire Flippers took one
parser function, because every source is one function. That is the
shape of the work here, not a rewrite. What cannot be recreated by
starting over is the 42 days of daily snapshots already in the
database.

── Reason for selling ─────────────────────────────────────────
I built the collector to answer a question for myself and it turned
into a dataset worth more to someone working in acquisitions full
time than to me. I would rather hand it over while the daily job is
running cleanly than let it go stale.

── Contact email ──────────────────────────────────────────────
eyeouting@gmail.com   (다른 두 곳과 같은 주소로)

── 스크린샷 ───────────────────────────────────────────────────
다른 등록에 쓴 것 그대로:
  1) 메인 (거래 목록)  2) 판매 소요 시간  3) 가치 평가  4) 운영 현황
