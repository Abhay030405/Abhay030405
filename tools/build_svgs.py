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
ACCENT = "#8aa4ff"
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


def hero():
    """Bright gradient banner: identity on the left, key facts on a frosted panel."""
    W, H = 1200, 300
    lines = [
        "building agentic systems that hold up in production",
        "multi-agent orchestration · RAG · tool use · MCP",
        "evaluating LLMs against ground truth",
    ]
    facts = [
        ("EXPERIENCE", "Software Engineer Intern · EmployLabs"),
        ("FOCUS", "Agentic AI · RAG · LLM Evaluation"),
        ("EDUCATION", "B.Tech · MNNIT Allahabad"),
    ]
    px, py, pw, ph = 788, 52, 360, 196
    fact_svg = []
    for i, (label, value) in enumerate(facts):
        y = py + 46 + i * 56
        fact_svg.append(
            f'<text x="{px + 28}" y="{y}" font-family="{MONO}" font-weight="500" font-size="11.5" letter-spacing="2" fill="#ffffff" fill-opacity=".72">{label}</text>'
            f'<text x="{px + 28}" y="{y + 24}" font-family="{SANS}" font-weight="600" font-size="17" fill="#ffffff">{escape(value)}</text>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Abhay Agarwal, Software Engineer and AI Engineer. Experience: Software Engineer Intern at EmployLabs. Focus: Agentic AI, RAG, LLM evaluation. Education: B.Tech, MNNIT Allahabad.">
  <title>Abhay Agarwal · Software Engineer · AI Engineer</title>
  <style>{font_css("inter-400", "inter-600", "inter-700", "mono-400", "mono-500")}</style>
  <defs>
    <linearGradient id="base" x1="0" y1="0" x2="1" y2=".35">
      <stop offset="0" stop-color="#3730a3"/><stop offset=".45" stop-color="#6d28d9"/><stop offset=".8" stop-color="#c026d3"/><stop offset="1" stop-color="#e11d48"/>
    </linearGradient>
    <radialGradient id="cyan" cx=".08" cy="1.05" r=".55"><stop offset="0" stop-color="#22d3ee" stop-opacity=".85"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></radialGradient>
    <radialGradient id="amber" cx=".98" cy="-.1" r=".5"><stop offset="0" stop-color="#fb923c" stop-opacity=".8"/><stop offset="1" stop-color="#fb923c" stop-opacity="0"/></radialGradient>
    <radialGradient id="blue" cx=".45" cy=".1" r=".45"><stop offset="0" stop-color="#3b82f6" stop-opacity=".45"/><stop offset="1" stop-color="#3b82f6" stop-opacity="0"/></radialGradient>
    <linearGradient id="shade" x1="0" x2="1"><stop offset="0" stop-color="#0b1020" stop-opacity=".35"/><stop offset=".6" stop-color="#0b1020" stop-opacity="0"/></linearGradient>
    <filter id="grain" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/>
      <feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .55 0"/>
    </filter>
    <clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath>
  </defs>
  <g clip-path="url(#c)">
    <rect width="{W}" height="{H}" fill="url(#base)"/>
    <rect width="{W}" height="{H}" fill="url(#blue)"/>
    <rect width="{W}" height="{H}" fill="url(#cyan)"/>
    <rect width="{W}" height="{H}" fill="url(#amber)"/>
    <rect width="{W}" height="{H}" fill="url(#shade)"/>
    <rect width="{W}" height="{H}" filter="url(#grain)" opacity=".07"/>
  </g>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="17.5" fill="none" stroke="#ffffff" stroke-opacity=".18"/>

  <rect x="64" y="70" width="20" height="2" rx="1" fill="#ffffff"/>
  <text x="96" y="76" font-family="{MONO}" font-weight="500" font-size="13" letter-spacing="2.5" fill="#ffffff" fill-opacity=".9">SOFTWARE ENGINEER  ·  AI ENGINEER</text>
  <text x="60" y="148" font-family="{SANS}" font-weight="700" font-size="62" letter-spacing="-1.5" fill="#ffffff">Abhay Agarwal</text>
  <text x="64" y="191" font-family="{SANS}" font-size="19" fill="#ffffff" fill-opacity=".86">I build agentic AI systems, and the evaluations that prove they work.</text>
  <rect x="64" y="214" width="660" height="42" rx="11" fill="#ffffff" fill-opacity=".12" stroke="#ffffff" stroke-opacity=".28"/>
  <text x="82" y="240" font-family="{MONO}" font-size="15" fill="#ffffff" fill-opacity=".8">›</text>
  {typing_animation(lines, 100, 240, 15, color="#ffffff", cursor_color="#ffffff")}

  <rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="16" fill="#ffffff" fill-opacity=".12" stroke="#ffffff" stroke-opacity=".3"/>
  {"".join(fact_svg)}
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
    "light": {"title": "#1f2328", "bar": "#3b5bdb", "line": "#d0d7de"},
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
    write("cover.svg", hero())
    for slug, title in HEADINGS:
        for theme in HEADING_THEMES:
            write(f"heading-{slug}-{theme}.svg", heading(title, theme))
    for slug, icon, label in BUTTONS:
        write(f"btn-{slug}.svg", button(icon, label))


if __name__ == "__main__":
    main()
