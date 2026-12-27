#!/usr/bin/env python3
"""
Honkai: Star Rail (崩坏：星穹铁道) inspired kinetic SVG generator for meat-daemon-404.
Zero external dependencies (Python 3 stdlib only).
Zero resume/bio text — pure Astral Express spectacle, gacha warp & Simulated Universe FX.

Scenes:
  1. hsr-express.svg  — Astral Express gliding along the golden Star Rail + astrolabe + starlight
  2. hsr-warp.svg     — Live 5-Star Warp Jump sequence (Blue -> Violet -> Gold!) with rotating SSR drops
  3. hsr-simu.svg     — Simulated Universe 52-week real contribution constellation & faceted star crystals
  4. hsr-ult.svg      — Turn-Order Timeline + diagonal Acheron-style cosmic slash shattering BUG // 404
  5. hsr-ticket.svg   — Holographic golden Astral Express Boarding Pass (愿此行，终抵群星)
"""

from __future__ import annotations

import json
import math
import os
import random
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ASSETS_DIR = ROOT / "assets"
LOGIN = os.environ.get("GITHUB_LOGIN", "meat-daemon-404")

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    login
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

FONT_SERIF = "'Georgia', 'Times New Roman', 'Palatino Linotype', 'Songti SC', serif"
FONT_MONO = "ui-monospace, 'SFMono-Regular', 'Cascadia Code', Consolas, monospace"
FONT_SANS = "'Segoe UI', system-ui, -apple-system, 'PingFang SC', 'Microsoft YaHei', sans-serif"

# Signature HSR Palette
OBSIDIAN = "#060916"
NAVY = "#0c132d"
GOLD = "#f5d78e"
GOLD_DEEP = "#b88a2e"
GOLD_BRIGHT = "#fff3c4"
STAR_WHITE = "#eef4ff"
SAPPHIRE = "#5ec8ff"
VIOLET = "#a78bfa"
CRIMSON = "#ff4d6d"


def fetch_github_data() -> dict:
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
                "User-Agent": f"{LOGIN}-hsr-bot",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        if "errors" in data:
            raise RuntimeError(f"GraphQL errors: {data['errors']}")
        return data

    raw = subprocess.check_output(["gh", "api", "graphql", "--input", "-"], input=payload)
    return json.loads(raw.decode("utf-8"))


def compute_stats(raw: dict) -> dict:
    user = raw["data"]["user"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    counts = [d["contributionCount"] for d in days]
    max_day = max(counts) if counts else 1
    active_days = sum(1 for c in counts if c > 0)

    repos = user["repositories"]
    stars = sum(n["stargazerCount"] for n in repos["nodes"])
    langs: dict[str, int] = {}
    for n in repos["nodes"]:
        for e in n["languages"]["edges"]:
            nm = e["node"]["name"]
            langs[nm] = langs.get(nm, 0) + e["size"]
    top_langs = sorted(langs.items(), key=lambda kv: -kv[1])[:8]

    return {
        "login": user["login"],
        "total": cal["totalContributions"],
        "weeks": weeks,
        "max_day": max(1, max_day),
        "active_days": active_days,
        "public_repos": repos["totalCount"],
        "stars": stars,
        "top_langs": top_langs,
    }


def _star4(cx: float, cy: float, r: float, fill: str, opacity: float = 1.0, inner_ratio: float = 0.24) -> str:
    """Signature Honkai: Star Rail 4-pointed diamond starburst."""
    ir = r * inner_ratio
    d = (
        f"M{cx:.1f},{cy - r:.1f} "
        f"Q{cx + ir * 0.4:.1f},{cy - ir * 0.4:.1f} {cx + r:.1f},{cy:.1f} "
        f"Q{cx + ir * 0.4:.1f},{cy + ir * 0.4:.1f} {cx:.1f},{cy + r:.1f} "
        f"Q{cx - ir * 0.4:.1f},{cy + ir * 0.4:.1f} {cx - r:.1f},{cy:.1f} "
        f"Q{cx - ir * 0.4:.1f},{cy - ir * 0.4:.1f} {cx:.1f},{cy - r:.1f} Z"
    )
    return f'<path d="{d}" fill="{fill}" opacity="{opacity:.2f}"/>'


def _hsr_frame(w: int, h: int, pad: int = 12, notch: int = 18) -> str:
    """Luxury HSR notched gold hairline double-border with corner 4-point stars."""
    o = (
        f"M{pad + notch},{pad} L{w - pad - notch},{pad} L{w - pad},{pad + notch} "
        f"L{w - pad},{h - pad - notch} L{w - pad - notch},{h - pad} L{pad + notch},{h - pad} "
        f"L{pad},{h - pad - notch} L{pad},{pad + notch} Z"
    )
    p2 = pad + 5
    n2 = notch - 3
    inn = (
        f"M{p2 + n2},{p2} L{w - p2 - n2},{p2} L{w - p2},{p2 + n2} "
        f"L{w - p2},{h - p2 - n2} L{w - p2 - n2},{h - p2} L{p2 + n2},{h - p2} "
        f"L{p2},{h - p2 - n2} L{p2},{p2 + n2} Z"
    )
    return (
        f'<path d="{o}" fill="none" stroke="{GOLD}" stroke-width="1.35" opacity="0.82"/>'
        f'<path d="{inn}" fill="none" stroke="{GOLD}" stroke-width="0.6" opacity="0.34"/>'
        f'{_star4(pad + 6, pad + 6, 7.5, GOLD_BRIGHT, 0.95)}'
        f'{_star4(w - pad - 6, pad + 6, 7.5, GOLD_BRIGHT, 0.95)}'
        f'{_star4(pad + 6, h - pad - 6, 7.5, GOLD_BRIGHT, 0.95)}'
        f'{_star4(w - pad - 6, h - pad - 6, 7.5, GOLD_BRIGHT, 0.95)}'
    )


def _twinkle_field(rng: random.Random, w: int, h: int, n_dots: int = 90, n_stars4: int = 12) -> str:
    out = []
    for _ in range(n_dots):
        x = rng.uniform(18, w - 18)
        y = rng.uniform(16, h - 16)
        r = rng.uniform(0.55, 1.8)
        col = rng.choice([STAR_WHITE, GOLD_BRIGHT, "#b8dcff", VIOLET])
        lo = rng.uniform(0.12, 0.35)
        hi = rng.uniform(0.7, 1.0)
        dur = rng.uniform(2.4, 5.8)
        beg = rng.uniform(0, 5.0)
        out.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{col}" opacity="{lo:.2f}">'
            f'<animate attributeName="opacity" values="{lo:.2f};{hi:.2f};{lo:.2f}" dur="{dur:.2f}s" begin="-{beg:.2f}s" repeatCount="indefinite"/>'
            "</circle>"
        )
    for _ in range(n_stars4):
        x = rng.uniform(36, w - 36)
        y = rng.uniform(30, h - 30)
        r = rng.uniform(4.5, 11.5)
        col = rng.choice([GOLD_BRIGHT, STAR_WHITE, SAPPHIRE])
        dur = rng.uniform(3.0, 6.0)
        beg = rng.uniform(0, 4.5)
        out.append(
            f'<g opacity="0.25">'
            f'{_star4(x, y, r, col, 1.0, 0.16)}'
            f'<animate attributeName="opacity" values="0.18;0.95;0.18" dur="{dur:.2f}s" begin="-{beg:.2f}s" repeatCount="indefinite"/>'
            "</g>"
        )
    return "".join(out)


