#!/usr/bin/env python3
"""Refreshes unified 1408x686 (1344x622 inner + 32px bleed) 4-layer breakout 60fps assets/hsr-passport.svg every 6h."""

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

FRAME_W = 1344
BLEED = 32
CW = FRAME_W + BLEED * 2  # 1408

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


def star4(r: float, inner: float = 0.18) -> str:
    ir = r * inner
    return f"M0,{-r:.1f} Q{ir:.1f},{-ir:.1f} {r:.1f},0 Q{ir:.1f},{ir:.1f} 0,{r:.1f} Q{-ir:.1f},{ir:.1f} {-r:.1f},0 Q{-ir:.1f},{-ir:.1f} 0,{-r:.1f} Z"


def to_b64_webp(im: Image.Image, q: int = 86) -> str:
    buf = io.BytesIO()
    im.convert("RGBA").save(buf, format="WEBP", quality=q, method=5)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def file_b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("ascii")


def fetch_stats() -> dict:
    payload = json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode("utf-8")
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=payload,
            headers={
                "Authorization": f"bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": f"{LOGIN}-passport",
            },
            method="POST",
        )
        raw = json.loads(urllib.request.urlopen(req, timeout=30).read().decode("utf-8"))
    else:
        raw = json.loads(
            subprocess.check_output(["gh", "api", "graphql", "--input", "-"], input=payload).decode("utf-8")
        )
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
    fh = 622
    ch = fh + BLEED * 2  # 686
    char_sz = 720
    char_x = CW - char_sz + 12  # 700 — cleanly clears stats box at x=688
    char_y = -6

    bg_b64 = file_b64(TPL / "passport_bg_4l.jpg")
    scrim_b64 = file_b64(TPL / "passport_scrim_4l.webp")
    char_b64 = file_b64(TPL / "passport_char_4l.webp")
    logo_b64 = file_b64(TPL / "logo_cn_sm.png")

    sb = ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", r"C:\Windows\Fonts\georgiab.ttf"]
    sr = ["/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", r"C:\Windows\Fonts\georgia.ttf"]
    zb = [
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
        r"C:\Windows\Fonts\msyhbd.ttc",
    ]
    zr = [
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
        r"C:\Windows\Fonts\msyh.ttc",
    ]

    ov = Image.new("RGBA", (FRAME_W, fh), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    d.text((68, 48), "漫游签证", font=load_font(zb, 28), fill=(*GOLD_BRIGHT, 255))
    d.text((196, 58), "TRAILBLAZE PROFILE", font=load_font(sr, 16), fill=(*GOLD, 215))
    d.line([(68, 94), (656, 94)], fill=(*GOLD, 125), width=2)

    av = circle_img(Image.open(TPL / "icon_hyacine.png"), 110)
    d.ellipse([67, 119, 189, 241], fill=(22, 26, 52, 255), outline=(*GOLD_BRIGHT, 245), width=3)
    d.ellipse([61, 113, 195, 247], outline=(*GOLD, 110), width=1)
    ov.alpha_composite(av, (73, 125))
    d = ImageDraw.Draw(ov)

    d.text((216, 134), stats["login"], font=load_font(sb, 38), fill=(*WHITE, 255))
    d.rounded_rectangle([216, 190, 404, 224], radius=17, fill=(24, 32, 62, 218), outline=(*GOLD, 168), width=1)
    d.text((310, 196), "GitHub 实时同步", anchor="mt", font=load_font(zr, 15), fill=(*GOLD_BRIGHT, 245))

    d.rounded_rectangle([68, 272, 656, 418], radius=12, fill=(12, 16, 36, 232), outline=(*GOLD, 150), width=1)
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

    ui_b64 = to_b64_webp(ov, 86)

    rng = random.Random(100)
    ax, ay = BLEED + 975, BLEED + 298
    stars_fg = []
    cols = ["#7dd3fc", "#f9a8d4", "#fff3c4", "#a7f3d0", "#ffffff"]
    for i in range(30):
        px, py = rng.uniform(420, CW - 12), rng.uniform(10, ch - 10)
        sr_v, dur, beg = rng.uniform(4.2, 10.0), rng.uniform(3.2, 5.8), rng.uniform(0, 5.5)
        stars_fg.append(
            f'<g transform="translate({px:.1f},{py:.1f})" filter="url(#sgP)">'
            f'<path d="{star4(sr_v, 0.18)}" fill="{cols[i % 5]}" opacity="0">'
            f'<animateTransform attributeName="transform" type="translate" values="0,50;0,-175" dur="{dur:.2f}s" begin="-{beg:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.96;0.5;0" dur="{dur:.2f}s" begin="-{beg:.2f}s" repeatCount="indefinite"/></path></g>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{CW}" height="{ch}" viewBox="0 0 {CW} {ch}" role="img" aria-label="Trailblaze Profile">
  <defs>
    <clipPath id="inP"><rect x="{BLEED}" y="{BLEED}" width="{FRAME_W}" height="{fh}" rx="18"/></clipPath>
    <radialGradient id="prP" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fff" stop-opacity="0.82"/><stop offset="38%" stop-color="#7dd3fc" stop-opacity="0.46"/>
      <stop offset="70%" stop-color="#f9a8d4" stop-opacity="0.22"/><stop offset="100%" stop-color="#000" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="bdrP" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#7dd3fc"/><stop offset="50%" stop-color="#f5d78e"/><stop offset="100%" stop-color="#f9a8d4"/>
    </linearGradient>
    <linearGradient id="shP" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#7dd3fc" stop-opacity="0"/><stop offset="48%" stop-color="#fff3c4" stop-opacity="0.16"/>
      <stop offset="52%" stop-color="#fff" stop-opacity="0.26"/><stop offset="100%" stop-color="#f9a8d4" stop-opacity="0"/>
    </linearGradient>
    <filter id="fgP" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="6" result="b1"/><feGaussianBlur stdDeviation="12" result="b2"/><feMerge><feMergeNode in="b2"/><feMergeNode in="b1"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <filter id="sgP" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <filter id="wpP" x="-15%" y="-15%" width="130%" height="130%"><feTurbulence type="fractalNoise" baseFrequency="0.012 0.03" numOctaves="2" seed="9" result="n"><animate attributeName="baseFrequency" values="0.012 0.03;0.02 0.045;0.012 0.03" dur="4.4s" repeatCount="indefinite"/></feTurbulence><feDisplacementMap in="SourceGraphic" in2="n" scale="15" xChannelSelector="R" yChannelSelector="G"/></filter>
    <filter id="rimP" x="-10%" y="-10%" width="120%" height="120%"><feDropShadow dx="0" dy="0" stdDeviation="11" flood-color="#bae6fd" flood-opacity="0.58"/></filter>
  </defs>
  <g clip-path="url(#inP)">
    <image href="data:image/jpeg;base64,{bg_b64}" x="{BLEED - 45}" y="{BLEED - 15}" width="{FRAME_W + 90}" height="{fh + 30}">
      <animateTransform attributeName="transform" type="translate" values="0,0;-30,0;0,0" dur="14s" repeatCount="indefinite"/>
    </image>
    <image href="data:image/webp;base64,{scrim_b64}" x="{BLEED}" y="{BLEED}" width="{FRAME_W}" height="{fh}"/>
    <circle cx="{ax}" cy="{ay}" r="250" fill="url(#prP)" filter="url(#wpP)"><animate attributeName="r" values="215;295;215" dur="4.6s" repeatCount="indefinite"/></circle>
    <g opacity="0.72">
      <circle cx="{ax}" cy="{ay}" r="218" fill="none" stroke="#f5d78e" stroke-width="1.6" stroke-dasharray="26 12 4 12"><animateTransform attributeName="transform" type="rotate" from="360 {ax} {ay}" to="0 {ax} {ay}" dur="26s" repeatCount="indefinite"/></circle>
      <circle cx="{ax}" cy="{ay}" r="168" fill="none" stroke="#7dd3fc" stroke-width="1.3" stroke-dasharray="14 8"><animateTransform attributeName="transform" type="rotate" from="0 {ax} {ay}" to="360 {ax} {ay}" dur="18s" repeatCount="indefinite"/></circle>
    </g>
    <circle cx="{ax}" cy="{ay}" r="60" fill="none" stroke="#7dd3fc" stroke-width="2.6" opacity="0" filter="url(#fgP)"><animate attributeName="r" values="60;380" dur="4.2s" repeatCount="indefinite"/><animate attributeName="opacity" values="0.78;0.25;0" keyTimes="0;0.4;1" dur="4.2s" repeatCount="indefinite"/></circle>
    <rect x="-320" y="{BLEED}" width="210" height="{fh}" fill="url(#shP)" transform="skewX(-24)"><animate attributeName="x" values="-360;{CW + 360};{CW + 360}" keyTimes="0;0.35;1" dur="6.4s" repeatCount="indefinite"/></rect>
  </g>
  <rect x="{BLEED}" y="{BLEED}" width="{FRAME_W}" height="{fh}" rx="18" fill="none" stroke="url(#bdrP)" stroke-width="2.8"/>
  <rect x="{BLEED + 7}" y="{BLEED + 7}" width="{FRAME_W - 14}" height="{fh - 14}" rx="13" fill="none" stroke="#fff3c4" stroke-opacity="0.28" stroke-width="1"/>
  <g filter="url(#rimP)"><animateTransform attributeName="transform" type="translate" values="0,0;0,-10;0,0" dur="4.6s" repeatCount="indefinite"/>
    <image href="data:image/webp;base64,{char_b64}" x="{char_x}" y="{char_y}" width="{char_sz}" height="{char_sz}"/>
  </g>
  <image href="data:image/webp;base64,{ui_b64}" x="{BLEED}" y="{BLEED}" width="{FRAME_W}" height="{fh}"/>
  <image href="data:image/png;base64,{logo_b64}" x="{BLEED + 482}" y="{BLEED + 14}" width="174" height="80" opacity="0.95"/>
  <circle cx="{BLEED + 128}" cy="{BLEED + 180}" r="66" fill="none" stroke="#fff3c4" stroke-width="1.5" stroke-dasharray="18 10" opacity="0.78"><animateTransform attributeName="transform" type="rotate" from="0 {BLEED + 128} {BLEED + 180}" to="360 {BLEED + 128} {BLEED + 180}" dur="16s" repeatCount="indefinite"/></circle>
  <g>{''.join(stars_fg)}</g>
</svg>
"""
    OUT.write_text(svg, encoding="utf-8")
    print(f"updated {OUT.relative_to(ROOT)} ({CW}x{ch}, {OUT.stat().st_size / 1024:.0f} KB, {stats})")


if __name__ == "__main__":
    main()
