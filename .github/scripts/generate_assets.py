#!/usr/bin/env python3
"""
Generate all custom theme-aware animated SVG assets for RudraNarapogu's GitHub profile:
  - dark.svg / light.svg                (1180x610 Hero Terminal + Animated Agentic Pipeline)
  - assets/stack-dark.svg / light.svg   (1180x200 Tech Stack & AI Capabilities Matrix)
  - assets/journey-dark.svg / light.svg (1180x350 Experience Timeline + Active Systems & Leadership)

Pure vector SVG + SMIL animation. Zero external dependencies. Lightweight & crisp on GitHub.
"""
import html
import math
import os

FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"

THEMES = {
    "dark": {
        "BG_OUT": "#070A10",
        "BG": "#0B0F17",
        "PANEL": "#0F1623",
        "PANEL_ALT": "#0D1320",
        "BAR": "#0D1320",
        "PRIMARY": "#10B981",      # Emerald
        "PRIMARY_SOFT": "#34D399",
        "PRIMARY_DIM": "rgba(16,185,129,0.14)",
        "SECONDARY": "#F59E0B",    # Amber
        "SECONDARY_DIM": "rgba(245,158,11,0.14)",
        "TERTIARY": "#38BDF8",     # Sky
        "TERTIARY_DIM": "rgba(56,189,248,0.14)",
        "TEXT": "#F8FAFC",
        "MUTED": "#94A3B8",
        "DIM": "#475569",
        "DOTS": "rgba(148,163,184,0.28)",
        "LINE": "rgba(255,255,255,0.09)",
        "CARD_STROKE": "rgba(16,185,129,0.32)",
        "CARD_STROKE_ALT": "rgba(56,189,248,0.25)",
        "GRID_DOT": "rgba(16,185,129,0.13)",
        "BADGE_BG": "#0E2921",
        "BADGE_TX": "#6EE7B7",
        "BADGE_STROKE": "rgba(16,185,129,0.45)",
        "PILL_BG": "rgba(15,23,42,0.85)",
        "PILL_STROKE": "rgba(148,163,184,0.24)",
        "QUOTE_BG": "rgba(16,185,129,0.07)",
        "LIVE_RED": "#F59E0B",
        "RING_TRACK": "rgba(148,163,184,0.14)",
    },
    "light": {
        "BG_OUT": "#FFFFFF",
        "BG": "#F8FAFC",
        "PANEL": "#FFFFFF",
        "PANEL_ALT": "#F1F5F9",
        "BAR": "#F1F5F9",
        "PRIMARY": "#059669",      # Emerald
        "PRIMARY_SOFT": "#047857",
        "PRIMARY_DIM": "rgba(5,150,105,0.10)",
        "SECONDARY": "#D97706",    # Amber
        "SECONDARY_DIM": "rgba(217,119,6,0.10)",
        "TERTIARY": "#0284C7",     # Sky
        "TERTIARY_DIM": "rgba(2,132,199,0.10)",
        "TEXT": "#0F172A",
        "MUTED": "#475569",
        "DIM": "#94A3B8",
        "DOTS": "rgba(100,116,139,0.30)",
        "LINE": "rgba(15,23,42,0.09)",
        "CARD_STROKE": "rgba(5,150,105,0.35)",
        "CARD_STROKE_ALT": "rgba(2,132,199,0.28)",
        "GRID_DOT": "rgba(5,150,105,0.14)",
        "BADGE_BG": "#ECFDF5",
        "BADGE_TX": "#047857",
        "BADGE_STROKE": "rgba(5,150,105,0.40)",
        "PILL_BG": "#F8FAFC",
        "PILL_STROKE": "rgba(15,23,42,0.14)",
        "QUOTE_BG": "rgba(5,150,105,0.06)",
        "LIVE_RED": "#D97706",
        "RING_TRACK": "rgba(100,116,139,0.20)",
    },
}


def esc(s):
    return html.escape(str(s), quote=True)


def animated_border_defs(prefix, t):
    return (
        f'<linearGradient id="{prefix}_accent" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{t["PRIMARY"]}">'
        f'<animate attributeName="stop-color" values="{t["PRIMARY"]};{t["TERTIARY"]};{t["SECONDARY"]};{t["PRIMARY"]}" dur="11s" repeatCount="indefinite"/></stop>'
        f'<stop offset="0.5" stop-color="{t["TERTIARY"]}">'
        f'<animate attributeName="stop-color" values="{t["TERTIARY"]};{t["SECONDARY"]};{t["PRIMARY"]};{t["TERTIARY"]}" dur="11s" repeatCount="indefinite"/></stop>'
        f'<stop offset="1" stop-color="{t["SECONDARY"]}">'
        f'<animate attributeName="stop-color" values="{t["SECONDARY"]};{t["PRIMARY"]};{t["TERTIARY"]};{t["SECONDARY"]}" dur="11s" repeatCount="indefinite"/></stop>'
        f'</linearGradient>'
    )


