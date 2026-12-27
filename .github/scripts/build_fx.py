#!/usr/bin/env python3
"""
Pure-SVG animated visual FX generator for meat-daemon-404 GitHub Profile.
Zero external dependencies (Python 3 stdlib only).
Zero resume/bio text — pure cybernetic visual spectacle driven by live GitHub telemetry.
"""

from __future__ import annotations

import json
import math
import os
import random
import subprocess
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ASSETS_DIR = ROOT / "assets"
LOGIN = os.environ.get("GITHUB_LOGIN", "meat-daemon-404")

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    login
    followers { totalCount }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
    repositories(first: 100, privacy: PUBLIC, isFork: false, orderBy: {field: UPDATED_AT, direction: DESC}) {
      totalCount
      nodes {
        stargazerCount
        forkCount
        languages(first: 8, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node { name color }
          }
        }
      }
    }
  }
}
"""

LANG_SHORT = {
    "TypeScript": "TS",
    "JavaScript": "JS",
    "Python": "PY",
    "CSS": "CSS",
    "HTML": "HTML",
    "C#": "CS",
    "C++": "CPP",
    "Java": "JAVA",
    "GDScript": "GD",
    "PowerShell": "PS",
    "Shell": "SH",
    "Rust": "RS",
    "Go": "GO",
    "Vue": "VUE",
    "Kotlin": "KT",
    "Swift": "SW",
    "Dart": "DART",
    "GLSL": "GLSL",
    "HLSL": "HLSL",
    "Inno Setup": "ISS",
}

NEON_PALETTE = [
    "#00f5ff",  # electric cyan
    "#38bdf8",  # sky plasma
    "#818cf8",  # indigo spark
    "#a855f7",  # neon violet
    "#ec4899",  # magenta pulse
    "#ff2e63",  # cyber crimson
    "#22d3ee",  # glacier cyan
    "#c084fc",  # orchid glow
]


def fetch_github_data() -> dict:
    """Fetch live GitHub user telemetry via GITHUB_TOKEN, local cache file, or gh CLI."""
    local_json = os.environ.get("GH_DATA_FILE")
    if local_json and Path(local_json).is_file():
        return json.loads(Path(local_json).read_text(encoding="utf-8"))

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": LOGIN}}).encode("utf-8")

    if token:
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=payload,
            headers={
                "Authorization": f"bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": f"{LOGIN}-fx-bot",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        if "errors" in data:
            raise RuntimeError(f"GraphQL errors: {data['errors']}")
        return data

    # Fallback: gh CLI (local dev)
    raw = subprocess.check_output(["gh", "api", "graphql", "--input", "-"], input=payload)
    return json.loads(raw.decode("utf-8"))


def compute_stats(raw: dict) -> dict:
    user = raw["data"]["user"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    counts = [d["contributionCount"] for d in days]
    active_days = sum(1 for c in counts if c > 0)
    max_day = max(counts) if counts else 0

    cur = longest = 0
    for c in counts:
        if c > 0:
            cur += 1
            if cur > longest:
                longest = cur
        else:
            cur = 0

    repos = user["repositories"]
    stars = sum(n["stargazerCount"] for n in repos["nodes"])
    forks = sum(n["forkCount"] for n in repos["nodes"])

    langs: dict[str, int] = {}
    for n in repos["nodes"]:
        for e in n["languages"]["edges"]:
            name = e["node"]["name"]
            langs[name] = langs.get(name, 0) + e["size"]
    top_langs = sorted(langs.items(), key=lambda kv: -kv[1])[:8]

    return {
        "login": user["login"],
        "total": cal["totalContributions"],
        "weeks": weeks,
        "active_days": active_days,
        "max_day": max_day,
        "longest_streak": longest,
        "public_repos": repos["totalCount"],
        "stars": stars,
        "forks": forks,
        "followers": user["followers"]["totalCount"],
        "top_langs": top_langs,
    }


def _hud_corners(w: int, h: int, pad: int = 14, arm: int = 26, color: str = "#00f5ff") -> str:
    return (
        f'<g stroke="{color}" stroke-width="2" fill="none" stroke-linecap="square" opacity="0.85">'
        f'<path d="M{pad},{pad + arm} L{pad},{pad} L{pad + arm},{pad}"/>'
        f'<path d="M{w - pad - arm},{pad} L{w - pad},{pad} L{w - pad},{pad + arm}"/>'
        f'<path d="M{pad},{h - pad - arm} L{pad},{h - pad} L{pad + arm},{h - pad}"/>'
        f'<path d="M{w - pad - arm},{h - pad} L{w - pad},{h - pad} L{w - pad},{h - pad - arm}"/>'
        f"</g>"
    )


def _scanlines_pattern(pid: str = "scan") -> str:
    return (
        f'<pattern id="{pid}" width="4" height="4" patternUnits="userSpaceOnUse">'
        '<rect width="4" height="1" fill="#00f5ff" opacity="0.035"/>'
        "</pattern>"
    )


def _frame_clip(w: int, h: int, r: int = 18, cid: str = "frameClip") -> str:
    return f'<clipPath id="{cid}"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{r}"/></clipPath>'


def build_hero_svg(stats: dict) -> str:
    w, h = 1200, 410
    rng = random.Random(404)
    title = stats["login"].upper()

    # Starfield layers
    stars = []
    for i in range(64):
        sx = rng.uniform(20, w - 20)
        sy = rng.uniform(16, 235)
        sr = rng.uniform(0.7, 2.2)
        col = rng.choice(["#ffffff", "#7dd3fc", "#c4b5fd", "#f9a8d4", "#00f5ff"])
        dur = rng.uniform(2.2, 5.8)
        begin = rng.uniform(0, 4.0)
        lo = rng.uniform(0.12, 0.35)
        hi = rng.uniform(0.75, 1.0)
        stars.append(
            f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.2f}" fill="{col}" opacity="{lo:.2f}">'
            f'<animate attributeName="opacity" values="{lo:.2f};{hi:.2f};{lo:.2f}" '
            f'dur="{dur:.2f}s" begin="-{begin:.2f}s" repeatCount="indefinite"/>'
            "</circle>"
        )

    # Shooting stars
    meteors = []
    for i, (mx, my, dx, dy, dur, begin, col) in enumerate([
        (160, 42, 260, 72, 6.4, 0.5, "#00f5ff"),
        (780, 28, -220, 68, 7.8, 3.1, "#ff2e63"),
        (540, 22, 280, 56, 9.2, 5.4, "#a855f7"),
    ]):
        meteors.append(
            f'<line x1="{mx}" y1="{my}" x2="{mx - dx * 0.28:.1f}" y2="{my - dy * 0.28:.1f}" '
            f'stroke="{col}" stroke-width="1.8" stroke-linecap="round" opacity="0">'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="0,0;{dx},{dy}" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.95;0.4;0;0" keyTimes="0;0.08;0.18;0.26;1" '
            f'dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>'
            "</line>"
        )

    # Synthwave 3D perspective horizon grid (horizon at y=248, bottom at y=410)
    hy = 248
    vp_x = w / 2
    grid_lines = []
    # Converging vertical rays
    for i in range(-14, 15):
        bx = vp_x + i * 96
        alpha = max(0.10, 0.52 - abs(i) * 0.025)
        col = "#00f5ff" if i % 2 == 0 else "#a855f7"
        grid_lines.append(
            f'<line x1="{vp_x}" y1="{hy}" x2="{bx:.1f}" y2="{h + 20}" '
            f'stroke="{col}" stroke-width="1.15" opacity="{alpha:.2f}"/>'
        )
    # Animated horizontal depth lines moving toward viewer (exponential ease)
    for k in range(10):
        begin = k * 0.42
        y_vals = []
        op_vals = []
        steps = 12
        for s in range(steps + 1):
            t = s / steps
            eased = t ** 2.6
            y = hy + eased * (h + 10 - hy)
            op = 0.05 + 0.72 * (t ** 1.3)
            y_vals.append(f"{y:.1f}")
            op_vals.append(f"{op:.2f}")
        grid_lines.append(
            f'<line x1="0" y1="{hy}" x2="{w}" y2="{hy}" stroke="#00f5ff" stroke-width="1.35" opacity="0.05">'
            f'<animate attributeName="y1" values="{";".join(y_vals)}" dur="4.2s" begin="-{begin:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y2" values="{";".join(y_vals)}" dur="4.2s" begin="-{begin:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="{";".join(op_vals)}" dur="4.2s" begin="-{begin:.2f}s" repeatCount="indefinite"/>'
            "</line>"
        )

    # Cyber sun slices in background
    sun_slices = []
    for sy_off, sh in [(6, 4), (16, 5), (27, 6), (39, 8), (52, 10), (67, 12)]:
        sun_slices.append(
            f'<rect x="{vp_x - 150:.0f}" y="{148 + sy_off}" width="300" height="{sh}" fill="#050714"/>'
        )

    # Side holographic orbital radars
    def holo_radar(cx: float, cy: float, r: float, direction: int, seed_col: str) -> str:
        rot_end = 360 * direction
        ticks = []
        for a in range(0, 360, 15):
            rad = math.radians(a)
            r1 = r - (8 if a % 45 == 0 else 4)
            x1, y1 = cx + math.cos(rad) * r1, cy + math.sin(rad) * r1
            x2, y2 = cx + math.cos(rad) * r, cy + math.sin(rad) * r
            ticks.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>')
        return f"""
        <g opacity="0.78">
          <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{seed_col}" stroke-width="1" stroke-dasharray="10 7" opacity="0.55">
            <animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="{rot_end} {cx} {cy}" dur="22s" repeatCount="indefinite"/>
          </circle>
          <circle cx="{cx}" cy="{cy}" r="{r * 0.76:.1f}" fill="none" stroke="#ff2e63" stroke-width="1.2" stroke-dasharray="28 18 6 12" opacity="0.65">
            <animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="{-rot_end} {cx} {cy}" dur="13s" repeatCount="indefinite"/>
          </circle>
          <circle cx="{cx}" cy="{cy}" r="{r * 0.50:.1f}" fill="none" stroke="#a855f7" stroke-width="1" stroke-dasharray="5 5" opacity="0.8">
            <animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="{rot_end} {cx} {cy}" dur="8s" repeatCount="indefinite"/>
          </circle>
          <g stroke="{seed_col}" stroke-width="1" opacity="0.5">{''.join(ticks)}</g>
          <path d="M{cx},{cy} L{cx + r * 0.92:.1f},{cy} A{r * 0.92:.1f},{r * 0.92:.1f} 0 0,1 {cx + r * 0.65:.1f},{cy + r * 0.65:.1f} Z" fill="url(#radarSweep)" opacity="0.55">
            <animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="{rot_end} {cx} {cy}" dur="4.8s" repeatCount="indefinite"/>
          </path>
          <circle cx="{cx}" cy="{cy}" r="3.5" fill="{seed_col}">
            <animate attributeName="r" values="2.5;5;2.5" dur="2.1s" repeatCount="indefinite"/>
            <animate attributeName="opacity" values="0.6;1;0.6" dur="2.1s" repeatCount="indefinite"/>
          </circle>
        </g>"""

    # Mini equalizer pips in bottom HUD
    hud_pips = []
    for i in range(18):
        px = 502 + i * 11
        p_col = NEON_PALETTE[i % len(NEON_PALETTE)]
        d = rng.uniform(0.9, 1.8)
        b = rng.uniform(0, 1.5)
        h1 = rng.randint(4, 9)
        h2 = rng.randint(12, 20)
        hud_pips.append(
            f'<rect x="{px}" y="{372 - h1}" width="5" height="{h1}" rx="1.5" fill="{p_col}" opacity="0.88">'
            f'<animate attributeName="height" values="{h1};{h2};{h1}" dur="{d:.2f}s" begin="-{b:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{372 - h1};{372 - h2};{372 - h1}" dur="{d:.2f}s" begin="-{b:.2f}s" repeatCount="indefinite"/>'
            "</rect>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="MEAT-DAEMON-404 Cybernetic Void">
  <defs>
    {_frame_clip(w, h, 20, "heroClip")}
    {_scanlines_pattern("heroScan")}
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#03040c"/>
      <stop offset="56%" stop-color="#090720"/>
      <stop offset="62%" stop-color="#14082b"/>
      <stop offset="100%" stop-color="#040511"/>
    </linearGradient>
    <radialGradient id="nebulaC" cx="22%" cy="32%" r="42%">
      <stop offset="0%" stop-color="#00f5ff" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#00f5ff" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="nebulaM" cx="78%" cy="28%" r="45%">
      <stop offset="0%" stop-color="#ff2e63" stop-opacity="0.26"/>
      <stop offset="100%" stop-color="#ff2e63" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="nebulaV" cx="50%" cy="60%" r="36%">
      <stop offset="0%" stop-color="#a855f7" stop-opacity="0.45"/>
      <stop offset="65%" stop-color="#4c1d95" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="sunGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#00f5ff"/>
      <stop offset="35%" stop-color="#a855f7"/>
      <stop offset="72%" stop-color="#ec4899"/>
      <stop offset="100%" stop-color="#ff2e63"/>
    </linearGradient>
    <linearGradient id="titleGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#e0faff"/>
      <stop offset="28%" stop-color="#00f5ff"/>
      <stop offset="52%" stop-color="#ffffff"/>
      <stop offset="74%" stop-color="#c084fc"/>
      <stop offset="100%" stop-color="#ff2e63"/>
    </linearGradient>
    <linearGradient id="horizonBeam" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00f5ff" stop-opacity="0"/>
      <stop offset="20%" stop-color="#00f5ff" stop-opacity="0.95"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="1"/>
      <stop offset="80%" stop-color="#ff2e63" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="#ff2e63" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="borderGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#00f5ff" stop-opacity="0.9"/>
      <stop offset="50%" stop-color="#a855f7" stop-opacity="0.7"/>
      <stop offset="100%" stop-color="#ff2e63" stop-opacity="0.9"/>
    </linearGradient>
    <linearGradient id="radarSweep" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#00f5ff" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#00f5ff" stop-opacity="0"/>
    </linearGradient>
    <filter id="neonGlow" x="-30%" y="-60%" width="160%" height="220%">
      <feGaussianBlur stdDeviation="5" result="b1"/>
      <feGaussianBlur stdDeviation="12" result="b2"/>
      <feMerge>
        <feMergeNode in="b2"/>
        <feMergeNode in="b1"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <filter id="softGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="9" result="b"/>
      <feMerge>
        <feMergeNode in="b"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <clipPath id="sunClip"><circle cx="{vp_x}" cy="212" r="118"/></clipPath>
    <style>
      .title {{
        font-family: ui-monospace, 'SFMono-Regular', 'Cascadia Code', 'JetBrains Mono', Consolas, monospace;
        font-size: 70px;
        font-weight: 900;
        letter-spacing: 5px;
      }}
      .hud {{
        font-family: ui-monospace, 'SFMono-Regular', Consolas, monospace;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 2.5px;
      }}
      .sub {{
        font-family: ui-monospace, 'SFMono-Regular', Consolas, monospace;
        font-size: 14px;
        font-weight: 600;
        letter-spacing: 7px;
      }}
    </style>
  </defs>

  <g clip-path="url(#heroClip)">
    <rect width="{w}" height="{h}" fill="url(#bgGrad)"/>

    <!-- Breathing nebulas -->
    <rect width="{w}" height="{h}" fill="url(#nebulaC)">
      <animate attributeName="opacity" values="0.7;1;0.7" dur="7.5s" repeatCount="indefinite"/>
    </rect>
    <rect width="{w}" height="{h}" fill="url(#nebulaM)">
      <animate attributeName="opacity" values="0.65;1;0.65" dur="6.2s" repeatCount="indefinite"/>
    </rect>
    <rect width="{w}" height="{h}" fill="url(#nebulaV)">
      <animate attributeName="opacity" values="0.8;1;0.8" dur="4.8s" repeatCount="indefinite"/>
    </rect>

    <!-- Starfield & shooting stars -->
    {''.join(stars)}
    {''.join(meteors)}

    <!-- Retro cyber sun behind horizon -->
    <g opacity="0.92">
      <circle cx="{vp_x}" cy="212" r="126" fill="url(#sunGrad)" opacity="0.22" filter="url(#softGlow)">
        <animate attributeName="r" values="120;134;120" dur="5.2s" repeatCount="indefinite"/>
      </circle>
      <g clip-path="url(#sunClip)">
        <rect x="{vp_x - 130}" y="84" width="260" height="250" fill="url(#sunGrad)" opacity="0.88"/>
        {''.join(sun_slices)}
      </g>
    </g>

    <!-- Floor veil under grid -->
    <rect x="0" y="{hy}" width="{w}" height="{h - hy}" fill="#050412" opacity="0.82"/>

    <!-- Animated synthwave horizon grid -->
    <g>{''.join(grid_lines)}</g>

    <!-- Glowing horizon energy line -->
    <rect x="0" y="{hy - 2}" width="{w}" height="4" fill="url(#horizonBeam)" filter="url(#softGlow)">
      <animate attributeName="opacity" values="0.75;1;0.75" dur="2.6s" repeatCount="indefinite"/>
    </rect>

    <!-- Side holographic radar rings -->
    {holo_radar(132, 165, 68, 1, "#00f5ff")}
    {holo_radar(w - 132, 165, 68, -1, "#ff2e63")}

    <!-- Energy brackets flanking main title -->
    <g stroke="#00f5ff" stroke-width="1.8" opacity="0.78" fill="none">
      <path d="M236,132 L214,132 L214,218 L236,218"/>
      <path d="M964,132 L986,132 L986,218 L964,218"/>
      <circle cx="214" cy="175" r="3" fill="#00f5ff"/>
      <circle cx="986" cy="175" r="3" fill="#ff2e63" stroke="#ff2e63"/>
    </g>

    <!-- Chromatic RGB glitch layers for title -->
    <g transform="translate(0, 0)">
      <text x="{vp_x}" y="192" text-anchor="middle" class="title" fill="#00f5ff" opacity="0">
        {title}
        <animate attributeName="opacity" values="0;0;0.85;0;0.65;0;0" keyTimes="0;0.42;0.44;0.47;0.81;0.83;1" dur="5.2s" repeatCount="indefinite"/>
        <animateTransform attributeName="transform" type="translate" values="0,0;-9,2;0,0;7,-2;0,0" keyTimes="0;0.43;0.47;0.82;1" dur="5.2s" repeatCount="indefinite"/>
      </text>
      <text x="{vp_x}" y="192" text-anchor="middle" class="title" fill="#ff2e63" opacity="0">
        {title}
        <animate attributeName="opacity" values="0;0;0.82;0;0.7;0;0" keyTimes="0;0.42;0.44;0.47;0.81;0.83;1" dur="5.2s" repeatCount="indefinite"/>
        <animateTransform attributeName="transform" type="translate" values="0,0;9,-2;0,0;-8,2;0,0" keyTimes="0;0.43;0.47;0.82;1" dur="5.2s" repeatCount="indefinite"/>
      </text>
      <!-- Main luminous title -->
      <text x="{vp_x}" y="192" text-anchor="middle" class="title" fill="url(#titleGrad)" filter="url(#neonGlow)">
        {title}
      </text>
    </g>

    <!-- Sweeping horizontal glitch bar across title -->
    <rect x="200" y="130" width="800" height="3" fill="#00f5ff" opacity="0.55" filter="url(#softGlow)">
      <animate attributeName="y" values="120;222;120" dur="3.8s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0;0.75;0.25;0.8;0" dur="3.8s" repeatCount="indefinite"/>
    </rect>

    <!-- Subtitle telemetry bar (ZERO resume text) -->
    <rect x="330" y="218" width="540" height="24" rx="12" fill="#050819" fill-opacity="0.72" stroke="#00f5ff" stroke-opacity="0.45" stroke-width="1"/>
    <text x="{vp_x}" y="235" text-anchor="middle" class="sub" fill="#aef8ff">
      VOID // CORE // ONLINE
      <animate attributeName="opacity" values="0.65;1;0.65" dur="2.8s" repeatCount="indefinite"/>
    </text>

    <!-- Top HUD telemetry -->
    <circle cx="58" cy="34" r="4" fill="#00f5ff">
      <animate attributeName="opacity" values="1;0.2;1" dur="1.4s" repeatCount="indefinite"/>
    </circle>
    <text x="72" y="38" class="hud" fill="#7dd3fc">SIGNAL // LOCKED</text>
    <text x="{w - 58}" y="38" text-anchor="end" class="hud" fill="#f9a8d4">NODE // 404</text>

    <!-- Bottom HUD telemetry -->
    <text x="58" y="370" class="hud" fill="#00f5ff" opacity="0.88">GRID_SYNC // 60HZ</text>
    <g>{''.join(hud_pips)}</g>
    <text x="{w - 58}" y="370" text-anchor="end" class="hud" fill="#c084fc" opacity="0.88">RENDER // VECTOR_FX</text>

    <!-- CRT scanlines overlay -->
    <rect width="{w}" height="{h}" fill="url(#heroScan)"/>
  </g>

  <!-- Corner brackets & crisp border -->
  <rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="20" fill="none" stroke="url(#borderGrad)" stroke-width="2" opacity="0.9"/>
  {_hud_corners(w, h, 16, 26, "#00f5ff")}
</svg>
"""


