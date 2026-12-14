#!/usr/bin/env python3
"""Regenerate docs/mouse-buttons.{en,zh}.svg.

The drawing is geometry-only; all wording lives in TEXT, so both language
variants always share the same layout. Run from the repo root:

    python3 tools/make_diagram.py

Standard library only.
"""

from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs"

FONT = '-apple-system, BlinkMacSystemFont, "PingFang SC", "Helvetica Neue", Arial, sans-serif'

# Mouse silhouette, top view. Buttons are clipped to this path so their
# outline *is* the silhouette instead of a floating rectangle.
BODY = (
    "M300 76 C350 76 384 108 390 168 L396 400 C400 470 386 520 366 548 "
    "C348 570 326 580 300 580 C274 580 252 570 234 548 C214 520 200 470 204 400 "
    "L210 168 C216 108 250 76 300 76 Z"
)

TEXT = {
    "en": {
        "title": "Mi mouse button map",
        "desc": (
            "Top view of the mouse. The middle button (scroll wheel) is a three-way gesture "
            "button: a single click is a middle click, a quick double click is Return, holding "
            "it is the voice input key. The two thumb buttons open the screenshot toolbar and "
            "Mission Control."
        ),
        "h3": "Middle button (scroll wheel)",
        "k_click": "Single click",
        "v_click": "→ middle click (sent 250 ms later)",
        "k_double": "Double click",
        "v_double": "→ Return / Enter",
        "k_hold": "Hold ≥ 500 ms",
        "v_hold": "→ voice input (right Command)",
        "note": "A single click waits out the double-click window — the price of three actions on one button.",
        "h4": "Side button 1",
        "v4": "→ ⇧⌘5  screenshot toolbar",
        "h5": "Side button 2",
        "v5": "→ Mission Control",
        "foot": [
            "Numbers follow the button ids shown in Karabiner-EventViewer.",
            "All three thresholds live in parameters — none of them is hard-coded in the rules.",
        ],
    },
    "zh": {
        "title": "小米鼠标按键映射",
        "desc": (
            "鼠标俯视图。中键（滚轮）是三档手势键：单击是中键，快速双击是回车，按住是语音输入键。"
            "两个侧键分别打开截图工具条和调度中心。"
        ),
        "h3": "中键（滚轮）",
        "k_click": "单击",
        "v_click": "→ 鼠标中键（250 毫秒后发出）",
        "k_double": "双击",
        "v_double": "→ 回车 Return",
        "k_hold": "长按 ≥ 500 毫秒",
        "v_hold": "→ 语音输入（右 Command）",
        "note": "单击要等双击窗口关闭才发出——三个动作挤在一个键上的代价。",
        "h4": "侧键（拇指键）",
        "v4": "→ ⇧⌘5  截图工具条",
        "h5": "侧键（拇指键）",
        "v5": "→ 调度中心 Mission Control",
        "foot": [
            "编号以 Karabiner-EventViewer 显示的 button 序号为准。",
            "三个阈值都在 parameters 里可调，规则本身不含硬编码数值。",
        ],
    },
}

STYLE = f"""
    text {{ font-family: {FONT}; fill: #1f2328; }}
    .body {{ fill: #eef1f4; stroke: #c6ced6; stroke-width: 3; }}
    .btn {{ fill: #ffffff; }}
    .seam {{ stroke: #c6ced6; stroke-width: 2; }}
    .wheel {{ fill: #0969da; }}
    .ridge {{ stroke: #ffffff; stroke-width: 2.5; stroke-linecap: round; opacity: .75; }}
    .badge {{ fill: #0969da; }}
    .badgeText {{ fill: #ffffff; font-size: 17px; font-weight: 700; text-anchor: middle; dominant-baseline: central; }}
    .lead {{ stroke: #0969da; stroke-width: 2; stroke-dasharray: 5 4; fill: none; }}
    .h {{ font-size: 21px; font-weight: 700; }}
    .k {{ font-size: 19px; font-weight: 600; }}
    .v {{ font-size: 19px; fill: #0969da; font-weight: 600; }}
    .n {{ font-size: 15px; fill: #57606a; }}
    .divider {{ stroke: #eaeef2; stroke-width: 2; }}
"""

ROW_Y = (200, 242, 284)
HEAD3_Y, NOTE_Y, DIV1 = 150, 322, 352
HEAD4_Y, DIV2, HEAD5_Y, FOOT_Y = 404, 450, 502, 566