def hero_row(x, y, key, val, width, delay, t, key_color=None, val_color=None):
    kc = key_color or t["PRIMARY"]
    vc = val_color or t["TEXT"]
    # Estimate monospace width: font-size 13.5 => ~8.15px/char
    char_w = 8.15
    used = (len(key) + len(val) + 2) * char_w
    dot_count = max(3, int((width - used) / char_w))
    dots = "." * dot_count
    return (
        f'<g opacity="0">'
        f'<animate attributeName="opacity" from="0" to="1" dur="0.38s" begin="{delay:.2f}s" fill="freeze"/>'
        f'<animateTransform attributeName="transform" type="translate" values="-8 0;0 0" dur="0.38s" begin="{delay:.2f}s" fill="freeze"/>'
        f'<text x="{x}" y="{y}" font-size="13.5" textLength="{width}" lengthAdjust="spacingAndGlyphs" xml:space="preserve">'
        f'<tspan fill="{kc}">{esc(key)} </tspan>'
        f'<tspan fill="{t["DOTS"]}">{dots}</tspan>'
        f'<tspan fill="{vc}" font-weight="600"> {esc(val)}</tspan>'
        f'</text></g>'
    )


def hero_divider(x, y, label, width, delay, t):
    char_w = 8.15
    prefix = f"─ {label} "
    dashes = "─" * max(4, int((width - len(prefix) * char_w) / char_w))
    return (
        f'<g opacity="0">'
        f'<animate attributeName="opacity" from="0" to="1" dur="0.38s" begin="{delay:.2f}s" fill="freeze"/>'
        f'<text x="{x}" y="{y}" font-size="12.5" xml:space="preserve">'
        f'<tspan fill="{t["SECONDARY"]}">─ </tspan>'
        f'<tspan fill="{t["MUTED"]}" font-weight="600">{esc(label)} </tspan>'
        f'<tspan fill="{t["DOTS"]}">{dashes}</tspan>'
        f'</text></g>'
    )


def hex_points(cx, cy, r, rotate_deg=-30):
    pts = []
    for i in range(6):
        ang = math.radians(rotate_deg + i * 60)
        pts.append(f"{cx + r * math.cos(ang):.1f},{cy + r * math.sin(ang):.1f}")
    return " ".join(pts)


