"""SNS 미리보기(og:image)용 대표이미지 생성.

사용: python make_thumb.py <출력파일명> "<큰 제목 1줄>" "<큰 제목 2줄>" "<카테고리>"
배경: assets/og_base.jpg (원장님 제공 사진, 2026-12-13). 1200x630 JPG를 assets/thumbs/ 에 저장.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent
BASE = ROOT / "assets" / "og_base.jpg"
OUT_DIR = ROOT / "assets" / "thumbs"
FONT_B = "C:/Windows/Fonts/malgunbd.ttf"
FONT_R = "C:/Windows/Fonts/malgun.ttf"
W, H = 1200, 630


def make(out_name, line1, line2, category):
    img = Image.open(BASE).convert("RGB")
    # 가운데(풀·석상 소실점) 기준으로 1200x630 크롭
    scale = max(W / img.width, H / img.height)
    img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    left = (img.width - W) // 2
    top = int((img.height - H) * 0.45)
    img = img.crop((left, top, left + W, top + H))

    # 글자 가독성: 아래쪽으로 갈수록 어두워지는 그라데이션
    shade = Image.new("L", (W, H))
    sd = ImageDraw.Draw(shade)
    for y in range(H):
        sd.line([(0, y), (W, y)], fill=int(90 + 120 * (y / H)))
    dark = Image.new("RGB", (W, H), (8, 20, 45))
    img = Image.composite(dark, img, shade.filter(ImageFilter.GaussianBlur(2)))

    d = ImageDraw.Draw(img)
    f_brand = ImageFont.truetype(FONT_B, 30)
    f_cat = ImageFont.truetype(FONT_B, 26)
    f_title = ImageFont.truetype(FONT_B, 64)
    f_foot = ImageFont.truetype(FONT_R, 24)

    d.text((60, 50), "황원장의 검진 결과 해석실", font=f_brand, fill=(255, 255, 255))
    # 카테고리 배지
    tw = d.textlength(category, font=f_cat)
    d.rounded_rectangle((60, 300, 60 + tw + 36, 346), radius=23, fill=(33, 150, 243))
    d.text((78, 304), category, font=f_cat, fill=(255, 255, 255))
    d.text((60, 368), line1, font=f_title, fill=(255, 255, 255))
    if line2:
        d.text((60, 448), line2, font=f_title, fill=(255, 224, 130))
    d.text((60, 566), "내과 전문의 황원장 · checkupdoctor.tistory.com", font=f_foot, fill=(210, 220, 235))

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / out_name
    img.save(out, "JPEG", quality=88)
    print(out)


if __name__ == "__main__":
    make(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "", sys.argv[4] if len(sys.argv) > 4 else "건강검진")