def badge(cx, cy, num, r=17):
    return (
        f'<circle class="badge" cx="{cx}" cy="{cy}" r="{r}"/>'
        f'<text class="badgeText" x="{cx}" y="{cy}">{num}</text>'
    )


def build(lang):
    t = TEXT[lang]
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="650" '
        'viewBox="0 0 1180 650" role="img" aria-labelledby="ttl dsc">',
        f'  <title id="ttl">{escape(t["title"])}</title>',
        f'  <desc id="dsc">{escape(t["desc"])}</desc>',
        f'  <style>{STYLE}  </style>',
        '  <rect width="1180" height="650" fill="#ffffff"/>',
        f'  <defs><clipPath id="body"><path d="{BODY}"/></clipPath></defs>',
        f'  <path class="body" d="{BODY}"/>',
        '  <g clip-path="url(#body)">',
        '    <rect class="btn" x="180" y="70" width="120" height="180"/>',
        '    <rect class="btn" x="300" y="70" width="130" height="180"/>',
        '  </g>',
        '  <line class="seam" x1="300" y1="76" x2="300" y2="250"/>',
        '  <line class="seam" x1="206" y1="250" x2="394" y2="250"/>',
        # scroll wheel = button 3
        '  <rect class="wheel" x="279" y="120" width="42" height="96" rx="16"/>',
        '  <line class="ridge" x1="288" y1="144" x2="312" y2="144"/>',
        '  <line class="ridge" x1="288" y1="168" x2="312" y2="168"/>',
        '  <line class="ridge" x1="288" y1="192" x2="312" y2="192"/>',
        # thumb buttons = button 4 / 5
        '  <rect class="btn" x="180" y="286" width="40" height="54" rx="12" stroke="#c6ced6" stroke-width="2"/>',
        '  <rect class="btn" x="180" y="356" width="40" height="54" rx="12" stroke="#c6ced6" stroke-width="2"/>',
        # leaders + badges
        '  <path class="lead" d="M321 168 L436 168"/>',
        badge(452, 168, "3"),
        # front thumb button is button5, rear one is button4 (verified on the device)
        '  <path class="lead" d="M180 313 L164 313"/>',
        badge(148, 313, "5"),
        '  <path class="lead" d="M180 383 L164 383"/>',
        badge(148, 383, "4"),
        # panel
        badge(512, HEAD3_Y - 7, "3", 15),
        f'  <text class="h" x="538" y="{HEAD3_Y}">{escape(t["h3"])}</text>',
        f'  <text class="k" x="500" y="{ROW_Y[0]}">{escape(t["k_click"])}</text>',
        f'  <text class="v" x="700" y="{ROW_Y[0]}">{escape(t["v_click"])}</text>',
        f'  <text class="k" x="500" y="{ROW_Y[1]}">{escape(t["k_double"])}</text>',
        f'  <text class="v" x="700" y="{ROW_Y[1]}">{escape(t["v_double"])}</text>',
        f'  <text class="k" x="500" y="{ROW_Y[2]}">{escape(t["k_hold"])}</text>',
        f'  <text class="v" x="700" y="{ROW_Y[2]}">{escape(t["v_hold"])}</text>',
        f'  <text class="n" x="500" y="{NOTE_Y}">{escape(t["note"])}</text>',
        f'  <line class="divider" x1="500" y1="{DIV1}" x2="1130" y2="{DIV1}"/>',
        badge(512, HEAD4_Y - 7, "4", 15),
        f'  <text class="h" x="538" y="{HEAD4_Y}">{escape(t["h4"])}</text>',
        f'  <text class="v" x="700" y="{HEAD4_Y}">{escape(t["v4"])}</text>',
        f'  <line class="divider" x1="500" y1="{DIV2}" x2="1130" y2="{DIV2}"/>',
        badge(512, HEAD5_Y - 7, "5", 15),
        f'  <text class="h" x="538" y="{HEAD5_Y}">{escape(t["h5"])}</text>',
        f'  <text class="v" x="700" y="{HEAD5_Y}">{escape(t["v5"])}</text>',
        f'  <text class="n" x="500" y="{FOOT_Y}">{escape(t["foot"][0])}</text>',
        f'  <text class="n" x="500" y="{FOOT_Y + 26}">{escape(t["foot"][1])}</text>',
        '</svg>',
    ]
    return "\n".join(parts) + "\n"


def main():
    OUT.mkdir(exist_ok=True)
    for lang in ("en", "zh"):
        path = OUT / f"mouse-buttons.{lang}.svg"
        path.write_text(build(lang), encoding="utf-8")
        print(f"wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
