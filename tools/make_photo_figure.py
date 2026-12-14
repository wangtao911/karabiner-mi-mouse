#!/usr/bin/env python3
"""Annotate docs/img/mouse-photo.jpg with leader lines and labels.

    python3 tools/make_photo_figure.py      # needs Pillow

Writes docs/img/mouse-buttons-photo.{en,zh}.png. Anchor points are given in
the pixels of the original photo and scaled with it.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
PHOTO = ROOT / "docs" / "img" / "mouse-photo.jpg"
OUT = ROOT / "docs" / "img"

PHOTO_W = 1200          # output width of the photo part
SIDE = 560              # white column on the right
FONT_CJK = "/System/Library/Fonts/Hiragino Sans GB.ttc"

ACCENT = (9, 105, 218, 255)
INK = (31, 35, 40)
MUTED = (87, 96, 106)

# Anchor coordinates are in the pixels of the *original* camera frame
# (2234x1234); they are scaled to whatever PHOTO_W the output uses.
ANCHOR_W = 2234
WHEEL = (560, 300)
BTN_B4 = (1400, 592)    # rear thumb button — button4 -> screenshot toolbar
BTN_B5 = (1070, 700)    # front thumb button — button5 -> Mission Control

TEXT = {
    "en": {
        "head": "Mi mouse  0x2717:0x5091",
        "h3": "Middle button (wheel)",
        "s3": ["single click → middle click (250 ms later)",
               "double click → Return",
               "hold → voice input (right Command)"],
        "h4": "Side button 1",
        "s4": ["→ Shift+Cmd+5  screenshot toolbar"],
        "h5": "Side button 2",
        "s5": ["→ Mission Control"],
        "foot": ["Button ids follow Karabiner-EventViewer.",
                 "All three thresholds live in parameters."],
    },
    "zh": {
        "head": "小米鼠标  0x2717:0x5091",
        "h3": "中键（滚轮）",
        "s3": ["单击 → 中键（250 毫秒后）",
               "双击 → 回车",
               "长按 → 语音输入（右 Command）"],
        "h4": "侧键 1",
        "s4": ["→ Shift+Cmd+5 截图工具条"],
        "h5": "侧键 2",
        "s5": ["→ 调度中心 Mission Control"],
        "foot": ["编号以 Karabiner-EventViewer 显示的 button 序号为准。",
                 "三个阈值都在 parameters 里可调。"],
    },
}

F_TITLE = ImageFont.truetype(FONT_CJK, 30, index=2)
F_SUB = ImageFont.truetype(FONT_CJK, 23, index=0)
F_SMALL = ImageFont.truetype(FONT_CJK, 17, index=0)
F_NUM = ImageFont.truetype(FONT_CJK, 22, index=2)


def draw_figure(lang):
    t = TEXT[lang]
    src = Image.open(PHOTO).convert("RGB")
    s = PHOTO_W / ANCHOR_W          # anchor scale, independent of source size
    photo = src.resize((PHOTO_W, round(src.height * PHOTO_W / src.width)), Image.LANCZOS)
    W, H = photo.width + SIDE, photo.height

    canvas = Image.new("RGB", (W, H), "white")
    canvas.paste(photo, (0, 0))
    d = ImageDraw.Draw(canvas, "RGBA")
    d.line([(photo.width, 0), (photo.width, H)], fill=(208, 215, 222), width=2)

    def pt(p):
        return (round(p[0] * s), round(p[1] * s))

    def leader(points, dot):
        for width, color in ((6, (255, 255, 255, 150)), (3, ACCENT)):
            d.line(points, fill=color, width=width, joint="curve")
        x, y = dot
        d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(255, 255, 255, 235))
        d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=ACCENT)

    def badge(cx, cy, num, r=19):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ACCENT)
        tw = d.textlength(num, font=F_NUM)
        d.text((cx - tw / 2, cy - r + 1), num, font=F_NUM, fill="white")

    x0 = photo.width
    lanes = {"3": round(150 * s), "4": round(600 * s), "5": round(760 * s)}

    # leaders: elbow from the part, then straight into the label block
    leader([pt(WHEEL), (pt(WHEEL)[0], lanes["3"]), (x0 - 6, lanes["3"])], pt(WHEEL))
    leader([pt(BTN_B4), (x0 - 6, pt(BTN_B4)[1])], pt(BTN_B4))
    leader([pt(BTN_B5), (pt(BTN_B5)[0], lanes["5"]), (x0 - 6, lanes["5"])], pt(BTN_B5))

    d.text((x0 + 46, 46), t["head"], font=F_SMALL, fill=MUTED)

    def block(y, num, title, subs):
        badge(x0 + 50, y + 4, num)
        d.text((x0 + 86, y - 12), title, font=F_TITLE, fill=INK)
        for i, line in enumerate(subs):
            d.text((x0 + 86, y + 24 + i * 29), line, font=F_SUB,
                   fill=ACCENT if i == 0 else MUTED)

    block(lanes["3"], "3", t["h3"], t["s3"])
    block(pt(BTN_B4)[1] - 4, "4", t["h4"], t["s4"])
    block(lanes["5"], "5", t["h5"], t["s5"])

    for i, line in enumerate(t["foot"]):
        d.text((x0 + 46, H - 62 + i * 23), line, font=F_SMALL, fill=MUTED)

    path = OUT / f"mouse-buttons-photo.{lang}.png"
    canvas.save(path, optimize=True)
    print(f"wrote {path.relative_to(ROOT)}  {canvas.size}")


def main():
    for lang in ("en", "zh"):
        draw_figure(lang)


if __name__ == "__main__":
    main()