def build_agent_core(t, theme_name):
    """Left panel animated Agentic Workflow & Neural Core visualization."""
    # Panel bounds: x=36, y=84, w=404, h=492  => center (238, 300)
    cx, cy = 238, 294
    out = []
    a = out.append

    # Blueprint dot grid inside panel
    a(f'<pattern id="dotGrid_{theme_name}" width="22" height="22" patternUnits="userSpaceOnUse">')
    a(f'<circle cx="11" cy="11" r="1.1" fill="{t["GRID_DOT"]}"/>')
    a('</pattern>')
    a(f'<rect x="38" y="86" width="400" height="488" rx="9" fill="url(#dotGrid_{theme_name})"/>')

    # Subtle radial glow behind core
    a(f'<radialGradient id="coreGlow_{theme_name}" cx="50%" cy="50%" r="50%">')
    a(f'<stop offset="0%" stop-color="{t["PRIMARY"]}" stop-opacity="0.28"/>')
    a(f'<stop offset="55%" stop-color="{t["TERTIARY"]}" stop-opacity="0.08"/>')
    a(f'<stop offset="100%" stop-color="{t["PRIMARY"]}" stop-opacity="0"/>')
    a('</radialGradient>')
    a(f'<circle cx="{cx}" cy="{cy}" r="165" fill="url(#coreGlow_{theme_name})"/>')

    # Top mini HUD bar inside VISUAL panel
    a(f'<text x="54" y="110" font-size="9.5" letter-spacing="1.6" fill="{t["DIM"]}">TOPOLOGY // 6-NODE</text>')
    a(f'<text x="422" y="110" text-anchor="end" font-size="9.5" fill="{t["PRIMARY"]}">'
      f'&#9679; ORCHESTRATING<animate attributeName="opacity" values="1;0.35;1" dur="2.1s" repeatCount="indefinite"/></text>')
    a(f'<line x1="54" y1="120" x2="422" y2="120" stroke="{t["LINE"]}"/>')

    # Counter-rotating orbital telemetry rings
    a(f'<circle cx="{cx}" cy="{cy}" r="142" fill="none" stroke="{t["RING_TRACK"]}" stroke-width="1"/>')
    a(f'<circle cx="{cx}" cy="{cy}" r="128" fill="none" stroke="{t["PRIMARY"]}" stroke-width="1.1" '
      f'stroke-dasharray="4 10" opacity="0.45">'
      f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="38s" repeatCount="indefinite"/>'
      f'</circle>')
    a(f'<circle cx="{cx}" cy="{cy}" r="88" fill="none" stroke="{t["TERTIARY"]}" stroke-width="1.2" '
      f'stroke-dasharray="16 8 4 8" opacity="0.5">'
      f'<animateTransform attributeName="transform" type="rotate" from="360 {cx} {cy}" to="0 {cx} {cy}" dur="26s" repeatCount="indefinite"/>'
      f'</circle>')

    # Expanding sonar pulse
    for i in range(2):
        begin = i * 2.0
        a(f'<circle cx="{cx}" cy="{cy}" r="42" fill="none" stroke="{t["PRIMARY"]}" stroke-width="1.4" opacity="0">'
          f'<animate attributeName="r" values="42;142" dur="4s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
          f'<animate attributeName="opacity" values="0.55;0" dur="4s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
          f'</circle>')

    # 6 Workflow nodes arranged around center
    radius = 128
    nodes = [
        ("TRIG", "Webhook", -90, t["SECONDARY"]),
        ("OCR", "Doc AI", -30, t["TERTIARY"]),
        ("LLM", "Agents", 30, t["PRIMARY"]),
        ("MEM", "RAG/DB", 90, t["TERTIARY"]),
        ("n8n", "Flows", 150, t["SECONDARY"]),
        ("API", "Ship", 210, t["PRIMARY"]),
    ]
    node_pos = []
    for label, sub, deg, col in nodes:
        rad = math.radians(deg)
        nx = cx + radius * math.cos(rad)
        ny = cy + radius * math.sin(rad)
        node_pos.append((nx, ny, label, sub, col))

    # Ring edges between consecutive nodes + animated data packets
    for i in range(6):
        x1, y1, _, _, c1 = node_pos[i]
        x2, y2, _, _, c2 = node_pos[(i + 1) % 6]
        # Slightly curved outward quadratic path
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        dx, dy = mx - cx, my - cy
        qx, qy = mx + dx * 0.16, my + dy * 0.16
        pid = f"edge_{theme_name}_{i}"
        a(f'<path id="{pid}" d="M {x1:.1f} {y1:.1f} Q {qx:.1f} {qy:.1f} {x2:.1f} {y2:.1f}" '
          f'fill="none" stroke="{c1}" stroke-width="1.2" opacity="0.32"/>')
        a(f'<circle r="3" fill="{c1}" filter="url(#{theme_name}_glow3)">'
          f'<animateMotion dur="2.6s" begin="{i * 0.42:.2f}s" repeatCount="indefinite">'
          f'<mpath href="#{pid}"/></animateMotion></circle>')

    # Spoke links from each node into the central core + inbound/outbound packets
    for i, (nx, ny, label, sub, col) in enumerate(node_pos):
        pid = f"spoke_{theme_name}_{i}"
        a(f'<path id="{pid}" d="M {nx:.1f} {ny:.1f} L {cx} {cy}" fill="none" stroke="{col}" '
          f'stroke-width="1.1" stroke-dasharray="3 5" opacity="0.45"/>')
        a(f'<circle r="2.6" fill="{t["TEXT"]}" opacity="0.9">'
          f'<animateMotion dur="2.2s" begin="{i * 0.36:.2f}s" repeatCount="indefinite" keyPoints="0;1;0" keyTimes="0;0.5;1" calcMode="linear">'
          f'<mpath href="#{pid}"/></animateMotion></circle>')

    # Central Hex Reactor with stylized R monogram
    a(f'<polygon points="{hex_points(cx, cy, 48)}" fill="{t["PANEL"]}" stroke="url(#hero_{theme_name}_accent)" stroke-width="2.2" filter="url(#{theme_name}_glow3)"/>')
    a(f'<polygon points="{hex_points(cx, cy, 40)}" fill="{t["BADGE_BG"]}" stroke="{t["PRIMARY"]}" stroke-width="1" opacity="0.9"/>')
    a(f'<text x="{cx}" y="{cy + 9}" text-anchor="middle" font-size="30" font-weight="800" fill="{t["TEXT"]}" letter-spacing="-1">R</text>')
    a(f'<text x="{cx}" y="{cy + 24}" text-anchor="middle" font-size="7.5" letter-spacing="2" fill="{t["PRIMARY"]}">CORE</text>')

    # Draw outer nodes
    for i, (nx, ny, label, sub, col) in enumerate(node_pos):
        a(f'<g>')
        a(f'<circle cx="{nx:.1f}" cy="{ny:.1f}" r="25" fill="{t["PANEL"]}" stroke="{col}" stroke-width="1.6"/>')
        a(f'<circle cx="{nx:.1f}" cy="{ny:.1f}" r="21" fill="{col}" opacity="0.08">'
          f'<animate attributeName="opacity" values="0.06;0.20;0.06" dur="2.8s" begin="{i * 0.4:.2f}s" repeatCount="indefinite"/></circle>')
        a(f'<text x="{nx:.1f}" y="{ny + 1:.1f}" text-anchor="middle" font-size="10.5" font-weight="700" fill="{t["TEXT"]}">{label}</text>')
        a(f'<text x="{nx:.1f}" y="{ny + 12.5:.1f}" text-anchor="middle" font-size="7.5" fill="{col}">{sub}</text>')
        a(f'</g>')

    # Mini animated waveform / signal bars strip at bottom of visual panel
    a(f'<rect x="54" y="484" width="368" height="72" rx="8" fill="{t["PANEL_ALT"]}" stroke="{t["LINE"]}"/>')
    a(f'<text x="68" y="504" font-size="9.5" letter-spacing="1.4" fill="{t["DIM"]}">AGENT.TELEMETRY</text>')
    a(f'<text x="408" y="504" text-anchor="end" font-size="9.5" fill="{t["SECONDARY"]}">99.4% UPTIME</text>')
    # Waveform bars
    bar_x = 68
    bar_base = 544
    bar_heights = [10, 18, 12, 24, 16, 26, 14, 20, 28, 15, 22, 11, 19, 25, 13, 17, 23, 12, 20, 14, 26, 18, 13, 21]
    for idx, bh in enumerate(bar_heights):
        bcol = t["PRIMARY"] if idx % 3 != 2 else (t["TERTIARY"] if idx % 2 == 0 else t["SECONDARY"])
        alt_h = max(6, (bh * 3) % 26 + 5)
        dur = 1.1 + (idx % 5) * 0.25
        a(
            f'<rect x="{bar_x}" y="{bar_base - bh}" width="4" height="{bh}" rx="2" fill="{bcol}" opacity="0.85">'
            f'<animate attributeName="height" values="{bh};{alt_h};{bh}" dur="{dur:.2f}s" begin="{idx * 0.08:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{bar_base - bh};{bar_base - alt_h};{bar_base - bh}" dur="{dur:.2f}s" begin="{idx * 0.08:.2f}s" repeatCount="indefinite"/>'
            f'</rect>'
        )
        bar_x += 7.4
    # Right side mini stats inside telemetry box
    a(f'<line x1="256" y1="514" x2="256" y2="546" stroke="{t["LINE"]}"/>')
    a(f'<text x="270" y="527" font-size="9.5" fill="{t["MUTED"]}">NODES  <tspan fill="{t["TEXT"]}" font-weight="700">06</tspan></text>')
    a(f'<text x="270" y="544" font-size="9.5" fill="{t["MUTED"]}">MODE   <tspan fill="{t["PRIMARY"]}" font-weight="700">AGENTIC</tspan></text>')
    a(f'<text x="342" y="527" font-size="9.5" fill="{t["MUTED"]}">FLOW  <tspan fill="{t["TERTIARY"]}" font-weight="700">SYNC</tspan></text>')
    a(f'<text x="342" y="544" font-size="9.5" fill="{t["MUTED"]}">SHIP  <tspan fill="{t["SECONDARY"]}" font-weight="700">AUTO</tspan></text>')

    # Subtle scanline bar sweeping softly down visual panel
    a(f'<rect x="38" y="86" width="400" height="2" fill="{t["PRIMARY"]}" opacity="0.18">'
      f'<animate attributeName="y" values="86;572;86" dur="8s" repeatCount="indefinite"/></rect>')

    # Corner HUD brackets
    b_col = t["PRIMARY"]
    a(f'<path d="M 52 84 L 36 84 L 36 100" fill="none" stroke="{b_col}" stroke-width="2.2" opacity="0.9"/>')
    a(f'<path d="M 424 84 L 440 84 L 440 100" fill="none" stroke="{b_col}" stroke-width="2.2" opacity="0.9"/>')
    a(f'<path d="M 52 576 L 36 576 L 36 560" fill="none" stroke="{b_col}" stroke-width="2.2" opacity="0.9"/>')
    a(f'<path d="M 424 576 L 440 576 L 440 560" fill="none" stroke="{b_col}" stroke-width="2.2" opacity="0.9"/>')

    return "".join(out)


