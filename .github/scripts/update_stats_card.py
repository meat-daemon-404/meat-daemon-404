#!/usr/bin/env python3
"""Refreshes assets/hsr-stats.jpg every 6h using live GitHub GraphQL telemetry."""

from __future__ import annotations

import json
import os
import subprocess
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
TPL = ROOT / ".github" / "stats_tpl"
OUT = ROOT / "assets" / "hsr-stats.jpg"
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

GOLD = (245, 215, 142)
GOLD_BRIGHT = (255, 243, 196)
WHITE = (244, 247, 255)
CYAN = (94, 200, 255)


def load_font(candidates: list[str], size: int):
    for p in candidates:
        if Path(p).is_file():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def fetch_stats() -> dict:
    payload = json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode("utf-8")
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=payload,
            headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": f"{LOGIN}-stats"},
            method="POST",
        )
        raw = json.loads(urllib.request.urlopen(req, timeout=30).read().decode("utf-8"))
    else:
        raw = json.loads(subprocess.check_output(["gh", "api", "graphql", "--input", "-"], input=payload).decode("utf-8"))
    u = raw["data"]["user"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    counts = [d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"]]
    return {
        "login": u["login"],
        "total": cal["totalContributions"],
        "max_day": max(counts) if counts else 0,
        "active_days": sum(1 for c in counts if c > 0),
        "repos": u["repositories"]["totalCount"],
        "stars": sum(n["stargazerCount"] for n in u["repositories"]["nodes"]),
    }


def draw_star4(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float, fill, inner: float = 0.25):
    pts = [
        (cx, cy - r), (cx + r * inner, cy - r * inner),
        (cx + r, cy), (cx + r * inner, cy + r * inner),
        (cx, cy + r), (cx - r * inner, cy + r * inner),
        (cx - r, cy), (cx - r * inner, cy - r * inner),
    ]
    draw.polygon(pts, fill=fill)


def main():
    stats = fetch_stats()
    w, h = 920, 220
    im = Image.open(TPL / "sim_bg.jpg").convert("RGBA")
    iw, ih = im.size
    scale = max(w / iw, h / ih)
    nw, nh = int(iw * scale), int(ih * scale)
    bg = im.resize((nw, nh), Image.Resampling.LANCZOS)
    y0 = int((nh - h) * 0.42)
    bg = bg.crop((0, y0, w, y0 + h)).filter(ImageFilter.GaussianBlur(radius=2.0))
    bg = ImageEnhance.Brightness(bg).enhance(0.45)
    bg.alpha_composite(Image.new("RGBA", (w, h), (6, 9, 24, 145)))

    pass_im = Image.open(TPL / "pass_special.png").convert("RGBA").resize((76, 76), Image.Resampling.LANCZOS)
    bg.alpha_composite(pass_im, (42, 72))

    f_serif_b = load_font(["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", r"C:\Windows\Fonts\georgiab.ttf"], 34)
    f_serif = load_font(["/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", r"C:\Windows\Fonts\georgia.ttf"], 13)
    f_zh_b = load_font(["/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", r"C:\Windows\Fonts\msyhbd.ttc"], 18)
    f_zh = load_font(["/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", r"C:\Windows\Fonts\msyh.ttc"], 13)

    d = ImageDraw.Draw(bg)
    d.rounded_rectangle([10, 10, w - 10, h - 10], radius=14, outline=(*GOLD, 210), width=2)
    d.rounded_rectangle([15, 15, w - 15, h - 15], radius=10, outline=(*GOLD_BRIGHT, 95), width=1)
    for sx, sy in [(22, 22), (w - 22, 22), (22, h - 22), (w - 22, h - 22)]:
        draw_star4(d, sx, sy, 7, (*GOLD_BRIGHT, 240))

    d.text((134, 44), "模拟宇宙  //  实时星海数据", font=f_zh_b, fill=(*GOLD_BRIGHT, 255))
    d.text((134, 72), f"TRAIN: {stats['login'].upper()}  ·  LIVE SYNCED", font=f_serif, fill=(*CYAN, 235))

    metrics = [
        ("年度祝福", f"{stats['total']:,}"),
        ("单日峰值", f"{stats['max_day']}"),
        ("活跃天数", f"{stats['active_days']}D"),
        ("公开星域", f"{stats['repos']}"),
        ("星标累计", f"{stats['stars']}"),
    ]
    for i, (lbl, val) in enumerate(metrics):
        mx = 136 + i * 152
        d.text((mx, 118), val, font=f_serif_b, fill=(*GOLD_BRIGHT, 255))
        d.text((mx, 162), lbl, font=f_zh, fill=(*WHITE, 215))
        if i < len(metrics) - 1:
            d.line([(mx + 128, 122), (mx + 128, 178)], fill=(*GOLD, 95), width=1)

    bg.convert("RGB").save(OUT, quality=92, optimize=True)
    print(f"updated {OUT.relative_to(ROOT)} ({stats})")


if __name__ == "__main__":
    main()
