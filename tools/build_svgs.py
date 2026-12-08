"""Generate the custom SVGs used by the profile README.

    python tools/build_svgs.py                       # uses tools/fonts/*.woff2
    python tools/build_svgs.py --ttf Inter.ttf JetBrainsMono.ttf   # re-subset fonts first

Fonts: Inter and JetBrains Mono (SIL Open Font License 1.1), subset to the
characters used here and embedded as base64 so the SVGs render identically
everywhere (an <img> SVG cannot load external fonts).
"""

import base64
import io
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "tools" / "fonts"
OUT = ROOT / "assets"

CHARS = "".join(chr(c) for c in range(0x20, 0x7F)) + "·—–→❯▌•’“”…↗✓"

# name -> (source font, axis location)
FACES = {
    "inter-400": ("inter", {"wght": 400, "opsz": 14}),
    "inter-500": ("inter", {"wght": 500, "opsz": 14}),
    "inter-600": ("inter", {"wght": 600, "opsz": 28}),
    "inter-700": ("inter", {"wght": 700, "opsz": 32}),
    "mono-400": ("mono", {"wght": 400}),
    "mono-500": ("mono", {"wght": 500}),
}


# --------------------------------------------------------------------------- fonts
def subset_fonts(inter_ttf, mono_ttf):
    from fontTools.subset import Options, Subsetter
    from fontTools.varLib.instancer import instantiateVariableFont

    FONTS.mkdir(parents=True, exist_ok=True)
    src = {"inter": inter_ttf, "mono": mono_ttf}
    for name, (fam, loc) in FACES.items():
        f = TTFont(src[fam])
        f = instantiateVariableFont(f, loc)
        opts = Options()
        opts.flavor = "woff2"
        opts.layout_features = ["kern", "liga", "calt"]
        opts.name_IDs = []
        opts.hinting = False
        s = Subsetter(opts)
        s.populate(text=CHARS)
        s.subset(f)
        f.flavor = "woff2"
        f.save(FONTS / f"{name}.woff2")
        print("subset", name, (FONTS / f"{name}.woff2").stat().st_size, "bytes")


_metrics = {}


def width(text, face, size, spacing=0.0):
    """Advance width of `text` in px (no kerning, close enough for layout)."""
    if face not in _metrics:
        f = TTFont(io.BytesIO((FONTS / f"{face}.woff2").read_bytes()))
        _metrics[face] = (f.getBestCmap(), f["hmtx"].metrics, f["head"].unitsPerEm)
    cmap, hmtx, upm = _metrics[face]
    units = sum(hmtx[cmap.get(ord(ch), ".notdef")][0] for ch in text)
    return units * size / upm + spacing * max(len(text) - 1, 0)


def font_css(*faces):
    """Placeholder; write() swaps in fonts subset to the characters the SVG uses."""
    return "".join(f"/*FONT:{face}*/" for face in faces)


def _subset_face(face, text):
    from fontTools.subset import Options, Subsetter

    f = TTFont(io.BytesIO((FONTS / f"{face}.woff2").read_bytes()))
    opts = Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern"]
    opts.name_IDs = []
    opts.hinting = False
    sub = Subsetter(opts)
    sub.populate(text=text + " ")
    sub.subset(f)
    buf = io.BytesIO()
    f.flavor = "woff2"
    f.save(buf)
    fam, weight = face.split("-")
    family = "Inter" if fam == "inter" else "JBMono"
    data = base64.b64encode(buf.getvalue()).decode()
    return (f"@font-face{{font-family:'{family}';font-weight:{weight};"
            f"src:url(data:font/woff2;base64,{data}) format('woff2');}}")


def _embed_fonts(svg):
    import html
    text = "".join(html.unescape(t) for t in re.findall(r">([^<>]+)<", svg))
    return re.sub(r"/\*FONT:([a-z]+-\d+)\*/", lambda m: _subset_face(m.group(1), text), svg)


SANS = "'Inter',-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "'JBMono',ui-monospace,SFMono-Regular,Consolas,monospace"


def write(name, svg):
    OUT.mkdir(exist_ok=True)
    svg = _embed_fonts(svg)
    (OUT / name).write_text(svg, encoding="utf-8", newline="\n")
    print("wrote", name, len(svg.encode()), "bytes")


# --------------------------------------------------------------------------- palette
BG_STOPS = ("#070a14", "#0e1533", "#070a14")
ACCENT = "#8aa4ff"
ACCENT_2 = "#5eead4"
INK = "#e6edf3"
MUTED = "#8b97b5"


def rise(delay, dy=10, dur=0.9):
    """SMIL fade-and-rise entrance (children of an element with opacity="0")."""
    return (f'<animate attributeName="opacity" values="0;1" begin="{delay}s" dur="{dur}s" fill="freeze" '
            f'calcMode="spline" keyTimes="0;1" keySplines=".2 .7 .2 1"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 {dy};0 0" begin="{delay}s" '
            f'dur="{dur}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .7 .2 1"/>')


def card_defs(w, h, uid, tint=ACCENT_2):
    """Shared background: gradient, glow orbs, fading dot grid, hairline border."""
    return f"""
    <linearGradient id="{uid}bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{BG_STOPS[0]}"/><stop offset=".55" stop-color="{BG_STOPS[1]}"/><stop offset="1" stop-color="{BG_STOPS[2]}"/>
    </linearGradient>
    <radialGradient id="{uid}glowA"><stop offset="0" stop-color="#5b6cff" stop-opacity=".45"/><stop offset="1" stop-color="#5b6cff" stop-opacity="0"/></radialGradient>
    <radialGradient id="{uid}glowB"><stop offset="0" stop-color="{tint}" stop-opacity=".16"/><stop offset="1" stop-color="{tint}" stop-opacity="0"/></radialGradient>
    <pattern id="{uid}dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="#ffffff" fill-opacity=".07"/></pattern>
    <radialGradient id="{uid}fade" cx=".5" cy=".5" r=".65"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
    <mask id="{uid}gridmask"><rect width="{w}" height="{h}" fill="url(#{uid}fade)"/></mask>
    <linearGradient id="{uid}topline" x1="0" x2="1"><stop offset="0" stop-color="{ACCENT}" stop-opacity="0"/><stop offset=".5" stop-color="{ACCENT}" stop-opacity=".9"/><stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></linearGradient>
    <clipPath id="{uid}clip"><rect width="{w}" height="{h}" rx="20"/></clipPath>"""