def build_hero(theme_name):
    t = THEMES[theme_name]
    W, H = 1180, 610
    p = f"hero_{theme_name}"
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'font-family="{FONT}" role="img" aria-label="Rudra Narapogu — AI Automation &amp; Agentic Systems Developer">',
        "<defs>",
        animated_border_defs(p, t),
        f'<linearGradient id="{p}_panelGrad" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{t["BG"]}"/><stop offset="1" stop-color="{t["PANEL"]}"/></linearGradient>',
        f'<filter id="{theme_name}_glow8" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="6"/></filter>',
        f'<filter id="{theme_name}_glow3" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="2.5"/></filter>',
        f'<clipPath id="{p}_clip"><rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="18"/></clipPath>',
        "</defs>",
        f'<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="18" fill="{t["BG_OUT"]}"/>',
        f'<g clip-path="url(#{p}_clip)">',
        f'<rect x="2" y="2" width="{W - 4}" height="{H - 4}" fill="url(#{p}_panelGrad)"/>',
        # Window top bar
        f'<rect x="2" y="2" width="{W - 4}" height="46" fill="{t["BAR"]}"/>',
        f'<line x1="2" y1="48" x2="{W - 2}" y2="48" stroke="{t["LINE"]}"/>',
        '<circle cx="30" cy="25" r="5.5" fill="#ff5f56"/>',
        '<circle cx="50" cy="25" r="5.5" fill="#ffbd2e"/>',
        '<circle cx="70" cy="25" r="5.5" fill="#27c93f"/>',
        f'<text x="{W / 2:.0f}" y="29" text-anchor="middle" font-size="12" fill="{t["MUTED"]}">'
        f'rudra@ai-lab ~ % ./profile.sh --agentic --live</text>',
        f'<text x="{W - 28}" y="29" text-anchor="end" font-size="10.5" fill="{t["DIM"]}">v2.6</text>',
        # Left panel label + frame
        f'<text x="38" y="74" font-size="10" letter-spacing="3" fill="{t["DIM"]}">AGENT.PIPELINE</text>',
        f'<rect x="36" y="84" width="404" height="492" rx="10" fill="{t["BG"]}" stroke="{t["CARD_STROKE"]}"/>',
        build_agent_core(t, theme_name),
        # Right panel header
        f'<text x="476" y="106" font-size="13" letter-spacing="2.2" font-weight="700" fill="{t["PRIMARY"]}">SYSTEM.INFO</text>',
        f'<line x1="590" y1="102" x2="1055" y2="102" stroke="{t["LINE"]}"/>',
        f'<text x="1140" y="106" text-anchor="end" font-size="11.5" fill="{t["LIVE_RED"]}" font-weight="700">'
        f'&#9679; ONLINE<animate attributeName="opacity" values="1;0.3;1" dur="1.7s" repeatCount="indefinite"/></text>',
        # Highlighted email chip
        f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur="0.45s" begin="0.45s" fill="freeze"/>',
        f'<rect x="476" y="120" width="232" height="23" rx="5" fill="{t["BADGE_BG"]}" stroke="{t["BADGE_STROKE"]}"/>',
        f'<text x="488" y="135.5" font-size="12.5" font-weight="700" fill="{t["BADGE_TX"]}">narapogurudra@gmail.com</text>',
        f'<rect x="718" y="120" width="150" height="23" rx="5" fill="{t["SECONDARY_DIM"]}" stroke="{t["SECONDARY"]}" stroke-opacity="0.45"/>',
        f'<text x="793" y="135.5" text-anchor="middle" font-size="10.5" font-weight="700" fill="{t["SECONDARY"]}">OPEN TO BUILD</text>',
        f'<line x1="878" y1="131.5" x2="1140" y2="131.5" stroke="{t["LINE"]}"/>',
        "</g>",
    ]

    rx, rw = 476, 664
    rows_top = [
        ("Subject", "Rudra Narapogu", 0.55),
        ("Role", "AI Automation & Agentic AI Developer", 0.64),
        ("Origin", "Khammam, Telangana, India", 0.73),
        ("Education", "B.Tech CSE (Data Science) · '28", 0.82),
        ("Leadership", "Google Ambassador · GFG Mantri", 0.91),
        ("Status", "Freelancing + Building + Shipping", 1.00),
    ]
    y = 164
    for k, v, d in rows_top:
        out.append(hero_row(rx, y, k, v, rw, d, t))
        y += 19.5

    out.append(hero_divider(rx, y + 4, "Stack", rw, 1.12, t))
    y += 23
    rows_stack = [
        ("AI.Auto", "n8n, LLMs, RAG, OCR, Voice AI", 1.20),
        ("Core.Lang", "Python, Java, JavaScript, TypeScript, C", 1.29),
        ("Core.Web", "React, Django, Node.js, Tailwind", 1.38),
        ("Core.Data", "MySQL, PostgreSQL, SQLite, PL/pgSQL", 1.47),
        ("Core.Infra", "Docker, AWS, Git, REST APIs, Socket.IO", 1.56),
    ]
    for k, v, d in rows_stack:
        out.append(hero_row(rx, y, k, v, rw, d, t, key_color=t["TERTIARY"]))
        y += 19.5

    out.append(hero_divider(rx, y + 4, "Connect", rw, 1.68, t))
    y += 23
    rows_conn = [
        ("Grid.Mail", "narapogurudra@gmail.com", 1.76),
        ("Grid.Web", "rudranarapogu.github.io/RudraPortfolio", 1.85),
        ("Grid.LinkedIn", "in/rudranarapogu", 1.94),
        ("Grid.GitHub", "@RudraNarapogu", 2.03),
        ("Grid.IG", "@buildwith.rudra", 2.12),
    ]
    for k, v, d in rows_conn:
        out.append(hero_row(rx, y, k, v, rw, d, t, key_color=t["SECONDARY"]))
        y += 19.5

    # Quote chip + bottom blinking prompt (zero overlap with Connect rows!)
    out.append(
        f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur="0.45s" begin="2.30s" fill="freeze"/>'
        f'<rect x="{rx}" y="524" width="{rw}" height="28" rx="5" fill="{t["QUOTE_BG"]}"/>'
        f'<line x1="{rx}" y1="524" x2="{rx}" y2="552" stroke="{t["PRIMARY"]}" stroke-width="2.5"/>'
        f'<text x="{rx + 12}" y="542" font-size="11.5" font-style="italic" fill="{t["MUTED"]}">'
        f'"I don\'t just build applications — I build systems that make work smarter."</text>'
        f'</g>'
    )
    out.append(
        f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur="0.4s" begin="2.48s" fill="freeze"/>'
        f'<text x="{rx}" y="575" font-size="12.5" fill="{t["MUTED"]}">'
        f'<tspan fill="{t["PRIMARY"]}">&#9656;</tspan> Scroll for live metrics, snake &amp; shipped systems &#8595; '
        f'<tspan fill="{t["PRIMARY"]}">&#9608;<animate attributeName="fill-opacity" values="1;0;1" dur="1.05s" repeatCount="indefinite"/></tspan>'
        f'</text></g>'
    )

    out.extend([
        "</g>",
        f'<rect x="3" y="3" width="{W - 6}" height="{H - 6}" rx="17" fill="none" stroke="url(#{p}_accent)" stroke-width="2.8" opacity="0.45" filter="url(#{theme_name}_glow8)"/>',
        f'<rect x="3" y="3" width="{W - 6}" height="{H - 6}" rx="17" fill="none" stroke="url(#{p}_accent)" stroke-width="1.6"/>',
        "</svg>",
    ])
    return "".join(out)


