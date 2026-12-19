"""쿠팡 파트너스 카드 2개(중간·하단)를 초안 HTML에 넣는다 — doctorhwang(tistory-automation) 방식.

사용: python -E -P coupang_cards.py drafts/<초안>.html "<검색어>" ["<대체 검색어>"]
  - 쿠팡 OpenAPI(tistory-automation/.env 키)로 상품 검색 → 상품명에 검색어가 들어간 것만, 이름 중복 제거 → 2개 선택
  - 초안의 <!-- COUPANG_MID --> / <!-- COUPANG_BOTTOM --> 자리를 카드로 교체
    (MID 표식이 없으면 doctorhwang처럼 본문 가운데 h2 앞에 넣음)
  - 상품이 1개뿐이면 대체 검색어로 2번째를 찾고, 그래도 없으면 같은 상품을 하단에도 사용
"""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TA = ROOT.parent / "tistory-automation"
sys.path.insert(0, str(TA))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(TA / ".env")
import modules.coupang_affiliate as ca  # noqa: E402  (load_dotenv 뒤에 import해야 키가 잡힘)

NOTICE = "* 이 게시물은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다."
MID_MARK = "<!-- COUPANG_MID -->"
BOTTOM_MARK = "<!-- COUPANG_BOTTOM -->"


def _score(name: str, query: str) -> int:
    """2 = 검색어 단어 모두 포함, 1 = 마지막 단어(핵심 명사)만 포함, 0 = 무관(제외)."""
    tokens = [t for t in query.split() if len(t) >= 2] or [query]
    compact = name.replace(" ", "")
    if all(t in compact for t in tokens):
        return 2
    return 1 if tokens[-1] in compact else 0


def find_products(queries: list[str], need: int = 2) -> list[dict]:
    picked, names = [], set()
    for q in queries:
        cands = [(s, it) for it in ca.search_products(q, limit=10)
                 if it.get("affiliate_url") and (s := _score(it.get("product_name", ""), q))]
        for _, it in sorted(cands, key=lambda x: -x[0]):  # 정렬은 안정적 → 같은 점수면 쿠팡 순위 유지
            if it["product_name"] in names:
                continue
            picked.append(it)
            names.add(it["product_name"])
            if len(picked) >= need:
                return picked
    return picked


def card(p: dict, position: str) -> str:
    name = html.escape(p["product_name"], quote=False)
    name_attr = html.escape(p["product_name"], quote=True)
    url = html.escape(p["affiliate_url"], quote=True)
    img = html.escape(p.get("image_url", ""), quote=True)
    price = p.get("product_price") or 0
    price_text = f"{int(price):,}원" if price else "쿠팡 추천"
    if position == "bottom":
        wrap = '<div style="border-top:1px solid #eee;margin-top:40px;padding-top:20px;">'
        notice = f'<p style="font-size:13px;color:#e74c3c;font-weight:bold;margin-bottom:10px;">{NOTICE}</p>'
    else:
        wrap = '<div style="margin:32px 0;padding-top:8px;">'
        notice = '<p style="font-size:11px;color:#aaa;margin-bottom:8px;">* 쿠팡 파트너스 활동 일환으로 수수료를 제공받을 수 있습니다.</p>'
    img_html = (f'<img src="{img}" alt="{name_attr}" style="width:80px;height:80px;object-fit:cover;'
                'border-radius:4px;flex-shrink:0;">') if img else ""
    return (
        f"{wrap}{notice}"
        f'<a href="{url}" target="_blank" rel="noopener sponsored" referrerpolicy="unsafe-url" '
        'style="display:flex;align-items:center;background:#fff;border:1px solid #e0e0e0;'
        'border-radius:8px;padding:16px 20px;text-decoration:none;color:#333;max-width:420px;">'
        f"{img_html}"
        f'<div style="padding-left:{"12px" if img_html else "0"}">'
        f'<strong style="font-size:15px;display:block;margin-bottom:4px;">{name}</strong>'
        f'<span style="font-size:13px;color:#666;display:block;margin-bottom:8px;">{price_text}</span>'
        '<span style="font-size:11px;color:#e74c3c;">COUPANG</span></div></a></div>'
    )


def inject(doc: str, mid: str, bottom: str) -> str:
    if MID_MARK in doc:
        doc = doc.replace(MID_MARK, mid)
    else:
        pos = [m.start() for m in re.finditer(r"<h2", doc)]
        if len(pos) >= 2:
            t = pos[len(pos) // 2]
            doc = doc[:t] + mid + doc[t:]
    if BOTTOM_MARK not in doc:
        raise SystemExit(f"초안에 {BOTTOM_MARK} 표식이 없습니다 (template.html 기준으로 작성할 것)")
    return doc.replace(BOTTOM_MARK, bottom)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    draft = Path(sys.argv[1])
    if not draft.is_absolute():
        draft = ROOT / draft
    queries = sys.argv[2:]
    products = find_products(queries)
    if not products:
        raise SystemExit(f"쿠팡 상품 없음: {queries} → 다른 검색어로 재실행")
    if len(products) == 1:
        products.append(products[0])
    doc = inject(draft.read_text(encoding="utf-8"), card(products[0], "middle"), card(products[1], "bottom"))
    draft.write_text(doc, encoding="utf-8")
    for pos, p in zip(("중간", "하단"), products):
        print(f"{pos}: {p['product_name']} | {p['product_price']} | {p['affiliate_url']}")


if __name__ == "__main__":
    main()
