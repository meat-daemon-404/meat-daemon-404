#!/usr/bin/env python3
"""
Ultra-dynamic, funny, zero-resume kinetic SVG generator for meat-daemon-404.
Zero external dependencies (Python 3 stdlib only).
Produces 5 wild animated SVG spectacles driven by live GitHub telemetry:
  1. hero-warp.svg      — Hyperspace warp + Cyber Daemon laser-eye visor + lightning + glitch popups
  2. commit-arcade.svg  — Space Invaders shooting real contribution bricks + flapping alien bugs + explosions
  3. cyber-rocket.svg   — Turbo Cyber-Cat Daemon riding a rainbow waveform zapping CORS/NULL/NaN & passing lang planets
  4. daemon-chaos.svg   — Real 3D projected rotating nested wireframe + hilarious overclocked terminal + DO NOT PRESS button
  5. snake-portal.svg   — 14-segment neon serpent hunting commit orbs + bouncing color-changing DVD 404 logo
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
}

NEON = ["#00f5ff", "#38bdf8", "#818cf8", "#a855f7", "#ec4899", "#ff2e63", "#facc15", "#22ff88"]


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
                "User-Agent": f"{LOGIN}-fx-bot",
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


def _lightning_path(rng: random.Random, x1: float, y1: float, x2: float, y2: float, segs: int = 9, spread: float = 28) -> str:
    pts = [(x1, y1)]
    for i in range(1, segs):
        t = i / segs
        px = x1 + (x2 - x1) * t + rng.uniform(-spread, spread)
        py = y1 + (y2 - y1) * t + rng.uniform(-spread * 0.45, spread * 0.45)
        pts.append((px, py))
    pts.append((x2, y2))
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)


# ---------------------------------------------------------------------------
# SCENE 1: Hyperspace Warp + Cyber Mecha Daemon Visor + Lightning + Chaos Popups
# ---------------------------------------------------------------------------
def build_hero_warp_svg(stats: dict) -> str:
    w, h = 1200, 440
    cx, cy = w / 2, h / 2 - 8
    rng = random.Random(40401)
    title = stats["login"].upper()

    # 60 high-speed radial hyperspace warp streaks shooting outward from center
    warp_lines = []
    for i in range(60):
        ang = (i / 60) * 2 * math.pi + rng.uniform(-0.04, 0.04)
        r0 = rng.uniform(18, 85)
        r1 = r0 + rng.uniform(35, 110)
        r2 = rng.uniform(520, 720)
        dur = rng.uniform(0.85, 2.15)
        beg = rng.uniform(0, 2.2)
        col = rng.choice(["#00f5ff", "#ffffff", "#a855f7", "#ff2e63", "#38bdf8", "#facc15"])
        sw = rng.uniform(1.0, 3.0)
        x0, y0 = cx + math.cos(ang) * r0, cy + math.sin(ang) * r0
        x1, y1 = cx + math.cos(ang) * r1, cy + math.sin(ang) * r1
        dx, dy = math.cos(ang) * r2, math.sin(ang) * r2
        warp_lines.append(
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{col}" stroke-width="{sw:.1f}" stroke-linecap="round">'
            f'<animateTransform attributeName="transform" type="translate" values="0,0;{dx:.1f},{dy:.1f}" dur="{dur:.2f}s" begin="-{beg:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.95;1;0" keyTimes="0;0.2;0.8;1" dur="{dur:.2f}s" begin="-{beg:.2f}s" repeatCount="indefinite"/>'
            "</line>"
        )

    # Lightning bolts flashing dramatically
    bolts = []
    for idx, (lx1, ly1, lx2, ly2, col, kt, dur) in enumerate([
        (140, 0, 310, 240, "#00f5ff", "0;0.18;0.20;0.22;0.24;0.27;1", 4.1),
        (1060, 0, 880, 280, "#ff2e63", "0;0.54;0.56;0.58;0.60;0.63;1", 4.7),
        (600, 0, 480, 175, "#facc15", "0;0.78;0.80;0.82;0.85;1", 5.5),
    ]):
        d = _lightning_path(rng, lx1, ly1, lx2, ly2, segs=10, spread=36)
        bolts.append(
            f'<g opacity="0">'
            f'<path d="{d}" fill="none" stroke="{col}" stroke-width="6" filter="url(#bigGlow)"/>'
            f'<path d="{d}" fill="none" stroke="#ffffff" stroke-width="2.2"/>'
            f'<animate attributeName="opacity" values="0;0;1;0.15;1;0;0" keyTimes="{kt}" dur="{dur}s" repeatCount="indefinite"/>'
            "</g>"
        )

    # Funny floating tilted glitch popups
    popups = [
        (68, 62, -6, "#ff2e63", "HTTP 404", "SLEEP NOT FOUND", 0.0),
        (924, 58, 5, "#00f5ff", "GIT PUSH", "--FORCE YOLO", 1.1),
        (60, 186, 4, "#facc15", "BUG.EXE", "IS NOW A FEATURE", 2.0),
        (928, 182, -5, "#22ff88", "CTRL + Z", "FAILED SUCCESSFULLY", 0.7),
    ]
    popup_svg = []
    for px, py, rot, col, k, v, beg in popups:
        popup_svg.append(
            f'<g transform="translate({px},{py}) rotate({rot})">'
            f'<g>'
            f'<animateTransform attributeName="transform" type="translate" values="0,0;0,-8;0,0;0,5;0,0" dur="4.2s" begin="-{beg}s" repeatCount="indefinite"/>'
            f'<rect width="206" height="46" rx="6" fill="#09081a" fill-opacity="0.92" stroke="{col}" stroke-width="1.8"/>'
            f'<rect width="206" height="14" rx="4" fill="{col}" opacity="0.24"/>'
            f'<text x="10" y="11" fill="{col}" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="900" letter-spacing="1.5">{k}</text>'
            f'<circle cx="192" cy="7" r="3" fill="{col}"/>'
            f'<text x="10" y="34" fill="#f8fafc" font-family="ui-monospace,Consolas,monospace" font-size="12.5" font-weight="800" letter-spacing="0.8">{v}</text>'
            f"</g></g>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="MEAT-DAEMON-404 Hyperspace Daemon">
  <defs>
    <clipPath id="hwClip"><rect width="{w}" height="{h}" rx="18"/></clipPath>
    <radialGradient id="hwBg" cx="50%" cy="48%" r="72%">
      <stop offset="0%" stop-color="#2b0648"/>
      <stop offset="38%" stop-color="#0b0620"/>
      <stop offset="100%" stop-color="#020309"/>
    </radialGradient>
    <radialGradient id="coreBurst" cx="50%" cy="48%" r="42%">
      <stop offset="0%" stop-color="#ff2e63" stop-opacity="0.46"/>
      <stop offset="45%" stop-color="#7e22ce" stop-opacity="0.26"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="armorGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#1e1b4b"/>
      <stop offset="100%" stop-color="#090717"/>
    </linearGradient>
    <linearGradient id="titleNeon" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00f5ff"/>
      <stop offset="32%" stop-color="#ffffff"/>
      <stop offset="68%" stop-color="#ff2e63"/>
      <stop offset="100%" stop-color="#facc15"/>
    </linearGradient>
    <linearGradient id="laserEyeL" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#ff2e63" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="#ff2e63" stop-opacity="0"/>
    </linearGradient>
    <filter id="bigGlow" x="-40%" y="-60%" width="180%" height="220%">
      <feGaussianBlur stdDeviation="8" result="b1"/>
      <feGaussianBlur stdDeviation="16" result="b2"/>
      <feMerge><feMergeNode in="b2"/><feMergeNode in="b1"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="eyeGlow" x="-80%" y="-80%" width="260%" height="260%">
      <feGaussianBlur stdDeviation="6" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <pattern id="crtLines" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#ffffff" opacity="0.045"/>
    </pattern>
  </defs>

  <g clip-path="url(#hwClip)">
    <g>
      <!-- Subtle periodic screen shake during lightning strike! -->
      <animateTransform attributeName="transform" type="translate"
        values="0,0;0,0;-5,3;5,-4;-3,2;0,0;0,0;4,3;-4,-2;0,0"
        keyTimes="0;0.18;0.195;0.21;0.225;0.24;0.54;0.56;0.58;1"
        dur="4.1s" repeatCount="indefinite"/>

      <rect width="{w}" height="{h}" fill="url(#hwBg)"/>
      <rect width="{w}" height="{h}" fill="url(#coreBurst)">
        <animate attributeName="opacity" values="0.7;1;0.75;1;0.7" dur="2.8s" repeatCount="indefinite"/>
      </rect>

      <!-- Hyperspace star warp tunnel -->
      <g>{''.join(warp_lines)}</g>

      <!-- Giant shockwave rings exploding from the daemon core -->
      <circle cx="{cx}" cy="{cy}" r="40" fill="none" stroke="#00f5ff" stroke-width="2.5">
        <animate attributeName="r" values="30;520" dur="3.0s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.85;0" dur="3.0s" repeatCount="indefinite"/>
      </circle>
      <circle cx="{cx}" cy="{cy}" r="40" fill="none" stroke="#ff2e63" stroke-width="2.5">
        <animate attributeName="r" values="30;520" dur="3.0s" begin="-1.5s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.85;0" dur="3.0s" begin="-1.5s" repeatCount="indefinite"/>
      </circle>

      <!-- Giant Cyber Mecha Daemon Visor & Horns (positioned high so laser eyes blaze ABOVE title!) -->
      <g>
        <animateTransform attributeName="transform" type="translate"
          values="{cx},{cy - 54};{cx},{cy - 42};{cx},{cy - 54}" dur="3.6s" repeatCount="indefinite"/>
        <!-- Horns -->
        <polygon points="-132,-56 -228,-168 -164,-120 -78,-90" fill="url(#armorGrad)" stroke="#ff2e63" stroke-width="2.6"/>
        <polygon points="132,-56 228,-168 164,-120 78,-90" fill="url(#armorGrad)" stroke="#00f5ff" stroke-width="2.6"/>
        <!-- Crown plate -->
        <polygon points="0,-130 144,-74 166,46 84,124 0,144 -84,124 -166,46 -144,-74" fill="url(#armorGrad)" stroke="#a855f7" stroke-width="2.8"/>
        <polygon points="0,-112 118,-64 136,36 68,104 0,120 -68,104 -136,36 -118,-64" fill="#070514" stroke="#00f5ff" stroke-opacity="0.45" stroke-width="1.2"/>
        <!-- Sweeping forehead crest -->
        <polygon points="0,-102 22,-54 0,-38 -22,-54" fill="#ff2e63" filter="url(#eyeGlow)"/>
        <!-- Angular Blazing Laser Eyes (100% unobstructed!) -->
        <g filter="url(#eyeGlow)">
          <polygon points="-110,-16 -22,-4 -36,20 -98,14" fill="#ff2e63">
            <animate attributeName="fill" values="#ff2e63;#ffffff;#00f5ff;#ff2e63" dur="3.2s" repeatCount="indefinite"/>
          </polygon>
          <polygon points="110,-16 22,-4 36,20 98,14" fill="#00f5ff">
            <animate attributeName="fill" values="#00f5ff;#ffffff;#ff2e63;#00f5ff" dur="3.2s" repeatCount="indefinite"/>
          </polygon>
          <!-- Sweeping laser vision cones! -->
          <polygon points="-70,8 -450,210 -290,250 -44,14" fill="url(#laserEyeL)" opacity="0.48">
            <animate attributeName="opacity" values="0.15;0.78;0.2;0.88;0.15" dur="2.9s" repeatCount="indefinite"/>
          </polygon>
          <polygon points="70,8 450,210 290,250 44,14" fill="url(#laserEyeL)" opacity="0.48">
            <animate attributeName="opacity" values="0.88;0.2;0.78;0.15;0.88" dur="2.9s" repeatCount="indefinite"/>
          </polygon>
        </g>
        <!-- Glowing Daemon Jaw Grille -->
        <g stroke="#00f5ff" stroke-width="3.2" stroke-linecap="round" opacity="0.85">
          <line x1="-54" y1="68" x2="54" y2="68"/>
          <line x1="-42" y1="84" x2="42" y2="84" stroke="#ff2e63"/>
          <line x1="-28" y1="100" x2="28" y2="100" stroke="#facc15"/>
        </g>
      </g>

      <!-- Lightning flashes -->
      {''.join(bolts)}

      <!-- Explosive Title Plate placed cleanly below laser eyes! -->
      <rect x="130" y="256" width="940" height="90" rx="10" fill="#03020a" fill-opacity="0.78" stroke="url(#titleNeon)" stroke-width="1.8"/>
      <text x="{cx}" y="322" text-anchor="middle" font-family="ui-monospace,'Cascadia Code',Consolas,monospace" font-size="76" font-weight="900" letter-spacing="5" fill="#00f5ff" opacity="0">
        {title}
        <animate attributeName="opacity" values="0;0;0.9;0;0.85;0;0" keyTimes="0;0.24;0.26;0.29;0.71;0.74;1" dur="3.1s" repeatCount="indefinite"/>
        <animateTransform attributeName="transform" type="translate" values="0,0;-14,4;8,-3;-6,0;0,0" keyTimes="0;0.25;0.27;0.72;1" dur="3.1s" repeatCount="indefinite"/>
      </text>
      <text x="{cx}" y="322" text-anchor="middle" font-family="ui-monospace,'Cascadia Code',Consolas,monospace" font-size="76" font-weight="900" letter-spacing="5" fill="#ff2e63" opacity="0">
        {title}
        <animate attributeName="opacity" values="0;0;0.9;0;0.85;0;0" keyTimes="0;0.24;0.26;0.29;0.71;0.74;1" dur="3.1s" repeatCount="indefinite"/>
        <animateTransform attributeName="transform" type="translate" values="0,0;14,-4;-10,3;6,0;0,0" keyTimes="0;0.25;0.27;0.72;1" dur="3.1s" repeatCount="indefinite"/>
      </text>
      <text x="{cx}" y="322" text-anchor="middle" font-family="ui-monospace,'Cascadia Code',Consolas,monospace" font-size="76" font-weight="900" letter-spacing="5" fill="url(#titleNeon)" filter="url(#bigGlow)">
        {title}
      </text>

      <!-- Floating Funny Error Popups -->
      {''.join(popup_svg)}

      <!-- Bottom Caution Hazard Marquee -->
      <rect x="0" y="{h - 28}" width="{w}" height="28" fill="#11041c" opacity="0.92"/>
      <text x="{cx}" y="{h - 9}" text-anchor="middle" fill="#facc15" font-family="ui-monospace,Consolas,monospace" font-size="12" font-weight="900" letter-spacing="3.2">
        WARNING: CAFFEINE LEVEL CRITICAL  //  REALITY.EXE NOT FOUND  //  PRESS F5 FOR CHAOS
        <animate attributeName="opacity" values="0.7;1;0.4;1;0.7" dur="1.8s" repeatCount="indefinite"/>
      </text>

      <rect width="{w}" height="{h}" fill="url(#crtLines)"/>
    </g>
  </g>
  <rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="18" fill="none" stroke="url(#titleNeon)" stroke-width="2.4"/>
</svg>
"""


