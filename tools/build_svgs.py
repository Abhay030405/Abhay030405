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

CHARS = "".join(chr(c) for c in range(0x20, 0x7F)) + "·—–→❯▌•’“”…"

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


def card_defs(w, h, uid):
    """Shared background: gradient, glow orbs, fading dot grid, hairline border."""
    return f"""
    <linearGradient id="{uid}bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{BG_STOPS[0]}"/><stop offset=".55" stop-color="{BG_STOPS[1]}"/><stop offset="1" stop-color="{BG_STOPS[2]}"/>
    </linearGradient>
    <radialGradient id="{uid}glowA"><stop offset="0" stop-color="#5b6cff" stop-opacity=".45"/><stop offset="1" stop-color="#5b6cff" stop-opacity="0"/></radialGradient>
    <radialGradient id="{uid}glowB"><stop offset="0" stop-color="{ACCENT_2}" stop-opacity=".16"/><stop offset="1" stop-color="{ACCENT_2}" stop-opacity="0"/></radialGradient>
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


# --------------------------------------------------------------------------- main
def main():
    if "--ttf" in sys.argv:
        i = sys.argv.index("--ttf")
        subset_fonts(sys.argv[i + 1], sys.argv[i + 2])
    write("hero.svg", hero())
    write("about.svg", about_card())
    write("footer.svg", footer())
    for slug, num, title, cmd in SECTIONS:
        for theme in THEMES:
            write(f"h-{slug}-{theme}.svg", heading(num, title, cmd, theme))
    for slug, icon, label in BUTTONS:
        write(f"btn-{slug}.svg", button(icon, label))


if __name__ == "__main__":
    main()
