SideProjectors 등록 (먼저 할 것)
https://www.sideprojectors.com  → 가입 후 "Submit a project"

비용: 일반 판매 등록은 유료 표시가 없음 (무료로 보임).
      유료 항목은 경매 방식 $5, 홍보 글 게재 $20 — 둘 다 우리는 안 씀.
      판매 수수료: 안내 페이지 없음 — 확인불가
심사: 사람이 거르는 단계는 확인되지 않음. 매출 없는 매물도 그대로 올라가 있음
      ("Monthly Visitors: pre-launch" 로 등재된 매물이 현재 여러 건 확인됨)

════════════════════════════════════════════════════════════════
칸별로 넣을 내용
════════════════════════════════════════════════════════════════

── Project name ───────────────────────────────────────────────
Sold For

── Tagline / short description ────────────────────────────────
A daily-updated database of what software businesses actually sold
for — closed prices, not asking prices.

── Project type ───────────────────────────────────────────────
SaaS
(Website 로 분류해도 맞지만, SaaS 쪽이 사는 사람이 더 많습니다)

── Markets / tags ─────────────────────────────────────────────
Analytics, Business Intelligence, Data, SaaS, Marketplace
(목록에서 고르는 방식입니다. 비슷한 이름이 있으면 그걸 고르세요)

── Website URL ────────────────────────────────────────────────
https://kwonhyundong.github.io/sold-for/

── Listing type ───────────────────────────────────────────────
For sale

── Asking price ───────────────────────────────────────────────
3000  (USD)
※ PreRevMarket 에도 같은 $3,000 을 씁니다. 두 곳 가격이 다르면 신뢰를 잃습니다.

── Average Monthly Revenue ────────────────────────────────────
Pre-revenue
(이 값이 선택지에 있습니다. 비워두거나 다른 값을 넣지 마세요)

── Monthly Visitors ───────────────────────────────────────────
Search Console 에 뜨는 실제 숫자. 없으면 pre-launch.

── What's included (여러 개 체크) ─────────────────────────────
  ☑ Source code
  ☑ All related data
  ☑ Domain  ← GitHub Pages 주소만 넘기면 체크하지 마세요.
               별도 도메인을 사서 붙인 뒤라면 체크.
  ☐ Users / customers  (없으므로 체크 안 함)
  ☐ Social media accounts (없으므로 체크 안 함)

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
 · a time-to-sale page built from daily snapshots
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

── Next step (사는 사람이 바로 뭘 할 수 있는지) ───────────────
The dataset answers a question founders pay for and search for every
day: "what did something like mine sell for, and how long will it
take?" The pages are already structured one deal per page, which is
how that search traffic lands. The obvious next moves are an email
digest of each week's closed deals, a paid tier for the valuation
tool, and broker or marketplace sponsorship — all of which need the
daily collection to already exist, which is what is being sold.

── Reason for selling ─────────────────────────────────────────
I built the collector to answer a question for myself and it turned
into a dataset worth more to someone working in acquisitions full
time than to me. I would rather hand it over while the daily job is
running cleanly than let it go stale.

── 스크린샷 (3~4장 올리는 칸이 있습니다) ─────────────────────
이 세션에서 뽑아 드린 파일을 그대로 올리세요:
  1) 메인 (거래 목록)
  2) 판매 소요 시간 페이지
  3) 가치 평가 페이지
  4) 운영 현황 페이지
