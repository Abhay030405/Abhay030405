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

CHARS = "".join(chr(c) for c in range(0x20, 0x7F)) + "·—–→❯▌•’“”…↗✓|"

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
ACCENT = "#8b7bff"   # banner purple
COPPER = ACCENT
CREAM = "#f3ece3"
INK = "#e6edf3"
MUTED = "#9198a1"


# --------------------------------------------------------------------------- banner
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
  <defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#1a1830"/></linearGradient></defs>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="{(H - 1) / 2}" fill="url(#g)" stroke="{ACCENT}" stroke-opacity=".35"/>
  <g transform="translate(18 {(H - 18) / 2}) scale(.75)">{ICONS[icon].format(c=ACCENT)}</g>
  <text x="46" y="{H / 2 + 5.3}" font-family="{SANS}" font-weight="500" font-size="{size}" fill="{INK}">{escape(label)}</text>
</svg>
"""


# --------------------------------------------------------------------------- banner (reference layout)
BANNER_THEMES = {
    "dark": dict(ink="#f0f6fc", sub="#c9d1d9", muted="#8b949e", line="#30363d", pill_bg="#0d1117", pill_bd="#30363d",
                 term_txt="#e6edf3", ok_bg="#0f1f17", ok_bd="#1f5133", ok_txt="#e6edf3", desk="#1c1b2e", desk_top="#2b2945",
                 glow=.55, icon="#e6edf3"),
    "light": dict(ink="#1f2328", sub="#424a53", muted="#6e7781", line="#d0d7de", pill_bg="#f6f8fa", pill_bd="#d0d7de",
                  term_txt="#1f2328", ok_bg="#effaf3", ok_bd="#aee5c2", ok_txt="#1f2328", desk="#d9d6ec", desk_top="#ebe8f7",
                  glow=.18, icon="#1f2328"),
}

def desk_scene(t, x0=0):
    """Flat illustration: desk, laptop with code, plant, labelled book stack, mug."""
    P = "#8b7bff"
    out = []
    # ambient glow behind the laptop
    out.append(f'<ellipse cx="{1195 + x0}" cy="260" rx="260" ry="170" fill="url(#bglow)" opacity="{t["glow"]}"/>')
    # plant (behind books)
    px, py = 1006 + x0, 304
    out.append(f'<path d="M{px - 24} {py} h48 l-6 70 h-36 z" fill="#6d4fd8"/><rect x="{px - 27}" y="{py - 6}" width="54" height="10" rx="3" fill="#7c5ff0"/>')
    leaves = [("M0 0 C -10 -40 -48 -60 -70 -58 C -58 -28 -30 -8 0 0", "#2f9e5a"),
              ("M0 0 C 6 -46 30 -82 58 -92 C 56 -52 34 -18 0 0", "#3fbf6f"),
              ("M0 0 C -2 -40 -10 -80 -4 -116 C 16 -84 14 -36 0 0", "#36ad63"),
              ("M0 0 C 14 -22 44 -34 70 -30 C 56 -10 28 2 0 0", "#2a8f50")]
    for d, c in leaves:
        out.append(f'<path d="{d}" transform="translate({px} {py - 4})" fill="{c}"/>')
    out.append(f'<path d="M{px} {py - 4} v-70" stroke="#2a8f50" stroke-width="3"/>')
    # book stack
    labels = ["Systems", "Agentic AI", "LLMs", "AI / ML"]
    for i, lab in enumerate(labels):
        bx = 846 + x0 + (i % 2) * 6
        by = 392 - 36 * (i + 1)
        out.append(f'<rect x="{bx}" y="{by}" width="168" height="33" rx="4" fill="#23213a" stroke="#3a3760"/>'
                   f'<rect x="{bx + 160}" y="{by + 2}" width="6" height="29" rx="2" fill="{P}" opacity=".85"/>'
                   f'<text x="{bx + 80}" y="{by + 22}" text-anchor="middle" font-family="{SANS}" font-weight="500" font-size="15" fill="#e4e2f5">{escape(lab)}</text>')
    # laptop screen
    sx, sy, sw, sh = 1070 + x0, 138, 300, 214
    out.append(f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="14" fill="#262439" stroke="{P}" stroke-opacity=".7" stroke-width="2"/>'
               f'<rect x="{sx + 10}" y="{sy + 10}" width="{sw - 20}" height="{sh - 20}" rx="8" fill="#0f0e1c"/>'
               f'<circle cx="{sx + 26}" cy="{sy + 26}" r="4" fill="#ff5f57"/><circle cx="{sx + 40}" cy="{sy + 26}" r="4" fill="#febc2e"/><circle cx="{sx + 54}" cy="{sy + 26}" r="4" fill="#28c840"/>')
    code = [(0, 70, "#a78bfa"), (1, 120, "#60a5fa"), (2, 90, "#34d399"), (2, 140, "#c084fc"), (1, 60, "#60a5fa"),
            (2, 110, "#f472b6"), (3, 80, "#34d399"), (2, 130, "#a78bfa"), (1, 50, "#60a5fa"), (0, 40, "#c084fc")]
    for i, (ind, w, c) in enumerate(code):
        y = sy + 46 + i * 15
        out.append(f'<rect x="{sx + 24}" y="{y}" width="6" height="4" rx="2" fill="#3b3a55"/>'
                   f'<rect x="{sx + 42 + ind * 16}" y="{y}" width="{w}" height="4" rx="2" fill="{c}" opacity=".85"/>')
    # cursor line on screen
    out.append(f'<rect x="{sx + 42}" y="{sy + 46 + 10 * 15}" width="8" height="5" fill="#e6e6f0"><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1s" repeatCount="indefinite"/></rect>')
    # laptop base
    out.append(f'<path d="M{sx - 26} {sy + sh + 6} H{sx + sw + 26} L{sx + sw + 52} 392 H{sx - 52} Z" fill="#3a3856" stroke="{P}" stroke-opacity=".45"/>'
               f'<rect x="{sx + sw / 2 - 40}" y="{386}" width="80" height="5" rx="2.5" fill="#26243a"/>')
    # mug
    mx, my = 1414 + x0, 330
    out.append(f'<path d="M{mx + 48} {my + 14} a16 16 0 0 1 0 34" fill="none" stroke="#25233b" stroke-width="8"/>'
               f'<rect x="{mx}" y="{my}" width="52" height="62" rx="8" fill="#25233b" stroke="#3a3760"/>'
               f'<text x="{mx + 26}" y="{my + 38}" text-anchor="middle" font-family="{MONO}" font-weight="500" font-size="16" fill="{P}">&lt;/&gt;</text>')
    # desk
    out.append(f'<rect x="{810 + x0}" y="392" width="690" height="16" rx="8" fill="{t["desk_top"]}"/>'
               f'<rect x="{830 + x0}" y="408" width="650" height="10" rx="5" fill="{t["desk"]}"/>'
               f'<rect x="{810 + x0}" y="392" width="690" height="2" rx="1" fill="{P}" opacity=".6"/>')
    return "".join(out)


def hero(theme="dark"):
    """Transparent banner modelled on the user's reference: greeting, roles, terminal, links, desk scene."""
    t = BANNER_THEMES[theme]
    W, H = 1660, 470
    P = "#8b7bff"
    lines = [
        "Agentic AI, LLMs, RAG, and Real-World AI Applications",
        "Multi-agent orchestration · tool use · MCP",
        "Evaluating LLMs against ground truth",
    ]
    # headline geometry
    hi = "Hi, I'm "
    name = "Abhay Agarwal"
    fs = 76
    hi_w = width(hi, "inter-700", fs, -1.5)
    name_w = width(name, "inter-700", fs, -1.5)
    nx = 44 + hi_w
    # roles
    roles = ["Software Engineer", "AI Engineer", "Building Intelligent Systems"]
    rx, role_svg = 46, []
    for i, r in enumerate(roles):
        role_svg.append(f'<text x="{rx:.1f}" y="250" font-family="{SANS}" font-size="27" fill="{t["sub"]}">{r}</text>')
        rx += width(r, "inter-400", 27)
        if i < len(roles) - 1:
            role_svg.append(f'<text x="{rx + 22:.1f}" y="249" font-family="{SANS}" font-size="27" fill="{t["muted"]}">|</text>')
            rx += 56
    # links row
    link_icons = {
        "GitHub": ICONS["github"], "LinkedIn": ICONS["linkedin"], "Portfolio": ICONS["globe"], "Email": ICONS["mail"],
    }
    lx, links = 46, []
    for i, (lab, ic) in enumerate(link_icons.items()):
        links.append(f'<g transform="translate({lx} 403) scale(1.1)">{ic.format(c=t["icon"])}</g>'
                     f'<text x="{lx + 40}" y="424" font-family="{SANS}" font-size="22" fill="{t["sub"]}">{lab}</text>')
        lx += 40 + width(lab, "inter-400", 22) + 30
        if i < 3:
            links.append(f'<line x1="{lx:.1f}" y1="402" x2="{lx:.1f}" y2="432" stroke="{t["line"]}" stroke-width="2"/>')
            lx += 30
    pill_txt = "Open to Opportunities"
    pw = width(pill_txt, "inter-500", 19) + 66
    pxx = W - 48 - pw
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Hi, I'm Abhay Agarwal. Software Engineer, AI Engineer, building intelligent systems. Open to opportunities.">
  <title>Hi, I'm Abhay Agarwal · Software Engineer · AI Engineer</title>
  <style>{font_css("inter-400", "inter-500", "inter-700", "mono-400", "mono-500")}</style>
  <defs>
    <linearGradient id="nameg" x1="0" x2="1"><stop offset="0" stop-color="#5b8cff"/><stop offset=".55" stop-color="#9b7bff"/><stop offset="1" stop-color="#c084fc"/></linearGradient>
    <linearGradient id="rule" x1="0" x2="1"><stop offset="0" stop-color="{P}" stop-opacity=".8"/><stop offset="1" stop-color="{P}" stop-opacity="0"/></linearGradient>
    <radialGradient id="bglow"><stop offset="0" stop-color="#7c3aed" stop-opacity=".55"/><stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></radialGradient>
    <filter id="soft" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="14"/></filter>
  </defs>

  <text x="44" y="70" font-family="{MONO}" font-weight="500" font-size="28" fill="{P}">&lt;/&gt;</text>
  <text x="104" y="68" font-family="{SANS}" font-weight="500" font-size="19" letter-spacing="7" fill="{t['sub']}">ABHAY AGARWAL</text>
  <rect x="400" y="60" width="230" height="2" fill="url(#rule)"/>

  <rect x="{pxx:.1f}" y="36" width="{pw:.1f}" height="46" rx="23" fill="{t['ok_bg']}" stroke="{t['ok_bd']}"/>
  <circle cx="{pxx + 26:.1f}" cy="59" r="7" fill="#22c55e"><animate attributeName="opacity" values="1;.45;1" dur="2s" repeatCount="indefinite"/></circle>
  <text x="{pxx + 44:.1f}" y="66" font-family="{SANS}" font-weight="500" font-size="19" fill="{t['ok_txt']}">{pill_txt}</text>

  <text x="{nx:.1f}" y="184" font-family="{SANS}" font-weight="700" font-size="{fs}" letter-spacing="-1.5" fill="url(#nameg)" filter="url(#soft)" opacity="{t['glow']}">{name}</text>
  <text x="44" y="184" font-family="{SANS}" font-weight="700" font-size="{fs}" letter-spacing="-1.5" fill="{t['ink']}">{hi}<tspan fill="url(#nameg)">{name}</tspan></text>
  <text x="{nx + name_w + 22:.1f}" y="178" font-family="'Segoe UI Emoji','Apple Color Emoji','Noto Color Emoji',sans-serif" font-size="58">👋</text>

  {"".join(role_svg)}

  <rect x="44" y="292" width="760" height="62" rx="31" fill="{t['pill_bg']}" stroke="{t['pill_bd']}" stroke-width="1.5"/>
  <text x="76" y="331" font-family="{MONO}" font-weight="500" font-size="22" fill="#22c55e">&gt;</text>
  {typing_animation(lines, 106, 331, 20, color=t['term_txt'], cursor_color=t['term_txt'])}

  {"".join(links)}

  {desk_scene(t, x0=110)}
