#!/usr/bin/env python3
"""Refreshes animated 60fps assets/hsr-passport.svg every 6h via GitHub Actions."""

from __future__ import annotations

import base64
import io
import json
import os
import random
import subprocess
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
TPL = ROOT / ".github" / "passport_tpl"
OUT = ROOT / "assets" / "hsr-passport.svg"
LOGIN = os.environ.get("GITHUB_LOGIN", "meat-daemon-404")

QUERY = """
query($login: String!) {
  user(login: $login) {
    login
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { contributionCount } }
      }
    }
    repositories(first: 100, privacy: PUBLIC, isFork: false) {
      totalCount
      nodes { stargazerCount }
    }
  }
}
"""

GOLD = (238, 206, 132)
GOLD_BRIGHT = (255, 242, 198)
WHITE = (244, 246, 252)
MUTED = (176, 186, 210)


def load_font(candidates: list[str], size: int):
    for p in candidates:
        if Path(p).is_file():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def circle_img(im: Image.Image, size: int) -> Image.Image:
    im = im.convert("RGBA").resize((size, size), Image.Resampling.LANCZOS)
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).ellipse([0, 0, size, size], fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(im, (0, 0), m)
    return out


def contain_fit(im: Image.Image, tw: int, th: int) -> Image.Image:
    im = im.convert("RGBA")
    sc = min(tw / im.width, th / im.height)
    return im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.Resampling.LANCZOS)


def draw_star4(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float, fill, inner=0.22):
    pts = [
        (cx, cy - r), (cx + r * inner, cy - r * inner),
        (cx + r, cy), (cx + r * inner, cy + r * inner),
        (cx, cy + r), (cx - r * inner, cy + r * inner),
        (cx - r, cy), (cx - r * inner, cy - r * inner),
    ]
    d.polygon(pts, fill=fill)


def star4_svg_path(r: float = 8.5) -> str:
    ir = r * 0.24
    return f"M0,{-r:.1f} Q{ir:.1f},{-ir:.1f} {r:.1f},0 Q{ir:.1f},{ir:.1f} 0,{r:.1f} Q{-ir:.1f},{ir:.1f} {-r:.1f},0 Q{-ir:.1f},{-ir:.1f} 0,{-r:.1f} Z"