def card_body(w, h, uid, orbs):
    orb_svg = "".join(
        f"""<circle cx="{x}" cy="{y}" r="{r}" fill="url(#{uid}{g})">
        <animateTransform attributeName="transform" type="translate" values="0 0;{dx} {dy};0 0" dur="{d}s" repeatCount="indefinite"/></circle>"""
        for x, y, r, g, dx, dy, d in orbs
    )
    return f"""
  <g clip-path="url(#{uid}clip)">
    <rect width="{w}" height="{h}" fill="url(#{uid}bg)"/>
    {orb_svg}
    <rect width="{w}" height="{h}" fill="url(#{uid}dots)" mask="url(#{uid}gridmask)"/>
    <rect x="{w*0.15}" y="0" width="{w*0.7}" height="1.5" fill="url(#{uid}topline)">
      <animate attributeName="opacity" values=".35;1;.35" dur="6s" repeatCount="indefinite"/>
    </rect>
  </g>
  <rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="19.5" fill="none" stroke="#ffffff" stroke-opacity=".08"/>"""


# --------------------------------------------------------------------------- hero
def typing_animation(lines, x0, y, size, cycle_per_line=4.6, color=INK, cursor_color=ACCENT):
    """Typewriter that cycles through `lines` using discrete SMIL width steps."""
    char_w = width("M", "mono-400", size)
    n = len(lines)
    total = cycle_per_line * n
    type_t, hold_t, erase_t = 1.9, 1.9, 0.5  # seconds within each slot

    def schedule(i):
        """(time, width) points for line i over the whole cycle."""
        L = len(lines[i])
        start = i * cycle_per_line
        pts = [(0.0, 0.0)]
        for k in range(L + 1):
            pts.append((start + type_t * k / L, k * char_w))
        pts.append((start + type_t + hold_t, L * char_w))
        for k in range(1, L + 1):
            pts.append((start + type_t + hold_t + erase_t * k / L, (L - k) * char_w))
        return pts

    def anim(pts, attr, offset=0.0):
        pts = sorted(set(pts))
        # collapse duplicate times, keep last value
        dedup = {}
        for t, v in pts:
            dedup[round(t / total, 5)] = v
        keys = sorted(dedup)
        if keys[0] != 0:
            keys.insert(0, 0.0)
            dedup[0.0] = 0.0
        vals = ";".join(f"{dedup[k] + offset:.2f}" for k in keys)
        kt = ";".join(f"{k:.5f}" for k in keys)
        return (f'<animate attributeName="{attr}" dur="{total}s" repeatCount="indefinite" '
                f'calcMode="discrete" keyTimes="{kt}" values="{vals}"/>')

    out = []
    cursor_pts = []
    for i, line in enumerate(lines):
        pts = schedule(i)
        lo, hi = i * cycle_per_line, (i + 1) * cycle_per_line
        cursor_pts += [(t, v) for t, v in pts if lo <= t < hi or (i == 0 and t == 0)]
        out.append(f"""
    <clipPath id="type{i}"><rect x="{x0}" y="{y - size}" width="0" height="{size * 1.5}">{anim(pts, "width")}</rect></clipPath>
    <text x="{x0}" y="{y}" clip-path="url(#type{i})" font-family="{MONO}" font-size="{size}" fill="{color}">{escape(line)}</text>""")
    out.append(f"""
    <rect y="{y - size * 0.82}" width="{char_w * 0.55:.1f}" height="{size * 1.05:.1f}" rx="1.5" fill="{cursor_color}" x="{x0}">
      {anim(cursor_pts, "x", offset=x0 + 2)}
      <animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1s" repeatCount="indefinite"/>
    </rect>""")
    return "".join(out)