def build_stack(theme_name):
    """4-column Tech Stack & AI Automation Capabilities Matrix."""
    t = THEMES[theme_name]
    W, H = 1180, 200
    p = f"stack_{theme_name}"
    cols = [
        ("01 // AI & AUTO", t["PRIMARY"], ["n8n", "LLMs", "RAG", "OCR", "AI Agents", "Voice AI", "Prompts", "Groq"]),
        ("02 // LANGUAGES", t["TERTIARY"], ["Python", "Java", "JavaScript", "TypeScript", "C", "SQL", "PL/pgSQL"]),
        ("03 // WEB & APIS", t["SECONDARY"], ["React", "Django", "Node.js", "Express", "Tailwind", "Prisma", "Socket.IO", "REST"]),
        ("04 // DATA & CLOUD", t["PRIMARY"], ["MySQL", "PostgreSQL", "SQLite", "Docker", "AWS", "Git", "GitHub", "Linux"]),
    ]

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'font-family="{FONT}" role="img" aria-label="Tech Stack and AI Capabilities">',
        "<defs>",
        animated_border_defs(p, t),
        "</defs>",
        f'<rect width="{W}" height="{H}" rx="12" fill="{t["BG"]}"/>',
        f'<text x="9" y="20" font-size="11.5" letter-spacing="2.2" font-weight="700" fill="{t["PRIMARY"]}">TECH.MATRIX</text>',
        f'<text x="130" y="20" font-size="10.5" fill="{t["DIM"]}">./stack.sh --capabilities</text>',
        f'<text x="{W - 9}" y="20" text-anchor="end" font-size="10" fill="{t["MUTED"]}">4 domains · production toolkit</text>',
        f'<line x1="5" y1="30" x2="{W - 5}" y2="30" stroke="url(#{p}_accent)" stroke-width="1.5" opacity="0.78"/>',
    ]

    gap = 12
    cw = (W - 10 - gap * 3) / 4
    for i, (title, accent, items) in enumerate(cols):
        cx = 5 + i * (cw + gap)
        cy = 44
        ch = 146
        b = 0.15 + i * 0.12
        out.append(
            f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur="0.45s" begin="{b:.2f}s" fill="freeze"/>'
            f'<rect x="{cx:.1f}" y="{cy}" width="{cw:.1f}" height="{ch}" rx="11" fill="{t["PANEL"]}" stroke="{t["LINE"]}"/>'
            f'<rect x="{cx:.1f}" y="{cy}" width="{cw:.1f}" height="3" rx="1.5" fill="{accent}" opacity="0.85"/>'
            f'<text x="{cx + 16:.1f}" y="{cy + 27}" font-size="10.5" font-weight="700" letter-spacing="1.2" fill="{accent}">{esc(title)}</text>'
            f'<line x1="{cx + 16:.1f}" y1="{cy + 37}" x2="{cx + cw - 16:.1f}" y2="{cy + 37}" stroke="{t["LINE"]}"/>'
        )
        # Flow pills neatly inside column
        px = cx + 16
        py = cy + 50
        max_px = cx + cw - 14
        for item in items:
            pw = max(52, len(item) * 6.8 + 18)
            if px + pw > max_px:
                px = cx + 16
                py += 30
            out.append(
                f'<rect x="{px:.1f}" y="{py}" width="{pw:.1f}" height="22" rx="6" fill="{t["PILL_BG"]}" stroke="{t["PILL_STROKE"]}"/>'
                f'<circle cx="{px + 9:.1f}" cy="{py + 11}" r="2" fill="{accent}"/>'
                f'<text x="{px + 15.5:.1f}" y="{py + 14.5}" font-size="10" font-weight="600" fill="{t["TEXT"]}">{esc(item)}</text>'
            )
            px += pw + 6
        out.append("</g>")

    out.append("</svg>")
    return "".join(out)