def fetch_stats() -> dict:
    payload = json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode("utf-8")
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=payload,
            headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": f"{LOGIN}-passport"},
            method="POST",
        )
        raw = json.loads(urllib.request.urlopen(req, timeout=30).read().decode("utf-8"))
    else:
        raw = json.loads(subprocess.check_output(["gh", "api", "graphql", "--input", "-"], input=payload).decode("utf-8"))
    u = raw["data"]["user"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    counts = [day["contributionCount"] for wk in cal["weeks"] for day in wk["contributionDays"]]
    return {
        "login": u["login"],
        "total": cal["totalContributions"],
        "max_day": max(counts) if counts else 0,
        "active_days": sum(1 for c in counts if c > 0),
        "repos": u["repositories"]["totalCount"],
        "stars": sum(n["stargazerCount"] for n in u["repositories"]["nodes"]),
    }


def main():
    stats = fetch_stats()
    w, h = 1080, 500
    bg = Image.open(TPL / "passport_bg.jpg").convert("RGBA")
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    f_serif_b = load_font(["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", r"C:\Windows\Fonts\georgiab.ttf"], 30)
    f_serif_num = load_font(["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", r"C:\Windows\Fonts\georgiab.ttf"], 32)
    f_serif = load_font(["/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", r"C:\Windows\Fonts\georgia.ttf"], 13)
    f_serif_sm = load_font(["/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", r"C:\Windows\Fonts\georgia.ttf"], 11)
    f_zh_22 = load_font(["/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", r"C:\Windows\Fonts\msyhbd.ttc"], 22)
    f_zh_14 = load_font(["/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", r"C:\Windows\Fonts\msyhbd.ttc"], 14)
    f_zh_13 = load_font(["/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", r"C:\Windows\Fonts\msyhbd.ttc"], 13)
    f_zh_12 = load_font(["/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", r"C:\Windows\Fonts\msyh.ttc"], 12)
    f_zh_11 = load_font(["/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", r"C:\Windows\Fonts\msyh.ttc"], 11)

    d.text((54, 40), "漫游签证", font=f_zh_22, fill=(*GOLD_BRIGHT, 255))
    d.text((156, 48), "TRAILBLAZE PROFILE", font=f_serif, fill=(*GOLD, 215))
    d.line([(54, 76), (528, 76)], fill=(*GOLD, 120), width=1)

    av = circle_img(Image.open(TPL / "icon_hyacine.png"), 88)
    d.ellipse([54, 96, 152, 194], fill=(22, 26, 52, 255), outline=(*GOLD_BRIGHT, 240), width=3)
    d.ellipse([49, 91, 157, 199], outline=(*GOLD, 105), width=1)
    ov.alpha_composite(av, (59, 101))
    d = ImageDraw.Draw(ov)

    d.text((174, 108), stats["login"], font=f_serif_b, fill=(*WHITE, 255))
    d.rounded_rectangle([174, 152, 326, 180], radius=14, fill=(24, 32, 62, 215), outline=(*GOLD, 160), width=1)
    d.text((250, 157), "GitHub 实时同步", anchor="mt", font=f_zh_12, fill=(*GOLD_BRIGHT, 245))

    d.rounded_rectangle([54, 218, 528, 336], radius=10, fill=(14, 20, 42, 190), outline=(*GOLD, 120), width=1)
    for i, (lbl, val) in enumerate([
        ("年度提交", f"{stats['total']:,}"),
        ("单日最高", f"{stats['max_day']}"),
        ("活跃天数", f"{stats['active_days']}"),
    ]):
        mx = 54 + i * 158 + 79
        d.text((mx, 232), val, anchor="mt", font=f_serif_num, fill=(*GOLD_BRIGHT, 255))
        d.text((mx, 272), lbl, anchor="mt", font=f_zh_12, fill=(*MUTED, 235))
        if i < 2:
            d.line([(54 + (i + 1) * 158, 232), (54 + (i + 1) * 158, 290)], fill=(*GOLD, 85), width=1)

    d.line([(72, 298), (510, 298)], fill=(*GOLD, 70), width=1)
    d.text((134, 308), f"公开仓库  {stats['repos']}", anchor="mt", font=f_zh_13, fill=(*WHITE, 235))
    d.line([(291, 305), (291, 328)], fill=(*GOLD, 80), width=1)
    d.text((406, 308), f"获得 Star  {stats['stars']}", anchor="mt", font=f_zh_13, fill=(*WHITE, 235))

    d.text((54, 358), "支援角色", font=f_zh_14, fill=(*GOLD, 240))
    d.text((120, 361), "FEATURED SHOWCASE  ·  8 / 8", font=f_serif_sm, fill=(*MUTED, 200))

    supports = [
        ("icon_hyacine.png",   "el_wind.png",    "风堇",   (125, 211, 252)),
        ("icon_acheron.png",   "el_thunder.png", "黄泉",   (255, 108, 138)),
        ("icon_firefly.png",   "el_fire.png",    "流萤",   (110, 231, 183)),
        ("icon_castorice.png", "el_quantum.png", "遐蝶",   (196, 162, 255)),
        ("icon_cyrene.png",    "el_ice.png",     "昔涟",   (249, 168, 212)),
        ("icon_theherta.png",  "el_ice.png",     "大黑塔", (192, 132, 252)),
        ("icon_sw.png",        "el_quantum.png", "银狼",   (56, 189, 248)),
        ("icon_sparkle.png",   "el_quantum.png", "花火",   (251, 113, 133)),
    ]
    for i, (ic_fn, el_fn, nm, acc) in enumerate(supports):
        sx = 54 + i * 60
        sy = 392
        d.ellipse([sx, sy, sx + 50, sy + 50], fill=(22, 28, 56, 255), outline=(*acc, 235), width=2)
        ov.alpha_composite(circle_img(Image.open(TPL / ic_fn), 46), (sx + 2, sy + 2))
        el_im = contain_fit(Image.open(TPL / el_fn), 17, 17)
        d.ellipse([sx - 2, sy + 33, sx + 19, sy + 54], fill=(12, 16, 34, 240), outline=(*acc, 200), width=1)
        ov.alpha_composite(el_im, (sx, sy + 35))
        d = ImageDraw.Draw(ov)
        d.text((sx + 25, sy + 56), nm, anchor="mt", font=f_zh_11, fill=(*WHITE, 230))

    d.rounded_rectangle([12, 12, w - 12, h - 12], radius=16, outline=(*GOLD, 210), width=2)
    d.rounded_rectangle([17, 17, w - 17, h - 17], radius=12, outline=(*GOLD_BRIGHT, 85), width=1)
    for sx, sy in [(26, 26), (w - 26, 26), (26, h - 26), (w - 26, h - 26)]:
        draw_star4(d, sx, sy, 6.5, (*GOLD_BRIGHT, 235))

    bg.alpha_composite(ov)
    buf = io.BytesIO()
    bg.convert("RGB").save(buf, format="JPEG", quality=86, optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")

    # 60fps pure-SVG SMIL VFX overlay
    rng = random.Random(100)
    parts = [
        '<g opacity="0.52">'
        '<circle cx="820" cy="240" r="186" fill="none" stroke="#7dd3fc" stroke-width="1.2" stroke-dasharray="18 10 4 10">'
        '<animateTransform attributeName="transform" type="rotate" from="0 820 240" to="360 820 240" dur="34s" repeatCount="indefinite"/>'
        '</circle>'
        '<circle cx="820" cy="240" r="226" fill="none" stroke="#f5d78e" stroke-width="0.9" stroke-dasharray="6 12">'
        '<animateTransform attributeName="transform" type="rotate" from="360 820 240" to="0 820 240" dur="46s" repeatCount="indefinite"/>'
        '</circle></g>',
        f'<rect x="-240" y="0" width="150" height="{h}" fill="url(#foilP)" transform="skewX(-22)">'
        f'<animate attributeName="x" values="-240;{w + 260};{w + 260}" keyTimes="0;0.34;1" dur="6.8s" repeatCount="indefinite"/></rect>',
        '<circle cx="820" cy="240" r="60" fill="none" stroke="#7dd3fc" stroke-width="1.6" opacity="0">'
        '<animate attributeName="r" values="70;260" dur="4.6s" repeatCount="indefinite"/>'
        '<animate attributeName="opacity" values="0.55;0" dur="4.6s" repeatCount="indefinite"/></circle>',
        '<circle cx="103" cy="145" r="54" fill="none" stroke="#fff3c4" stroke-width="1.2" stroke-dasharray="16 10" opacity="0.72">'
        '<animateTransform attributeName="transform" type="rotate" from="0 103 145" to="360 103 145" dur="18s" repeatCount="indefinite"/></circle>',
    ]
    cols = ["#7dd3fc", "#f9a8d4", "#fff3c4", "#a7f3d0"]
    for i in range(18):
        px, py = rng.uniform(360, w - 30), rng.uniform(40, h - 20)
        sr, dur, beg = rng.uniform(3.5, 7.5), rng.uniform(4.2, 7.5), rng.uniform(0, 6.0)
        parts.append(
            f'<g transform="translate({px:.1f},{py:.1f})"><path d="{star4_svg_path(sr)}" fill="{cols[i % 4]}" opacity="0">'
            f'<animateTransform attributeName="transform" type="translate" values="0,35;0,-120" dur="{dur:.2f}s" begin="-{beg:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.95;0.5;0" dur="{dur:.2f}s" begin="-{beg:.2f}s" repeatCount="indefinite"/></path></g>'
        )
    for (sx, sy), bi in zip([(26, 26), (w - 26, 26), (26, h - 26), (w - 26, h - 26)], [0, 0.8, 1.6, 2.4]):
        parts.append(
            f'<g transform="translate({sx},{sy})"><path d="{star4_svg_path(8.5)}" fill="#fff3c4" opacity="0.4">'
            f'<animate attributeName="opacity" values="0.35;1;0.35" dur="3.0s" begin="-{bi}s" repeatCount="indefinite"/></path></g>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
  <defs>
    <clipPath id="cpP"><rect x="12" y="12" width="{w - 24}" height="{h - 24}" rx="16"/></clipPath>
    <linearGradient id="foilP" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#7dd3fc" stop-opacity="0"/>
      <stop offset="46%" stop-color="#fff3c4" stop-opacity="0.16"/>
      <stop offset="52%" stop-color="#ffffff" stop-opacity="0.24"/>
      <stop offset="58%" stop-color="#7dd3fc" stop-opacity="0.15"/>
      <stop offset="100%" stop-color="#7dd3fc" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <g clip-path="url(#cpP)">
    <image href="data:image/jpeg;base64,{b64}" width="{w}" height="{h}"/>
    {''.join(parts)}
  </g>
</svg>
"""
    OUT.write_text(svg, encoding="utf-8")
    print(f"updated {OUT.relative_to(ROOT)} ({stats})")


if __name__ == "__main__":
    main()
