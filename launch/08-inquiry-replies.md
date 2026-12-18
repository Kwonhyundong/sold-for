문의가 오면 보낼 답장 (영문)
수신처: eyeouting@gmail.com  ← PreRevMarket 매물 페이지에 이 주소가 걸려 있습니다

규칙
 · 24시간 안에 답장. 이 바닥은 중위 3일 안에 거래가 끝납니다.
 · 숫자를 부풀리지 않습니다. 사는 사람은 사이트를 먼저 열어봅니다.
 · 가격을 먼저 깎지 않습니다. 상대가 제시하게 둡니다.

════════════════════════════════════════════════════════════════
1) 첫 문의 — "관심 있다 / 더 알려달라"
════════════════════════════════════════════════════════════════
Subject: Re: Sold For

Hi <이름>,

Thanks for reaching out. Here is the full picture.

What it is: a collector that captures every listing on micro-acquisition
marketplaces once a day, then opens each listing's own page to confirm
whether it sold or was withdrawn. 204 closed deals with prices on record, and 280 listings tracked daily.

The part that cannot be recreated: the daily snapshots. Because the
collection has run every day since day one, it answers a question no
marketplace publishes — how long a listing takes to sell. 75 confirmed
sales so far, median 3 days, 83% of listings sell rather than expire,
and the asking price barely moves the timeline. Starting this today
means waiting a month before the first useful number.

What transfers: the GitHub repository, the full historical SQLite
database, the daily collection workflow, and the generator that builds
the 214 pages. The daily job keeps running the moment the repository
changes hands — nothing needs rebuilding.

Running cost: $0/month. Python standard library only, no dependencies,
no database server, no paid APIs. Static hosting and the scheduled job
both sit on free tiers.

What it does not have: revenue, ads, signups or a mailing list. The
$3,000 asking price reflects that. What is finished is the pipeline
and the dataset.

Happy to walk you through the repository on a call or just answer
questions by email, whichever you prefer.

Best,
Hyundong

════════════════════════════════════════════════════════════════
2) "왜 $3,000 인가"
════════════════════════════════════════════════════════════════
Two things set the price.

First, the time. The dataset is only valuable because it has been
collected daily without a gap. Rebuilding it means starting at zero
and waiting — the code can be rewritten in a weekend, the history
cannot.

Second, what it costs to run: nothing. There is no server bill to
inherit and no vendor to keep paying, so the whole price goes into
the asset rather than into covering a monthly burn.

I am open to a reasonable offer, but I would rather hold it than
sell it below what the collection history is worth.

════════════════════════════════════════════════════════════════
3) "매출이 없는데" / "트래픽이 없는데"
════════════════════════════════════════════════════════════════
That is correct, and I have not dressed it up anywhere in the listing.

I did not try to monetise it. The pages went up structured one deal
per page, which is how search traffic for "what did X sell for" lands,
but it is new and I have not built on that. There is no email list and
no paid tier.

What I am selling is the collection pipeline and the history it has
accumulated, to someone who will do the part I did not.

════════════════════════════════════════════════════════════════
4) 인수 절차 (상대가 사겠다고 하면)
════════════════════════════════════════════════════════════════
Suggested handover, and I am flexible on all of it:

1. You review the repository and the database first — I can give
   read access before any money moves.
2. Payment. I would use Escrow.com for anything at this size and
   split the fee, or PayPal if you prefer and we agree on the order.
3. I transfer the GitHub repository to your account, which carries
   the full commit history and the database with it.
4. I stay available for two weeks afterwards for any question about
   the pipeline, at no charge.

The daily job runs on GitHub Actions, so it continues under your
account without any migration step.

════════════════════════════════════════════════════════════════
5) 거절할 때 (너무 낮은 제안)
════════════════════════════════════════════════════════════════
Thanks for the offer. That is below what I am willing to take, so I
will pass for now — but if you change your mind the listing stays up
and I am easy to reach.
