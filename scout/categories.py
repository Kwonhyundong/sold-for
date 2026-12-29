"""마켓플레이스가 적어 보낸 분류명을 사람이 읽는 이름으로 모은다.

긁어온 분류명은 손으로 적은 것이라 제멋대로다. 같은 업종이 'Mobile app',
'Mobile App', 'Apps', 'AndroidAppV2' 로 넷으로 갈라지면 페이지도 넷으로
갈라져 전부 얇아지고, 'AndroidAppV2' 같은 제목은 아무도 검색하지 않는다.
여기서 한 번 모아 준다.
"""
from __future__ import annotations

import re

# 왼쪽(소문자, 공백·기호 제거)을 만나면 오른쪽 이름으로 쓴다.
_MAP = {
    "ecommercestore": "Ecommerce store",
    "contentsite": "Content site",
    "content": "Content site",
    "saas": "SaaS",
    "service": "Service business",
    "amazonkdp": "Amazon KDP",
    "amazonfba": "Amazon FBA",
    "youtube": "YouTube channel",
    "youtubechannel": "YouTube channel",
    "iosappv2": "iOS app",
    "iosapp": "iOS app",
    "androidappv2": "Android app",
    "androidapp": "Android app",
    "mobileapp": "Mobile app",
    "apps": "Mobile app",
    "appssite": "Mobile app",
    "marketplace": "Marketplace",
    "webapp": "Web app",
    "softwaredevelopment": "Software development",
    "marketingagency": "Agency",
    "digitalagency": "Agency",
    "agency": "Agency",
    "otherserviceandagency": "Agency",
    # Empire Flippers 가 쓰는 '수익화 방식' 용어
    "displayadvertising": "Content site",
    "affiliate": "Content site",
    "affiliatesales": "Content site",
    "amazonassociates": "Content site",
    "ecommerce": "Ecommerce store",
    "dropshipping": "Ecommerce store",
    "amazonfbm": "Amazon FBM",
    "amazonmerch": "Amazon Merch",
    "leadgeneration": "Lead generation",
    "productizedservice": "Service business",
}


def normalize(raw: str | None) -> str | None:
    """표시용 이름. 모르는 값은 그대로 두되 첫 글자만 올린다."""
    if not raw:
        return None
    key = re.sub(r"[^a-z0-9]", "", raw.lower())
    if key in _MAP:
        return _MAP[key]
    s = raw.strip()
    return s[:1].upper() + s[1:] if s else None


def slug(raw: str | None) -> str | None:
    name = normalize(raw)
    if not name:
        return None
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or None


# 묶음 페이지 제목에 쓰는 복수형. 사람들이 검색창에 치는 말은
# "Ecommerce store" 가 아니라 "ecommerce stores" 쪽이다.
_PLURAL = {
    "Ecommerce store": "ecommerce stores",
    "Content site": "content sites",
    "SaaS": "SaaS businesses",
    "Service business": "service businesses",
    "Amazon KDP": "Amazon KDP businesses",
    "Amazon FBA": "Amazon FBA businesses",
    "YouTube channel": "YouTube channels",
    "iOS app": "iOS apps",
    "Android app": "Android apps",
    "Mobile app": "mobile apps",
    "Marketplace": "marketplaces",
    "Web app": "web apps",
    "Software development": "software development businesses",
    "Agency": "agencies",
}


def plural(name: str) -> str:
    """'Service business' → 'service businesses'. 모르는 건 뒤에 businesses 를 붙인다."""
    if not name:
        return "businesses"
    return _PLURAL.get(name, f"{name.lower()} businesses")


def sentence(name: str) -> str:
    """복수형을 문장 머리에 쓸 수 있게. 'iOS apps' 처럼 두 번째 글자가
    대문자면 상표 표기이므로 건드리지 않는다."""
    p = plural(name)
    if len(p) > 1 and p[1].isupper():
        return p
    return p[0].upper() + p[1:]