def build_journey(theme_name):
    """Dual-column Experience Timeline + Active Automation Systems & Leadership card."""
    t = THEMES[theme_name]
    W, H = 1180, 344
    p = f"journey_{theme_name}"
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'font-family="{FONT}" role="img" aria-label="Experience, Automation Systems and Leadership">',
        "<defs>",
        animated_border_defs(p, t),
        "</defs>",
        f'<rect width="{W}" height="{H}" rx="12" fill="{t["BG"]}"/>',
        f'<text x="9" y="20" font-size="11.5" letter-spacing="2.2" font-weight="700" fill="{t["PRIMARY"]}">RUNTIME.LOG</text>',
        f'<text x="130" y="20" font-size="10.5" fill="{t["DIM"]}">./history.sh --experience --impact</text>',
        f'<text x="{W - 9}" y="20" text-anchor="end" font-size="10" fill="{t["MUTED"]}">experience · automation · community</text>',
        f'<line x1="5" y1="30" x2="{W - 5}" y2="30" stroke="url(#{p}_accent)" stroke-width="1.5" opacity="0.78"/>',
    ]

    # Left Card: Experience Timeline
    lx, ly, lw, lh = 5, 44, 578, 288
    out.append(
        f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="12" fill="{t["PANEL"]}" stroke="{t["CARD_STROKE"]}"/>'
        f'<rect x="{lx}" y="{ly}" width="{lw}" height="32" rx="12" fill="{t["BAR"]}"/>'
        f'<rect x="{lx}" y="{ly + 18}" width="{lw}" height="14" fill="{t["BAR"]}"/>'
        f'<line x1="{lx}" y1="{ly + 32}" x2="{lx + lw}" y2="{ly + 32}" stroke="{t["LINE"]}"/>'
        f'<text x="{lx + 16}" y="{ly + 20}" font-size="10.5" font-weight="700" fill="{t["PRIMARY"]}">&#9679; EXPERIENCE.TIMELINE</text>'
        f'<text x="{lx + lw - 16}" y="{ly + 20}" text-anchor="end" font-size="9.5" fill="{t["DIM"]}">git log --roles</text>'
    )

    # Vertical timeline spine
    spine_x = lx + 30
    out.append(f'<line x1="{spine_x}" y1="{ly + 66}" x2="{spine_x}" y2="{ly + 240}" stroke="{t["LINE"]}" stroke-width="2"/>')

    roles = [
        ("Freelance AI Automation Developer", "Self-Employed · Jan 2025 – Present", "n8n workflows, OCR pipelines, AI voice agents, CRM & invoice ops", t["PRIMARY"], True),
        ("Full Stack Developer Intern", "Crimson Innovative Technologies Pvt. Ltd.", "Employee Task Management modules with Django, JS & MySQL", t["TERTIARY"], False),
        ("Data Science & ML Intern", "Upskill Campus", "Exploratory Data Analysis, preprocessing & ML model evaluation", t["SECONDARY"], False),
    ]
    ry = ly + 66
    for idx, (title, org, desc, col, active) in enumerate(roles):
        b = 0.25 + idx * 0.18
        pulse = (
            f'<circle cx="{spine_x}" cy="{ry}" r="9" fill="{col}" opacity="0.25">'
            f'<animate attributeName="r" values="6;13;6" dur="2.2s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0.35;0.05;0.35" dur="2.2s" repeatCount="indefinite"/></circle>'
            if active else ""
        )
        out.append(
            f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur="0.45s" begin="{b:.2f}s" fill="freeze"/>'
            f'{pulse}'
            f'<circle cx="{spine_x}" cy="{ry}" r="5" fill="{col}"/>'
            f'<text x="{lx + 52}" y="{ry + 1}" font-size="13.5" font-weight="700" fill="{t["TEXT"]}">{esc(title)}</text>'
            f'<text x="{lx + 52}" y="{ry + 18}" font-size="10.5" fill="{col}">{esc(org)}</text>'
            f'<text x="{lx + 52}" y="{ry + 35}" font-size="10.5" fill="{t["MUTED"]}">{esc(desc)}</text>'
            f'</g>'
        )
        if idx < 2:
            out.append(f'<line x1="{lx + 52}" y1="{ry + 50}" x2="{lx + lw - 22}" y2="{ry + 50}" stroke="{t["LINE"]}"/>')
        ry += 74

    # Right Card: Automation Systems + Leadership
    rx, rly, rw, rh = 597, 44, 578, 288
    out.append(
        f'<rect x="{rx}" y="{rly}" width="{rw}" height="{rh}" rx="12" fill="{t["PANEL"]}" stroke="{t["CARD_STROKE_ALT"]}"/>'
        f'<rect x="{rx}" y="{rly}" width="{rw}" height="32" rx="12" fill="{t["BAR"]}"/>'
        f'<rect x="{rx}" y="{rly + 18}" width="{rw}" height="14" fill="{t["BAR"]}"/>'
        f'<line x1="{rx}" y1="{rly + 32}" x2="{rx + rw}" y2="{rly + 32}" stroke="{t["LINE"]}"/>'
        f'<text x="{rx + 16}" y="{rly + 20}" font-size="10.5" font-weight="700" fill="{t["TERTIARY"]}">&#9679; APPLIED.AUTOMATION &amp; LEADERSHIP</text>'
        f'<text x="{rx + rw - 16}" y="{rly + 20}" text-anchor="end" font-size="9.5" fill="{t["DIM"]}">live systems</text>'
    )

    autos = [
        ("AI Telegram OCR", "Image-to-structured-data via OCR & AI", "OCR · n8n", t["PRIMARY"]),
        ("AI Voice Agent", "Conversational AI for customer ops", "VOICE · LLM", t["TERTIARY"]),
        ("Hospital Automation", "Automating repetitive clinic admin ops", "OPS · API", t["SECONDARY"]),
        ("Business Suite", "Invoice, CRM, Email, WhatsApp & leads", "END-TO-END", t["PRIMARY"]),
    ]
    ay = rly + 48
    for idx, (name, desc, tag, col) in enumerate(autos):
        b = 0.25 + idx * 0.14
        row_x = rx + 16 + (idx % 2) * 278
        row_y = ay + (idx // 2) * 68
        out.append(
            f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur="0.4s" begin="{b:.2f}s" fill="freeze"/>'
            f'<rect x="{row_x}" y="{row_y}" width="268" height="58" rx="8" fill="{t["PANEL_ALT"]}" stroke="{t["LINE"]}"/>'
            f'<rect x="{row_x}" y="{row_y}" width="3" height="58" rx="1.5" fill="{col}"/>'
            f'<text x="{row_x + 12}" y="{row_y + 20}" font-size="11.5" font-weight="700" fill="{t["TEXT"]}">{esc(name)}</text>'
            f'<text x="{row_x + 256}" y="{row_y + 19}" text-anchor="end" font-size="8.2" font-weight="700" fill="{col}">{esc(tag)}</text>'
            f'<text x="{row_x + 12}" y="{row_y + 39}" font-size="9.5" fill="{t["MUTED"]}">{esc(desc[:40])}</text>'
            f'</g>'
        )

    # Leadership & Community section at bottom of right panel
    lby = rly + 194
    out.append(f'<line x1="{rx + 16}" y1="{lby}" x2="{rx + rw - 16}" y2="{lby}" stroke="{t["LINE"]}"/>')
    out.append(f'<text x="{rx + 16}" y="{lby + 20}" font-size="9.5" letter-spacing="1.5" font-weight="700" fill="{t["SECONDARY"]}">LEADERSHIP &amp; COMMUNITY</text>')

    badges = [
        ("Google Student Ambassador '26", t["PRIMARY"], 16, lby + 32, 206),
        ("GFG Campus Mantri '26", t["TERTIARY"], 230, lby + 32, 162),
        ("GDG Community Member", t["SECONDARY"], 400, lby + 32, 160),
    ]
    for label, col, ox, oy, bw in badges:
        out.append(
            f'<rect x="{rx + ox}" y="{oy}" width="{bw}" height="24" rx="12" fill="{t["PILL_BG"]}" stroke="{col}" stroke-opacity="0.5"/>'
            f'<text x="{rx + ox + bw / 2:.1f}" y="{oy + 15.5}" text-anchor="middle" font-size="9.5" font-weight="700" fill="{t["TEXT"]}">{esc(label)}</text>'
        )

    # Currently exploring ticker
    out.append(
        f'<text x="{rx + 16}" y="{lby + 78}" font-size="10" fill="{t["MUTED"]}">'
        f'<tspan fill="{t["PRIMARY"]}" font-weight="700">EXPLORING &#9656; </tspan>'
        f'Agentic Workflows · RAG · System Design · Distributed Systems · Granite Marketplace</text>'
    )

    out.append("</svg>")
    return "".join(out)


def main():
    os.makedirs("assets", exist_ok=True)
    for theme in ("dark", "light"):
        hero = build_hero(theme)
        with open(f"{theme}.svg", "w", encoding="utf-8") as f:
            f.write(hero)
        print(f"wrote {theme}.svg ({len(hero) // 1024}KB)")

        stack = build_stack(theme)
        with open(f"assets/stack-{theme}.svg", "w", encoding="utf-8") as f:
            f.write(stack)
        print(f"wrote assets/stack-{theme}.svg ({len(stack) // 1024}KB)")

        journey = build_journey(theme)
        with open(f"assets/journey-{theme}.svg", "w", encoding="utf-8") as f:
            f.write(journey)
        print(f"wrote assets/journey-{theme}.svg ({len(journey) // 1024}KB)")


if __name__ == "__main__":
    main()
