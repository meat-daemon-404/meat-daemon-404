#!/usr/bin/env python3
"""Refreshes assets/hsr-passport.jpg every 6h using live GitHub GraphQL stats."""

from __future__ import annotations

import json
import os
import subprocess
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
TPL = ROOT / ".github" / "passport_tpl"
OUT = ROOT / "assets" / "hsr-passport.jpg"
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
    f_zh_12b = load_font(["/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", r"C:\Windows\Fonts\msyhbd.ttc"], 12)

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
    top_metrics = [
        ("年度提交", f"{stats['total']:,}"),
        ("单日最高", f"{stats['max_day']}"),
        ("活跃天数", f"{stats['active_days']}"),
    ]
    for i, (lbl, val) in enumerate(top_metrics):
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
    d.text((120, 361), "FEATURED SHOWCASE", font=f_serif_sm, fill=(*MUTED, 200))

    supports = [
        ("icon_hyacine.png",   "el_wind.png",    "风堇", (125, 211, 252)),
        ("icon_acheron.png",   "el_thunder.png", "黄泉", (255, 108, 138)),
        ("icon_firefly.png",   "el_fire.png",    "流萤", (110, 231, 183)),
        ("icon_castorice.png", "el_quantum.png", "遐蝶", (192, 132, 252)),
    ]
    for i, (ic_fn, el_fn, nm, acc) in enumerate(supports):
        sx = 54 + i * 124
        sy = 386
        d.ellipse([sx, sy, sx + 72, sy + 72], fill=(22, 28, 56, 255), outline=(*acc, 230), width=2)
        ov.alpha_composite(circle_img(Image.open(TPL / ic_fn), 66), (sx + 3, sy + 3))
        el_im = contain_fit(Image.open(TPL / el_fn), 24, 24)
        d.ellipse([sx - 3, sy + 46, sx + 25, sy + 74], fill=(12, 16, 34, 240), outline=(*acc, 200), width=1)
        ov.alpha_composite(el_im, (sx - 1, sy + 48))
        d = ImageDraw.Draw(ov)
        d.text((sx + 36, sy + 76), nm, anchor="mt", font=f_zh_12b, fill=(*WHITE, 235))

    d.rounded_rectangle([12, 12, w - 12, h - 12], radius=16, outline=(*GOLD, 210), width=2)
    d.rounded_rectangle([17, 17, w - 17, h - 17], radius=12, outline=(*GOLD_BRIGHT, 85), width=1)
    for sx, sy in [(26, 26), (w - 26, 26), (26, h - 26), (w - 26, h - 26)]:
        draw_star4(d, sx, sy, 6.5, (*GOLD_BRIGHT, 235))

    bg.alpha_composite(ov)
    bg.convert("RGB").save(OUT, quality=93, optimize=True)
    print(f"updated {OUT.relative_to(ROOT)} ({stats})")


if __name__ == "__main__":
    main()