def hero():
    W, H, u = 1200, 380, "h"
    name = "Abhay Agarwal"
    eyebrow = "SOFTWARE ENGINEER  ·  AI ENGINEER"

    # agent network on the right
    nodes = {
        "agent": (968, 192, 30),
        "LLM": (834, 92, 22),
        "RAG": (1096, 86, 22),
        "TOOLS": (1124, 206, 24),
        "MCP": (1066, 312, 22),
        "MEMORY": (858, 306, 27),
        "EVAL": (796, 198, 22),
    }
    edges = [("agent", k) for k in nodes if k != "agent"] + [
        ("LLM", "RAG"), ("RAG", "TOOLS"), ("TOOLS", "MCP"), ("MEMORY", "EVAL"), ("EVAL", "LLM"), ("MCP", "MEMORY"),
    ]
    edge_svg, pulse_svg = [], []
    for idx, (a, b) in enumerate(edges):
        (x1, y1, _), (x2, y2, _) = nodes[a], nodes[b]
        d = f"M{x1},{y1} L{x2},{y2}"
        spoke = a == "agent"
        edge_svg.append(
            f'<path d="{d}" stroke="{ACCENT}" stroke-opacity="{.32 if spoke else .14}" stroke-width="{1.3 if spoke else 1}"'
            f'{"" if spoke else " stroke-dasharray=\"3 5\""} fill="none"/>'
        )
        dur = 2.2 + (idx % 4) * 0.55
        begin = (idx * 0.37) % 2.5
        rev = idx % 2 == 1
        kp = 'keyPoints="1;0" keyTimes="0;1" calcMode="linear"' if rev else ""
        col = ACCENT_2 if idx % 3 == 0 else "#c7d2fe"
        pulse_svg.append(f"""
      <circle r="{2.8 if spoke else 2.2}" fill="{col}" filter="url(#{u}glow)" opacity="{1 if spoke else .7}">
        <animateMotion dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite" path="{d}" {kp}/>
      </circle>""")

    node_svg = []
    for label, (x, y, r) in nodes.items():
        if label == "agent":
            node_svg.append(f"""
      <circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{ACCENT}" stroke-opacity=".6">
        <animate attributeName="r" values="{r};{r + 26}" dur="2.8s" repeatCount="indefinite"/>
        <animate attributeName="stroke-opacity" values=".55;0" dur="2.8s" repeatCount="indefinite"/>
      </circle>
      <circle cx="{x}" cy="{y}" r="{r}" fill="url(#{u}core)" stroke="{ACCENT}" stroke-width="1.5"/>
      <text x="{x}" y="{y + 4.5}" text-anchor="middle" font-family="{MONO}" font-weight="500" font-size="13" fill="#ffffff">agent</text>""")
        else:
            node_svg.append(f"""
      <circle cx="{x}" cy="{y}" r="{r}" fill="#0b1022" stroke="{ACCENT}" stroke-opacity=".55"/>
      <text x="{x}" y="{y + 3.6}" text-anchor="middle" font-family="{MONO}" font-size="10" letter-spacing=".6" fill="#b9c6ff">{label}</text>""")

    lines = [
        "building agentic systems that hold up in production",
        "multi-agent orchestration · RAG · tool use · MCP",
        "evaluating LLMs against ground truth, not vibes",
        "voice agents, coding agents & what sits beneath",
    ]
    term_x, term_y, term_w, term_h = 64, 276, 640, 50
    typing = typing_animation(lines, term_x + 46, term_y + 31, 16)

    name_size = 70
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Abhay Agarwal, Software Engineer and AI Engineer">
  <title>Abhay Agarwal · Software Engineer · AI Engineer</title>
  <style>{font_css("inter-400", "inter-700", "mono-400", "mono-500")}</style>
  <defs>{card_defs(W, H, u)}
    <linearGradient id="{u}name" x1="0" x2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".55" stop-color="#dbe3ff"/><stop offset="1" stop-color="{ACCENT}"/></linearGradient>
    <radialGradient id="{u}core"><stop offset="0" stop-color="#3a4fc4"/><stop offset="1" stop-color="#151d45"/></radialGradient>
    <filter id="{u}glow" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="2.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  </defs>
  {card_body(W, H, u, [(930, 150, 300, "glowA", -50, 30, 16), (260, 420, 320, "glowB", 60, -30, 20)])}

  <g opacity="0">{rise(0.6, 0, 1.4)}{"".join(edge_svg)}{"".join(pulse_svg)}{"".join(node_svg)}</g>

  <g opacity="0">{rise(0.1)}
    <rect x="64" y="78" width="22" height="2" fill="{ACCENT}"/>
    <text x="96" y="84" font-family="{MONO}" font-weight="500" font-size="13" letter-spacing="3" fill="{ACCENT}">{escape(eyebrow)}</text>
  </g>
  <g opacity="0">{rise(0.3, 14)}
    <text x="60" y="164" font-family="{SANS}" font-weight="700" font-size="{name_size}" letter-spacing="-1.5" fill="url(#{u}name)">{name}</text>
  </g>
  <g opacity="0" font-family="{SANS}" font-size="20" fill="{MUTED}">
    {rise(0.5)}
    <text x="64" y="212">I build agentic AI systems, and the evaluations</text>
    <text x="64" y="240">that prove they work.</text>
  </g>
  <g opacity="0">{rise(0.7)}
    <rect x="{term_x}" y="{term_y}" width="{term_w}" height="{term_h}" rx="12" fill="#0a0f22" fill-opacity=".85" stroke="{ACCENT}" stroke-opacity=".22"/>
    <text x="{term_x + 20}" y="{term_y + 31}" font-family="{MONO}" font-size="16" font-weight="500" fill="{ACCENT_2}">❯</text>
    {typing}
  </g>
</svg>
"""


# --------------------------------------------------------------------------- headings
THEMES = {
    "dark": {"title": "#e6edf3", "num": ACCENT, "line": "#30363d", "cmd": "#7d8590", "streak": ACCENT},
    "light": {"title": "#1f2328", "num": "#3b5bdb", "line": "#d0d7de", "cmd": "#656d76", "streak": "#3b5bdb"},
}

SECTIONS = [
    ("about", "01", "About", "$ whoami"),
    ("experience", "02", "Experience", "$ git log --work"),
    ("projects", "03", "Featured Projects", "$ ls ~/projects"),
    ("skills", "04", "Technical Skills", "$ cat stack.yml"),
    ("achievements", "05", "Achievements", "$ grep -r wins"),
    ("analytics", "06", "GitHub Analytics", "$ gh stats"),
    ("contact", "07", "Contact", "$ ping abhay"),
]


def heading(num, title, cmd, theme):
    t = THEMES[theme]
    W, H = 1200, 76
    base = 50
    num_w = width(num, "mono-500", 18)
    title_x = num_w + 22
    title_w = width(title, "inter-600", 32, -0.4)
    cmd_w = width(cmd, "mono-400", 15)
    x1 = title_x + title_w + 28
    x2 = W - cmd_w - 24
    ly = base - 10
    sw = 160
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{num} {escape(title)}">
  <title>{num} · {escape(title)}</title>
  <style>{font_css("inter-600", "mono-400", "mono-500")}</style>
  <defs>
    <linearGradient id="s" x1="0" x2="1"><stop offset="0" stop-color="{t['streak']}" stop-opacity="0"/><stop offset=".5" stop-color="{t['streak']}"/><stop offset="1" stop-color="{t['streak']}" stop-opacity="0"/></linearGradient>
    <clipPath id="c"><rect x="{x1:.1f}" y="{ly - 3}" width="{x2 - x1:.1f}" height="6"/></clipPath>
  </defs>
  <text x="0" y="{base}" font-family="{MONO}" font-weight="500" font-size="18" fill="{t['num']}">{num}</text>
  <text x="{title_x:.1f}" y="{base}" font-family="{SANS}" font-weight="600" font-size="32" letter-spacing="-.4" fill="{t['title']}">{escape(title)}</text>
  <line x1="{x1:.1f}" y1="{ly}" x2="{x2:.1f}" y2="{ly}" stroke="{t['line']}" stroke-width="1"/>
  <g clip-path="url(#c)">
    <rect x="{x1 - sw:.1f}" y="{ly - 1}" width="{sw}" height="2" fill="url(#s)">
      <animate attributeName="x" values="{x1 - sw:.1f};{x2:.1f}" dur="3.6s" repeatCount="indefinite"/>
    </rect>
  </g>
  <circle cx="{x1:.1f}" cy="{ly}" r="2.5" fill="{t['streak']}"/>
  <text x="{W}" y="{ly + 5}" text-anchor="end" font-family="{MONO}" font-size="15" fill="{t['cmd']}">{escape(cmd)}</text>
</svg>
"""