# ---------------------------------------------------------------------------
# SCENE 1: Astral Express Breaking Through the Golden Star Rail
# ---------------------------------------------------------------------------
def build_hsr_express_svg(stats: dict) -> str:
    w, h = 1200, 460
    cx, cy = w / 2, h / 2
    rng = random.Random(202604)
    title = stats["login"].upper()

    # Astrolabe tick marks
    ticks = []
    for deg in range(0, 360, 5):
        rad = math.radians(deg)
        r1 = 156 if deg % 30 == 0 else (162 if deg % 10 == 0 else 166)
        r2 = 172
        x1, y1 = cx + math.cos(rad) * r1, cy + math.sin(rad) * r1
        x2, y2 = cx + math.cos(rad) * r2, cy + math.sin(rad) * r2
        sw = "1.4" if deg % 30 == 0 else "0.7"
        op = "0.85" if deg % 30 == 0 else "0.35"
        ticks.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{GOLD}" stroke-width="{sw}" opacity="{op}"/>')

    # Star Rail golden orbital track path sweeping majestically across the entire banner
    rail_d = "M-160,368 C220,335 430,270 610,192 C790,114 980,82 1380,62"
    rail_parallel_d = "M-160,378 C224,344 434,279 614,201 C794,123 984,91 1380,71"

    # Express train cars gliding smoothly along the Star Rail curve!
    cars = []
    # Locomotive (i=0) + 4 passenger carriages
    for i in range(5):
        lag = 3.8 + i * 0.42
        cw = 62 if i == 0 else 52
        ch = 16 if i == 0 else 14
        if i == 0:
            body = (
                f'<polygon points="{-cw / 2:.1f},{-ch / 2:.1f} {cw / 2 - 12:.1f},{-ch / 2:.1f} {cw / 2 + 8:.1f},2 {cw / 2 - 4:.1f},{ch / 2:.1f} {-cw / 2:.1f},{ch / 2:.1f}" fill="#17203d" stroke="{GOLD}" stroke-width="1.6"/>'
                f'<rect x="{-cw / 2 + 6:.1f}" y="-2" width="32" height="3.2" fill="{GOLD_BRIGHT}" opacity="0.9"/>'
                # Golden headlight beam cone piercing ahead!
                f'<polygon points="{cw / 2 + 6:.1f},0 {cw / 2 + 128:.1f},-24 {cw / 2 + 128:.1f},24" fill="url(#headBeam)" opacity="0.72"/>'
                f'<circle cx="{cw / 2 + 6:.1f}" cy="1" r="4" fill="#ffffff" filter="url(#goldGlow)"/>'
            )
        else:
            body = (
                f'<rect x="{-cw / 2:.1f}" y="{-ch / 2:.1f}" width="{cw}" height="{ch}" rx="3" fill="#e8edf8" stroke="{GOLD}" stroke-width="1.3"/>'
                f'<rect x="{-cw / 2 + 2:.1f}" y="-1.5" width="{cw - 4}" height="3" fill="{GOLD_DEEP}"/>'
                f'<line x1="{-cw / 2 + 7:.1f}" y1="-4" x2="{cw / 2 - 7:.1f}" y2="-4" stroke="{NAVY}" stroke-width="2" stroke-dasharray="6 4"/>'
                f'<line x1="{-cw / 2 + 7:.1f}" y1="4" x2="{cw / 2 - 7:.1f}" y2="4" stroke="{SAPPHIRE}" stroke-width="1.8" stroke-dasharray="6 4" opacity="0.85"/>'
            )
        cars.append(
            f'<g>'
            f'<animateMotion dur="9.6s" begin="-{lag:.2f}s" rotate="auto" repeatCount="indefinite">'
            f'<mpath href="#starRailPath"/>'
            f"</animateMotion>"
            f'{body}'
            f"</g>"
        )

    # Golden rail trail sparkles gliding behind the express
    sparks = []
    for k in range(12):
        lag = 5.9 + k * 0.24
        r = 1.6 + (k % 3) * 0.9
        col = GOLD_BRIGHT if k % 2 == 0 else SAPPHIRE
        sparks.append(
            f'<circle r="{r:.1f}" fill="{col}" opacity="0.85" filter="url(#softStar)">'
            f'<animateMotion dur="9.6s" begin="-{lag:.2f}s" repeatCount="indefinite"><mpath href="#starRailPath"/></animateMotion>'
            f'<animate attributeName="opacity" values="0.95;0.15;0.95" dur="1.4s" begin="-{k * 0.2:.2f}s" repeatCount="indefinite"/>'
            "</circle>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Astral Express Star Rail">
  <defs>
    <clipPath id="exClip"><rect width="{w}" height="{h}" rx="18"/></clipPath>
    <linearGradient id="exBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#050814"/>
      <stop offset="48%" stop-color="#0d1533"/>
      <stop offset="100%" stop-color="#191130"/>
    </linearGradient>
    <radialGradient id="nebulaGold" cx="50%" cy="48%" r="44%">
      <stop offset="0%" stop-color="{GOLD}" stop-opacity="0.24"/>
      <stop offset="50%" stop-color="#4338ca" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="nebulaBlue" cx="18%" cy="76%" r="46%">
      <stop offset="0%" stop-color="{SAPPHIRE}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{SAPPHIRE}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="goldTitle" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{GOLD_DEEP}"/>
      <stop offset="28%" stop-color="{GOLD_BRIGHT}"/>
      <stop offset="50%" stop-color="#ffffff"/>
      <stop offset="72%" stop-color="{GOLD}"/>
      <stop offset="100%" stop-color="{GOLD_DEEP}"/>
    </linearGradient>
    <linearGradient id="railGlow" x1="0%" y1="100%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{SAPPHIRE}" stop-opacity="0.2"/>
      <stop offset="38%" stop-color="{GOLD}" stop-opacity="0.95"/>
      <stop offset="68%" stop-color="{GOLD_BRIGHT}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{SAPPHIRE}" stop-opacity="0.35"/>
    </linearGradient>
    <linearGradient id="headBeam" x1="0%" y1="50%" x2="100%" y2="50%">
      <stop offset="0%" stop-color="{GOLD_BRIGHT}" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="{GOLD_BRIGHT}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="foilSweep" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="{GOLD_BRIGHT}" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <filter id="goldGlow" x="-40%" y="-60%" width="180%" height="220%">
      <feGaussianBlur stdDeviation="5.5" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="softStar" x="-80%" y="-80%" width="260%" height="260%">
      <feGaussianBlur stdDeviation="2.5" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <clipPath id="titleClipEx">
      <rect x="120" y="160" width="960" height="120"/>
    </clipPath>
  </defs>

  <g clip-path="url(#exClip)">
    <rect width="{w}" height="{h}" fill="url(#exBg)"/>
    <rect width="{w}" height="{h}" fill="url(#nebulaGold)">
      <animate attributeName="opacity" values="0.72;1;0.72" dur="6s" repeatCount="indefinite"/>
    </rect>
    <rect width="{w}" height="{h}" fill="url(#nebulaBlue)"/>

    <!-- Celestial twinkling starfield -->
    {_twinkle_field(rng, w, h, 96, 14)}

    <!-- Giant slowly rotating golden astrolabe / armillary sphere -->
    <g opacity="0.62">
      <circle cx="{cx}" cy="{cy}" r="172" fill="none" stroke="{GOLD}" stroke-width="0.9" opacity="0.45"/>
      <g>
        <animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="64s" repeatCount="indefinite"/>
        {''.join(ticks)}
      </g>
      <ellipse cx="{cx}" cy="{cy}" rx="280" ry="74" fill="none" stroke="{GOLD}" stroke-width="1" stroke-dasharray="14 8" opacity="0.48" transform="rotate(-14 {cx} {cy})"/>
      <ellipse cx="{cx}" cy="{cy}" rx="240" ry="94" fill="none" stroke="{SAPPHIRE}" stroke-width="0.9" stroke-dasharray="4 10" opacity="0.42" transform="rotate(18 {cx} {cy})"/>
      <circle cx="{cx}" cy="{cy}" r="134" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="0.8" stroke-dasharray="38 14 4 14" opacity="0.5">
        <animateTransform attributeName="transform" type="rotate" from="360 {cx} {cy}" to="0 {cx} {cy}" dur="42s" repeatCount="indefinite"/>
      </circle>
    </g>

    <!-- Diagonal Golden Star Rail sweeping across the galaxy -->
    <path id="starRailPath" d="{rail_d}" fill="none" stroke="url(#railGlow)" stroke-width="3.2" filter="url(#goldGlow)"/>
    <path d="{rail_parallel_d}" fill="none" stroke="{SAPPHIRE}" stroke-width="1.2" opacity="0.55" stroke-dasharray="18 10"/>

    <!-- Astral Express Train & starlight trail gliding continuously! -->
    <g>{''.join(sparks)}</g>
    <g>{''.join(cars)}</g>

    <!-- Top luxury HSR eyebrow -->
    <line x1="270" y1="74" x2="462" y2="74" stroke="{GOLD}" stroke-width="0.9" opacity="0.65"/>
    <text x="{cx}" y="78" text-anchor="middle" fill="{GOLD_BRIGHT}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="4.2">ASTRAL EXPRESS</text>
    <line x1="738" y1="74" x2="930" y2="74" stroke="{GOLD}" stroke-width="0.9" opacity="0.65"/>

    <!-- Signature center 4-point star emblem above title -->
    <g filter="url(#goldGlow)">
      {_star4(cx, 128, 22, GOLD_BRIGHT, 0.96, 0.22)}
      {_star4(cx, 128, 12, "#ffffff", 1.0, 0.26)}
    </g>

    <!-- Main Champagne-Gold Title with Foil Sheen -->
    <rect x="132" y="182" width="936" height="92" rx="4" fill="#060918" fill-opacity="0.66"/>
    <line x1="170" y1="182" x2="1030" y2="182" stroke="{GOLD}" stroke-width="1" opacity="0.6"/>
    <line x1="170" y1="274" x2="1030" y2="274" stroke="{GOLD}" stroke-width="1" opacity="0.6"/>
    <g clip-path="url(#titleClipEx)">
      <text x="{cx}" y="248" text-anchor="middle" fill="url(#goldTitle)" filter="url(#goldGlow)"
            font-family="{FONT_SERIF}" font-size="68" font-weight="700" letter-spacing="6">
        {title}
      </text>
      <rect x="-260" y="176" width="160" height="110" fill="url(#foilSweep)" transform="skewX(-24)">
        <animate attributeName="x" values="-260;1420;1420" keyTimes="0;0.42;1" dur="5.2s" repeatCount="indefinite"/>
      </rect>
    </g>

    <!-- Minimal poetic Star Rail subtitle (ZERO resume) -->
    <text x="{cx}" y="316" text-anchor="middle" fill="{STAR_WHITE}" font-family="{FONT_SANS}" font-size="14" font-weight="500" letter-spacing="5" opacity="0.88">
      愿此行，终抵群星  ·  PATH OF THE 404
    </text>
    <text x="{cx}" y="346" text-anchor="middle" fill="{GOLD}" font-family="{FONT_MONO}" font-size="11" letter-spacing="3" opacity="0.72">
      NEXT STOP // UNKNOWN GALAXY  ·  SIGNAL // {stats['public_repos']} NODES
    </text>

    <!-- Bottom subtle HSR diamond pips -->
    <g transform="translate({cx}, 414)">
      <line x1="-150" y1="0" x2="-18" y2="0" stroke="{GOLD}" stroke-width="0.8" opacity="0.5"/>
      {_star4(0, 0, 8, GOLD_BRIGHT, 0.9, 0.25)}
      <line x1="18" y1="0" x2="150" y2="0" stroke="{GOLD}" stroke-width="0.8" opacity="0.5"/>
    </g>

    {_hsr_frame(w, h, 14, 22)}
  </g>
</svg>
"""


# ---------------------------------------------------------------------------
# SCENE 2: Live 5-Star Gacha Warp Jump (星穹跃迁 · 十连出金!)
# ---------------------------------------------------------------------------
def build_hsr_warp_svg() -> str:
    w, h = 1200, 380
    rng = random.Random(202605)

    # Radiant spinning sunburst rays on the right 5-star reveal stage
    rays = []
    rx, ry = 875, 190
    for i in range(18):
        ang = i * 20
        rad1 = math.radians(ang - 4)
        rad2 = math.radians(ang + 4)
        r_len = 220 if i % 2 == 0 else 150
        p1 = (rx + math.cos(rad1) * r_len, ry + math.sin(rad1) * r_len)
        p2 = (rx + math.cos(rad2) * r_len, ry + math.sin(rad2) * r_len)
        rays.append(f'<polygon points="{rx},{ry} {p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}" fill="{GOLD}" opacity="{0.14 if i % 2 == 0 else 0.08}"/>')

    # Five shining golden stars row
    five_stars = "".join(_star4(795 + i * 40, 272, 13, GOLD_BRIGHT, 1.0, 0.30) for i in range(5))

    # 3 rotating hilarious 5-star SSR drops cycling seamlessly every 9 seconds!
    drops = [
        ("BUG-FREE CODE", "LIMITED · PROBABILITY 0.0001%", "ERUDITION · E6S5", 0),
        ("8 HOURS OF SLEEP", "MYTHICAL · 404 NOT FOUND", "HARMONY · LOST 50/50", 1),
        ("DEPLOY ON FRIDAY", "DESTRUCTION · ZERO BACKUP", "PATH OF YOLO · MAX", 2),
    ]
    drop_svg = []
    for name, sub1, sub2, idx in drops:
        # Each card visible for 1/3 of the 10.5s cycle
        s = idx / 3.0
        m1 = s + 0.05
        m2 = s + 0.28
        e = s + 0.33
        kt = f"0;{s:.3f};{m1:.3f};{m2:.3f};{e:.3f};1" if idx > 0 else f"0;{m1:.3f};{m2:.3f};{e:.3f};1"
        vals = "0;0;1;1;0;0" if idx > 0 else "1;1;0;0;0"
        drop_svg.append(
            f'<g opacity="0">'
            f'<animate attributeName="opacity" values="{vals}" keyTimes="{kt}" dur="10.5s" repeatCount="indefinite"/>'
            f'<text x="{rx}" y="138" text-anchor="middle" fill="{GOLD_BRIGHT}" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="3">WARP RESULT // SSR</text>'
            f'<text x="{rx}" y="198" text-anchor="middle" fill="url(#ssrGold)" font-family="{FONT_SERIF}" font-size="38" font-weight="700" letter-spacing="2" filter="url(#wGoldGlow)">{name}</text>'
            f'<line x1="720" y1="218" x2="1030" y2="218" stroke="{GOLD}" stroke-width="1" opacity="0.72"/>'
            f'<text x="{rx}" y="242" text-anchor="middle" fill="{STAR_WHITE}" font-family="{FONT_MONO}" font-size="12" letter-spacing="2">{sub1}</text>'
            f'<text x="{rx}" y="308" text-anchor="middle" fill="{SAPPHIRE}" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="2.4">{sub2}</text>'
            f"</g>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Star Rail 5-Star Warp Jump">
  <defs>
    <clipPath id="wpClip"><rect width="{w}" height="{h}" rx="18"/></clipPath>
    <linearGradient id="wpBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#050816"/>
      <stop offset="52%" stop-color="#111033"/>
      <stop offset="100%" stop-color="#241918"/>
    </linearGradient>
    <radialGradient id="goldBurst" cx="73%" cy="50%" r="36%">
      <stop offset="0%" stop-color="{GOLD_BRIGHT}" stop-opacity="0.45"/>
      <stop offset="45%" stop-color="{GOLD}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="passGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fff6d1"/>
      <stop offset="35%" stop-color="{GOLD}"/>
      <stop offset="70%" stop-color="#b47b21"/>
      <stop offset="100%" stop-color="{GOLD_BRIGHT}"/>
    </linearGradient>
    <linearGradient id="ssrGold" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="45%" stop-color="{GOLD_BRIGHT}"/>
      <stop offset="100%" stop-color="#d49b35"/>
    </linearGradient>
    <linearGradient id="cometTail" x1="0%" y1="50%" x2="100%" y2="50%">
      <stop offset="0%" stop-color="#000000" stop-opacity="0"/>
      <stop offset="55%" stop-color="{GOLD}" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="1"/>
    </linearGradient>
    <filter id="wGoldGlow" x="-40%" y="-60%" width="180%" height="220%">
      <feGaussianBlur stdDeviation="6" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>

  <g clip-path="url(#wpClip)">
    <rect width="{w}" height="{h}" fill="url(#wpBg)"/>
    <rect width="{w}" height="{h}" fill="url(#goldBurst)">
      <animate attributeName="opacity" values="0.65;1;0.65" dur="3.5s" repeatCount="indefinite"/>
    </rect>
    {_twinkle_field(rng, w, h, 80, 10)}

    <!-- Header bar -->
    <text x="48" y="46" fill="{GOLD_BRIGHT}" font-family="{FONT_SANS}" font-size="15" font-weight="700" letter-spacing="3">星穹跃迁  //  EVENT WARP</text>
    <text x="{w - 48}" y="46" text-anchor="end" fill="{GOLD}" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="2">PITY 89/90  ·  RATE UP: GUARANTEED</text>

    <!-- LEFT: Rotating Iconic Star Rail Special Pass (星轨专票) -->
    <g transform="translate(178, 194) rotate(-9)">
      <g>
        <animateTransform attributeName="transform" type="translate" values="0,-8;0,8;0,-8" dur="3.8s" repeatCount="indefinite"/>
        <rect x="-102" y="-56" width="204" height="112" rx="10" fill="url(#passGrad)" stroke="#fff8dc" stroke-width="1.8" filter="url(#wGoldGlow)"/>
        <rect x="-92" y="-46" width="184" height="92" rx="6" fill="#0d1430" stroke="{GOLD_BRIGHT}" stroke-width="1"/>
        {_star4(-42, 0, 28, GOLD_BRIGHT, 0.95, 0.22)}
        {_star4(-42, 0, 14, "#ffffff", 1.0, 0.28)}
        <text x="34" y="-12" text-anchor="middle" fill="{GOLD_BRIGHT}" font-family="{FONT_SERIF}" font-size="16" font-weight="700" letter-spacing="2">SPECIAL</text>
        <text x="34" y="10" text-anchor="middle" fill="{STAR_WHITE}" font-family="{FONT_SERIF}" font-size="18" font-weight="700" letter-spacing="3">PASS</text>
        <line x1="-2" y1="22" x2="72" y2="22" stroke="{GOLD}" stroke-width="0.9" opacity="0.7"/>
        <text x="34" y="36" text-anchor="middle" fill="{SAPPHIRE}" font-family="{FONT_MONO}" font-size="9" font-weight="700" letter-spacing="1.6">NO. 000404</text>
      </g>
    </g>

    <!-- CENTER: The Iconic Color-Shifting Gacha Comet Streak (Blue -> Violet -> GOLD!) -->
    <g>
      <path d="M292,222 Q455,168 628,188" fill="none" stroke="{GOLD}" stroke-width="1.1" stroke-dasharray="6 8" opacity="0.35"/>
      <g>
        <animateTransform attributeName="transform" type="translate" values="348,208;635,186;635,186" keyTimes="0;0.34;1" dur="3.5s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.04;0.34;0.42;1" dur="3.5s" repeatCount="indefinite"/>
        <rect x="-64" y="-4" width="64" height="8" rx="4" fill="url(#cometTail)">
          <animate attributeName="fill" values="{SAPPHIRE};{VIOLET};{GOLD_BRIGHT};{GOLD_BRIGHT}" keyTimes="0;0.35;0.65;1" dur="3.5s" repeatCount="indefinite"/>
        </rect>
        <g filter="url(#wGoldGlow)">
          <circle r="14" fill="{GOLD_BRIGHT}">
            <animate attributeName="fill" values="{SAPPHIRE};{VIOLET};{GOLD_BRIGHT};{GOLD_BRIGHT}" keyTimes="0;0.35;0.65;1" dur="3.5s" repeatCount="indefinite"/>
          </circle>
          {_star4(0, 0, 24, "#ffffff", 0.95, 0.22)}
        </g>
      </g>
      <!-- Impact flash ring turning GOLD at x=635, y=186 -->
      <circle cx="635" cy="186" r="10" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="3" opacity="0">
        <animate attributeName="r" values="8;14;115;115" keyTimes="0;0.33;0.54;1" dur="3.5s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0;0;0.95;0;0" keyTimes="0;0.32;0.36;0.58;1" dur="3.5s" repeatCount="indefinite"/>
      </circle>
    </g>

    <!-- RIGHT: Radiant 5-Star SSR Splash Reveal Stage -->
    <g>
      <g>
        <animateTransform attributeName="transform" type="rotate" from="0 {rx} {ry}" to="360 {rx} {ry}" dur="32s" repeatCount="indefinite"/>
        {''.join(rays)}
      </g>
      <!-- Decorative golden reveal diamonds -->
      <rect x="650" y="76" width="450" height="248" rx="14" fill="#070a1b" fill-opacity="0.68" stroke="{GOLD}" stroke-width="1.4" stroke-opacity="0.72"/>
      <rect x="658" y="84" width="434" height="232" rx="10" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="0.6" stroke-opacity="0.38"/>

      <!-- 5 glowing golden stars -->
      <g filter="url(#wGoldGlow)">{five_stars}</g>

      <!-- Rotating hilarious SSR drop titles -->
      {''.join(drop_svg)}
    </g>

    <text x="{w // 2}" y="{h - 24}" text-anchor="middle" fill="{GOLD}" font-family="{FONT_MONO}" font-size="11" letter-spacing="3" opacity="0.78">
      BLUE -&gt; VIOLET -&gt; GOLDEN LIGHT  ·  THIS TIME IT'S DEFINITELY NOT YANQING
    </text>

    {_hsr_frame(w, h, 14, 20)}
  </g>
</svg>
"""


# ---------------------------------------------------------------------------
# SCENE 3: Simulated Universe — Real 52-Week Contributions as Star Constellation
# ---------------------------------------------------------------------------
def build_hsr_simu_svg(stats: dict) -> str:
    w, h = 1200, 440
    weeks = stats["weeks"][-52:]
    n_w = len(weeks)
    max_day = stats["max_day"]
    step_x = 18.8
    step_y = 26.5
    gx0 = (w - (n_w - 1) * step_x) / 2
    gy0 = 138.0

    # Collect star positions and pick top 12 peaks for golden constellation links!
    stars = []
    active_nodes = []
    for wi, wk in enumerate(weeks):
        for di, day in enumerate(wk["contributionDays"]):
            cnt = day["contributionCount"]
            sx = gx0 + wi * step_x
            # Subtle celestial vertical wave drift so it feels like a star-chart, NOT a flat table!
            sy = gy0 + di * step_y + math.sin(wi * 0.28 + di * 0.35) * 8.0
            if cnt > 0:
                ratio = math.log1p(cnt) / math.log1p(max_day)
                active_nodes.append((sx, sy, cnt, ratio, wi, di))
            else:
                stars.append(
                    f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="1.4" fill="#64748b" opacity="0.28"/>'
                )

    # Golden constellation connecting top 12 brightest commit stars left-to-right!
    top_stars = sorted(active_nodes, key=lambda x: -x[2])[:12]
    top_stars.sort(key=lambda x: x[0])
    const_lines = []
    for i in range(len(top_stars) - 1):
        a, b = top_stars[i], top_stars[i + 1]
        const_lines.append(
            f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{GOLD}" stroke-width="1.2" opacity="0.58" stroke-dasharray="5 5"/>'
        )
    # Add 2 delicate secondary branches for organic constellation beauty
    for idx_a, idx_b in [(1, 4), (5, 8)]:
        if idx_b < len(top_stars):
            a, b = top_stars[idx_a], top_stars[idx_b]
            const_lines.append(
                f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{SAPPHIRE}" stroke-width="0.8" opacity="0.34"/>'
            )

    peak_set = {(x[4], x[5]) for x in top_stars[:4]}
    crystals = []
    for sx, sy, cnt, ratio, wi, di in active_nodes:
        if ratio < 0.30:
            col, r = SAPPHIRE, 4.4
        elif ratio < 0.58:
            col, r = VIOLET, 5.8
        elif ratio < 0.82:
            col, r = GOLD, 7.2
        else:
            col, r = GOLD_BRIGHT, 9.6
        beg = (wi * 0.11 + di * 0.19) % 4.0
        if (wi, di) in peak_set:
            # Supernova 5-star peak flare!
            crystals.append(
                f'<g filter="url(#simuGlow)">'
                f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="14" fill="{GOLD}" opacity="0.22">'
                f'<animate attributeName="r" values="10;22;10" dur="3.0s" begin="-{beg:.2f}s" repeatCount="indefinite"/>'
                "</circle>"
                f'{_star4(sx, sy, 14.5, GOLD_BRIGHT, 1.0, 0.20)}'
                f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="3.2" fill="#ffffff"/>'
                f"</g>"
            )
        else:
            crystals.append(
                f'<g opacity="0.86">'
                f'<animate attributeName="opacity" values="0.62;1;0.62" dur="{2.6 + (wi % 4) * 0.5:.1f}s" begin="-{beg:.2f}s" repeatCount="indefinite"/>'
                f'{_star4(sx, sy, r, col, 1.0, 0.34)}'
                f"</g>"
            )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Simulated Universe Contribution Constellation">
  <defs>
    <clipPath id="suClip"><rect width="{w}" height="{h}" rx="18"/></clipPath>
    <linearGradient id="suBg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#060919"/>
      <stop offset="52%" stop-color="#111033"/>
      <stop offset="100%" stop-color="#070a1c"/>
    </linearGradient>
    <radialGradient id="suHalo" cx="68%" cy="54%" r="48%">
      <stop offset="0%" stop-color="{GOLD}" stop-opacity="0.18"/>
      <stop offset="48%" stop-color="{VIOLET}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>
    <filter id="simuGlow" x="-80%" y="-80%" width="260%" height="260%">
      <feGaussianBlur stdDeviation="4.5" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <pattern id="hexDots" width="36" height="36" patternUnits="userSpaceOnUse">
      <path d="M18,2 L34,18 L18,34 L2,18 Z" fill="none" stroke="{GOLD}" stroke-width="0.4" opacity="0.09"/>
    </pattern>
  </defs>

  <g clip-path="url(#suClip)">
    <rect width="{w}" height="{h}" fill="url(#suBg)"/>
    <rect width="{w}" height="{h}" fill="url(#hexDots)"/>
    <rect width="{w}" height="{h}" fill="url(#suHalo)"/>

    <!-- Faint background orbital ellipses -->
    <ellipse cx="600" cy="228" rx="520" ry="128" fill="none" stroke="{GOLD}" stroke-width="0.8" stroke-dasharray="8 10" opacity="0.28"/>
    <ellipse cx="600" cy="228" rx="410" ry="156" fill="none" stroke="{VIOLET}" stroke-width="0.7" opacity="0.22"/>

    <!-- Top Simulated Universe HUD -->
    <text x="52" y="48" fill="{GOLD_BRIGHT}" font-family="{FONT_SANS}" font-size="16" font-weight="700" letter-spacing="3">模拟宇宙  //  SIMULATED UNIVERSE</text>
    <text x="52" y="74" fill="{STAR_WHITE}" font-family="{FONT_MONO}" font-size="12" letter-spacing="2" opacity="0.78">52-WEEK REAL CONSTELLATION  ·  PATH: ERUDITION</text>

    <g transform="translate({w - 52}, 48)">
      <text x="0" y="0" text-anchor="end" fill="{GOLD}" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="2">BLESSINGS</text>
      <text x="0" y="34" text-anchor="end" fill="#ffffff" font-family="{FONT_SERIF}" font-size="32" font-weight="700" filter="url(#simuGlow)">{stats['total']:,}</text>
    </g>

    <!-- Quiet background stars -->
    <g>{''.join(stars)}</g>

    <!-- Golden constellation lines linking peak commit stars -->
    <g>{''.join(const_lines)}</g>

    <!-- Real contribution diamond crystals & peak supernovas -->
    <g>{''.join(crystals)}</g>

    <!-- Gentle vertical golden scanner sweep -->
    <rect x="-120" y="90" width="96" height="276" fill="{GOLD}" opacity="0.06">
      <animateTransform attributeName="transform" type="translate" values="0,0;1480,0" dur="8.2s" repeatCount="indefinite"/>
    </rect>

    <!-- Bottom Curio & Legend Badges (ZERO resume) -->
    <g transform="translate(52, {h - 56})">
      <rect width="266" height="28" rx="4" fill="#090d22" fill-opacity="0.82" stroke="{GOLD}" stroke-width="0.9" stroke-opacity="0.6"/>
      {_star4(18, 14, 6, GOLD_BRIGHT, 0.95, 0.25)}
      <text x="34" y="18" fill="{GOLD_BRIGHT}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="1.5">CURIO: PEAK_DAY = {stats['max_day']}</text>
    </g>
    <g transform="translate(334, {h - 56})">
      <rect width="268" height="28" rx="4" fill="#090d22" fill-opacity="0.82" stroke="{SAPPHIRE}" stroke-width="0.9" stroke-opacity="0.6"/>
      {_star4(18, 14, 6, SAPPHIRE, 0.95, 0.25)}
      <text x="34" y="18" fill="{STAR_WHITE}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="1.5">ACTIVE_NODES = {stats['active_days']}D</text>
    </g>
    <g transform="translate({w - 300}, {h - 50})">
      <text x="0" y="10" fill="{STAR_WHITE}" font-family="{FONT_MONO}" font-size="10" letter-spacing="1.8" opacity="0.7">MAGNITUDE</text>
      {_star4(92, 6, 4.5, SAPPHIRE, 0.95, 0.34)}
      {_star4(114, 6, 5.8, VIOLET, 0.95, 0.34)}
      {_star4(138, 6, 7.2, GOLD, 0.95, 0.34)}
      {_star4(166, 6, 9.2, GOLD_BRIGHT, 1.0, 0.22)}
    </g>

    {_hsr_frame(w, h, 14, 20)}
  </g>
</svg>
"""


# ---------------------------------------------------------------------------
# SCENE 4: Ultimate Slash & Turn-Order Action Bar (Acheron / Trailblazer vibe)
# ---------------------------------------------------------------------------
def build_hsr_ult_svg() -> str:
    w, h = 1200, 360
    cx, cy = 620, 198
    rng = random.Random(202607)

    # Drifting crimson & gold starlight petals
    petals = []
    for i in range(28):
        px = rng.uniform(40, w - 40)
        py = rng.uniform(55, h - 55)
        col = rng.choice([CRIMSON, GOLD_BRIGHT, STAR_WHITE])
        dx = rng.uniform(-120, -40)
        dy = rng.uniform(35, 95)
        dur = rng.uniform(3.2, 6.2)
        beg = rng.uniform(0, 5.0)
        petals.append(
            f'<polygon points="{px:.1f},{py:.1f} {px + 8:.1f},{py - 3:.1f} {px + 12:.1f},{py + 3:.1f} {px + 3:.1f},{py + 5:.1f}" fill="{col}" opacity="0.72">'
            f'<animateTransform attributeName="transform" type="translate" values="0,0;{dx:.1f},{dy:.1f}" dur="{dur:.2f}s" begin="-{beg:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.88;0" dur="{dur:.2f}s" begin="-{beg:.2f}s" repeatCount="indefinite"/>'
            "</polygon>"
        )

    # HSR Turn-Order Timeline Bar (行动条) at top left
    turn_items = [
        ("MEAT-404", "0", GOLD_BRIGHT, 0.0),
        ("BUG_404", "14", CRIMSON, 0.14),
        ("NULL_PTR", "28", VIOLET, 0.28),
        ("DEADLINE", "55", SAPPHIRE, 0.44),
    ]
    turns_svg = []
    for idx, (lbl, av, col, frac) in enumerate(turn_items):
        tx = 68 + idx * 142
        turns_svg.append(
            f'<g transform="translate({tx}, 38)">'
            f'<rect x="0" y="0" width="128" height="32" rx="4" fill="#0b1024" fill-opacity="0.9" stroke="{col}" stroke-width="1.2"/>'
            f'<rect x="0" y="0" width="5" height="32" fill="{col}"/>'
            f'<text x="14" y="14" fill="{STAR_WHITE}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700">{lbl}</text>'
            f'<text x="14" y="26" fill="{col}" font-family="{FONT_MONO}" font-size="8.5" font-weight="700">AV: {av}</text>'
            f"</g>"
        )

    # Explosion shards flying out from the shattered BUG // 404 Stellaron Orb!
    shards = []
    for s in range(14):
        ang = (s / 14) * 2 * math.pi + 0.18
        dist = 75 + (s % 3) * 45
        sdx = math.cos(ang) * dist
        sdy = math.sin(ang) * dist
        col = CRIMSON if s % 2 == 0 else GOLD_BRIGHT
        shards.append(
            f'<polygon points="{cx},{cy} {cx + 12},{cy - 5} {cx + 6},{cy + 10}" fill="{col}" opacity="0">'
            f'<animateTransform attributeName="transform" type="translate" values="0,0;0,0;{sdx:.1f},{sdy:.1f};{sdx:.1f},{sdy:.1f}" keyTimes="0;0.42;0.66;1" dur="4.2s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;0.41;0.45;0.70;1" dur="4.2s" repeatCount="indefinite"/>'
            "</polygon>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Ultimate Slash on BUG 404">
  <defs>
    <clipPath id="ulClip"><rect width="{w}" height="{h}" rx="18"/></clipPath>
    <linearGradient id="ulBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#05060f"/>
      <stop offset="50%" stop-color="#170818"/>
      <stop offset="100%" stop-color="#070a1d"/>
    </linearGradient>
    <linearGradient id="slashGrad" x1="0%" y1="50%" x2="100%" y2="50%">
      <stop offset="0%" stop-color="{CRIMSON}" stop-opacity="0"/>
      <stop offset="28%" stop-color="{CRIMSON}" stop-opacity="0.95"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="1"/>
      <stop offset="72%" stop-color="{GOLD_BRIGHT}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{GOLD}" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="bugCore" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="35%" stop-color="{CRIMSON}"/>
      <stop offset="78%" stop-color="#4c0519"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>
    <filter id="ulGlow" x="-40%" y="-60%" width="180%" height="220%">
      <feGaussianBlur stdDeviation="6" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>

  <g clip-path="url(#ulClip)">
    <rect width="{w}" height="{h}" fill="url(#ulBg)"/>

    <!-- Dramatic monochrome flash right at slash impact! -->
    <rect width="{w}" height="{h}" fill="{CRIMSON}" opacity="0">
      <animate attributeName="opacity" values="0;0;0.34;0;0" keyTimes="0;0.41;0.44;0.54;1" dur="4.2s" repeatCount="indefinite"/>
    </rect>

    <!-- Drifting starlight & crimson petals -->
    <g>{''.join(petals)}</g>

    <!-- Top Turn-Order Timeline Bar -->
    {''.join(turns_svg)}
    <text x="{w - 52}" y="58" text-anchor="end" fill="{GOLD_BRIGHT}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="2.4">ULTIMATE READY  ·  100%</text>

    <!-- Target Stellaron BUG // 404 Core Orb -->
    <g>
      <circle cx="{cx}" cy="{cy}" r="74" fill="url(#bugCore)" opacity="0.88">
        <animate attributeName="r" values="68;78;68;12;68" keyTimes="0;0.38;0.42;0.52;1" dur="4.2s" repeatCount="indefinite"/>
      </circle>
      <circle cx="{cx}" cy="{cy}" r="58" fill="none" stroke="{CRIMSON}" stroke-width="1.6" stroke-dasharray="12 8" opacity="0.8">
        <animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="-360 {cx} {cy}" dur="9s" repeatCount="indefinite"/>
      </circle>
      <text x="{cx}" y="{cy - 4}" text-anchor="middle" fill="#ffffff" font-family="{FONT_MONO}" font-size="13" font-weight="900" letter-spacing="2">BUG // 404</text>
      <text x="{cx}" y="{cy + 14}" text-anchor="middle" fill="{GOLD_BRIGHT}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="1.6">WEAKNESS: GIT</text>
    </g>

    <!-- Shattered debris flying outward -->
    <g>{''.join(shards)}</g>

    <!-- Full-Width Diagonal Acheron-Style Cosmic Slash! -->
    <g transform="rotate(-14 {cx} {cy})">
      <rect x="-120" y="{cy - 4}" width="1440" height="8" fill="url(#slashGrad)" filter="url(#ulGlow)" opacity="0.92">
        <animate attributeName="height" values="4;4;44;10;4;4" keyTimes="0;0.38;0.44;0.55;0.74;1" dur="4.2s" begin="-1.8s" repeatCount="indefinite"/>
        <animate attributeName="y" values="{cy - 2};{cy - 2};{cy - 22};{cy - 5};{cy - 2};{cy - 2}" keyTimes="0;0.38;0.44;0.55;0.74;1" dur="4.2s" begin="-1.8s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.35;0.45;1;0.9;0.35;0.35" keyTimes="0;0.38;0.43;0.54;0.72;1" dur="4.2s" begin="-1.8s" repeatCount="indefinite"/>
      </rect>
      <line x1="-120" y1="{cy}" x2="1320" y2="{cy}" stroke="#ffffff" stroke-width="2" opacity="0.6">
        <animate attributeName="opacity" values="0.2;0.3;1;0.25;0.2" keyTimes="0;0.41;0.44;0.58;1" dur="4.2s" begin="-1.8s" repeatCount="indefinite"/>
      </line>
    </g>

    <!-- Left Cinema Skill Title -->
    <g transform="translate(68, 286)">
      <text x="0" y="0" fill="{CRIMSON}" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="3">终结技  //  ULTIMATE</text>
      <text x="0" y="34" fill="{STAR_WHITE}" font-family="{FONT_SERIF}" font-size="30" font-weight="700" letter-spacing="2">一斩清空：FORCE PUSH</text>
    </g>

    <!-- Right Massive Golden CRIT Damage Popup -->
    <g transform="translate(970, 210)">
      <animateTransform attributeName="transform" type="translate" values="970,224;970,210;970,192;970,192" keyTimes="0;0.42;0.66;1" dur="4.2s" begin="-1.8s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.65;0.65;1;1;0.65" keyTimes="0;0.40;0.46;0.76;1" dur="4.2s" begin="-1.8s" repeatCount="indefinite"/>
      <text x="0" y="-10" text-anchor="middle" fill="{GOLD_BRIGHT}" font-family="{FONT_MONO}" font-size="11" font-weight="900" letter-spacing="2.8">WEAKNESS BREAK</text>
      <text x="0" y="36" text-anchor="middle" fill="{GOLD_BRIGHT}" font-family="{FONT_SERIF}" font-size="54" font-weight="700" filter="url(#ulGlow)">404,999</text>
      <text x="0" y="58" text-anchor="middle" fill="{CRIMSON}" font-family="{FONT_MONO}" font-size="11" font-weight="900" letter-spacing="2.6">CRIT  ·  ZERO REGRETS</text>
    </g>

    {_hsr_frame(w, h, 14, 20)}
  </g>
</svg>
"""


# ---------------------------------------------------------------------------
# SCENE 5: Luxury Holographic Golden Astral Express Boarding Pass
# ---------------------------------------------------------------------------
def build_hsr_ticket_svg(stats: dict) -> str:
    w, h = 1200, 232
    rng = random.Random(202609)

    # Decorative vector barcode on right stub
    bars = []
    bx = 1004
    for i in range(28):
        bw = rng.choice([2, 3, 5, 2, 4])
        if bx + bw > 1138:
            break
        bars.append(f'<rect x="{bx}" y="76" width="{bw}" height="82" fill="{GOLD_BRIGHT}" opacity="{rng.uniform(0.55, 0.95):.2f}"/>')
        bx += bw + rng.choice([2, 3, 4])

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Astral Express Boarding Pass">
  <defs>
    <clipPath id="tkClip"><rect width="{w}" height="{h}" rx="18"/></clipPath>
    <linearGradient id="tkBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#070a1b"/>
      <stop offset="48%" stop-color="#14132f"/>
      <stop offset="100%" stop-color="#221914"/>
    </linearGradient>
    <linearGradient id="tkFoil" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="42%" stop-color="{GOLD_BRIGHT}" stop-opacity="0.22"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.34"/>
      <stop offset="58%" stop-color="{SAPPHIRE}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <filter id="tkGlow" x="-40%" y="-60%" width="180%" height="220%">
      <feGaussianBlur stdDeviation="4" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>

  <g clip-path="url(#tkClip)">
    <rect width="{w}" height="{h}" fill="url(#tkBg)"/>
    {_twinkle_field(rng, w, h, 42, 6)}

    <!-- Golden boarding pass body -->
    <rect x="44" y="28" width="{w - 88}" height="{h - 56}" rx="14" fill="#090d22" fill-opacity="0.88" stroke="{GOLD}" stroke-width="1.8"/>
    <rect x="52" y="36" width="{w - 104}" height="{h - 72}" rx="10" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="0.6" opacity="0.42"/>

    <!-- Perforated divider before barcode stub -->
    <line x1="972" y1="36" x2="972" y2="{h - 36}" stroke="{GOLD}" stroke-width="1.2" stroke-dasharray="6 6" opacity="0.68"/>
    <circle cx="972" cy="28" r="10" fill="{OBSIDIAN}" stroke="{GOLD}" stroke-width="1.4"/>
    <circle cx="972" cy="{h - 28}" r="10" fill="{OBSIDIAN}" stroke="{GOLD}" stroke-width="1.4"/>

    <!-- Left Rotating Golden Express Seal -->
    <g transform="translate(152, {h // 2})">
      <circle r="48" fill="none" stroke="{GOLD}" stroke-width="1" stroke-dasharray="8 6" opacity="0.68">
        <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="22s" repeatCount="indefinite"/>
      </circle>
      <circle r="36" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="0.8" opacity="0.45"/>
      <g filter="url(#tkGlow)">
        {_star4(0, 0, 26, GOLD_BRIGHT, 0.96, 0.22)}
        {_star4(0, 0, 12, "#ffffff", 1.0, 0.26)}
      </g>
    </g>

    <!-- Main Route Info -->
    <text x="244" y="68" fill="{GOLD}" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="3">ASTRAL EXPRESS  ·  BOARDING PASS</text>
    <text x="244" y="128" fill="{STAR_WHITE}" font-family="{FONT_SERIF}" font-size="44" font-weight="700" letter-spacing="3">SLEEP</text>

    <!-- Glowing dotted route line with animated mini star traveling across! -->
    <line x1="418" y1="114" x2="672" y2="114" stroke="{GOLD}" stroke-width="1.4" stroke-dasharray="6 7" opacity="0.65"/>
    <g filter="url(#tkGlow)">
      <animateTransform attributeName="transform" type="translate" values="418,114;672,114;418,114" dur="5.2s" repeatCount="indefinite"/>
      {_star4(0, 0, 9.5, GOLD_BRIGHT, 1.0, 0.22)}
    </g>
    <text x="702" y="128" fill="{GOLD_BRIGHT}" font-family="{FONT_SERIF}" font-size="44" font-weight="700" letter-spacing="3">COSMOS</text>

    <line x1="244" y1="148" x2="928" y2="148" stroke="{GOLD}" stroke-width="0.7" opacity="0.4"/>
    <text x="244" y="174" fill="{SAPPHIRE}" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="2">PASSENGER: {stats['login'].upper()}</text>
    <text x="580" y="174" fill="{GOLD}" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="2">SEAT: 404-A</text>
    <text x="752" y="174" fill="{STAR_WHITE}" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="2">CAR: STELLAR</text>

    <!-- Right barcode stub -->
    <text x="1071" y="62" text-anchor="middle" fill="{GOLD}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="2">TICKET ID</text>
    <g>{''.join(bars)}</g>
    <text x="1071" y="178" text-anchor="middle" fill="{STAR_WHITE}" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="2.2">NO. 000404</text>

    <!-- Sweeping holographic foil glint across entire boarding pass -->
    <rect x="-260" y="0" width="220" height="{h}" fill="url(#tkFoil)" transform="skewX(-22)">
      <animate attributeName="x" values="-280;1420;1420" keyTimes="0;0.48;1" dur="5.8s" repeatCount="indefinite"/>
    </rect>
  </g>
</svg>
"""


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    # Remove any old assets so only the cohesive Honkai: Star Rail suite remains
    keep = {"hsr-express.svg", "hsr-warp.svg", "hsr-simu.svg", "hsr-ult.svg", "hsr-ticket.svg"}
    for existing in list(ASSETS_DIR.glob("*.svg")):
        if existing.name not in keep:
            existing.unlink()

    raw = fetch_github_data()
    stats = compute_stats(raw)

    outputs = {
        "hsr-express.svg": build_hsr_express_svg(stats),
        "hsr-warp.svg": build_hsr_warp_svg(),
        "hsr-simu.svg": build_hsr_simu_svg(stats),
        "hsr-ult.svg": build_hsr_ult_svg(),
        "hsr-ticket.svg": build_hsr_ticket_svg(stats),
    }
    for name, content in outputs.items():
        p = ASSETS_DIR / name
        p.write_text(content, encoding="utf-8")
        print(f"wrote assets/{name} ({len(content.encode('utf-8'))} bytes)")


if __name__ == "__main__":
    main()
