#!/usr/bin/env python3
"""
Pure-stdlib SVG generator for assets/naiwa-stats.svg.
Matches the '所以，我决定成为一只奶蛙' (Milk Frog x Yorushika) zine collage aesthetic:
archival cream paper, charcoal ink, vermilion sun, mint-teal brush arc, milk-frog yellow bar & piano strip.
Updates live every 6h via GitHub Actions.
"""

from __future__ import annotations

import json
import os
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "naiwa-stats.svg"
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


def fetch_stats() -> dict:
    payload = json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode("utf-8")
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=payload,
            headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": f"{LOGIN}-naiwa"},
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
    s = fetch_stats()
    w, h = 960, 236

    # Mini animated piano strip along bottom border
    n_k = 32
    kw = w / n_k
    pkeys = []
    for i in range(n_k):
        x = i * kw
        if i % 6 == 0:
            col = "#ffd426"
            beg = (i * 0.3) % 3.6
            pkeys.append(
                f'<rect x="{x + 0.5:.1f}" y="{h - 24}" width="{kw - 1:.1f}" height="24" fill="#f4efe4" stroke="#1c1c1e" stroke-width="0.8">'
                f'<animate attributeName="fill" values="#f4efe4;{col};#f4efe4;#f4efe4" keyTimes="0;0.15;0.38;1" dur="3.6s" begin="-{beg:.2f}s" repeatCount="indefinite"/>'
                "</rect>"
            )
        else:
            pkeys.append(f'<rect x="{x + 0.5:.1f}" y="{h - 24}" width="{kw - 1:.1f}" height="24" fill="#f4efe4" stroke="#1c1c1e" stroke-width="0.8"/>')
    for i in range(n_k - 1):
        if (i % 7) in {0, 1, 3, 4, 5}:
            bx = (i + 1) * kw - kw * 0.31
            pkeys.append(f'<rect x="{bx:.1f}" y="{h - 24}" width="{kw * 0.62:.1f}" height="14" fill="#18181b"/>')

    # Stats items
    metrics = [
        ("年度提交", f"{s['total']:,}"),
        ("单日最高", f"{s['max_day']}"),
        ("活跃天数", f"{s['active_days']}"),
        ("公开仓库", f"{s['repos']}"),
        ("获得 Star", f"{s['stars']}"),
    ]
    cells = []
    for i, (lbl, val) in enumerate(metrics):
        cx = 76 + i * 168
        cells.append(
            f'<text x="{cx}" y="138" font-family="Georgia,serif" font-size="38" font-weight="700" fill="#141414">{val}</text>'
            f'<text x="{cx}" y="164" font-family="PingFang SC,Microsoft YaHei,Noto Sans CJK SC,sans-serif" font-size="13" font-weight="600" fill="#52525b">{lbl}</text>'
        )
        if i < len(metrics) - 1:
            cells.append(f'<line x1="{cx + 132}" y1="104" x2="{cx + 132}" y2="170" stroke="#18181b" stroke-opacity="0.18" stroke-width="1"/>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub 实时数据">
  <defs>
    <clipPath id="nc"><rect width="{w}" height="{h}" rx="12"/></clipPath>
    <pattern id="grain" width="12" height="12" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="3" r="0.6" fill="#000000" opacity="0.045"/>
      <circle cx="9" cy="8" r="0.5" fill="#000000" opacity="0.04"/>
    </pattern>
  </defs>
  <g clip-path="url(#nc)">
    <!-- Archival warm cream paper backdrop -->
    <rect width="{w}" height="{h}" fill="#f4efe4"/>
    <rect width="{w}" height="{h}" fill="url(#grain)"/>

    <!-- Bold Milk-Frog Yellow editorial block strip on left edge -->
    <rect x="0" y="0" width="18" height="{h - 24}" fill="#ffd426"/>

    <!-- Mint-teal hand-drawn orbital arc sweeping subtly above text -->
    <ellipse cx="838" cy="64" rx="142" ry="42" fill="none" stroke="#2dd4bf" stroke-width="5" opacity="0.72" transform="rotate(-11 838 64)" stroke-dasharray="280 90">
      <animate attributeName="stroke-dashoffset" values="0;370" dur="14s" repeatCount="indefinite"/>
    </ellipse>

    <!-- Iconic Vermilion Sun Circle -->
    <circle cx="886" cy="54" r="30" fill="#f2441d">
      <animate attributeName="r" values="28;32;28" dur="4.2s" repeatCount="indefinite"/>
    </circle>

    <!-- Archival ink header -->
    <rect x="52" y="28" width="110" height="30" fill="#141414"/>
    <text x="107" y="48" text-anchor="middle" font-family="PingFang SC,Microsoft YaHei,Noto Sans CJK SC,sans-serif" font-size="14" font-weight="700" fill="#ffd426" letter-spacing="2">成为奶蛙</text>
    <text x="178" y="48" font-family="Georgia,serif" font-size="15" font-weight="700" fill="#141414" letter-spacing="1.5">{s['login']}  ·  GitHub 实时数据</text>

    <line x1="52" y1="74" x2="778" y2="74" stroke="#141414" stroke-width="1.6" opacity="0.82"/>

    <!-- 5 real live plain-label metrics -->
    {''.join(cells)}

    <!-- Subtle bottom poetic line -->
    <text x="52" y="196" font-family="PingFang SC,Microsoft YaHei,Noto Sans CJK SC,sans-serif" font-size="11.5" fill="#71717a" letter-spacing="1">人生好像没有标准答案，所以，我决定成为一只奶蛙。  ·  GitHub GraphQL API 实时同步</text>

    <!-- Piano key strip along bottom edge -->
    {''.join(pkeys)}
  </g>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="none" stroke="#141414" stroke-width="2"/>
</svg>
"""
    OUT.write_text(svg, encoding="utf-8")
    print(f"updated {OUT.relative_to(ROOT)} ({s})")


if __name__ == "__main__":
    main()
