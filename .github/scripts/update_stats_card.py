#!/usr/bin/env python3
"""
Refreshes TWO live assets every 6h via GitHub Actions:
  1. assets/hsr-stats.jpg     — Plain honest GitHub stats card on official Simulated Universe backdrop
  2. assets/hsr-groupchat.gif — Animated Honkai: Star Rail in-game Phone Group Chat reacting to
                                the user's REAL latest public commit & repo!
"""

from __future__ import annotations

import json
import os
import subprocess
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
TPL = ROOT / ".github" / "stats_tpl"
OUT_STATS = ROOT / "assets" / "hsr-stats.jpg"
OUT_CHAT = ROOT / "assets" / "hsr-groupchat.gif"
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
    repositories(first: 20, privacy: PUBLIC, isFork: false, orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        name
        pushedAt
        defaultBranchRef {
          target {
            ... on Commit {
              messageHeadline
              committedDate
            }
          }
        }
      }
    }
    allRepos: repositories(first: 100, privacy: PUBLIC, isFork: false) {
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
MUTED = (165, 178, 206)


def load_font(candidates: list[str], size: int):
    for p in candidates:
        if Path(p).is_file():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def fonts():
    zh_b = load_font([
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
        r"C:\Windows\Fonts\msyhbd.ttc",
    ], 16)
    zh_s_b = load_font([
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
        r"C:\Windows\Fonts\msyhbd.ttc",
    ], 13)
    zh = load_font([
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
        r"C:\Windows\Fonts\msyh.ttc",
    ], 14)
    zh_sm = load_font([
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
        r"C:\Windows\Fonts\msyh.ttc",
    ], 12)
    serif_b = load_font([
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        r"C:\Windows\Fonts\georgiab.ttf",
    ], 34)
    return zh_b, zh_s_b, zh, zh_sm, serif_b


def fetch_data() -> dict:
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
    repos = u["repositories"]

    # Pick latest pushed non-profile coding repo so characters roast real projects!
    latest_repo = LOGIN
    latest_msg = "update README"
    latest_time = "刚刚"
    commit_hour = 14
    for n in repos["nodes"]:
        if n["name"] == LOGIN:
            continue
        tgt = (n.get("defaultBranchRef") or {}).get("target") or {}
        if tgt.get("messageHeadline"):
            latest_repo = n["name"]
            latest_msg = tgt["messageHeadline"]
            cd = tgt.get("committedDate")
            if cd:
                try:
                    dt = datetime.fromisoformat(cd.replace("Z", "+00:00")).astimezone(timezone(timedelta(hours=8)))
                    latest_time = dt.strftime("%m-%d %H:%M")
                    commit_hour = dt.hour
                except Exception:
                    latest_time = "最近"
            break

    stars = sum(n["stargazerCount"] for n in u["allRepos"]["nodes"])
    return {
        "login": u["login"],
        "total": cal["totalContributions"],
        "max_day": max(counts) if counts else 0,
        "active_days": sum(1 for c in counts if c > 0),
        "repos": u["allRepos"]["totalCount"],
        "stars": stars,
        "latest_repo": latest_repo,
        "latest_msg": latest_msg,
        "latest_time": latest_time,
        "commit_hour": commit_hour,
    }


def draw_star4(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float, fill, inner: float = 0.25):
    pts = [
        (cx, cy - r), (cx + r * inner, cy - r * inner),
        (cx + r, cy), (cx + r * inner, cy + r * inner),
        (cx, cy + r), (cx - r * inner, cy + r * inner),
        (cx - r, cy), (cx - r * inner, cy - r * inner),
    ]
    draw.polygon(pts, fill=fill)


def shorten(text: str, max_chars: int = 34) -> str:
    text = text.strip().replace("\n", " ")
    return text if len(text) <= max_chars else text[: max_chars - 1] + "…"


def render_stats_card(stats: dict):
    zh_b, _, zh, _, serif_b = fonts()
    f_title = load_font([
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
        r"C:\Windows\Fonts\msyhbd.ttc",
    ], 18)
    f_lbl = load_font([
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
        r"C:\Windows\Fonts\msyh.ttc",
    ], 13)

    w, h = 920, 220
    im = Image.open(TPL / "sim_bg.jpg").convert("RGBA")
    scale = max(w / im.width, h / im.height)
    nw, nh = int(im.width * scale), int(im.height * scale)
    bg = im.resize((nw, nh), Image.Resampling.LANCZOS)
    y0 = int((nh - h) * 0.42)
    bg = bg.crop((0, y0, w, y0 + h)).filter(ImageFilter.GaussianBlur(radius=2.0))
    bg = ImageEnhance.Brightness(bg).enhance(0.45)
    bg.alpha_composite(Image.new("RGBA", (w, h), (6, 9, 24, 145)))

    pass_im = Image.open(TPL / "pass_special.png").convert("RGBA").resize((76, 76), Image.Resampling.LANCZOS)
    bg.alpha_composite(pass_im, (42, 72))

    d = ImageDraw.Draw(bg)
    d.rounded_rectangle([10, 10, w - 10, h - 10], radius=14, outline=(*GOLD, 210), width=2)
    d.rounded_rectangle([15, 15, w - 15, h - 15], radius=10, outline=(*GOLD_BRIGHT, 95), width=1)
    for sx, sy in [(22, 22), (w - 22, 22), (22, h - 22), (w - 22, h - 22)]:
        draw_star4(d, sx, sy, 7, (*GOLD_BRIGHT, 240))

    d.text((134, 44), "GitHub 实时数据", font=f_title, fill=(*GOLD_BRIGHT, 255))
    d.text((134, 72), f"{stats['login']}  ·  GitHub GraphQL API 同步", font=f_lbl, fill=(*CYAN, 235))

    metrics = [
        ("年度提交", f"{stats['total']:,}"),
        ("单日最高", f"{stats['max_day']}"),
        ("活跃天数", f"{stats['active_days']}"),
        ("公开仓库", f"{stats['repos']}"),
        ("获得 Star", f"{stats['stars']}"),
    ]
    for i, (lbl, val) in enumerate(metrics):
        mx = 136 + i * 152
        d.text((mx, 118), val, font=serif_b, fill=(*GOLD_BRIGHT, 255))
        d.text((mx, 162), lbl, font=f_lbl, fill=(*WHITE, 215))
        if i < len(metrics) - 1:
            d.line([(mx + 128, 122), (mx + 128, 178)], fill=(*GOLD, 95), width=1)

    bg.convert("RGB").save(OUT_STATS, quality=92, optimize=True)
    print(f"updated {OUT_STATS.relative_to(ROOT)}")


def _load_circle_avatar(fn: str, size: int = 44) -> Image.Image:
    im = Image.open(TPL / fn).convert("RGBA").resize((size, size), Image.Resampling.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, size, size], fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    return out


def render_groupchat_gif(stats: dict):
    """Animated HSR in-game Phone Group Chat reacting to the user's REAL latest commit."""
    zh_b, zh_s_b, zh, zh_sm, _ = fonts()
    w, h = 920, 466

    avatars = {
        "sw": _load_circle_avatar("icon_sw.png", 44),
        "hyacine": _load_circle_avatar("icon_hyacine.png", 44),
        "firefly": _load_circle_avatar("icon_firefly.png", 44),
        "acheron": _load_circle_avatar("icon_acheron.png", 44),
        "theherta": _load_circle_avatar("icon_theherta.png", 44),
    }

    repo_short = shorten(stats["latest_repo"], 28)
    msg_short = shorten(stats["latest_msg"], 56)
    hr = stats.get("commit_hour", 14)
    if hr < 6:
        group_name = "群聊  ·  星穹列车深夜摸鱼组 (6)"
        hyacine_line = "都凌晨了还在写代码呀，快去休息，小伊卡盯着你呢"
    elif hr < 12:
        group_name = "群聊  ·  星穹列车早八摸鱼组 (6)"
        hyacine_line = "早安呀，记得吃早饭，小伊卡今天也给你加油"
    elif hr < 18:
        group_name = "群聊  ·  星穹列车午后摸鱼组 (6)"
        hyacine_line = "下午也这么拼呀，记得活动一下肩膀，小伊卡盯着你呢"
    else:
        group_name = "群聊  ·  星穹列车晚间摸鱼组 (6)"
        hyacine_line = "忙完这波早点休息呀，记得喝点温水，小伊卡盯着你呢"

    messages = [
        ("sw", "银狼", (250, 204, 21), f"刚抓到他往 {repo_short} 推了新代码 ({stats['latest_time']})"),
        ("sw", "银狼", (250, 204, 21), f"提交信息：「{msg_short}」"),
        ("hyacine", "风堇", (125, 211, 252), hyacine_line),
        ("firefly", "流萤", (110, 231, 183), "只要不是周五晚上直推生产环境……应该没事吧？"),
        ("acheron", "黄泉", (255, 108, 138), "这是……哪个群聊？我好像又走错了"),
        ("theherta", "大黑塔", (192, 132, 252), f"行了，本天才宣布：年度 {stats['total']:,} 次提交，勉强算合格"),
    ]

    def base_canvas() -> tuple[Image.Image, ImageDraw.ImageDraw]:
        im = Image.new("RGBA", (w, h), (7, 10, 24, 255))
        d = ImageDraw.Draw(im)
        # Outer HSR phone frame
        d.rounded_rectangle([8, 8, w - 8, h - 8], radius=16, fill=(13, 18, 38, 255), outline=(*GOLD, 215), width=2)
        d.rounded_rectangle([13, 13, w - 13, h - 13], radius=12, outline=(*GOLD_BRIGHT, 70), width=1)
        # Top phone header bar
        d.rounded_rectangle([14, 14, w - 14, 68], radius=11, fill=(22, 28, 56, 255))
        d.rectangle([14, 52, w - 14, 68], fill=(22, 28, 56, 255))
        d.line([(14, 68), (w - 14, 68)], fill=(*GOLD, 160), width=1)
        draw_star4(d, 40, 41, 8, (*GOLD_BRIGHT, 255))
        d.text((58, 24), group_name, font=zh_b, fill=(*GOLD_BRIGHT, 255))
        d.text((58, 46), f"实时监控仓库：{repo_short}  ·  自动同步 GitHub", font=zh_sm, fill=(*MUTED, 235))
        # Online signal pill
        d.rounded_rectangle([w - 126, 27, w - 28, 53], radius=13, fill=(16, 46, 44, 240), outline=(110, 231, 183, 210), width=1)
        d.ellipse([w - 114, 36, w - 106, 44], fill=(110, 231, 183, 255))
        d.text((w - 98, 32), "LIVE", font=zh_s_b, fill=(180, 255, 225, 255))
        return im, d

    def draw_msg(im: Image.Image, d: ImageDraw.ImageDraw, idx: int, typing: bool = False):
        key, name, acc, txt = messages[idx]
        ry = 82 + idx * 60
        av = avatars[key]
        d.ellipse([30, ry, 78, ry + 48], fill=(26, 32, 62, 255), outline=(*acc, 235), width=2)
        im.alpha_composite(av, (32, ry + 2))
        d.text((92, ry - 1), name, font=zh_s_b, fill=(*acc, 255))
        if typing:
            d.rounded_rectangle([92, ry + 18, 174, ry + 48], radius=12, fill=(28, 36, 68, 245), outline=(*acc, 110), width=1)
            for k in range(3):
                col = (*GOLD_BRIGHT, 240) if k < 2 else (*MUTED, 140)
                d.ellipse([110 + k * 19, ry + 29, 118 + k * 19, ry + 37], fill=col)
        else:
            bbox = d.textbbox((0, 0), txt, font=zh)
            tw = min(w - 150, bbox[2] - bbox[0] + 32)
            d.rounded_rectangle([92, ry + 18, 92 + tw, ry + 49], radius=10, fill=(238, 242, 252, 248), outline=(*acc, 165), width=1)
            # Crisp tiny HSR speech pointer
            d.polygon([(86, ry + 30), (93, ry + 24), (93, ry + 36)], fill=(238, 242, 252, 248))
            d.text((108, ry + 25), txt, font=zh, fill=(18, 24, 46, 255))

    frames = []
    durs = []
    preview_final = None

    for step in range(len(messages)):
        # Typing indicator frame
        im, d = base_canvas()
        for prev in range(step):
            draw_msg(im, d, prev, typing=False)
        draw_msg(im, d, step, typing=True)
        frames.append(im.convert("RGB").quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE))
        durs.append(480)

        # Pop-in completed message frame
        im2, d2 = base_canvas()
        for prev in range(step + 1):
            draw_msg(im2, d2, prev, typing=False)
        if step == len(messages) - 1:
            preview_final = im2.convert("RGB")
        frames.append(im2.convert("RGB").quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE))
        durs.append(4600 if step == len(messages) - 1 else 950)

    frames[0].save(OUT_CHAT, save_all=True, append_images=frames[1:], duration=durs, loop=0, optimize=True)
    if os.environ.get("CHAT_PREVIEW") and preview_final is not None:
        preview_final.save(os.environ["CHAT_PREVIEW"])
    print(f"updated {OUT_CHAT.relative_to(ROOT)} ({OUT_CHAT.stat().st_size / 1024:.0f}KB, {len(frames)} frames)")


def main():
    stats = fetch_data()
    render_stats_card(stats)
    render_groupchat_gif(stats)


if __name__ == "__main__":
    main()
