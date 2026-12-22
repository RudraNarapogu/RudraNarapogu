#!/usr/bin/env python3
"""
Generate animated, theme-matched project cards (projects.svg / projects-light.svg).

Palette: Obsidian Signal (dark) & Editorial Paper (light)
  - Emerald (#10B981 / #059669)
  - Amber   (#F59E0B / #D97706)
  - Sky     (#38BDF8 / #0284C7)
"""
import base64
import html
import json
import math
import os
import sys
from datetime import datetime, timezone

THEMES = {
    "dark": {
        "BG": "#0B0F17",
        "PANEL": "#0F1623",
        "PANEL_BAR": "#0D1320",
        "PRIMARY": "#10B981",
        "SECONDARY": "#F59E0B",
        "TERTIARY": "#38BDF8",
        "TEXT": "#F8FAFC",
        "MUTED": "#94A3B8",
        "DIM": "#475569",
        "STROKE": "rgba(16,185,129,0.28)",
        "STROKE_HI": "rgba(16,185,129,0.58)",
        "STROKE_LO": "rgba(16,185,129,0.20)",
        "BARLINE": "rgba(255,255,255,0.08)",
        "RING_BG": "rgba(148,163,184,0.14)",
        "PILL_BG": "rgba(16,185,129,0.12)",
        "PILL_STROKE": "rgba(16,185,129,0.42)",
        "PILL_TEXT": "#34D399",
        "MONO_BG": "#11221D",
        "MONO_STROKE": "rgba(16,185,129,0.55)",
        "MONO_TX": "#34D399",
        "DONUT": ["#10B981", "#38BDF8", "#F59E0B", "#A78BFA", "#64748B"],
    },
    "light": {
        "BG": "#F8FAFC",
        "PANEL": "#FFFFFF",
        "PANEL_BAR": "#F1F5F9",
        "PRIMARY": "#059669",
        "SECONDARY": "#D97706",
        "TERTIARY": "#0284C7",
        "TEXT": "#0F172A",
        "MUTED": "#475569",
        "DIM": "#94A3B8",
        "STROKE": "rgba(5,150,105,0.28)",
        "STROKE_HI": "rgba(5,150,105,0.58)",
        "STROKE_LO": "rgba(5,150,105,0.20)",
        "BARLINE": "rgba(15,23,42,0.08)",
        "RING_BG": "rgba(100,116,139,0.18)",
        "PILL_BG": "rgba(5,150,105,0.08)",
        "PILL_STROKE": "rgba(5,150,105,0.36)",
        "PILL_TEXT": "#047857",
        "MONO_BG": "#ECFDF5",
        "MONO_STROKE": "rgba(5,150,105,0.45)",
        "MONO_TX": "#047857",
        "DONUT": ["#059669", "#0284C7", "#D97706", "#7C3AED", "#64748B"],
    },
}

W = 1180
CARD_W = 578
CARD_H = 214
GAP = 14
MARGIN = 5
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"


def esc(s):
    return html.escape(str(s), quote=True)


def rel_time(iso):
    if not iso:
        return "active"
    try:
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        d = datetime.now(timezone.utc) - dt
        if d.days < 0:
            return "today"
        if d.days > 365:
            return f"{d.days // 365}y ago"
        if d.days > 30:
            return f"{d.days // 30}mo ago"
        if d.days > 0:
            return f"{d.days}d ago"
        h = d.seconds // 3600
        return f"{h}h ago" if h else "just now"
    except Exception:
        return "active"


def load_logo_b64(path):
    if not path:
        return None
    for base in ("logos", "."):
        p = os.path.join(base, path)
        if os.path.exists(p):
            ext = os.path.splitext(p)[1].lower().lstrip(".")
            mime = {
                "png": "image/png",
                "svg": "image/svg+xml",
                "jpg": "image/jpeg",
                "jpeg": "image/jpeg",
                "webp": "image/webp",
            }.get(ext, "image/png")
            with open(p, "rb") as f:
                return f"data:{mime};base64," + base64.b64encode(f.read()).decode()
    return None


