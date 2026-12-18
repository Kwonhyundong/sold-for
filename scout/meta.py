"""페이지 머리에 들어가는 공유·검색용 태그.

생성기가 네 개(site, seo, calc_site, speed_page)라 머리 블록도 네 벌이다.
공유 태그가 한 군데만 빠져도 그 페이지는 링크를 붙였을 때 민짜로 뜬다.
그래서 여기 한 번만 쓰고 네 곳에서 불러 쓴다.
"""
from __future__ import annotations

from html import escape

SITE = "https://kwonhyundong.github.io/sold-for"
OG_IMAGE = f"{SITE}/og.png"          # static/og.png 가 사이트 루트로 복사된다
OG_W, OG_H = 1200, 630


def _e(s: str) -> str:
    return escape(str(s), quote=True)


def head_tags(*, title: str, desc: str, path: str = "/") -> str:
    """공유 카드 + 정규 주소. path 는 사이트 루트 기준이고 슬래시로 끝낸다."""
    url = SITE + path
    return "\n".join([
        f'<link rel="canonical" href="{_e(url)}">',
        f'<meta property="og:type" content="website">',
        f'<meta property="og:site_name" content="Sold For">',
        f'<meta property="og:title" content="{_e(title)}">',
        f'<meta property="og:description" content="{_e(desc)}">',
        f'<meta property="og:url" content="{_e(url)}">',
        f'<meta property="og:image" content="{_e(OG_IMAGE)}">',
        f'<meta property="og:image:width" content="{OG_W}">',
        f'<meta property="og:image:height" content="{OG_H}">',
        f'<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{_e(title)}">',
        f'<meta name="twitter:description" content="{_e(desc)}">',
        f'<meta name="twitter:image" content="{_e(OG_IMAGE)}">',
    ])


def dataset_jsonld(*, n_deals: int, updated: str) -> str:
    """이 사이트는 실제로 데이터셋이다. 그렇게 표시하면 구글 데이터셋 검색에 잡힌다.

    없는 걸 꾸며 넣으면 역효과가 나므로, 사실인 항목만 적는다.
    """
    import json
    data = {
        "@context": "https://schema.org",
        "@type": "Dataset",
        "name": "Sold For — closing prices of software businesses",
        "description": (
            "Prices that software businesses, apps and websites actually closed "
            f"at, not the prices sellers asked. {n_deals} closed deals, each "
            "confirmed from the listing or the seller's own public account, "
            "collected once a day."
        ),
        "url": SITE + "/",
        "license": "https://creativecommons.org/licenses/by/4.0/",
        "isAccessibleForFree": True,
        "dateModified": updated,
        "creator": {"@type": "Person", "name": "Hyundong Kwon"},
        "keywords": [
            "acquisition prices", "micro-acquisition", "SaaS valuation",
            "exit price", "startup acquisition", "website sale price",
        ],
        "variableMeasured": [
            {"@type": "PropertyValue", "name": "Closing price", "unitText": "USD"},
            {"@type": "PropertyValue", "name": "Annual revenue at sale", "unitText": "USD"},
            {"@type": "PropertyValue", "name": "Days from listing to sold"},
        ],
    }
    return ('<script type="application/ld+json">'
            + json.dumps(data, ensure_ascii=False) + "</script>")


def breadcrumb_jsonld(trail: list[tuple[str, str]]) -> str:
    """[(이름, 경로)] 순서대로. 검색 결과에 경로가 같이 뜬다."""
    import json
    items = [
        {"@type": "ListItem", "position": i, "name": name,
         "item": SITE + path}
        for i, (name, path) in enumerate(trail, 1)
    ]
    return ('<script type="application/ld+json">'
            + json.dumps({"@context": "https://schema.org",
                          "@type": "BreadcrumbList",
                          "itemListElement": items}, ensure_ascii=False)
            + "</script>")