</svg>
"""


# --------------------------------------------------------------------------- section headings
HEADINGS = [
    ("about", "About"),
    ("experience", "Experience"),
    ("projects", "Featured Projects"),
    ("skills", "Technical Skills"),
    ("achievements", "Achievements"),
    ("analytics", "GitHub Analytics"),
    ("contact", "Contact"),
]
HEADING_THEMES = {
    "dark": {"title": "#f0f6fc", "bar": ACCENT, "line": "#30363d"},
    "light": {"title": "#1f2328", "bar": "#6d4fd8", "line": "#d0d7de"},
}


def heading(title, theme):
    """Static section heading: accent bar, bold title, hairline rule."""
    t = HEADING_THEMES[theme]
    W, H, size = 1200, 72, 34
    tw = width(title, "inter-700", size, -0.6)
    x1 = 24 + tw + 24
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(title)}">
  <title>{escape(title)}</title>
  <style>{font_css("inter-700")}</style>
  <rect x="0" y="22" width="6" height="34" rx="3" fill="{t['bar']}"/>
  <text x="24" y="51" font-family="{SANS}" font-weight="700" font-size="{size}" letter-spacing="-.6" fill="{t['title']}">{escape(title)}</text>
  <line x1="{x1:.1f}" y1="40" x2="{W}" y2="40" stroke="{t['line']}" stroke-width="1.5"/>
</svg>
"""


# --------------------------------------------------------------------------- main
def main():
    if "--ttf" in sys.argv:
        i = sys.argv.index("--ttf")
        subset_fonts(sys.argv[i + 1], sys.argv[i + 2])
    for theme in BANNER_THEMES:
        write(f"hello-{theme}.svg", hero(theme))
    for slug, title in HEADINGS:
        for theme in HEADING_THEMES:
            write(f"title-{slug}-{theme}.svg", heading(title, theme))
    for slug, icon, label in BUTTONS:
        write(f"link-{slug}.svg", button(icon, label))


if __name__ == "__main__":
    main()