def _sine_wave_path(period: int, width: int, base_y: float, amp: float, phase: float = 0.0) -> str:
    pts = []
    step = 15
    for x in range(-period, width + period + step, step):
        y = base_y + math.sin((x / period) * 2 * math.pi + phase) * amp
        pts.append(f"{x},{y:.1f}")
    return "M" + " L".join(pts)


def build_pulse_divider_svg() -> str:
    w, h = 1200, 112
    period = 400
    w1 = _sine_wave_path(period, w, 56, 28, 0.0)
    w2 = _sine_wave_path(period, w, 56, 22, math.pi * 0.65)
    w3 = _sine_wave_path(period, w, 56, 16, math.pi * 1.35)

    rng = random.Random(4041)
    rain = []
    for i in range(44):
        rx = 28 + i * 26.5 + rng.uniform(-6, 6)
        rh = rng.uniform(16, 44)
        dur = rng.uniform(2.0, 4.6)
        beg = rng.uniform(0, 4.0)
        col = rng.choice(["#00f5ff", "#a855f7", "#ff2e63"])
        rain.append(
            f'<line x1="{rx:.1f}" y1="0" x2="{rx:.1f}" y2="{rh:.1f}" stroke="{col}" stroke-width="1.3" opacity="0.32">'
            f'<animateTransform attributeName="transform" type="translate" values="0,-{rh:.0f};0,{h + 10}" '
            f'dur="{dur:.2f}s" begin="-{beg:.2f}s" repeatCount="indefinite"/>'
            "</line>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Plasma Waveform Divider">
  <defs>
    {_frame_clip(w, h, 14, "divClip")}
    <linearGradient id="dBg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#050614"/>
      <stop offset="50%" stop-color="#11092a"/>
      <stop offset="100%" stop-color="#050614"/>
    </linearGradient>
    <linearGradient id="waveC" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00f5ff" stop-opacity="0.25"/>
      <stop offset="50%" stop-color="#00f5ff" stop-opacity="1"/>
      <stop offset="100%" stop-color="#00f5ff" stop-opacity="0.25"/>
    </linearGradient>
    <linearGradient id="waveV" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#a855f7" stop-opacity="0.2"/>
      <stop offset="50%" stop-color="#c084fc" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="#a855f7" stop-opacity="0.2"/>
    </linearGradient>
    <linearGradient id="waveM" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ff2e63" stop-opacity="0.2"/>
      <stop offset="50%" stop-color="#ff2e63" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="#ff2e63" stop-opacity="0.2"/>
    </linearGradient>
    <filter id="wGlow" x="-5%" y="-50%" width="110%" height="200%">
      <feGaussianBlur stdDeviation="4" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <g clip-path="url(#divClip)">
    <rect width="{w}" height="{h}" fill="url(#dBg)"/>
    {''.join(rain)}
    <line x1="0" y1="56" x2="{w}" y2="56" stroke="#ffffff" stroke-width="0.6" opacity="0.18"/>

    <g filter="url(#wGlow)" fill="none">
      <path d="{w1}" stroke="url(#waveC)" stroke-width="2.4">
        <animateTransform attributeName="transform" type="translate" from="0,0" to="{period},0" dur="3.4s" repeatCount="indefinite"/>
      </path>
      <path d="{w2}" stroke="url(#waveV)" stroke-width="2.0" opacity="0.9">
        <animateTransform attributeName="transform" type="translate" from="{period},0" to="0,0" dur="4.6s" repeatCount="indefinite"/>
      </path>
      <path d="{w3}" stroke="url(#waveM)" stroke-width="1.8" opacity="0.88">
        <animateTransform attributeName="transform" type="translate" from="0,0" to="{period},0" dur="2.7s" repeatCount="indefinite"/>
      </path>
    </g>

    <!-- Central pulsing plasma core -->
    <g transform="translate({w // 2}, 56)">
      <circle r="10" fill="none" stroke="#00f5ff" stroke-width="1.5" opacity="0.85">
        <animate attributeName="r" values="8;48" dur="2.4s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.9;0" dur="2.4s" repeatCount="indefinite"/>
      </circle>
      <circle r="10" fill="none" stroke="#ff2e63" stroke-width="1.5" opacity="0.85">
        <animate attributeName="r" values="8;48" dur="2.4s" begin="-1.2s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.9;0" dur="2.4s" begin="-1.2s" repeatCount="indefinite"/>
      </circle>
      <polygon points="0,-13 13,0 0,13 -13,0" fill="#090c1f" stroke="#00f5ff" stroke-width="2" filter="url(#wGlow)">
        <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="8s" repeatCount="indefinite"/>
      </polygon>
      <circle r="4" fill="#ffffff" filter="url(#wGlow)"/>
    </g>
  </g>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="none" stroke="#00f5ff" stroke-opacity="0.32" stroke-width="1.5"/>
</svg>
"""


def _tower_colors(ratio: float) -> tuple[str, str, str]:
    """Return (top_color, left_color, right_color) for a 3D isometric contribution tower."""
    if ratio <= 0.0:
        return ("#161b33", "#0d1124", "#090c1b")
    if ratio < 0.25:
        return ("#0ea5e9", "#0369a1", "#082f49")
    if ratio < 0.50:
        return ("#00f5ff", "#0284c7", "#0c4a6e")
    if ratio < 0.72:
        return ("#a855f7", "#7e22ce", "#3b0764")
    if ratio < 0.90:
        return ("#ec4899", "#be185d", "#500724")
    return ("#fff0f7", "#ff2e63", "#881337")


def build_contrib_3d_svg(stats: dict) -> str:
    w, h = 1200, 480
    weeks = stats["weeks"][-52:]
    n_weeks = len(weeks)
    max_day = max(1, stats["max_day"])

    # Isometric projection tuning so 52x7 spans cleanly across 1200x480
    dx = 16.4
    dy = 8.4
    # Center the isometric footprint horizontally & lower it to leave headroom for soaring towers
    origin_x = 136.0
    origin_y = 266.0

    def iso(col: float, row: float) -> tuple[float, float]:
        # Classic neat isometric tilt: col goes right-down, row goes left-down, centered at x~600
        x = 278.0 + col * 14.9 - row * 18.2
        y = 198.0 + col * 3.15 + row * 13.0
        return x, y

    # Compute exact base plate outline tightly framing all tile diamonds with even margin
    pad_c = 0.55
    pad_r = 0.45
    p00 = iso(-pad_c, -pad_r)
    p10 = iso(n_weeks - 1 + pad_c, -pad_r)
    p11 = iso(n_weeks - 1 + pad_c, 6 + pad_r)
    p01 = iso(-pad_c, 6 + pad_r)
    plate_pts = f"{p00[0]:.1f},{p00[1]:.1f} {p10[0]:.1f},{p10[1]:.1f} {p11[0]:.1f},{p11[1]:.1f} {p01[0]:.1f},{p01[1]:.1f}"

    # Subtle dormant runway grid lines across the isometric base plate
    plate_grid = []
    for wi in range(0, n_weeks, 4):
        a = iso(wi, -pad_r)
        b = iso(wi, 6 + pad_r)
        plate_grid.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#00f5ff" stroke-width="0.6" opacity="0.16"/>')
    for di in range(0, 8):
        a = iso(-pad_c, di - 0.5)
        b = iso(n_weeks - 1 + pad_c, di - 0.5)
        plate_grid.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#a855f7" stroke-width="0.5" opacity="0.14"/>')

    # Gather all cells with height & find top 6 peaks for sky beams
    cells = []
    for wi, wk in enumerate(weeks):
        for di, day in enumerate(wk["contributionDays"]):
            cnt = day["contributionCount"]
            if cnt > 0:
                ratio = math.log1p(cnt) / math.log1p(max_day)
                th = 10.0 + (ratio ** 1.25) * 165.0
            else:
                ratio = 0.0
                th = 3.0
            cells.append((wi, di, cnt, ratio, th))

    peak_keys = {
        (c[0], c[1])
        for c in sorted(cells, key=lambda x: -x[2])[:6]
        if c[2] > 0
    }

    # Painter's algorithm: draw from lowest (wi + di*5?) -> back edge is row=0, col=0..n
    # Since y increases with both wi (+3.15) and di (+13.0), sorting by (di, wi) paints strictly back-to-front!
    cells.sort(key=lambda x: (x[1], x[0]))

    tile_w = 10.6
    tile_d = 9.0
    towers = []
    beams = []

    for wi, di, cnt, ratio, th in cells:
        bx, by = iso(wi, di)
        top_c, left_c, right_c = _tower_colors(ratio)

        # Tile footprint diamond centered at (bx, by)
        p_t = (bx - tile_w * 0.15, by - tile_d * 0.52)
        p_r = (bx + tile_w * 0.72, by - tile_d * 0.12)
        p_b = (bx + tile_w * 0.15, by + tile_d * 0.52)
        p_l = (bx - tile_w * 0.72, by + tile_d * 0.12)

        def pt(p, z=0.0):
            return f"{p[0]:.1f},{p[1] - z:.1f}"

        top_poly = f"{pt(p_t, th)} {pt(p_r, th)} {pt(p_b, th)} {pt(p_l, th)}"
        left_poly = f"{pt(p_l, th)} {pt(p_b, th)} {pt(p_b, 0)} {pt(p_l, 0)}"
        right_poly = f"{pt(p_b, th)} {pt(p_r, th)} {pt(p_r, 0)} {pt(p_b, 0)}"

        if cnt > 0:
            delay = wi * 0.085 + di * 0.12
            pulse = (
                f'<animate attributeName="opacity" values="0.86;1;0.86" '
                f'dur="3.6s" begin="-{delay:.2f}s" repeatCount="indefinite"/>'
            )
            towers.append(
                f'<g>'
                f'<polygon points="{left_poly}" fill="{left_c}" opacity="0.95"/>'
                f'<polygon points="{right_poly}" fill="{right_c}" opacity="0.98"/>'
                f'<polygon points="{top_poly}" fill="{top_c}" stroke="#ffffff" stroke-opacity="0.22" stroke-width="0.4">{pulse}</polygon>'
                f"</g>"
            )
        else:
            wave_beg = (wi * 0.09 + di * 0.06) % 4.5
            towers.append(
                f'<polygon points="{top_poly}" fill="{top_c}" stroke="#00f5ff" stroke-opacity="0.16" stroke-width="0.45">'
                f'<animate attributeName="fill" values="#141a35;#1d2d56;#141a35" dur="4.5s" begin="-{wave_beg:.2f}s" repeatCount="indefinite"/>'
                f"</polygon>"
            )

        if (wi, di) in peak_keys:
            beam_h = min(155.0, by - th - 16.0)
            if beam_h > 25:
                beams.append(
                    f'<g opacity="0.82">'
                    f'<rect x="{bx - 4.5:.1f}" y="{by - th - beam_h:.1f}" width="9" height="{beam_h:.1f}" '
                    f'fill="url(#skyBeam)" opacity="0.32" rx="4"/>'
                    f'<rect x="{bx - 2.0:.1f}" y="{by - th - beam_h:.1f}" width="4.0" height="{beam_h:.1f}" '
                    f'fill="url(#skyBeam)" rx="2">'
                    f'<animate attributeName="opacity" values="0.35;1;0.35" dur="{2.2 + (wi % 3) * 0.55:.1f}s" begin="-{di * 0.4:.1f}s" repeatCount="indefinite"/>'
                    f"</rect>"
                    f'<circle cx="{bx:.1f}" cy="{by - th:.1f}" r="3.6" fill="#ffffff" filter="url(#towerGlow)"/>'
                    f'<ellipse cx="{bx:.1f}" cy="{by - th:.1f}" rx="8" ry="3.2" fill="none" stroke="#ff2e63" stroke-width="1" opacity="0.85">'
                    f'<animate attributeName="rx" values="4;18" dur="2.2s" begin="-{di * 0.35:.2f}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="ry" values="1.6;7" dur="2.2s" begin="-{di * 0.35:.2f}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" values="0.9;0" dur="2.2s" begin="-{di * 0.35:.2f}s" repeatCount="indefinite"/>'
                    f"</ellipse>"
                    f"</g>"
                )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="3D Isometric Contribution Skyline">
  <defs>
    {_frame_clip(w, h, 20, "c3dClip")}
    {_scanlines_pattern("c3dScan")}
    <linearGradient id="c3dBg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#040511"/>
      <stop offset="55%" stop-color="#0a0720"/>
      <stop offset="100%" stop-color="#040713"/>
    </linearGradient>
    <radialGradient id="cityGlow" cx="56%" cy="62%" r="48%">
      <stop offset="0%" stop-color="#00f5ff" stop-opacity="0.22"/>
      <stop offset="55%" stop-color="#a855f7" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="skyBeam" x1="0%" y1="100%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="#ff2e63" stop-opacity="0.95"/>
      <stop offset="45%" stop-color="#00f5ff" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#00f5ff" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="plateGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0e1633" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="#170b2b" stop-opacity="0.92"/>
    </linearGradient>
    <filter id="towerGlow" x="-120%" y="-120%" width="340%" height="340%">
      <feGaussianBlur stdDeviation="4" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <style>
      .hud3 {{
        font-family: ui-monospace, 'SFMono-Regular', Consolas, monospace;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 2px;
      }}
      .val3 {{
        font-family: ui-monospace, 'SFMono-Regular', Consolas, monospace;
        font-size: 26px;
        font-weight: 900;
        letter-spacing: 1.5px;
      }}
    </style>
  </defs>

  <g clip-path="url(#c3dClip)">
    <rect width="{w}" height="{h}" fill="url(#c3dBg)"/>
    <rect width="{w}" height="{h}" fill="url(#cityGlow)"/>

    <!-- Subtle radar rings behind skyline -->
    <ellipse cx="615" cy="312" rx="465" ry="125" fill="none" stroke="#00f5ff" stroke-width="0.9" stroke-dasharray="10 10" opacity="0.24"/>
    <ellipse cx="615" cy="312" rx="540" ry="155" fill="none" stroke="#a855f7" stroke-width="0.9" stroke-dasharray="4 14" opacity="0.18"/>

    <!-- Isometric holographic base plate -->
    <polygon points="{plate_pts}" fill="url(#plateGrad)" stroke="#00f5ff" stroke-opacity="0.56" stroke-width="1.6"/>
    <g>{''.join(plate_grid)}</g>
    <circle cx="{p00[0]:.1f}" cy="{p00[1]:.1f}" r="2.8" fill="#00f5ff"/>
    <circle cx="{p10[0]:.1f}" cy="{p10[1]:.1f}" r="2.8" fill="#00f5ff"/>
    <circle cx="{p11[0]:.1f}" cy="{p11[1]:.1f}" r="2.8" fill="#ff2e63"/>
    <circle cx="{p01[0]:.1f}" cy="{p01[1]:.1f}" r="2.8" fill="#a855f7"/>

    <!-- Sky laser beams behind/above towers -->
    <g>{''.join(beams)}</g>

    <!-- 3D Neon Skyline (painter's order) -->
    <g>{''.join(towers)}</g>

    <!-- Sweeping diagnostic scan beam across city -->
    <rect x="-120" y="0" width="90" height="{h}" fill="#00f5ff" opacity="0.065">
      <animateTransform attributeName="transform" type="translate" values="0,0;1480,0" dur="6.8s" repeatCount="indefinite"/>
    </rect>

    <!-- Minimal HUD telemetry counters (NO resume/bio) -->
    <text x="48" y="42" class="hud3" fill="#00f5ff">CONTRIB_MATRIX // 52W_ISOMETRIC</text>
    <text x="48" y="76" class="val3" fill="#ffffff" filter="url(#towerGlow)">{stats['total']:,}</text>
    <text x="48" y="96" class="hud3" fill="#7dd3fc" opacity="0.82">TOTAL_PULSES</text>

    <text x="{w - 48}" y="42" text-anchor="end" class="hud3" fill="#f9a8d4">PEAK_BURST // {stats['max_day']}</text>
    <text x="{w - 48}" y="76" text-anchor="end" class="val3" fill="#ff2e63">{stats['longest_streak']}D</text>
    <text x="{w - 48}" y="96" text-anchor="end" class="hud3" fill="#c084fc" opacity="0.82">MAX_STREAK</text>

    <!-- Legend strip (pure color intensity ramp) -->
    <g transform="translate(48, {h - 34})">
      <text x="0" y="10" class="hud3" fill="#94a3b8">INTENSITY</text>
      <rect x="96" y="0" width="16" height="10" rx="2" fill="#161b33" stroke="#334155" stroke-width="0.6"/>
      <rect x="116" y="0" width="16" height="10" rx="2" fill="#0ea5e9"/>
      <rect x="136" y="0" width="16" height="10" rx="2" fill="#00f5ff"/>
      <rect x="156" y="0" width="16" height="10" rx="2" fill="#a855f7"/>
      <rect x="176" y="0" width="16" height="10" rx="2" fill="#ec4899"/>
      <rect x="196" y="0" width="16" height="10" rx="2" fill="#fff0f7"/>
    </g>

    <text x="{w - 48}" y="{h - 24}" text-anchor="end" class="hud3" fill="#00f5ff" opacity="0.72">ACTIVE // {stats['active_days']}D</text>
    <rect width="{w}" height="{h}" fill="url(#c3dScan)"/>
  </g>
  <rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="20" fill="none" stroke="#a855f7" stroke-opacity="0.58" stroke-width="1.8"/>
  {_hud_corners(w, h, 16, 22, "#ff2e63")}
</svg>
"""


def build_spectrum_svg() -> str:
    w, h = 1200, 152
    n_bars = 72
    bar_w = 10.5
    gap = (w - 96 - n_bars * bar_w) / (n_bars - 1)
    mid_y = 92.0
    bars = []
    reflections = []
    peaks = []

    for i in range(n_bars):
        x = 48.0 + i * (bar_w + gap)
        t = i / (n_bars - 1)
        envelope = 0.35 + 0.65 * math.sin(t * math.pi)
        h_min = 6.0 + 10.0 * envelope
        h_mid = 20.0 + 44.0 * envelope * (0.55 + 0.45 * abs(math.sin(i * 0.45)))
        h_max = 26.0 + 52.0 * envelope * (0.65 + 0.35 * abs(math.cos(i * 0.31)))
        dur = 1.15 + (i % 7) * 0.16
        begin = i * 0.075
        vals_h = f"{h_min:.1f};{h_max:.1f};{h_mid:.1f};{h_max * 0.72:.1f};{h_min:.1f}"
        vals_y = ";".join(f"{mid_y - float(v):.1f}" for v in vals_h.split(";"))
        vals_rh = ";".join(f"{float(v) * 0.48:.1f}" for v in vals_h.split(";"))
        vals_py = ";".join(f"{mid_y - float(v) - 7:.1f}" for v in vals_h.split(";"))

        bars.append(
            f'<rect x="{x:.1f}" y="{mid_y - h_min:.1f}" width="{bar_w:.1f}" height="{h_min:.1f}" rx="2.5" fill="url(#specGrad)">'
            f'<animate attributeName="height" values="{vals_h}" dur="{dur:.2f}s" begin="-{begin:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{vals_y}" dur="{dur:.2f}s" begin="-{begin:.2f}s" repeatCount="indefinite"/>'
            "</rect>"
        )
        peaks.append(
            f'<rect x="{x:.1f}" y="{mid_y - h_min - 7:.1f}" width="{bar_w:.1f}" height="3" rx="1.5" fill="#ffffff" opacity="0.92">'
            f'<animate attributeName="y" values="{vals_py}" dur="{dur:.2f}s" begin="-{begin:.2f}s" repeatCount="indefinite"/>'
            "</rect>"
        )
        reflections.append(
            f'<rect x="{x:.1f}" y="{mid_y + 3}" width="{bar_w:.1f}" height="{h_min * 0.48:.1f}" rx="2" fill="url(#specRefl)" opacity="0.45">'
            f'<animate attributeName="height" values="{vals_rh}" dur="{dur:.2f}s" begin="-{begin:.2f}s" repeatCount="indefinite"/>'
            "</rect>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Quantum Audio Spectrum">
  <defs>
    {_frame_clip(w, h, 16, "spClip")}
    <linearGradient id="spBg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#050614"/>
      <stop offset="60%" stop-color="#0f0724"/>
      <stop offset="100%" stop-color="#050612"/>
    </linearGradient>
    <linearGradient id="specGrad" x1="0%" y1="100%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="#00f5ff"/>
      <stop offset="52%" stop-color="#a855f7"/>
      <stop offset="100%" stop-color="#ff2e63"/>
    </linearGradient>
    <linearGradient id="specRefl" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#00f5ff" stop-opacity="0.7"/>
      <stop offset="100%" stop-color="#00f5ff" stop-opacity="0"/>
    </linearGradient>
    <filter id="spGlow" x="-4%" y="-40%" width="108%" height="180%">
      <feGaussianBlur stdDeviation="3" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <g clip-path="url(#spClip)">
    <rect width="{w}" height="{h}" fill="url(#spBg)"/>
    <g opacity="0.16" stroke="#00f5ff" stroke-width="0.6">
      <line x1="40" y1="30" x2="{w - 40}" y2="30"/>
      <line x1="40" y1="60" x2="{w - 40}" y2="60"/>
    </g>
    <g filter="url(#spGlow)">{''.join(bars)}</g>
    <g>{''.join(peaks)}</g>
    <line x1="36" y1="{mid_y + 1}" x2="{w - 36}" y2="{mid_y + 1}" stroke="#00f5ff" stroke-width="1.3" opacity="0.75"/>
    <g>{''.join(reflections)}</g>
  </g>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="none" stroke="#00f5ff" stroke-opacity="0.38" stroke-width="1.5"/>
</svg>
"""


def _ellipse_path(cx: float, cy: float, rx: float, ry: float) -> str:
    return (
        f"M{cx - rx:.1f},{cy:.1f} "
        f"A{rx:.1f},{ry:.1f} 0 1,0 {cx + rx:.1f},{cy:.1f} "
        f"A{rx:.1f},{ry:.1f} 0 1,0 {cx - rx:.1f},{cy:.1f} Z"
    )


def build_galaxy_svg(stats: dict) -> str:
    w, h = 1200, 390
    cx, cy = w / 2, h / 2 + 4
    rng = random.Random(4049)

    # Background star dust
    stars = []
    for _ in range(90):
        sx = rng.uniform(16, w - 16)
        sy = rng.uniform(16, h - 16)
        sr = rng.uniform(0.5, 1.9)
        col = rng.choice(["#ffffff", "#00f5ff", "#c084fc", "#f9a8d4"])
        dur = rng.uniform(2.5, 6.2)
        beg = rng.uniform(0, 5.0)
        stars.append(
            f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.2f}" fill="{col}" opacity="0.2">'
            f'<animate attributeName="opacity" values="0.12;0.88;0.12" dur="{dur:.2f}s" begin="-{beg:.2f}s" repeatCount="indefinite"/>'
            "</circle>"
        )

    top_langs = stats["top_langs"] or [("TypeScript", 100), ("Python", 80), ("JavaScript", 60)]
    max_sz = max(sz for _, sz in top_langs)

    orbit_paths = []
    planets = []
    # Elliptical rings tilted gently via rotation around center
    for i, (lang_name, sz) in enumerate(top_langs):
        col = NEON_PALETTE[i % len(NEON_PALETTE)]
        rx = 132 + i * 52
        ry = 38 + i * 13.5
        tilt = (-10 if i % 2 == 0 else 8) + (i - 3.5) * 0.9
        pid = f"orb{i}"
        path_d = _ellipse_path(cx, cy, rx, ry)
        orbit_paths.append(
            f'<path id="{pid}" d="{path_d}" transform="rotate({tilt:.1f} {cx} {cy})" '
            f'fill="none" stroke="{col}" stroke-width="1" stroke-dasharray="{6 + (i % 3) * 4} 8" opacity="{max(0.24, 0.56 - i * 0.04):.2f}"/>'
        )
        pr = 7.8 + 9.4 * math.sqrt(sz / max_sz)
        dur = 10.5 + i * 3.4
        # Distribute starting phases evenly around the full 360-degree ellipse using golden ratio
        begin = dur * ((i * 0.61803398875 + 0.04) % 1.0)
        label = LANG_SHORT.get(lang_name, lang_name[:3].upper())
        moon = ""
        if i < 2:
            moon = (
                f'<circle cx="{pr + 7:.1f}" cy="0" r="2.2" fill="#ffffff" opacity="0.9">'
                f'<animateTransform attributeName="transform" type="rotate" from="0 0 0" to="360 0 0" dur="{2.2 + i * 1.1:.1f}s" repeatCount="indefinite"/>'
                f"</circle>"
            )
        planets.append(
            f'<g transform="rotate({tilt:.1f} {cx} {cy})">'
            f'<g>'
            f'<animateMotion dur="{dur:.2f}s" begin="-{begin:.2f}s" repeatCount="indefinite">'
            f'<mpath href="#{pid}"/>'
            f"</animateMotion>"
            f'<circle r="{pr + 8:.1f}" fill="{col}" opacity="0.28" filter="url(#gGlow)"/>'
            f'<circle r="{pr + 3.5:.1f}" fill="none" stroke="{col}" stroke-width="1.1" opacity="0.78"/>'
            f'<circle r="{pr:.1f}" fill="{col}"/>'
            f'<circle cx="{-pr * 0.3:.1f}" cy="{-pr * 0.3:.1f}" r="{pr * 0.36:.1f}" fill="#ffffff" opacity="0.82"/>'
            f'{moon}'
            f'<text y="{pr + 15:.1f}" text-anchor="middle" fill="#e2e8f0" '
            f'font-family="ui-monospace,Consolas,monospace" font-size="10.5" font-weight="800" letter-spacing="1">{label}</text>'
            f"</g></g>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Orbital Singularity Language Galaxy">
  <defs>
    {_frame_clip(w, h, 20, "galClip")}
    {_scanlines_pattern("galScan")}
    <radialGradient id="galBg" cx="50%" cy="50%" r="72%">
      <stop offset="0%" stop-color="#19083a"/>
      <stop offset="45%" stop-color="#090720"/>
      <stop offset="100%" stop-color="#03040c"/>
    </radialGradient>
    <radialGradient id="coreHalo" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.95"/>
      <stop offset="28%" stop-color="#00f5ff" stop-opacity="0.72"/>
      <stop offset="60%" stop-color="#a855f7" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="#ff2e63" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="diskGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00f5ff"/>
      <stop offset="50%" stop-color="#ffffff"/>
      <stop offset="100%" stop-color="#ff2e63"/>
    </linearGradient>
    <filter id="gGlow" x="-100%" y="-100%" width="300%" height="300%">
      <feGaussianBlur stdDeviation="5" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <style>
      .hudG {{
        font-family: ui-monospace, 'SFMono-Regular', Consolas, monospace;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 2px;
      }}
    </style>
  </defs>

  <g clip-path="url(#galClip)">
    <rect width="{w}" height="{h}" fill="url(#galBg)"/>
    {''.join(stars)}

    <!-- Orbit paths -->
    {''.join(orbit_paths)}

    <!-- Black-hole accretion core -->
    <g>
      <circle cx="{cx}" cy="{cy}" r="88" fill="url(#coreHalo)" opacity="0.8">
        <animate attributeName="r" values="80;98;80" dur="4.2s" repeatCount="indefinite"/>
      </circle>
      <ellipse cx="{cx}" cy="{cy}" rx="74" ry="20" fill="none" stroke="url(#diskGrad)" stroke-width="5.5" opacity="0.82" filter="url(#gGlow)" transform="rotate(-14 {cx} {cy})">
        <animateTransform attributeName="transform" type="rotate" values="-14 {cx} {cy};-10 {cx} {cy};-14 {cx} {cy}" dur="5s" repeatCount="indefinite"/>
      </ellipse>
      <ellipse cx="{cx}" cy="{cy}" rx="52" ry="48" fill="none" stroke="#00f5ff" stroke-width="1.6" stroke-dasharray="14 8" opacity="0.85">
        <animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="12s" repeatCount="indefinite"/>
      </ellipse>
      <circle cx="{cx}" cy="{cy}" r="32" fill="#03040b" stroke="url(#diskGrad)" stroke-width="2.4" filter="url(#gGlow)"/>
      <circle cx="{cx}" cy="{cy}" r="28" fill="#020309"/>
      <text x="{cx}" y="{cy + 4}" text-anchor="middle" fill="#00f5ff" font-family="ui-monospace,Consolas,monospace" font-size="13" font-weight="900" letter-spacing="2">404</text>
    </g>

    <!-- Orbiting language nodes -->
    {''.join(planets)}

    <!-- Pure HUD corner telemetry -->
    <text x="46" y="40" class="hudG" fill="#00f5ff">ORBITAL_SINGULARITY // LIVE</text>
    <text x="{w - 46}" y="40" text-anchor="end" class="hudG" fill="#f9a8d4">NODES // {stats['public_repos']}  ·  STARS // {stats['stars']}</text>
    <text x="46" y="{h - 24}" class="hudG" fill="#c084fc" opacity="0.8">GRAVITY_WELL // SYNCED</text>
    <text x="{w - 46}" y="{h - 24}" text-anchor="end" class="hudG" fill="#7dd3fc" opacity="0.8">SPECTRA // {len(top_langs)} BANDS</text>

    <rect width="{w}" height="{h}" fill="url(#galScan)"/>
  </g>
  <rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="20" fill="none" stroke="#00f5ff" stroke-opacity="0.52" stroke-width="1.8"/>
  {_hud_corners(w, h, 16, 22, "#a855f7")}
</svg>
"""


def build_footer_svg() -> str:
    w, h = 1200, 148
    vp_x = w / 2
    lines = []
    for i in range(-12, 13):
        tx = vp_x + i * 102
        alpha = max(0.08, 0.42 - abs(i) * 0.025)
        col = "#ff2e63" if i % 2 == 0 else "#00f5ff"
        lines.append(
            f'<line x1="{vp_x}" y1="{h}" x2="{tx:.1f}" y2="0" stroke="{col}" stroke-width="1" opacity="{alpha:.2f}"/>'
        )
    for k in range(6):
        beg = k * 0.55
        lines.append(
            f'<line x1="0" y1="0" x2="{w}" y2="0" stroke="#a855f7" stroke-width="1.2" opacity="0.08">'
            f'<animate attributeName="y1" values="0;{h}" dur="3.3s" begin="-{beg:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y2" values="0;{h}" dur="3.3s" begin="-{beg:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0.72;0.05" dur="3.3s" begin="-{beg:.2f}s" repeatCount="indefinite"/>'
            "</line>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Transmission Footer Portal">
  <defs>
    {_frame_clip(w, h, 18, "ftClip")}
    <linearGradient id="ftBg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#0a061e"/>
      <stop offset="100%" stop-color="#03040c"/>
    </linearGradient>
    <linearGradient id="laserGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00f5ff" stop-opacity="0"/>
      <stop offset="65%" stop-color="#00f5ff" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="1"/>
    </linearGradient>
    <linearGradient id="ftTextGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00f5ff"/>
      <stop offset="50%" stop-color="#e9d5ff"/>
      <stop offset="100%" stop-color="#ff2e63"/>
    </linearGradient>
    <filter id="ftGlow" x="-40%" y="-80%" width="180%" height="260%">
      <feGaussianBlur stdDeviation="5" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <g clip-path="url(#ftClip)">
    <rect width="{w}" height="{h}" fill="url(#ftBg)"/>
    <g opacity="0.72">{''.join(lines)}</g>

    <!-- Sweeping horizontal laser -->
    <rect x="-260" y="72" width="260" height="4" rx="2" fill="url(#laserGrad)" filter="url(#ftGlow)">
      <animateTransform attributeName="transform" type="translate" values="0,0;1520,0" dur="3.4s" repeatCount="indefinite"/>
    </rect>
    <line x1="0" y1="74" x2="{w}" y2="74" stroke="#00f5ff" stroke-width="0.7" opacity="0.28"/>

    <!-- Minimalist end-of-transmission stamp -->
    <circle cx="{vp_x}" cy="74" r="34" fill="none" stroke="#00f5ff" stroke-width="1.2" opacity="0.5">
      <animate attributeName="r" values="26;74" dur="3.0s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.65;0" dur="3.0s" repeatCount="indefinite"/>
    </circle>
    <rect x="370" y="50" width="460" height="48" rx="24" fill="#050614" fill-opacity="0.88" stroke="url(#ftTextGrad)" stroke-width="1.6"/>
    <text x="{vp_x}" y="80" text-anchor="middle" fill="url(#ftTextGrad)" filter="url(#ftGlow)"
          font-family="ui-monospace,'SFMono-Regular',Consolas,monospace" font-size="18" font-weight="900" letter-spacing="5">
      TRANSMISSION // 404
      <animate attributeName="opacity" values="0.72;1;0.72" dur="2.8s" repeatCount="indefinite"/>
    </text>
  </g>
  <rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="18" fill="none" stroke="#ff2e63" stroke-opacity="0.48" stroke-width="1.6"/>
  {_hud_corners(w, h, 14, 18, "#00f5ff")}
</svg>
"""


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    raw = fetch_github_data()
    stats = compute_stats(raw)

    files = {
        "hero.svg": build_hero_svg(stats),
        "pulse-divider.svg": build_pulse_divider_svg(),
        "contrib-3d.svg": build_contrib_3d_svg(stats),
        "spectrum.svg": build_spectrum_svg(),
        "galaxy.svg": build_galaxy_svg(stats),
        "footer.svg": build_footer_svg(),
    }
    for name, content in files.items():
        out = ASSETS_DIR / name
        out.write_text(content, encoding="utf-8")
        print(f"wrote {out.relative_to(ROOT)} ({len(content.encode('utf-8'))} bytes)")

    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    print(f"stats: total={stats['total']} peak={stats['max_day']} streak={stats['longest_streak']}d repos={stats['public_repos']} stars={stats['stars']} at {ts}")


if __name__ == "__main__":
    main()