# --------------------------------------------------------------------------- about card
def about_card():
    W, H = 600, 352
    K, P, S, C, V = ACCENT, "#6e7681", "#a5d6ff", "#6e7681", "#e6edf3"
    rows = [
        [("# about.yaml", C)],
        [("name", K), (": ", P), ("Abhay Agarwal", S)],
        [("role", K), (": ", P), ("[", P), ("Software Engineer", S), (", ", P), ("AI Engineer", S), ("]", P)],
        [("school", K), (": ", P), ("MNNIT Allahabad · B.Tech (2024–)", S)],
        [("focus", K), (":", P)],
        [("  - ", P), ("Agentic AI & multi-agent systems", V)],
        [("  - ", P), ("LLMs, RAG & retrieval memory", V)],
        [("  - ", P), ("LLM evaluation & reliability", V)],
        [("building", K), (": ", P), ("[", P), ("Orbi", S), (", ", P), ("Moon", S), ("]", P)],
        [("contact", K), (": ", P), ("itsabhay@abhay.si", S)],
    ]
    size, x0, y0, step = 15, 58, 84, 26
    out = []
    for i, row in enumerate(rows):
        spans = "".join(f'<tspan fill="{c}">{escape(txt)}</tspan>' for txt, c in row)
        out.append(
            f'<g opacity="0">{rise(round(0.25 + i * 0.12, 2), 6, 0.6)}'
            f'<text x="24" y="{y0 + i * step}" font-family="{MONO}" font-size="12" fill="#3d4663">{i + 1:>2}</text>'
            f'<text x="{x0}" y="{y0 + i * step}" font-family="{MONO}" font-size="{size}" xml:space="preserve">{spans}</text></g>'
        )
    last_w = width("".join(t for t, _ in rows[-1]), "mono-400", size)
    cy = y0 + (len(rows) - 1) * step
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="about.yaml: Abhay Agarwal, Software Engineer and AI Engineer at MNNIT Allahabad">
  <title>about.yaml</title>
  <style>{font_css("mono-400", "mono-500")}</style>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1020"/><stop offset="1" stop-color="#0d1330"/></linearGradient>
    <linearGradient id="top" x1="0" x2="1"><stop offset="0" stop-color="{ACCENT}" stop-opacity="0"/><stop offset=".5" stop-color="{ACCENT}" stop-opacity=".8"/><stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></linearGradient>
  </defs>
  <rect width="{W}" height="{H}" rx="16" fill="url(#bg)"/>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="15.5" fill="none" stroke="#ffffff" stroke-opacity=".09"/>
  <rect x="120" y="0" width="360" height="1.5" fill="url(#top)"/>
  <path d="M0 44 H{W}" stroke="#ffffff" stroke-opacity=".07"/>
  <circle cx="24" cy="22" r="5.5" fill="#ff5f57" fill-opacity=".85"/><circle cx="42" cy="22" r="5.5" fill="#febc2e" fill-opacity=".85"/><circle cx="60" cy="22" r="5.5" fill="#28c840" fill-opacity=".85"/>
  <text x="{W / 2}" y="27" text-anchor="middle" font-family="{MONO}" font-size="13" fill="#7d8590">~/abhay/about.yaml</text>
  {"".join(out)}
  <rect x="{x0 + last_w + 4:.1f}" y="{cy - 13}" width="8.5" height="17" rx="1.5" fill="{ACCENT}">
    <animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1s" repeatCount="indefinite"/>
  </rect>
</svg>
"""


# --------------------------------------------------------------------------- buttons
ICONS = {
    "globe": '<g fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9.5"/><path d="M2.5 12h19"/><path d="M12 2.5a14.5 14.5 0 0 1 3.8 9.5A14.5 14.5 0 0 1 12 21.5 14.5 14.5 0 0 1 8.2 12 14.5 14.5 0 0 1 12 2.5z"/></g>',
    "linkedin": '<path fill="{c}" d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.064 2.064 0 1 1 0-4.128 2.064 2.064 0 0 1 0 4.128zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/>',
    "github": '<path fill="{c}" d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"/>',
    "mail": '<g fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="4" width="20" height="16" rx="2.5"/><path d="m2.5 6.5 9.5 6.5 9.5-6.5"/></g>',
}

BUTTONS = [
    ("portfolio", "globe", "abhay.si"),
    ("linkedin", "linkedin", "LinkedIn"),
    ("github", "github", "GitHub"),
    ("email", "mail", "itsabhay@abhay.si"),
]


def button(icon, label):
    size = 15
    H = 44
    W = round(18 + 18 + 10 + width(label, "inter-500", size) + 20)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(label)}">
  <title>{escape(label)}</title>
  <style>{font_css("inter-500")}</style>
  <defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1020"/><stop offset="1" stop-color="#141c42"/></linearGradient></defs>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="{(H - 1) / 2}" fill="url(#g)" stroke="{ACCENT}" stroke-opacity=".35"/>
  <g transform="translate(18 {(H - 18) / 2}) scale(.75)">{ICONS[icon].format(c=ACCENT)}</g>
  <text x="46" y="{H / 2 + 5.3}" font-family="{SANS}" font-weight="500" font-size="{size}" fill="{INK}">{escape(label)}</text>
</svg>
"""