def wrap_text(s, max_chars=48, max_lines=2):
    words = s.split()
    lines, cur = [], ""
    for w in words:
        cand = (cur + " " + w).strip()
        if len(cand) <= max_chars:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
            if len(lines) == max_lines:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    used_words = sum(len(ln.split()) for ln in lines)
    if used_words < len(words) and lines:
        lines[-1] = lines[-1][: max_chars - 1].rstrip(" ,.;:") + "…"
    return lines


def mono_glyph(idx, col):
    """Crisp geometric SVG icons for each project slot (zero external deps)."""
    icons = [
        # Neural/Memory nodes (Deal Intelligence)
        f'<circle cx="12" cy="12" r="2.2" fill="{col}"/>'
        f'<circle cx="5.5" cy="7" r="1.6" fill="{col}" opacity="0.8"/>'
        f'<circle cx="18.5" cy="7" r="1.6" fill="{col}" opacity="0.8"/>'
        f'<circle cx="6.5" cy="18" r="1.6" fill="{col}" opacity="0.8"/>'
        f'<circle cx="17.5" cy="18" r="1.6" fill="{col}" opacity="0.8"/>'
        f'<path d="M12 12L5.5 7M12 12L18.5 7M12 12L6.5 18M12 12L17.5 18" stroke="{col}" stroke-width="1.2" opacity="0.7"/>',
        # Ledger bars (PayTrack)
        f'<rect x="4" y="5" width="16" height="14" rx="2" fill="none" stroke="{col}" stroke-width="1.4"/>'
        f'<line x1="7.5" y1="9.5" x2="16.5" y2="9.5" stroke="{col}" stroke-width="1.4" stroke-linecap="round"/>'
        f'<line x1="7.5" y1="13" x2="13.5" y2="13" stroke="{col}" stroke-width="1.4" stroke-linecap="round"/>'
        f'<circle cx="16" cy="14.5" r="1.5" fill="{col}"/>',
        # Gear / Wrench (MekaNik)
        f'<circle cx="12" cy="12" r="4" fill="none" stroke="{col}" stroke-width="1.6"/>'
        f'<path d="M12 4v2.5M12 17.5V20M4 12h2.5M17.5 12H20M6.3 6.3l1.8 1.8M15.9 15.9l1.8 1.8M17.7 6.3l-1.8 1.8M8.1 15.9l-1.8 1.8" stroke="{col}" stroke-width="1.5" stroke-linecap="round"/>',
        # Aperture (Aura Studio)
        f'<circle cx="12" cy="12" r="7.5" fill="none" stroke="{col}" stroke-width="1.4"/>'
        f'<circle cx="12" cy="12" r="3" fill="none" stroke="{col}" stroke-width="1.4"/>'
        f'<path d="M12 4.5l3 5.2M18.5 8.2l-6 0M18.5 15.8l-3-5.2M12 19.5l-3-5.2M5.5 15.8l6 0M5.5 8.2l3 5.2" stroke="{col}" stroke-width="1.1" opacity="0.7"/>',
        # Ticket / Stadium (IPL Booking)
        f'<path d="M4 9a2 2 0 012-2h12a2 2 0 012 2v1.5a1.5 1.5 0 000 3V15a2 2 0 01-2 2H6a2 2 0 01-2-2v-1.5a1.5 1.5 0 000-3V9z" fill="none" stroke="{col}" stroke-width="1.4"/>'
        f'<line x1="10" y1="8" x2="10" y2="16" stroke="{col}" stroke-width="1.2" stroke-dasharray="2 2"/>',
        # Analytics Wave (Agri Yield ML)
        f'<path d="M4 18h16M5 14l4-4 3.5 3L18 7" fill="none" stroke="{col}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<circle cx="18" cy="7" r="1.8" fill="{col}"/>',
    ]
    return icons[idx % len(icons)]


