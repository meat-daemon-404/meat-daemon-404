#!/usr/bin/env python3
"""Refreshes unified 1344x622 HD 60fps assets/hsr-passport.svg every 6h via GitHub Actions."""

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


def star4_path(r: float = 9.5, inner: float = 0.2) -> str:
    ir = r * inner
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
    w, h = 1344, 622
    bg = Image.open(TPL / "passport_bg.jpg").convert("RGBA")
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    sb = ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", r"C:\Windows\Fonts\georgiab.ttf"]
    sr = ["/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", r"C:\Windows\Fonts\georgia.ttf"]
    zb = ["/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", r"C:\Windows\Fonts\msyhbd.ttc"]
    zr = ["/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", r"C:\Windows\Fonts\msyh.ttc"]

    d.text((68, 48), "漫游签证", font=load_font(zb, 28), fill=(*GOLD_BRIGHT, 255))
    d.text((196, 58), "TRAILBLAZE PROFILE", font=load_font(sr, 16), fill=(*GOLD, 215))
    d.line([(68, 94), (656, 94)], fill=(*GOLD, 125), width=2)

    av = circle_img(Image.open(TPL / "icon_hyacine.png"), 110)
    d.ellipse([67, 119, 189, 241], fill=(22, 26, 52, 255), outline=(*GOLD_BRIGHT, 245), width=3)
    d.ellipse([61, 113, 195, 247], outline=(*GOLD, 110), width=1)
    ov.alpha_composite(av, (73, 125))
    d = ImageDraw.Draw(ov)

    d.text((216, 134), stats["login"], font=load_font(sb, 38), fill=(*WHITE, 255))
    d.rounded_rectangle([216, 190, 404, 224], radius=17, fill=(24, 32, 62, 215), outline=(*GOLD, 165), width=1)
    d.text((310, 196), "GitHub 实时同步", anchor="mt", font=load_font(zr, 15), fill=(*GOLD_BRIGHT, 245))

    d.rounded_rectangle([68, 272, 656, 418], radius=12, fill=(14, 20, 42, 192), outline=(*GOLD, 125), width=1)
    for i, (lbl, val) in enumerate([
        ("年度提交", f"{stats['total']:,}"),
        ("单日最高", f"{stats['max_day']}"),
        ("活跃天数", f"{stats['active_days']}"),
    ]):
        mx = 68 + i * 196 + 98
        d.text((mx, 288), val, anchor="mt", font=load_font(sb, 40), fill=(*GOLD_BRIGHT, 255))
        d.text((mx, 338), lbl, anchor="mt", font=load_font(zr, 15), fill=(*MUTED, 235))
        if i < 2:
            d.line([(68 + (i + 1) * 196, 288), (68 + (i + 1) * 196, 360)], fill=(*GOLD, 85), width=1)

    d.line([(90, 372), (634, 372)], fill=(*GOLD, 72), width=1)
    d.text((166, 384), f"公开仓库  {stats['repos']}", anchor="mt", font=load_font(zb, 16), fill=(*WHITE, 235))
    d.line([(362, 380), (362, 408)], fill=(*GOLD, 82), width=1)
    d.text((506, 384), f"获得 Star  {stats['stars']}", anchor="mt", font=load_font(zb, 16), fill=(*WHITE, 235))

    d.text((68, 444), "支援角色", font=load_font(zb, 18), fill=(*GOLD, 240))
    d.text((152, 449), "FEATURED SHOWCASE  ·  8 / 8", font=load_font(sr, 13), fill=(*MUTED, 200))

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
        sx, sy = 68 + i * 74, 486
        d.ellipse([sx, sy, sx + 62, sy + 62], fill=(22, 28, 56, 255), outline=(*acc, 238), width=2)
        ov.alpha_composite(circle_img(Image.open(TPL / ic_fn), 56), (sx + 3, sy + 3))
        el_im = contain_fit(Image.open(TPL / el_fn), 22, 22)
        d.ellipse([sx - 3, sy + 41, sx + 23, sy + 67], fill=(12, 16, 34, 242), outline=(*acc, 200), width=1)
        ov.alpha_composite(el_im, (sx - 1, sy + 43))
        d = ImageDraw.Draw(ov)
        d.text((sx + 31, sy + 70), nm, anchor="mt", font=load_font(zr, 13), fill=(*WHITE, 232))

    bg.alpha_composite(ov)
    buf = io.BytesIO()
    bg.convert("RGB").save(buf, format="JPEG", quality=87, optimize=True, progressive=True)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")

    rng = random.Random(100)
    L = [
        '<g opacity="0.58">'
        '<circle cx="986" cy="304" r="228" fill="none" stroke="#7dd3fc" stroke-width="1.35" stroke-dasharray="22 12 4 12">'
        '<animateTransform attributeName="transform" type="rotate" from="0 986 304" to="360 986 304" dur="28s" repeatCount="indefinite"/>'
        '</circle>'
        '<circle cx="986" cy="304" r="178" fill="none" stroke="#f5d78e" stroke-width="1.0" stroke-dasharray="10 10">'
        '<animateTransform attributeName="transform" type="rotate" from="360 986 304" to="0 986 304" dur="20s" repeatCount="indefinite"/>'
        '</circle></g>',
        '<circle cx="986" cy="304" r="50" fill="none" stroke="#7dd3fc" stroke-width="2.0" opacity="0" filter="url(#fg100)">'
        '<animate attributeName="r" values="64;333" dur="3.8s" repeatCount="indefinite"/>'
        '<animate attributeName="opacity" values="0.62;0.28;0" keyTimes="0;0.35;1" dur="3.8s" repeatCount="indefinite"/></circle>',
        '<circle cx="986" cy="304" r="50" fill="none" stroke="#fff3c4" stroke-width="2.0" opacity="0" filter="url(#fg100)">'
        '<animate attributeName="r" values="64;333" dur="3.8s" begin="-1.9s" repeatCount="indefinite"/>'
        '<animate attributeName="opacity" values="0.62;0.28;0" keyTimes="0;0.35;1" dur="3.8s" begin="-1.9s" repeatCount="indefinite"/></circle>',
        f'<rect x="-320" y="0" width="210" height="{h}" fill="url(#sh100)" transform="skewX(-24)">'
        f'<animate attributeName="x" values="-340;{w + 360};{w + 360}" keyTimes="0;0.35;1" dur="6.6s" begin="-1.3s" repeatCount="indefinite"/></rect>',
        '<circle cx="986" cy="260" r="96" fill="url(#core100)" opacity="0.48">'
        '<animate attributeName="r" values="84;132;84" dur="3.6s" repeatCount="indefinite"/></circle>',
        '<circle cx="128" cy="180" r="66" fill="none" stroke="#fff3c4" stroke-width="1.5" stroke-dasharray="18 10" opacity="0.78">'
        '<animateTransform attributeName="transform" type="rotate" from="0 128 180" to="360 128 180" dur="16s" repeatCount="indefinite"/></circle>',
    ]
    for gx, gy, gr, beg in [(830, 292, 22, 0.0), (1055, 160, 20, 0.9), (985, 340, 18, 1.7), (1180, 260, 20, 2.5)]:
        L.append(
            f'<g transform="translate({gx},{gy})" filter="url(#sg100)"><path d="{star4_path(gr, 0.15)}" fill="#fffef0" opacity="0">'
            f'<animate attributeName="opacity" values="0;0.98;0.1;0" keyTimes="0;0.2;0.45;1" dur="3.8s" begin="-{beg}s" repeatCount="indefinite"/>'
            f'<animateTransform attributeName="transform" type="scale" values="0.3;1.15;0.3" dur="3.8s" begin="-{beg}s" repeatCount="indefinite"/></path></g>'
        )
    cols = ["#7dd3fc", "#f9a8d4", "#fff3c4", "#a7f3d0"]
    for i in range(28):
        px, py = rng.uniform(520, w - 28), rng.uniform(36, h - 18)
        sr_v, dur, beg = rng.uniform(4.0, 9.0), rng.uniform(3.4, 6.2), rng.uniform(0, 5.5)
        L.append(
            f'<g transform="translate({px:.1f},{py:.1f})" filter="url(#sg100)"><path d="{star4_path(sr_v, 0.2)}" fill="{cols[i % 4]}" opacity="0">'
            f'<animateTransform attributeName="transform" type="translate" values="0,42;0,-155" dur="{dur:.2f}s" begin="-{beg:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.98;0.45;0" dur="{dur:.2f}s" begin="-{beg:.2f}s" repeatCount="indefinite"/></path></g>'
        )

    frame = (
        f'<rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="18" fill="none" stroke="url(#bdr100)" stroke-width="2.6" opacity="0.92"/>'
        f'<rect x="9" y="9" width="{w - 18}" height="{h - 18}" rx="13" fill="none" stroke="#fff3c4" stroke-opacity="0.28" stroke-width="1"/>'
    )
    for (cx0, cy0), beg in zip([(22, 22), (w - 22, 22), (22, h - 22), (w - 22, h - 22)], [0, 0.7, 1.4, 2.1]):
        frame += (
            f'<g transform="translate({cx0},{cy0})"><path d="{star4_path(9.5, 0.2)}" fill="#fff3c4" opacity="0.5">'
            f'<animate attributeName="opacity" values="0.35;1;0.35" dur="2.8s" begin="-{beg}s" repeatCount="indefinite"/></path></g>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
  <defs>
    <clipPath id="cp100"><rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="18"/></clipPath>
    <radialGradient id="core100" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.85"/>
      <stop offset="40%" stop-color="#7dd3fc" stop-opacity="0.48"/>
      <stop offset="100%" stop-color="#7dd3fc" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="sh100" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#7dd3fc" stop-opacity="0"/>
      <stop offset="46%" stop-color="#fff3c4" stop-opacity="0.14"/>
      <stop offset="52%" stop-color="#ffffff" stop-opacity="0.24"/>
      <stop offset="58%" stop-color="#7dd3fc" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#7dd3fc" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="bdr100" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#7dd3fc"/>
      <stop offset="50%" stop-color="#f5d78e"/>
      <stop offset="100%" stop-color="#7dd3fc"/>
    </linearGradient>
    <filter id="fg100" x="-60%" y="-60%" width="220%" height="220%">
      <feGaussianBlur stdDeviation="5" result="b1"/>
      <feGaussianBlur stdDeviation="10" result="b2"/>
      <feMerge><feMergeNode in="b2"/><feMergeNode in="b1"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="sg100" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="2.2" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <g clip-path="url(#cp100)">
    <g transform="translate({w / 2},{h / 2})">
      <g>
        <animateTransform attributeName="transform" type="scale" values="1.0;1.022;1.0" dur="8.2s" repeatCount="indefinite"/>
        <g transform="translate({-w / 2},{-h / 2})">
          <image href="data:image/jpeg;base64,{b64}" width="{w}" height="{h}"/>
          {''.join(L)}
        </g>
      </g>
    </g>
  </g>
  {frame}
</svg>
"""
    OUT.write_text(svg, encoding="utf-8")
    print(f"updated {OUT.relative_to(ROOT)} ({stats})")


if __name__ == "__main__":
    main()