# --------------------------------------------------------------------------- footer
def footer():
    W, H, u = 1200, 210, "f"

    def wave(amp, length, y):
        pts = [f"M0 {y}"]
        x = 0
        while x < W * 2 + length:
            pts.append(f"q{length / 4} {-amp} {length / 2} 0 t{length / 2} 0")
            x += length
        return " ".join(pts) + f" V{H} H0 Z"

    waves = [
        (16, 300, 158, ACCENT, .10, 18),
        (12, 240, 170, ACCENT_2, .07, 13),
        (10, 400, 182, ACCENT, .12, 24),
    ]
    wave_svg = "".join(
        f"""<path d="{wave(a, l, y)}" fill="{c}" fill-opacity="{o}">
      <animateTransform attributeName="transform" type="translate" values="0 0;{-l * 2} 0" dur="{d}s" repeatCount="indefinite"/></path>"""
        for a, l, y, c, o, d in waves
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Thanks for stopping by">
  <title>Thanks for stopping by</title>
  <style>{font_css("inter-600", "mono-400")}</style>
  <defs>{card_defs(W, H, u)}
    <linearGradient id="{u}txt" x1="0" x2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="{ACCENT}"/></linearGradient>
  </defs>
  {card_body(W, H, u, [(600, 40, 320, "glowA", 40, 10, 14)])}
  <g clip-path="url(#{u}clip)">{wave_svg}</g>
  <text x="{W / 2}" y="86" text-anchor="middle" font-family="{SANS}" font-weight="600" font-size="34" letter-spacing="-.5" fill="url(#{u}txt)">Thanks for stopping by.</text>
  <text x="{W / 2}" y="122" text-anchor="middle" font-family="{MONO}" font-size="15" fill="{MUTED}">itsabhay@abhay.si  ·  abhay.si  ·  github.com/Abhay030405</text>
</svg>
"""


# --------------------------------------------------------------------------- rich text helpers
def _runs(text):
    """Split '**bold** plain' into [(word, bold, glued)] tokens; glued = no space before it."""
    out, prev = [], ""
    for i, part in enumerate(text.split("**")):
        bold = i % 2 == 1
        for k, w in enumerate(part.split(" ")):
            if w:
                glued = k == 0 and bool(out) and not part.startswith(" ") and not prev.endswith(" ")
                out.append((w, bold, glued))
        prev = part
    return out


def wrap_rich(text, size, maxw, regular="inter-400", strong="inter-600"):
    """Greedy wrap of rich text. Returns list of lines; each line is [(word, bold)]."""
    space = width(" ", regular, size)
    lines, cur, cur_w = [], [], 0.0
    for word, bold, glued in _runs(text):
        ww = width(word, strong if bold else regular, size)
        if glued and cur:  # stick to previous token, never break here
            cur.append((word, bold, True))
            cur_w += ww
            continue
        add = ww + (space if cur else 0)
        if cur and cur_w + add > maxw:
            lines.append(cur)
            cur, cur_w = [(word, bold, False)], ww
        else:
            cur.append((word, bold, False))
            cur_w += add
    if cur:
        lines.append(cur)
    return lines


def rich_text(lines, x, y, size, lh, fill, strong_fill=INK):
    out = []
    for i, line in enumerate(lines):
        spans = []
        for j, (word, bold, glued) in enumerate(line):
            sp = " " if j and not glued else ""
            if bold:
                spans.append(f'<tspan font-weight="600" fill="{strong_fill}">{escape(sp + word)}</tspan>')
            else:
                spans.append(f'<tspan>{escape(sp + word)}</tspan>')
        out.append(f'<text x="{x}" y="{y + i * lh:.1f}" font-family="{SANS}" font-size="{size}" fill="{fill}" xml:space="preserve">{"".join(spans)}</text>')
    return "".join(out)


def chips(items, x, y, tint, size=13, gap=10, maxw=None):
    """Monospace pill tags laid out left to right (wrapping if maxw given). Returns (svg, bottom_y)."""
    out, cx, cy, h = [], x, y, 30
    for it in items:
        w = width(it, "mono-400", size) + 24
        if maxw and cx + w > x + maxw:
            cx, cy = x, cy + h + 10
        out.append(
            f'<rect x="{cx:.1f}" y="{cy}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{tint}" fill-opacity=".08" stroke="{tint}" stroke-opacity=".35"/>'
            f'<text x="{cx + 12:.1f}" y="{cy + 19.5}" font-family="{MONO}" font-size="{size}" fill="#dbe3ff">{escape(it)}</text>')
        cx += w + gap
    return "".join(out), cy + h


def metric_tile(x, y, w, h, value, label, tint, delay):
    lab = wrap_rich(label, 12, w - 28, "mono-400", "mono-400")
    lab_svg = "".join(
        f'<text x="{x + 16}" y="{y + 72 + i * 17}" font-family="{MONO}" font-size="12" fill="{MUTED}">{escape(" ".join(t[0] for t in ln))}</text>'
        for i, ln in enumerate(lab))
    return f"""<g opacity="0">{rise(delay, 8, .7)}
      <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#0a0f22" fill-opacity=".75" stroke="{tint}" stroke-opacity=".28"/>
      <rect x="{x + 16}" y="{y}" width="28" height="2" fill="{tint}"/>
      <text x="{x + 16}" y="{y + 48}" font-family="{SANS}" font-weight="700" font-size="32" letter-spacing="-.6" fill="{INK}">{escape(value)}</text>
      {lab_svg}
    </g>"""


# --------------------------------------------------------------------------- experience
def experience():
    W, u, tint = 1200, "x", ACCENT_2
    left_w = 300
    rx0 = 352           # right column x
    rw = W - rx0 - 48   # right column width
    tiles = [("10", "async agentic tools"), ("15", "synthetic personas"),
             ("97%", "scoring consistency"), ("2 / 6", "leaky properties caught")]
    bullets = [
        "Shipped a **multi-agent HR Copilot** backend in Python on the Anthropic API: an intent-parsing orchestrator, async agentic tools and conversation-driven state management with a regex fallback.",
        "Built the **RAG memory pipeline** for the Zia voice agent, with Qdrant vector search, a multi-stage relationship tracker and a Hinglish language calibrator for per-candidate personalization.",
        "Designed a **synthetic ground-truth evaluation framework** with controlled personas to validate an autonomous LLM interview scorer across repeated scoring runs.",
        "Built a three-gate **validation harness** with structural bias tests that isolate cost, communication and competence signals in the scorer.",
    ]
    stack = ["Python", "Anthropic API", "Multi-agent", "Qdrant", "RAG", "LLM evaluation"]

    top = 56
    tgap = 16
    tw = (rw - tgap * 3) / 4
    th = 108
    tiles_svg = "".join(metric_tile(rx0 + i * (tw + tgap), top, round(tw, 1), th, v, l, tint, 0.3 + i * 0.12)
                        for i, (v, l) in enumerate(tiles))

    by = top + th + 46
    size, lh = 18, 27
    b_svg = []
    for i, b in enumerate(bullets):
        lines = wrap_rich(b, size, rw - 30)
        b_svg.append(f"""<g opacity="0">{rise(0.7 + i * 0.12, 6, .7)}
      <rect x="{rx0}" y="{by - 12}" width="8" height="8" rx="2" transform="rotate(45 {rx0 + 4} {by - 8})" fill="{tint}"/>
      {rich_text(lines, rx0 + 26, by, size, lh, "#aeb9d4")}</g>""")
        by += len(lines) * lh + 16
    chip_svg, bottom = chips(stack, rx0, by + 4, ACCENT)
    H = bottom + 48

    # left: timeline rail
    rail_x = 64
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Experience: Software Engineer Intern, Backend and AI Systems, at EmployLabs, March to July 2026">
  <title>Software Engineer Intern · EmployLabs · Mar 2026 – Jul 2026</title>
  <style>{font_css("inter-400", "inter-600", "inter-700", "mono-400", "mono-500")}</style>
  <defs>{card_defs(W, H, u, tint)}
    <linearGradient id="{u}rail" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{tint}"/><stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></linearGradient>
    <filter id="{u}glow" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="3"/></filter>
  </defs>
  {card_body(W, H, u, [(1000, 60, 300, "glowA", -40, 30, 18), (150, H, 280, "glowB", 40, -20, 16)])}

  <line x1="{rail_x}" y1="78" x2="{rail_x}" y2="{H - 40}" stroke="url(#{u}rail)" stroke-width="2"/>
  <line x1="{rail_x}" y1="78" x2="{rail_x}" y2="{H - 40}" stroke="{tint}" stroke-width="2" stroke-dasharray="2 18" stroke-opacity=".9">
    <animate attributeName="stroke-dashoffset" values="0;-40" dur="1.6s" repeatCount="indefinite"/>
  </line>
  <circle cx="{rail_x}" cy="70" r="14" fill="{tint}" opacity=".35" filter="url(#{u}glow)">
    <animate attributeName="r" values="10;18;10" dur="2.4s" repeatCount="indefinite"/>
  </circle>
  <circle cx="{rail_x}" cy="70" r="7" fill="{tint}"/>
  <circle cx="{rail_x}" cy="70" r="3" fill="#06221f"/>

  <g opacity="0">{rise(0.1)}
    <text x="{rail_x + 30}" y="76" font-family="{MONO}" font-weight="500" font-size="13" letter-spacing="2" fill="{tint}">MAR 2026 → JUL 2026</text>
    <text x="{rail_x + 30}" y="124" font-family="{SANS}" font-weight="700" font-size="36" letter-spacing="-.8" fill="{INK}">EmployLabs</text>
    <text x="{rail_x + 30}" y="158" font-family="{SANS}" font-weight="600" font-size="18" fill="#c9d1d9">Software Engineer Intern</text>
    <text x="{rail_x + 30}" y="184" font-family="{SANS}" font-size="16" fill="{MUTED}">Backend + AI Systems</text>
    <g transform="translate({rail_x + 30} 206)">
      <rect width="86" height="28" rx="14" fill="{ACCENT}" fill-opacity=".1" stroke="{ACCENT}" stroke-opacity=".35"/>
      <circle cx="16" cy="14" r="3.5" fill="{ACCENT}"/>
      <text x="27" y="19" font-family="{MONO}" font-size="12.5" fill="#dbe3ff">Remote</text>
    </g>
    <text x="{rail_x + 30}" y="264" font-family="{MONO}" font-size="12.5" fill="#5d6a8a">employlabs.ai ↗</text>
  </g>
  <line x1="{left_w + 20}" y1="48" x2="{left_w + 20}" y2="{H - 48}" stroke="#ffffff" stroke-opacity=".07"/>

  {tiles_svg}
  {"".join(b_svg)}
  <g opacity="0">{rise(1.3, 6, .7)}{chip_svg}</g>
</svg>
"""


# --------------------------------------------------------------------------- projects
def motif_orbi(x, y, w, h, tint):
    """Voice waveform with on-device badge."""
    n, gap = 34, 4
    bw = (w - gap * (n - 1)) / n
    mid = y + h / 2 - 6
    bars = []
    import math
    for i in range(n):
        env = math.sin(math.pi * (i + .5) / n)
        hi = 10 + 70 * env * (0.55 + 0.45 * abs(math.sin(i * 1.7)))
        lo = 6 + 18 * env
        dur = 0.9 + (i % 5) * 0.17
        bx = x + i * (bw + gap)
        bars.append(f"""<rect x="{bx:.1f}" width="{bw:.1f}" rx="{bw / 2:.1f}" fill="url(#ow)">
        <animate attributeName="height" values="{lo:.0f};{hi:.0f};{lo:.0f}" dur="{dur:.2f}s" repeatCount="indefinite"/>
        <animate attributeName="y" values="{mid - lo / 2:.0f};{mid - hi / 2:.0f};{mid - lo / 2:.0f}" dur="{dur:.2f}s" repeatCount="indefinite"/></rect>""")
    return f"""<defs><linearGradient id="ow" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{tint}"/><stop offset="1" stop-color="{ACCENT}"/></linearGradient></defs>
    {"".join(bars)}
    <g transform="translate({x} {y + h - 22})">
      <circle cx="6" cy="0" r="4" fill="{tint}"><animate attributeName="opacity" values="1;.25;1" dur="1.4s" repeatCount="indefinite"/></circle>
      <text x="18" y="4.5" font-family="{MONO}" font-size="12.5" fill="{MUTED}">listening · on-device · nothing leaves the PC</text>
    </g>"""


def motif_moon(x, y, w, h, tint):
    """Mini diff view: removed / added hunks, accept pill."""
    rows = [(" ", .62), ("-", .48), ("-", .55), ("+", .7), ("+", .52), (" ", .4)]
    lh = 19
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#0a0f22" fill-opacity=".8" stroke="#ffffff" stroke-opacity=".08"/>']
    for i, (sign, frac) in enumerate(rows):
        ry = y + 16 + i * lh
        col = {"-": "#f87171", "+": "#4ade80", " ": "#ffffff"}[sign]
        bg_op = {"-": .1, "+": .1, " ": 0}[sign]
        out.append(f'<rect x="{x + 1}" y="{ry - 2}" width="{w - 2}" height="{lh - 2}" fill="{col}" fill-opacity="{bg_op}"/>')
        out.append(f'<text x="{x + 14}" y="{ry + 11}" font-family="{MONO}" font-size="12" fill="{col}" fill-opacity=".85">{sign}</text>')
        out.append(f'<rect x="{x + 32}" y="{ry + 4}" width="{(w - 150) * frac:.0f}" height="6" rx="3" fill="{col}" fill-opacity="{.55 if sign != " " else .18}"/>')
    # sweep highlight over the added hunk + accept pill
    ay = y + 16 + 3 * lh - 2
    out.append(f"""<rect x="{x + 1}" y="{ay}" width="{w - 2}" height="{lh * 2 - 2}" fill="none" stroke="#4ade80" stroke-opacity=".7" rx="3">
      <animate attributeName="stroke-opacity" values="0;.8;.8;0" keyTimes="0;.2;.8;1" dur="3s" repeatCount="indefinite"/></rect>
    <g transform="translate({x + w - 108} {ay + 6})">
      <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.25;.8;1" dur="3s" repeatCount="indefinite"/>
      <rect width="96" height="26" rx="13" fill="#4ade80" fill-opacity=".14" stroke="#4ade80" stroke-opacity=".6"/>
      <text x="48" y="17.5" text-anchor="middle" font-family="{MONO}" font-size="12" fill="#bbf7d0">✓ accept</text>
    </g>""")
    return "".join(out)


def motif_talnex(x, y, w, h, tint):
    """Browser window with a scan line and checks appearing."""
    out = [f"""<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#0a0f22" fill-opacity=".8" stroke="#ffffff" stroke-opacity=".08"/>
    <path d="M{x} {y + 28} H{x + w}" stroke="#ffffff" stroke-opacity=".08"/>
    <circle cx="{x + 16}" cy="{y + 14}" r="4" fill="#ffffff" fill-opacity=".18"/><circle cx="{x + 30}" cy="{y + 14}" r="4" fill="#ffffff" fill-opacity=".18"/><circle cx="{x + 44}" cy="{y + 14}" r="4" fill="#ffffff" fill-opacity=".18"/>
    <rect x="{x + 62}" y="{y + 7}" width="{w - 80}" height="14" rx="7" fill="#ffffff" fill-opacity=".06"/>
    <text x="{x + 72}" y="{y + 18}" font-family="{MONO}" font-size="10" fill="{MUTED}">live-app.example / demo</text>"""]
    checks = ["login flow works", "upload claim verified", "proof card captured"]
    for i, c in enumerate(checks):
        cy = y + 52 + i * 26
        b = 0.6 + i * 0.7
        out.append(f"""<g opacity="0">
      <animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{b / 4.5:.3f};{(b + .3) / 4.5:.3f};.92;1" dur="4.5s" repeatCount="indefinite"/>
      <circle cx="{x + 24}" cy="{cy - 4}" r="8" fill="{tint}" fill-opacity=".18" stroke="{tint}" stroke-opacity=".7"/>
      <path d="M{x + 20} {cy - 4} l3 3 l5 -6" fill="none" stroke="{tint}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
      <text x="{x + 42}" y="{cy}" font-family="{MONO}" font-size="12.5" fill="#dbe3ff">{c}</text></g>""")
    out.append(f"""<rect x="{x + 1}" y="{y + 30}" width="{w - 2}" height="2" fill="{tint}" opacity=".7">
      <animate attributeName="y" values="{y + 30};{y + h - 4};{y + 30}" dur="4.5s" repeatCount="indefinite"/></rect>""")
    return "".join(out)


PROJECTS = [
    dict(slug="orbi", num="01", name="Orbi", tint="#5eead4", motif=motif_orbi, badge=None,
         tagline="Hands-free voice and gesture control of Windows for people who cannot use a keyboard or mouse.",
         points=[
             "**Claude Haiku/Sonnet router** with tool use and prompt caching, falling back offline to a **fine-tuned Gemma 3 270M**.",
             "Wake word, speech and hand gestures run **on-device**, so no audio or video leaves the PC.",
             "Permission-gated tools, local secret masking, outbound logging and **chaos tests** for exactly-once actions.",
         ],
         metrics=[("70+", "tools behind permissions"), ("145", "unit tests"), ("0.4%", "of one CPU core at idle")],
         stack=["TypeScript", "Electron", "Claude API", "MediaPipe", "Gemma 3"]),
    dict(slug="moon", num="02", name="Moon", tint="#a78bfa", motif=motif_moon, badge=None,
         tagline="A VS Code coding agent that edits across files and applies changes only after your review.",
         points=[
             "Plans multi-file changes in a hidden repo copy and shows **per-hunk diffs** to accept or undo.",
             "Editor abilities exposed as **MCP tools** on TrueForge, with a tree-sitter project map and a scout subagent.",
             "Resumable memory and automatic **Claude → DeepSeek failover**; Stop cancels in 30 ms.",
         ],
         metrics=[("14/14", "injections blocked"), ("154", "unit tests"), ("<0.5s", "model failover")],
         stack=["TypeScript", "VS Code API", "MCP", "tree-sitter", "Claude", "DeepSeek"]),
    dict(slug="talnex", num="03", name="TalNex", tint="#fbbf24", motif=motif_talnex, badge="HACKIIITD · TOP 4",
         tagline="Verifies project claims by clicking through the live app and capturing proof.",
         points=[
             "An **LLM agent** that extracts claims from demo videos and resumes, then tests them on the live web app.",
             "Drives the app through **TinyFish** with second-model verification and prompt-injection defenses.",
             "Every verdict is backed by a **screenshot proof card**, with per-request cost logging.",
         ],
         metrics=[("Top 4", "of 7,000+ at HackIIITD"), ("6", "planted test apps"), ("2 of 3", "repeat-run agreement")],
         stack=["Python", "Go", "Next.js", "PostgreSQL", "TinyFish", "OpenRouter"]),
]


def project(p):
    W, u, tint = 1200, "p" + p["slug"], p["tint"]
    lx, lw = 56, 600
    rx, rw = 712, 432

    # left column
    y = 76
    head = [f'<text x="{lx}" y="{y}" font-family="{MONO}" font-weight="500" font-size="13" letter-spacing="3" fill="{tint}">PROJECT {p["num"]}</text>']
    if p["badge"]:
        bx = lx + width(f'PROJECT {p["num"]}', "mono-500", 13, 3) + 20
        bw = width(p["badge"], "mono-500", 11.5, 1.5) + 26
        head.append(f'<rect x="{bx:.1f}" y="{y - 17}" width="{bw:.1f}" height="24" rx="12" fill="{tint}" fill-opacity=".14" stroke="{tint}" stroke-opacity=".6"/>'
                    f'<text x="{bx + 13:.1f}" y="{y - 1}" font-family="{MONO}" font-weight="500" font-size="11.5" letter-spacing="1.5" fill="{tint}">{p["badge"]}</text>')
    y += 54
    head.append(f'<text x="{lx - 2}" y="{y}" font-family="{SANS}" font-weight="700" font-size="46" letter-spacing="-1" fill="url(#{u}name)">{p["name"]}</text>')
    tl = wrap_rich(p["tagline"], 19, lw)
    y += 38
    head.append(rich_text(tl, lx, y, 19, 27, MUTED))
    y += len(tl) * 27 + 22

    pts = []
    for i, t in enumerate(p["points"]):
        lines = wrap_rich(t, 17, lw - 26)
        pts.append(f"""<g opacity="0">{rise(0.5 + i * 0.12, 6, .7)}
      <rect x="{lx}" y="{y - 11}" width="7" height="7" rx="1.5" transform="rotate(45 {lx + 3.5} {y - 7.5})" fill="{tint}"/>
      {rich_text(lines, lx + 22, y, 17, 25, "#aeb9d4")}</g>""")
        y += len(lines) * 25 + 12
    chip_svg, left_bottom = chips(p["stack"], lx, y + 8, tint, maxw=lw)

    # right column: motif + metric tiles
    my, mh = 52, 150
    motif = p["motif"](rx, my, rw, mh, tint)
    ty = my + mh + 22
    tgap = 12
    tw = (rw - 2 * tgap) / 3
    th = 112
    tiles = "".join(metric_tile(rx + i * (tw + tgap), ty, round(tw, 1), th, v, l, tint, 0.4 + i * 0.12)
                    for i, (v, l) in enumerate(p["metrics"]))
    right_bottom = ty + th + 28
    link_y = right_bottom + 6
    H = max(left_bottom, link_y) + 44

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(p['name'])}: {escape(p['tagline'])}">
  <title>{escape(p['name'])} · {escape(p['tagline'])}</title>
  <style>{font_css("inter-400", "inter-600", "inter-700", "mono-400", "mono-500")}</style>
  <defs>{card_defs(W, H, u, tint)}
    <linearGradient id="{u}name" x1="0" x2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="{tint}"/></linearGradient>
  </defs>
  {card_body(W, H, u, [(980, 40, 300, "glowB", -40, 20, 17), (120, H, 260, "glowA", 40, -20, 19)])}
  <g opacity="0">{rise(0.1)}{"".join(head)}</g>
  {"".join(pts)}
  <g opacity="0">{rise(0.9, 6, .7)}{chip_svg}</g>
  <g opacity="0">{rise(0.3, 0, 1)}{motif}</g>
  {tiles}
  <text x="{rx + rw}" y="{link_y}" text-anchor="end" font-family="{MONO}" font-size="13" fill="#5d6a8a">view repository ↗</text>
</svg>
"""


# --------------------------------------------------------------------------- main
def main():
    if "--ttf" in sys.argv:
        i = sys.argv.index("--ttf")
        subset_fonts(sys.argv[i + 1], sys.argv[i + 2])
    write("hero.svg", hero())
    write("about.svg", about_card())
    write("footer.svg", footer())
    write("experience.svg", experience())
    for p in PROJECTS:
        write(f"project-{p['slug']}.svg", project(p))
    for slug, num, title, cmd in SECTIONS:
        for theme in THEMES:
            write(f"h-{slug}-{theme}.svg", heading(num, title, cmd, theme))
    for slug, icon, label in BUTTONS:
        write(f"btn-{slug}.svg", button(icon, label))


if __name__ == "__main__":
    main()