def donut_segments(languages, cx, cy, r, begin, t):
    total = sum(languages.values()) or 1
    entries = [(k, v) for k, v in sorted(languages.items(), key=lambda kv: -kv[1]) if v / total >= 0.01][:3]
    if not entries:
        entries = sorted(languages.items(), key=lambda kv: -kv[1])[:1]
    other = total - sum(v for _, v in entries)
    if other > 0 and other / total >= 0.02 and len(entries) < 3:
        entries.append(("Other", other))
    C = 2 * math.pi * r
    out, legend = [], []
    offset = 0.0
    delay = begin
    for i, (lang, v) in enumerate(entries):
        frac = v / total
        seg = max(frac * C, 1.5)
        col = t["DONUT"][i % len(t["DONUT"])]
        out.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{col}" stroke-width="8.5" '
            f'stroke-dasharray="{seg:.2f} {C - seg:.2f}" stroke-dashoffset="{-offset:.2f}" '
            f'transform="rotate(-90 {cx} {cy})" opacity="0">'
            f'<animate attributeName="opacity" from="0" to="1" dur="0.01s" begin="{delay:.2f}s" fill="freeze"/>'
            f'<animate attributeName="stroke-dasharray" from="0 {C:.2f}" to="{seg:.2f} {C - seg:.2f}" '
            f'dur="0.65s" begin="{delay:.2f}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.3 0 0.2 1"/>'
            f'</circle>'
        )
        legend.append((lang, frac, col))
        offset += seg
        delay += 0.16
    return "".join(out), legend


