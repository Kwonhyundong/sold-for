PreRevMarket 등록
https://www.prerevmarket.com/submit

비용: $19 (할인코드 PRMBlackFriday26 쓰면 약 $15)
포함: 사이트 등재 + 뉴스레터 소개 + X 소개 + 영구 백링크
판매 수수료는 안내에 없음 — 확인불가

⚠️ 시작 전 확인할 것
  · X(트위터) 계정 주소가 필수입니다. 없으면 등록이 안 됩니다.
  · 결제가 먼저고 그다음 심사입니다 ("After payment your listing
    will be reviewed and published"). 반려될 경우 환불 여부는 안내에 없습니다.

════════════════════════════════════════════════════════════════
칸별로 넣을 내용
════════════════════════════════════════════════════════════════

── Your name ──────────────────────────────────────────────────
Hyundong Kwon

── Your email ─────────────────────────────────────────────────
kwonhyundong@gmail.com

── Your X (Twitter) URL ───────────────────────────────────────
(본인 X 계정 주소. 예: https://x.com/아이디)
없으면 등록 불가.

── Category (선택지에서 고르는 칸) ───────────────────────────
Database
(선택지: Database / Extension / Marketplace / Web App /
 Content Site / Mobile App / Micro-SaaS / Directory.
 "Database" 가 제일 정확합니다 — 실제로 데이터베이스를 파는 거라서요)

── Startup name ───────────────────────────────────────────────
Sold For

── Site URL ───────────────────────────────────────────────────
https://kwonhyundong.github.io/sold-for/

── Description ────────────────────────────────────────────────
A database of what software businesses actually sold for — closed
prices, not asking prices — collected automatically every day. It also
tracks how long listings take to sell, which no marketplace publishes.

── Number of users ────────────────────────────────────────────
0
※ 정확한 숫자는 Search Console 에서 확인한 뒤 그 값을 넣으세요.
  조회수가 있으면 그 수를, 없으면 0 을 그대로 씁니다.
  부풀리면 안 됩니다 — 사는 사람이 제일 먼저 확인하는 숫자입니다.

── Tech stack ─────────────────────────────────────────────────
Python 3 (standard library only, no dependencies), SQLite, static HTML,
GitHub Actions, GitHub Pages

── Expenses ───────────────────────────────────────────────────
$0/month — static hosting and scheduled jobs both run on free tiers,
no database server, no paid APIs

── Asking price ───────────────────────────────────────────────
$3k

════════════════════════════════════════════════════════════════
Description 칸이 더 길어도 된다면 이걸 쓰세요
════════════════════════════════════════════════════════════════

Marketplaces publish what sellers ask. What a software business
actually sold for is either unpublished or scattered, so I built a
collector that captures the index daily and reads each listing's own
page to confirm whether it sold.

209 closed deals on record. 119 sales tracked from listing to sold, which
produced a figure nobody publishes: the median listing clears in 3
days, and a $1,000 app takes about as long as a $153,000 business.

Four pages are live: the deal database, a time-to-sale page, a
valuation tool that shows comparable closed deals, and an operator
status page. 208 pages total, regenerated and redeployed daily by a
scheduled job. No revenue, no ads, no signup — the asking price
reflects that. What is finished is the collection pipeline and the
dataset, which is the part that takes time.

Flippa supplied 178 of the 192 marketplace prices and, on 14 December,
put its whole site behind a bot challenge; it has refused every request
since and I have not tried to get around it. Empire Flippers replaced
it on 29 December — 179 listings watched daily, 25 already marked sold.
Empire Flippers publishes list prices rather than closing prices, so
those rows are labelled separately and left out of the headline count,
median and range. Swapping it in took one parser function, because
every source is one function. The 42 days of daily snapshots already in
the database are what cannot be recreated by starting over.

Runs on $0/month. Python standard library only, no dependencies.