# ---------------------------------------------------------------------------
# SCENE 2: Live Space-Invaders Arcade Battle on REAL 52-Week Contribution Grid!
# ---------------------------------------------------------------------------
def _alien_svg(col: str, kind: int) -> str:
    """Cute 8x6 retro pixel alien sprite centered at (0,0)."""
    if kind % 2 == 0:
        # Classic crab invader
        pts = [
            (-8, -6), (4, -6),
            (-12, -2), (-8, -2), (-4, -2), (0, -2), (4, -2), (8, -2),
            (-12, 2), (-4, 2), (0, 2), (8, 2),
            (-12, 6), (-8, 6), (-4, 6), (0, 6), (4, 6), (8, 6),
        ]
    else:
        # Squid bug
        pts = [
            (-4, -6), (0, -6),
            (-8, -2), (-4, -2), (0, -2), (4, -2),
            (-12, 2), (-8, 2), (0, 2), (4, 2), (8, 2),
            (-8, 6), (4, 6),
        ]
    rects = "".join(f'<rect x="{x}" y="{y}" width="3.6" height="3.6" fill="{col}"/>' for x, y in pts)
    return rects


def build_commit_arcade_svg(stats: dict) -> str:
    w, h = 1200, 440
    weeks = stats["weeks"][-52:]
    n_w = len(weeks)
    cell_x = 19.6
    cell_y = 20.5
    gx0 = (w - n_w * cell_x) / 2
    gy0 = 96.0
    max_day = stats["max_day"]

    rng = random.Random(40402)
    bricks = []
    targets = []  # (bx, by, col, count)

    for wi, wk in enumerate(weeks):
        for di, day in enumerate(wk["contributionDays"]):
            cnt = day["contributionCount"]
            bx = gx0 + wi * cell_x + 2
            by = gy0 + di * cell_y + 2
            if cnt > 0:
                ratio = math.log1p(cnt) / math.log1p(max_day)
                if ratio < 0.30:
                    col = "#0ea5e9"
                elif ratio < 0.58:
                    col = "#00f5ff"
                elif ratio < 0.82:
                    col = "#a855f7"
                else:
                    col = "#ff2e63"
                bricks.append(
                    f'<rect x="{bx:.1f}" y="{by:.1f}" width="15.2" height="15.2" rx="3" fill="{col}" opacity="0.92">'
                    f'<animate attributeName="opacity" values="0.78;1;0.78" dur="{2.2 + (wi % 4) * 0.4:.1f}s" begin="-{wi * 0.08:.2f}s" repeatCount="indefinite"/>'
                    "</rect>"
                )
                targets.append((bx + 7.6, by + 7.6, col, cnt))
            else:
                bricks.append(
                    f'<rect x="{bx:.1f}" y="{by:.1f}" width="15.2" height="15.2" rx="3" fill="#11162e" opacity="0.58"/>'
                )

    # Marching retro pixel-bug aliens patrolling the quiet left side!
    alien_labels = ["BUG", "404", "NULL", "NaN", "CORS", "OOM", "SEG", "WTF"]
    aliens = []
    for i in range(8):
        ax = 128 + (i % 4) * 116
        ay = 128 + (i // 4) * 62
        col = NEON[i % len(NEON)]
        lbl = alien_labels[i]
        aliens.append(
            f'<g transform="translate({ax},{ay})">'
            f'<g>'
            f'<animateTransform attributeName="transform" type="translate" values="-28,0;38,0;-28,0" dur="{3.4 + (i % 3) * 0.6:.1f}s" begin="-{i * 0.4:.1f}s" repeatCount="indefinite"/>'
            f'{_alien_svg(col, i)}'
            f'<text y="19" text-anchor="middle" fill="{col}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="900">{lbl}</text>'
            f"</g></g>"
        )

    # Synchronized laser shots, explosions & floating arcade combat text!
    ship_y = 378
    cycle = 8.4
    shots_svg = []
    ship_x_keys = []
    ship_times = []

    if targets:
        chosen = sorted(targets, key=lambda t: (-t[3], t[0]))[:8]
        # Add 2 left-side alien coordinates so the ship shoots BOTH aliens and high-commit bricks!
        chosen_pts = [(160, 128, "#facc15", 404), (360, 190, "#22ff88", 999)] + chosen[:6]
        chosen_pts.sort(key=lambda t: t[0])
    else:
        chosen_pts = [(220, 150, "#00f5ff", 100), (600, 150, "#ff2e63", 404), (960, 150, "#22ff88", 221)]

    pop_words = ["CRIT!", "404!", "BOOM!", "REKT!", "YOLO!", "PATCH!", "GG!", "LGTM!"]
    n_shots = len(chosen_pts)
    for i, (tx, ty, col, cnt) in enumerate(chosen_pts):
        t_start = i / n_shots
        t_hit = min(0.99, t_start + 0.06)
        t_end = min(1.0, t_start + 0.115)
        ship_times.append(f"{t_start:.3f}")
        ship_x_keys.append(f"{tx:.1f}")

        # Laser bolt traveling straight up from ship to brick
        shots_svg.append(
            f'<rect x="{tx - 2.5:.1f}" y="{ship_y - 26}" width="5" height="28" rx="2.5" fill="#00f5ff" opacity="0" filter="url(#arcGlow)">'
            f'<animate attributeName="y" values="{ship_y - 26};{ty:.1f};{ty:.1f}" keyTimes="0;0.9;1" dur="{cycle * 0.065:.2f}s" begin="{t_start * cycle:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.1;0.9;1" dur="{cycle * 0.065:.2f}s" begin="{t_start * cycle:.2f}s" repeatCount="indefinite"/>'
            "</rect>"
        )

        # Explosive shockwave + flying shards at target brick!
        kt_exp = f"0;{max(0.0, t_hit - 0.005):.3f};{t_hit:.3f};{min(0.99, t_hit + 0.08):.3f};1"
        shards = []
        for s in range(6):
            ang = (s / 6) * 2 * math.pi + i * 0.3
            sdx = math.cos(ang) * 34
            sdy = math.sin(ang) * 34
            shards.append(
                f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="3.5" fill="{col if s % 2 == 0 else "#ffffff"}" opacity="0">'
                f'<animateTransform attributeName="transform" type="translate" values="0,0;0,0;{sdx:.1f},{sdy:.1f};{sdx:.1f},{sdy:.1f}" keyTimes="0;{t_hit:.3f};{min(0.99, t_hit + 0.07):.3f};1" dur="{cycle}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="{kt_exp}" dur="{cycle}s" repeatCount="indefinite"/>'
                "</circle>"
            )
        word = f"+{cnt}" if i % 2 == 0 else pop_words[i % len(pop_words)]
        shots_svg.append(
            f'<g>{"".join(shards)}'
            f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="6" fill="none" stroke="#ffffff" stroke-width="2.5" opacity="0">'
            f'<animate attributeName="r" values="6;6;42;42" keyTimes="0;{t_hit:.3f};{min(0.99, t_hit + 0.07):.3f};1" dur="{cycle}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="{kt_exp}" dur="{cycle}s" repeatCount="indefinite"/>'
            "</circle>"
            f'<text x="{tx:.1f}" y="{ty - 6:.1f}" text-anchor="middle" fill="#facc15" font-family="ui-monospace,Consolas,monospace" font-size="15" font-weight="900" opacity="0" filter="url(#arcGlow)">{word}'
            f'<animateTransform attributeName="transform" type="translate" values="0,0;0,0;0,-36;0,-36" keyTimes="0;{t_hit:.3f};{min(0.99, t_hit + 0.09):.3f};1" dur="{cycle}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="{kt_exp}" dur="{cycle}s" repeatCount="indefinite"/>'
            "</text></g>"
        )

    ship_x_keys.append(ship_x_keys[0])
    ship_times.append("1.000")

    # Alien return plasma bombs falling down
    bombs = []
    for i, bx in enumerate([180, 310, 440, 740, 910]):
        dur = 2.6 + (i % 3) * 0.55
        beg = i * 0.72
        bombs.append(
            f'<line x1="{bx}" y1="150" x2="{bx}" y2="168" stroke="#ff2e63" stroke-width="3" stroke-linecap="round" opacity="0">'
            f'<animateTransform attributeName="transform" type="translate" values="0,0;0,255" dur="{dur:.2f}s" begin="-{beg:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.95;0.95;0" keyTimes="0;0.1;0.85;1" dur="{dur:.2f}s" begin="-{beg:.2f}s" repeatCount="indefinite"/>'
            "</line>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Commit Space Invaders Arcade">
  <defs>
    <clipPath id="arcClip"><rect width="{w}" height="{h}" rx="18"/></clipPath>
    <linearGradient id="arcBg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#050414"/>
      <stop offset="65%" stop-color="#0c0824"/>
      <stop offset="100%" stop-color="#170726"/>
    </linearGradient>
    <linearGradient id="hpGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ff2e63"/>
      <stop offset="50%" stop-color="#facc15"/>
      <stop offset="100%" stop-color="#22ff88"/>
    </linearGradient>
    <filter id="arcGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="4" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <pattern id="arcScan" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#00f5ff" opacity="0.04"/>
    </pattern>
  </defs>

  <g clip-path="url(#arcClip)">
    <rect width="{w}" height="{h}" fill="url(#arcBg)"/>

    <!-- Arcade Scoreboard Marquee -->
    <rect x="0" y="0" width="{w}" height="62" fill="#060412" opacity="0.92"/>
    <line x1="0" y1="62" x2="{w}" y2="62" stroke="#00f5ff" stroke-opacity="0.55" stroke-width="1.5"/>
    <text x="42" y="28" fill="#00f5ff" font-family="ui-monospace,Consolas,monospace" font-size="12" font-weight="900" letter-spacing="2">STAGE // COMMIT_INVADERS_52W</text>
    <text x="42" y="49" fill="#ffffff" font-family="ui-monospace,Consolas,monospace" font-size="17" font-weight="900" letter-spacing="1.5">SCORE: {stats['total']:,}  ·  MAX_COMBO: {stats['max_day']}x</text>

    <!-- Animated Boss HP Bar -->
    <text x="{w - 42}" y="28" text-anchor="end" fill="#ff2e63" font-family="ui-monospace,Consolas,monospace" font-size="12" font-weight="900" letter-spacing="2">PRODUCTION_BOSS // HP</text>
    <rect x="{w - 282}" y="35" width="240" height="14" rx="7" fill="#1e1b4b" stroke="#ff2e63" stroke-width="1.2"/>
    <rect x="{w - 280}" y="37" width="236" height="10" rx="5" fill="url(#hpGrad)">
      <animate attributeName="width" values="236;180;210;92;140;28;236" dur="8.4s" repeatCount="indefinite"/>
    </rect>

    <!-- Real 52-week contribution destructible bricks -->
    <g>{''.join(bricks)}</g>

    <!-- Marching space-bug invaders on quiet sky -->
    <g>{''.join(aliens)}</g>

    <!-- Alien plasma return fire -->
    <g>{''.join(bombs)}</g>

    <!-- Ground horizon track -->
    <line x1="36" y1="398" x2="{w - 36}" y2="398" stroke="#00f5ff" stroke-opacity="0.45" stroke-width="1.5" stroke-dasharray="14 8"/>

    <!-- Lasers, explosions & floating CRIT popups -->
    <g>{''.join(shots_svg)}</g>

    <!-- Cyber Starfighter patrolling along bottom & firing! -->
    <g>
      <animateTransform attributeName="transform" type="translate"
        values="{';'.join(f'{x},{ship_y}' for x in ship_x_keys)}"
        keyTimes="{';'.join(ship_times)}" dur="{cycle}s" repeatCount="indefinite"/>
      <!-- Thruster exhaust -->
      <polygon points="-8,14 0,34 8,14" fill="#ff2e63" filter="url(#arcGlow)">
        <animate attributeName="points" values="-8,14 0,34 8,14;-6,14 0,24 6,14;-8,14 0,38 8,14" dur="0.22s" repeatCount="indefinite"/>
      </polygon>
      <polygon points="-24,12 0,-22 24,12 10,8 0,15 -10,8" fill="#00f5ff" stroke="#ffffff" stroke-width="1.6" filter="url(#arcGlow)"/>
      <polygon points="-8,4 0,-12 8,4" fill="#ffffff"/>
      <rect x="-26" y="-2" width="5" height="14" rx="2" fill="#facc15"/>
      <rect x="21" y="-2" width="5" height="14" rx="2" fill="#facc15"/>
    </g>

    <text x="{w // 2}" y="424" text-anchor="middle" fill="#a855f7" font-family="ui-monospace,Consolas,monospace" font-size="11.5" font-weight="900" letter-spacing="3">
      INSERT COIN  //  ACTUAL COMMITS = DESTRUCTIBLE SHIELDS  //  LIVE SYNCED
      <animate attributeName="opacity" values="0.5;1;0.5" dur="1.6s" repeatCount="indefinite"/>
    </text>

    <rect width="{w}" height="{h}" fill="url(#arcScan)"/>
  </g>
  <rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="18" fill="none" stroke="#ff2e63" stroke-opacity="0.72" stroke-width="2"/>
</svg>
"""


# ---------------------------------------------------------------------------
# SCENE 3: Turbo Cyber-Cat Daemon Rocket Blasting Rainbow Trail Through Planets
# ---------------------------------------------------------------------------
def build_cyber_rocket_svg(stats: dict) -> str:
    w, h = 1200, 340
    rng = random.Random(40403)

    # High-speed starfield streaking right-to-left
    stars = []
    for _ in range(72):
        sx = rng.uniform(0, w)
        sy = rng.uniform(16, h - 16)
        ln = rng.uniform(12, 48)
        dur = rng.uniform(0.75, 2.3)
        beg = rng.uniform(0, 2.5)
        col = rng.choice(["#ffffff", "#00f5ff", "#facc15", "#ff2e63", "#c084fc"])
        stars.append(
            f'<line x1="{w + 20}" y1="{sy:.1f}" x2="{w + 20 + ln:.1f}" y2="{sy:.1f}" stroke="{col}" stroke-width="1.8" stroke-linecap="round" opacity="0.72">'
            f'<animateTransform attributeName="transform" type="translate" values="0,0;-{w + 90},0" dur="{dur:.2f}s" begin="-{beg:.2f}s" repeatCount="indefinite"/>'
            "</line>"
        )

    # 7-stripe undulating Nyan-Cyber rainbow trail behind rocket (x: -40 .. 460)
    rainbow_cols = ["#ff2e63", "#fb923c", "#facc15", "#22ff88", "#00f5ff", "#818cf8", "#c084fc"]
    ribbons = []
    for ri, col in enumerate(rainbow_cols):
        y_base = 124 + ri * 14
        pts1 = []
        pts2 = []
        for x in range(-40, 475, 22):
            off = 10 * math.sin(x * 0.045)
            pts1.append(f"{x},{y_base + off:.1f}")
            pts2.append(f"{x},{y_base - off:.1f}")
        d1 = "M" + " L".join(pts1)
        d2 = "M" + " L".join(pts2)
        ribbons.append(
            f'<path d="{d1}" fill="none" stroke="{col}" stroke-width="14.5" stroke-linecap="round" opacity="0.92">'
            f'<animate attributeName="d" values="{d1};{d2};{d1}" dur="0.58s" repeatCount="indefinite"/>'
            "</path>"
        )

    # Real language planets zooming right-to-left!
    top_langs = stats["top_langs"] or [("TypeScript", 100), ("Python", 80), ("JavaScript", 60)]
    max_sz = max(s for _, s in top_langs)
    planets = []
    for i, (nm, sz) in enumerate(top_langs):
        col = NEON[i % len(NEON)]
        py = 56 + ((i * 73) % (h - 115))
        pr = 16 + 16 * math.sqrt(sz / max_sz)
        dur = 5.2 + (i % 4) * 1.15
        beg = i * 0.95
        lbl = LANG_SHORT.get(nm, nm[:3].upper())
        planets.append(
            f'<g>'
            f'<animateTransform attributeName="transform" type="translate" values="{w + 80},{py};-100,{py}" dur="{dur:.2f}s" begin="-{beg:.2f}s" repeatCount="indefinite"/>'
            f'<circle r="{pr + 9:.1f}" fill="{col}" opacity="0.22" filter="url(#rkGlow)"/>'
            f'<ellipse rx="{pr * 1.65:.1f}" ry="{pr * 0.36:.1f}" fill="none" stroke="{col}" stroke-width="1.8" opacity="0.7" transform="rotate(-18)"/>'
            f'<circle r="{pr:.1f}" fill="#0c0a24" stroke="{col}" stroke-width="2.5"/>'
            f'<text y="4.5" text-anchor="middle" fill="#ffffff" font-family="ui-monospace,Consolas,monospace" font-size="11.5" font-weight="900">{lbl}</text>'
            f"</g>"
        )

    # Comedy hazard bugs being shot by the rocket's laser cannon!
    hazards = ["CORS", "NULL", "NaN", "404"]
    hz_svg = []
    for i, htxt in enumerate(hazards):
        dur = 3.2
        beg = i * 0.8
        hz_svg.append(
            f'<g>'
            f'<animateTransform attributeName="transform" type="translate" values="{w + 40},168;820,168;820,168" keyTimes="0;0.75;1" dur="{dur}s" begin="-{beg}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="1;1;0" keyTimes="0;0.74;0.82" dur="{dur}s" begin="-{beg}s" repeatCount="indefinite"/>'
            f'<polygon points="0,-24 22,-8 14,22 -14,22 -22,-8" fill="#3b0764" stroke="#ff2e63" stroke-width="2"/>'
            f'<text y="4" text-anchor="middle" fill="#facc15" font-family="ui-monospace,Consolas,monospace" font-size="10.5" font-weight="900">{htxt}</text>'
            f"</g>"
        )

    # Rapid front laser beam firing straight at hazards!
    lasers = []
    for i in range(3):
        lasers.append(
            f'<rect x="572" y="164" width="64" height="6" rx="3" fill="#00f5ff" filter="url(#rkGlow)">'
            f'<animateTransform attributeName="transform" type="translate" values="0,0;310,0" dur="0.48s" begin="-{i * 0.16:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="1;1;0" keyTimes="0;0.8;1" dur="0.48s" begin="-{i * 0.16:.2f}s" repeatCount="indefinite"/>'
            "</rect>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Cyber Demon Cat Rocket">
  <defs>
    <clipPath id="rkClip"><rect width="{w}" height="{h}" rx="18"/></clipPath>
    <linearGradient id="rkBg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#14042e"/>
      <stop offset="50%" stop-color="#070a24"/>
      <stop offset="100%" stop-color="#040314"/>
    </linearGradient>
    <filter id="rkGlow" x="-40%" y="-60%" width="180%" height="220%">
      <feGaussianBlur stdDeviation="5" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>

  <g clip-path="url(#rkClip)">
    <rect width="{w}" height="{h}" fill="url(#rkBg)"/>
    <g>{''.join(stars)}</g>

    <!-- Orbiting language planets rushing past -->
    <g>{''.join(planets)}</g>

    <!-- Iridescent Rainbow Trail -->
    <g filter="url(#rkGlow)">{''.join(ribbons)}</g>

    <!-- Front laser bursts zapping CORS/NULL/NaN -->
    <g>{''.join(lasers)}</g>
    <g>{''.join(hz_svg)}</g>

    <!-- Explosion puff at x=820, y=168 -->
    <circle cx="820" cy="168" r="10" fill="none" stroke="#facc15" stroke-width="3">
      <animate attributeName="r" values="6;46;6" dur="0.8s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0;0.95;0" dur="0.8s" repeatCount="indefinite"/>
    </circle>

    <!-- Hilarious Cyber-Demon Cat-Bot Riding a Turbo Rocket! -->
    <g transform="translate(510, 168)">
      <animateTransform attributeName="transform" type="translate" values="510,160;510,178;510,160" dur="0.72s" repeatCount="indefinite"/>
      <!-- Speech bubble -->
      <g transform="translate(-86, -118)">
        <rect width="196" height="32" rx="14" fill="#ffffff" opacity="0.96"/>
        <polygon points="84,32 94,46 106,32" fill="#ffffff"/>
        <text x="98" y="21" text-anchor="middle" fill="#09071a" font-family="ui-monospace,Consolas,monospace" font-size="11.5" font-weight="900">SHIPPING TO PROD!</text>
      </g>
      <!-- Rocket body -->
      <polygon points="-76,-22 44,-22 86,0 44,22 -76,22" fill="#e2e8f0" stroke="#00f5ff" stroke-width="2.5"/>
      <polygon points="44,-22 86,0 44,22" fill="#ff2e63"/>
      <polygon points="-64,-22 -84,-42 -42,-22" fill="#a855f7"/>
      <polygon points="-64,22 -84,42 -42,22" fill="#a855f7"/>
      <text x="-18" y="5" text-anchor="middle" fill="#0f172a" font-family="ui-monospace,Consolas,monospace" font-size="13" font-weight="900" letter-spacing="1">404</text>
      <!-- Demon Cat Head peeking out on top -->
      <polygon points="-38,-22 -30,-68 -8,-48 16,-48 36,-68 42,-22" fill="#0b0820" stroke="#00f5ff" stroke-width="2.2"/>
      <!-- Little devil horns -->
      <polygon points="-14,-48 -20,-64 -4,-48" fill="#ff2e63"/>
      <polygon points="20,-48 26,-64 10,-48" fill="#ff2e63"/>
      <!-- Deal-with-it Neon Shades -->
      <rect x="-24" y="-42" width="22" height="10" rx="2" fill="#00f5ff"/>
      <rect x="6" y="-42" width="22" height="10" rx="2" fill="#ff2e63"/>
      <line x1="-2" y1="-37" x2="6" y2="-37" stroke="#ffffff" stroke-width="2.5"/>
      <!-- Tiny glowing engine flare -->
      <ellipse cx="-82" cy="0" rx="18" ry="22" fill="#facc15" filter="url(#rkGlow)">
        <animate attributeName="rx" values="14;28;16" dur="0.18s" repeatCount="indefinite"/>
      </ellipse>
    </g>

    <text x="34" y="34" fill="#00f5ff" font-family="ui-monospace,Consolas,monospace" font-size="12" font-weight="900" letter-spacing="2.2">HYPER_CAT // ZAPPING BUGS AT MACH 4.04</text>
    <text x="{w - 34}" y="{h - 18}" text-anchor="end" fill="#facc15" font-family="ui-monospace,Consolas,monospace" font-size="11.5" font-weight="900" letter-spacing="2">WORKS ON MY GPU  ·  {stats['public_repos']} REPOS  ·  {stats['stars']} STARS</text>
  </g>
  <rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="18" fill="none" stroke="#00f5ff" stroke-opacity="0.65" stroke-width="2"/>
</svg>
"""


# ---------------------------------------------------------------------------
# SCENE 4: True 3D Projected Rotating Tesseract + Hilarious Overclocked Console
# ---------------------------------------------------------------------------
def _rot3d(p: tuple[float, float, float], ax: float, ay: float, az: float) -> tuple[float, float, float]:
    x, y, z = p
    # X
    cx, sx = math.cos(ax), math.sin(ax)
    y, z = y * cx - z * sx, y * sx + z * cx
    # Y
    cy, sy = math.cos(ay), math.sin(ay)
    x, z = x * cy + z * sy, -x * sy + z * cy
    # Z
    cz, sz = math.cos(az), math.sin(az)
    x, y = x * cz - y * sz, x * sz + y * cz
    return x, y, z


def _proj(p: tuple[float, float, float], center_x: float, center_y: float, scale: float, dist: float = 4.2) -> tuple[float, float]:
    x, y, z = p
    f = dist / (dist - z)
    return center_x + x * scale * f, center_y + y * scale * f


def build_daemon_chaos_svg(stats: dict) -> str:
    w, h = 1200, 400
    n_frames = 36
    dur = 7.2

    # Outer cube vertices & edges
    cube_v = [(sx, sy, sz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    cube_e = [
        (0, 1), (0, 2), (0, 4), (1, 3), (1, 5), (2, 3),
        (2, 6), (3, 7), (4, 5), (4, 6), (5, 7), (6, 7),
    ]
    # Inner octahedron vertices & edges (tesseract-style visual!)
    inner_v = [(sx * 0.58, sy * 0.58, sz * 0.58) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    # Connecting bridge edges between outer & inner cube -> TRUE 4D-style hypercube wireframe!
    cx3, cy3 = 270.0, 204.0

    def edge_anim_svg(verts_a, verts_b, edges, scale, color, sw, phase_mul):
        out = []
        for a, b in edges:
            x1s, y1s, x2s, y2s = [], [], [], []
            for f in range(n_frames + 1):
                t = (f % n_frames) / n_frames
                ang = t * 2 * math.pi
                pa = _rot3d(verts_a[a], ang * phase_mul, ang, ang * 0.5)
                pb = _rot3d(verts_b[b], ang * phase_mul, ang, ang * 0.5)
                px1, py1 = _proj(pa, cx3, cy3, scale)
                px2, py2 = _proj(pb, cx3, cy3, scale)
                x1s.append(f"{px1:.1f}")
                y1s.append(f"{py1:.1f}")
                x2s.append(f"{px2:.1f}")
                y2s.append(f"{py2:.1f}")
            out.append(
                f'<line stroke="{color}" stroke-width="{sw}" stroke-linecap="round">'
                f'<animate attributeName="x1" values="{";".join(x1s)}" dur="{dur}s" repeatCount="indefinite"/>'
                f'<animate attributeName="y1" values="{";".join(y1s)}" dur="{dur}s" repeatCount="indefinite"/>'
                f'<animate attributeName="x2" values="{";".join(x2s)}" dur="{dur}s" repeatCount="indefinite"/>'
                f'<animate attributeName="y2" values="{";".join(y2s)}" dur="{dur}s" repeatCount="indefinite"/>'
                "</line>"
            )
        return out

    wire_lines = []
    wire_lines += edge_anim_svg(cube_v, cube_v, cube_e, 86, "#00f5ff", 2.4, 1.0)
    wire_lines += edge_anim_svg(inner_v, inner_v, cube_e, 86, "#ff2e63", 2.0, 1.0)
    bridge_edges = [(i, i) for i in range(8)]
    wire_lines += edge_anim_svg(cube_v, inner_v, bridge_edges, 86, "#a855f7", 1.3, 1.0)

    # Funny console lines
    log_lines = [
        ("#22ff88", "> sudo rm -rf sleep.exe ... OK"),
        ("#00f5ff", "> git push --force origin main ... YOLO"),
        ("#facc15", "> blaming previous dev ... wait it was me"),
        ("#ff2e63", "> fixing 1 bug -> spawned 404 new bugs"),
        ("#c084fc", "> coffee_buffer overflow at 0xDEADBEEF"),
        ("#00f5ff", "> compiling excuses ... [████████░░] 84%"),
    ]
    logs_svg = []
    for i, (col, txt) in enumerate(log_lines):
        ly = 104 + i * 24
        beg = i * 0.45
        logs_svg.append(
            f'<text x="580" y="{ly}" fill="{col}" font-family="ui-monospace,Consolas,monospace" font-size="13" font-weight="700">'
            f'{txt}'
            f'<animate attributeName="opacity" values="0.35;1;1;0.65;1" dur="4.2s" begin="-{beg:.2f}s" repeatCount="indefinite"/>'
            "</text>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="4D Hypercube and Overclocked Daemon Console">
  <defs>
    <clipPath id="dcClip"><rect width="{w}" height="{h}" rx="18"/></clipPath>
    <linearGradient id="dcBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#050414"/>
      <stop offset="50%" stop-color="#0c0724"/>
      <stop offset="100%" stop-color="#17061e"/>
    </linearGradient>
    <radialGradient id="cubeHalo" cx="23%" cy="51%" r="34%">
      <stop offset="0%" stop-color="#00f5ff" stop-opacity="0.30"/>
      <stop offset="55%" stop-color="#a855f7" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>
    <pattern id="haz" width="16" height="16" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <rect width="8" height="16" fill="#facc15" opacity="0.28"/>
    </pattern>
    <filter id="dcGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="4.5" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>

  <g clip-path="url(#dcClip)">
    <rect width="{w}" height="{h}" fill="url(#dcBg)"/>
    <rect width="{w}" height="{h}" fill="url(#cubeHalo)"/>

    <!-- LEFT: Real 3D/4D Projected Rotating Tesseract Hypercube! -->
    <circle cx="{cx3}" cy="{cy3}" r="146" fill="none" stroke="#00f5ff" stroke-width="1" stroke-dasharray="10 8" opacity="0.45">
      <animateTransform attributeName="transform" type="rotate" from="0 {cx3} {cy3}" to="360 {cx3} {cy3}" dur="18s" repeatCount="indefinite"/>
    </circle>
    <circle cx="{cx3}" cy="{cy3}" r="126" fill="none" stroke="#ff2e63" stroke-width="1.2" stroke-dasharray="24 12" opacity="0.45">
      <animateTransform attributeName="transform" type="rotate" from="0 {cx3} {cy3}" to="-360 {cx3} {cy3}" dur="11s" repeatCount="indefinite"/>
    </circle>
    <g filter="url(#dcGlow)">{''.join(wire_lines)}</g>
    <text x="{cx3}" y="38" text-anchor="middle" fill="#00f5ff" font-family="ui-monospace,Consolas,monospace" font-size="12" font-weight="900" letter-spacing="2.5">REAL_4D_TESSERACT // NO_JS</text>
    <text x="{cx3}" y="374" text-anchor="middle" fill="#c084fc" font-family="ui-monospace,Consolas,monospace" font-size="11.5" font-weight="800" letter-spacing="2">PURE SVG VERTEX PROJECTION</text>

    <!-- Divider -->
    <line x1="538" y1="26" x2="538" y2="{h - 26}" stroke="#a855f7" stroke-opacity="0.48" stroke-width="1.5" stroke-dasharray="6 6"/>

    <!-- RIGHT: Hilarious Overclocked Daemon Console -->
    <rect x="562" y="28" width="610" height="218" rx="12" fill="#04050e" fill-opacity="0.92" stroke="#00f5ff" stroke-opacity="0.45" stroke-width="1.4"/>
    <circle cx="584" cy="48" r="5" fill="#ff2e63"/>
    <circle cx="602" cy="48" r="5" fill="#facc15"/>
    <circle cx="620" cy="48" r="5" fill="#22ff88"/>
    <text x="644" y="52" fill="#94a3b8" font-family="ui-monospace,Consolas,monospace" font-size="11.5" font-weight="700">root@meat-daemon-404:~# ./chaos.sh</text>
    <line x1="562" y1="68" x2="1172" y2="68" stroke="#1e293b" stroke-width="1.2"/>
    {''.join(logs_svg)}
    <rect x="580" y="228" width="9" height="14" fill="#00f5ff">
      <animate attributeName="opacity" values="1;0;1" dur="0.9s" repeatCount="indefinite"/>
    </rect>

    <!-- Overclocked Comedy Gauges -->
    <g transform="translate(562, 266)">
      <text x="0" y="14" fill="#00f5ff" font-family="ui-monospace,Consolas,monospace" font-size="11.5" font-weight="900">SANITY</text>
      <rect x="86" y="3" width="230" height="14" rx="7" fill="#1e1b4b"/>
      <rect x="86" y="3" width="24" height="14" rx="7" fill="#ff2e63">
        <animate attributeName="width" values="22;48;14;32;8;22" dur="3.4s" repeatCount="indefinite"/>
      </rect>

      <text x="0" y="42" fill="#facc15" font-family="ui-monospace,Consolas,monospace" font-size="11.5" font-weight="900">COFFEE</text>
      <rect x="86" y="31" width="230" height="14" rx="7" fill="#1e1b4b"/>
      <rect x="86" y="31" width="224" height="14" rx="7" fill="#facc15">
        <animate attributeName="width" values="210;230;196;230;210" dur="1.7s" repeatCount="indefinite"/>
      </rect>

      <text x="0" y="70" fill="#22ff88" font-family="ui-monospace,Consolas,monospace" font-size="11.5" font-weight="900">YOLO_LVL</text>
      <rect x="86" y="59" width="230" height="14" rx="7" fill="#1e1b4b"/>
      <rect x="86" y="59" width="196" height="14" rx="7" fill="#22ff88">
        <animate attributeName="width" values="160;228;180;230;160" dur="2.3s" repeatCount="indefinite"/>
      </rect>

      <text x="0" y="98" fill="#ff2e63" font-family="ui-monospace,Consolas,monospace" font-size="11.5" font-weight="900">FRI_DEPLOY</text>
      <text x="86" y="98" fill="#ff2e63" font-family="ui-monospace,Consolas,monospace" font-size="12" font-weight="900">
        YES (NO BACKUP)
        <animate attributeName="opacity" values="1;0.2;1" dur="0.9s" repeatCount="indefinite"/>
      </text>
    </g>

    <!-- Giant Tempting Red Panic Button + Mischievous Cursor -->
    <g transform="translate(918, 266)">
      <rect width="254" height="106" rx="14" fill="url(#haz)" stroke="#ff2e63" stroke-width="2"/>
      <rect x="18" y="18" width="218" height="70" rx="35" fill="#dc2626" stroke="#ffffff" stroke-width="2.2" filter="url(#dcGlow)">
        <animate attributeName="fill" values="#dc2626;#ff2e63;#dc2626" dur="1.1s" repeatCount="indefinite"/>
      </rect>
      <text x="127" y="51" text-anchor="middle" fill="#ffffff" font-family="ui-monospace,Consolas,monospace" font-size="17" font-weight="900" letter-spacing="2">DO NOT PRESS</text>
      <text x="127" y="69" text-anchor="middle" fill="#fef08a" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="800" letter-spacing="1.5">DEPLOY_TO_PROD.EXE</text>
      <!-- Tempted animated mouse pointer! -->
      <g>
        <animateTransform attributeName="transform" type="translate" values="230,96;166,56;176,66;158,52;230,96" dur="3.6s" repeatCount="indefinite"/>
        <polygon points="0,0 0,24 6,18 11,28 15,26 10,16 18,16" fill="#ffffff" stroke="#000000" stroke-width="1.4"/>
      </g>
    </g>
  </g>
  <rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="18" fill="none" stroke="#a855f7" stroke-opacity="0.7" stroke-width="2"/>
</svg>
"""


# ---------------------------------------------------------------------------
# SCENE 5: 14-Segment Glowing Cyber Serpent + Bouncing Color-Changing DVD 404!
# ---------------------------------------------------------------------------
def build_snake_portal_svg(stats: dict) -> str:
    w, h = 1200, 290
    cols, rows = 24, 5
    gx0, gy0 = 72, 52
    sx, sy = 45.8, 36.0
    rng = random.Random(40405)

    # Background energy orb grid
    orbs = []
    for r in range(rows):
        for c in range(cols):
            ox, oy = gx0 + c * sx, gy0 + r * sy
            col = rng.choice(["#00f5ff", "#a855f7", "#ff2e63", "#22ff88", "#facc15"])
            is_bright = rng.random() < 0.35
            orbs.append(
                f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="{4.2 if is_bright else 2.2}" fill="{col}" opacity="{0.65 if is_bright else 0.18}">'
                + (f'<animate attributeName="opacity" values="0.2;0.95;0.2" dur="{1.6 + (c % 5) * 0.3:.1f}s" begin="-{r * 0.35:.1f}s" repeatCount="indefinite"/>' if is_bright else "")
                + "</circle>"
            )

    # Serpentine closed loop path visiting the arena!
    path_pts = []
    for r in range(rows):
        if r % 2 == 0:
            for c in range(cols):
                path_pts.append((gx0 + c * sx, gy0 + r * sy))
        else:
            for c in range(cols - 1, -1, -1):
                path_pts.append((gx0 + c * sx, gy0 + r * sy))
    # Return along left edge to close loop smoothly
    path_pts.append((gx0, gy0))
    snake_d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in path_pts)

    # 14 glowing tapered snake segments following <mpath>!
    snake_dur = 13.0
    segs = []
    n_seg = 14
    for i in range(n_seg - 1, -1, -1):
        t_frac = i / n_seg
        rad = 11.5 - t_frac * 6.5
        col = "#ffffff" if i == 0 else (["#00f5ff", "#38bdf8", "#818cf8", "#a855f7", "#ec4899", "#ff2e63"][min(5, int(t_frac * 6))])
        lag = i * 0.135
        if i == 0:
            # Fierce snake head with glowing eyes!
            body = (
                f'<circle r="{rad:.1f}" fill="{col}" stroke="#00f5ff" stroke-width="2" filter="url(#snGlow)"/>'
                f'<circle cx="4" cy="-4" r="2.6" fill="#ff2e63"/>'
                f'<circle cx="4" cy="4" r="2.6" fill="#ff2e63"/>'
            )
        else:
            body = f'<circle r="{rad:.1f}" fill="{col}" opacity="{1.0 - t_frac * 0.45:.2f}" filter="url(#snGlow)"/>'
        segs.append(
            f'<g><animateMotion dur="{snake_dur}s" begin="-{lag:.3f}s" rotate="auto" repeatCount="indefinite">'
            f'<mpath href="#snakeLoop"/></animateMotion>{body}</g>'
        )

    # Classic bouncing DVD-screensaver-style 404 badge!
    # Prime durations guarantee it roams the entire arena and bounces dramatically!
    dvd_w, dvd_h = 128, 52
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Neon Snake and Bouncing DVD 404">
  <defs>
    <clipPath id="snClip"><rect width="{w}" height="{h}" rx="18"/></clipPath>
    <linearGradient id="snBg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#050412"/>
      <stop offset="50%" stop-color="#0d0826"/>
      <stop offset="100%" stop-color="#050412"/>
    </linearGradient>
    <filter id="snGlow" x="-80%" y="-80%" width="260%" height="260%">
      <feGaussianBlur stdDeviation="4.5" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>

  <g clip-path="url(#snClip)">
    <rect width="{w}" height="{h}" fill="url(#snBg)"/>
    <path id="snakeLoop" d="{snake_d}" fill="none" stroke="#00f5ff" stroke-opacity="0.11" stroke-width="1.5"/>
    <g>{''.join(orbs)}</g>

    <!-- 14-segment slithering cyber serpent -->
    <g>{''.join(segs)}</g>

    <!-- Bouncing DVD-style 404 Logo (independent X/Y prime periods, clean starting offset!) -->
    <g>
      <animateTransform attributeName="transform" type="translate" values="16,0;{w - dvd_w - 16},0;16,0" dur="10.7s" begin="-3.8s" repeatCount="indefinite"/>
      <g>
        <animateTransform attributeName="transform" type="translate" values="0,14;0,{h - dvd_h - 34};0,14" dur="6.3s" begin="-2.2s" repeatCount="indefinite"/>
        <rect width="{dvd_w}" height="{dvd_h}" rx="26" fill="#060516" fill-opacity="0.92" stroke="#00f5ff" stroke-width="2.6" filter="url(#snGlow)">
          <animate attributeName="stroke" values="#00f5ff;#ff2e63;#facc15;#22ff88;#a855f7;#00f5ff" dur="7.5s" repeatCount="indefinite"/>
        </rect>
        <text x="{dvd_w / 2}" y="30" text-anchor="middle" fill="#00f5ff" font-family="ui-monospace,Consolas,monospace" font-size="24" font-weight="900" letter-spacing="3">
          404
          <animate attributeName="fill" values="#00f5ff;#ff2e63;#facc15;#22ff88;#a855f7;#00f5ff" dur="7.5s" repeatCount="indefinite"/>
        </text>
        <text x="{dvd_w / 2}" y="43" text-anchor="middle" fill="#e2e8f0" font-family="ui-monospace,Consolas,monospace" font-size="7.5" font-weight="800" letter-spacing="2">DVD // MODE</text>
      </g>
    </g>

    <!-- Bottom hilarious promise -->
    <rect x="0" y="{h - 28}" width="{w}" height="28" fill="#060412" opacity="0.9"/>
    <text x="{w // 2}" y="{h - 10}" text-anchor="middle" fill="#22ff88" font-family="ui-monospace,Consolas,monospace" font-size="11.5" font-weight="900" letter-spacing="2.8">
      IF THE 404 HITS THE EXACT CORNER, I WILL FIX ALL MY BUGS
      <animate attributeName="opacity" values="0.65;1;0.65" dur="2.1s" repeatCount="indefinite"/>
    </text>
  </g>
  <rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="18" fill="none" stroke="#22ff88" stroke-opacity="0.62" stroke-width="2"/>
</svg>
"""


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    # Remove stale v1 files so the repo stays clean
    for old in ("hero.svg", "pulse-divider.svg", "contrib-3d.svg", "spectrum.svg", "galaxy.svg", "footer.svg"):
        p = ASSETS_DIR / old
        if p.exists():
            p.unlink()

    raw = fetch_github_data()
    stats = compute_stats(raw)

    outputs = {
        "hero-warp.svg": build_hero_warp_svg(stats),
        "commit-arcade.svg": build_commit_arcade_svg(stats),
        "cyber-rocket.svg": build_cyber_rocket_svg(stats),
        "daemon-chaos.svg": build_daemon_chaos_svg(stats),
        "snake-portal.svg": build_snake_portal_svg(stats),
    }
    for name, content in outputs.items():
        p = ASSETS_DIR / name
        p.write_text(content, encoding="utf-8")
        print(f"wrote assets/{name} ({len(content.encode('utf-8'))} bytes)")


if __name__ == "__main__":
    main()