def card(p, x, y, idx, t):
    b = 0.22 + idx * 0.14
    repo = p.get("repo", "").strip().replace("https://github.com/", "").replace("http://github.com/", "").rstrip("/")
    href = f"https://github.com/{esc(repo)}"
    short_repo = repo if len(repo) <= 38 else repo[:35] + "…"
    accent_cycle = [t["PRIMARY"], t["TERTIARY"], t["SECONDARY"]]
    slot_accent = accent_cycle[idx % 3]

    days = 999
    try:
        dt = datetime.fromisoformat(p.get("pushed_at", "").replace("Z", "+00:00"))
        days = (datetime.now(timezone.utc) - dt).days
    except Exception:
        pass
    if days <= 30:
        status_dot = (
            f'<circle cx="{CARD_W - 20}" cy="18" r="4.2" fill="{t["PRIMARY"]}">'
            f'<animate attributeName="opacity" values="1;0.25;1" dur="1.8s" repeatCount="indefinite"/></circle>'
        )
    else:
        status_dot = f'<circle cx="{CARD_W - 20}" cy="18" r="3.8" fill="{t["TERTIARY"]}" opacity="0.72"/>'

    parts = [
        f'<a href="{href}" target="_blank">',
        f'<g opacity="0" transform="translate({x},{y})">',
        f'<animate attributeName="opacity" from="0" to="1" dur="0.5s" begin="{b:.2f}s" fill="freeze"/>',
        f'<rect width="{CARD_W}" height="{CARD_H}" rx="12" fill="{t["PANEL"]}" stroke="{t["STROKE"]}">'
        f'<animate attributeName="stroke" values="{t["STROKE_LO"]};{t["STROKE_HI"]};{t["STROKE_LO"]}" '
        f'dur="4.8s" begin="{b + idx * 0.6:.2f}s" repeatCount="indefinite"/></rect>',
        f'<rect width="{CARD_W}" height="36" rx="12" fill="{t["PANEL_BAR"]}"/>',
        f'<rect y="20" width="{CARD_W}" height="16" fill="{t["PANEL_BAR"]}"/>',
        f'<line x1="0" y1="36" x2="{CARD_W}" y2="36" stroke="{t["BARLINE"]}"/>',
        f'<text x="16" y="23" font-size="12.5" font-weight="600" fill="{t["MUTED"]}">'
        f'<tspan fill="{slot_accent}">&#9679;</tspan> {esc(short_repo)}</text>',
        status_dot,
    ]

    # Left floating icon badge
    float_anim = (
        f'<animateTransform attributeName="transform" type="translate" '
        f'values="0 0; 0 -2.5; 0 0" dur="5s" begin="{b + idx * 0.5:.2f}s" '
        f'repeatCount="indefinite" calcMode="spline" keyTimes="0;0.5;1" '
        f'keySplines="0.4 0 0.6 1;0.4 0 0.6 1"/>'
    )
    logo = p.get("_logo_b64")
    if logo:
        parts.append(f'<g>{float_anim}<image x="16" y="54" width="44" height="44" href="{logo}" preserveAspectRatio="xMidYMid meet"/></g>')
    else:
        parts.append(
            f'<g>{float_anim}'
            f'<rect x="16" y="54" width="44" height="44" rx="10" fill="{t["MONO_BG"]}" stroke="{t["MONO_STROKE"]}"/>'
            f'<g transform="translate(26,64)">{mono_glyph(idx, slot_accent)}</g>'
            f'</g>'
        )

    # Index tag + name + blinking cursor
    name = esc(p.get("name", "unnamed"))
    parts.append(
        f'<text x="74" y="76" font-size="20.5" font-weight="700" fill="{t["TEXT"]}">'
        f'<tspan font-size="14" fill="{slot_accent}">0{idx + 1}/ </tspan>{name}'
        f'<tspan fill="{t["PRIMARY"]}">_<animate attributeName="opacity" values="1;0;1" dur="1.2s" '
        f'begin="{b + 0.4:.2f}s" repeatCount="indefinite"/></tspan></text>'
    )

    # Description (large, crisp 13.5px text, max 2 lines, generous gutter before donut legend)
    for i, line in enumerate(wrap_text(p.get("description", ""), 35)):
        parts.append(f'<text x="74" y="{102 + i * 20}" font-size="13.5" fill="{t["MUTED"]}">{esc(line)}</text>')

    # Tag pills (readable 12px)
    tx = 74
    for tag in (p.get("tags") or [])[:3]:
        tw = len(tag) * 7.8 + 20
        parts.append(
            f'<rect x="{tx}" y="142" width="{tw:.0f}" height="24" rx="12" fill="{t["PILL_BG"]}" stroke="{t["PILL_STROKE"]}"/>'
            f'<text x="{tx + tw / 2:.0f}" y="158.5" text-anchor="middle" font-size="12" font-weight="600" fill="{t["PILL_TEXT"]}">{esc(tag)}</text>'
        )
        tx += tw + 8

    # Bottom metadata row (readable 13px)
    stars = p.get("stars", 0)
    homepage = p.get("homepage") or ""
    live_badge = f'<tspan fill="{t["PRIMARY"]}" dx="14" font-weight="700">&#9656; LIVE</tspan>' if homepage else ""
    parts.append(
        f'<text x="74" y="192" font-size="13" fill="{t["MUTED"]}">'
        f'<tspan fill="{t["SECONDARY"]}">&#9733;</tspan> {stars}'
        f'<tspan fill="{t["DIM"]}" dx="14">updated {rel_time(p.get("pushed_at"))}</tspan>'
        f'{live_badge}</text>'
    )

    # Language donut chart (bigger & clearer)
    langs = p.get("languages") or {}
    if langs:
        cx, cy, r = CARD_W - 56, CARD_H // 2 + 12, 30
        segs, legend = donut_segments(langs, cx, cy, r, b + 0.25, t)
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["RING_BG"]}" stroke-width="9"/>')
        parts.append(segs)
        top = legend[0]
        parts.append(
            f'<text x="{cx}" y="{cy + 4.5}" text-anchor="middle" font-size="12.5" font-weight="700" fill="{t["TEXT"]}">'
            f'{top[1] * 100:.0f}%</text>'
        )
        lang_aliases = {
            "JavaScript": "JS",
            "TypeScript": "TS",
            "Dockerfile": "Docker",
            "PLpgSQL": "PL/pgSQL",
        }
        dot_x = cx - r - 110
        text_x = dot_x + 12
        ly = cy - 22
        for lang, frac, col in legend[:3]:
            lbl = lang_aliases.get(lang, lang)
            if len(lbl) > 9:
                lbl = lbl[:8] + "…"
            parts.append(f'<circle cx="{dot_x}" cy="{ly}" r="3.8" fill="{col}"/>')
            parts.append(f'<text x="{text_x}" y="{ly + 4}" font-size="11.5" font-weight="600" fill="{t["MUTED"]}">{esc(lbl)} {frac * 100:.0f}%</text>')
            ly += 21

    parts.append("</g></a>")
    return "".join(parts)


def build(projects, theme="dark"):
    t = THEMES[theme]
    rows = math.ceil(len(projects) / 2)
    H = 62 + rows * (CARD_H + GAP) + MARGIN
    gid = f"proj_acc_{theme}"
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'font-family="{FONT}" role="img" aria-label="Featured Projects by Rudra Narapogu">',
        f'<rect width="{W}" height="{H}" rx="12" fill="{t["BG"]}"/>',
        f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{t["PRIMARY"]}"><animate attributeName="stop-color" '
        f'values="{t["PRIMARY"]};{t["TERTIARY"]};{t["SECONDARY"]};{t["PRIMARY"]}" dur="10s" repeatCount="indefinite"/></stop>'
        f'<stop offset="1" stop-color="{t["SECONDARY"]}"><animate attributeName="stop-color" '
        f'values="{t["SECONDARY"]};{t["PRIMARY"]};{t["TERTIARY"]};{t["SECONDARY"]}" dur="10s" repeatCount="indefinite"/></stop>'
        f'</linearGradient></defs>',
        f'<text x="{MARGIN + 5}" y="26" font-size="16" letter-spacing="2.2" font-weight="700" fill="{t["PRIMARY"]}">SHIPPED.SYSTEMS</text>',
        f'<text x="{MARGIN + 224}" y="26" font-size="13" fill="{t["DIM"]}">./projects.sh --featured --live</text>',
        f'<text x="{W - MARGIN - 5}" y="26" text-anchor="end" font-size="12.5" fill="{t["MUTED"]}">'
        f'<tspan fill="{t["PRIMARY"]}">&#9679;</tspan> {len(projects)} repositories · click any card</text>',
        f'<line x1="{MARGIN}" y1="38" x2="{W - MARGIN}" y2="38" stroke="url(#{gid})" stroke-width="1.8" opacity="0.8"/>',
    ]
    for i, p in enumerate(projects):
        x = MARGIN + (i % 2) * (CARD_W + GAP + 4)
        y = 52 + (i // 2) * (CARD_H + GAP)
        out.append(card(p, x, y, i, t))
    out.append("</svg>")
    return "".join(out)


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else "merged.json"
    outdir = sys.argv[2] if len(sys.argv) > 2 else "."
    os.makedirs(outdir, exist_ok=True)
    with open(src, encoding="utf-8") as f:
        projects = json.load(f)
    for p in projects:
        p["_logo_b64"] = load_logo_b64(p.get("logo"))
    for theme, fname in (("dark", "projects.svg"), ("light", "projects-light.svg")):
        svg = build(projects, theme)
        path = os.path.join(outdir, fname)
        with open(path, "w", encoding="utf-8") as f:
            f.write(svg)
        print(f"wrote {path}: {theme}, {len(projects)} projects, {len(svg) // 1024}KB")
