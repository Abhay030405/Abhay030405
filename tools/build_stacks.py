"""Build the tech-stack icon rows (assets/stack-*.svg) used in the README.

    python tools/build_stacks.py

Each row is one SVG: uniform dark tiles (Skill Icons style) with the tool's
name underneath. Logos come from Skill Icons where it has them, otherwise
from Simple Icons; tools with no public logo get a lettered tile. Downloaded
logos are cached in tools/icons/ so rebuilding works offline.
"""

import re
import sys
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_svgs import MONO, SANS, font_css, width, write  # noqa: E402

CACHE = Path(__file__).resolve().parent / "icons"
TILE_BG = "#242938"  # Skill Icons dark tile colour

# key -> (caption, source, ref)
#   source "skill": Skill Icons id   | "simple": Simple Icons slug | "mono": tile text
ICONS = {
    "python": ("Python", "skill", "python"),
    "ts": ("TypeScript", "skill", "ts"),
    "js": ("JavaScript", "skill", "js"),
    "java": ("Java", "skill", "java"),
    "go": ("Go", "skill", "go"),
    "fastapi": ("FastAPI", "skill", "fastapi"),
    "nodejs": ("Node.js", "skill", "nodejs"),
    "electron": ("Electron", "skill", "electron"),
    "nextjs": ("Next.js", "skill", "nextjs"),
    "pytorch": ("PyTorch", "skill", "pytorch"),
    "sklearn": ("scikit-learn", "skill", "sklearn"),
    "postgres": ("PostgreSQL", "skill", "postgres"),
    "mongodb": ("MongoDB", "skill", "mongodb"),
    "mysql": ("MySQL", "skill", "mysql"),
    "sqlite": ("SQLite", "skill", "sqlite"),
    "docker": ("Docker", "skill", "docker"),
    "azure": ("Azure", "skill", "azure"),
    "azure-foundry": ("Azure AI Foundry", "skill", "azure"),
    "git": ("Git", "skill", "git"),
    "github": ("GitHub", "skill", "github"),
    "vscode": ("VS Code", "skill", "vscode"),
    "langchain": ("LangChain", "simple", "langchain"),
    "langgraph": ("LangGraph", "simple", "langgraph"),
    "claude": ("Claude API", "simple", "claude"),
    "mcp": ("MCP", "simple", "modelcontextprotocol"),
    "openrouter": ("OpenRouter", "simple", "openrouter"),
    "ollama": ("Ollama", "simple", "ollama"),
    "qdrant": ("Qdrant", "simple", "qdrant"),
    "neo4j": ("Neo4j", "simple", "neo4j"),
    "mediapipe": ("MediaPipe", "simple", "mediapipe"),
    "deepseek": ("DeepSeek", "simple", "deepseek"),
    "rag": ("RAG", "mono", "RAG"),
    "langsmith": ("LangSmith", "mono", "LS"),
    "ragas": ("RAGAS", "mono", "RG"),
    "gemma": ("Gemma 3", "mono", "G3"),
    "treesitter": ("tree-sitter", "mono", "{ }"),
    "tinyfish": ("TinyFish", "mono", "TF"),
}

ROWS = {
    "languages": ["python", "ts", "js", "java"],
    "backend": ["fastapi", "nodejs", "electron"],
    "ai": ["pytorch", "sklearn", "langchain", "langgraph", "claude", "mcp", "openrouter", "ollama", "rag", "langsmith", "ragas"],
    "databases": ["postgres", "mongodb", "mysql", "sqlite", "qdrant", "neo4j"],
    "cloud": ["docker", "azure-foundry"],
    "tools": ["git", "github", "vscode"],
    "orbi": ["ts", "electron", "nodejs", "claude", "mediapipe", "gemma"],
    "moon": ["ts", "vscode", "nodejs", "mcp", "treesitter", "claude", "deepseek"],
    "talnex": ["python", "go", "nextjs", "postgres", "docker", "openrouter", "azure-foundry", "tinyfish"],
}


def fetch(url, dest):
    if not dest.exists():
        CACHE.mkdir(exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": "profile-readme-build"})
        dest.write_bytes(urllib.request.urlopen(req, timeout=30).read())
    return dest.read_text(encoding="utf-8")


def _luminance(hex_color):
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def skill_inner(ref, uid):
    """Inner markup of a 256x256 Skill Icons SVG, ids prefixed to stay unique."""
    svg = fetch(f"https://skillicons.dev/icons?i={ref}&theme=dark", CACHE / f"skill-{ref}.svg")
    inner = re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S).group(1)
    # Skill Icons wraps each icon in a translated <g>; drop the sprite offset
    inner = re.sub(r'^\s*<g transform="translate\([^)]*\)">(.*)</g>\s*$', r"\1", inner, flags=re.S)
    ids = set(re.findall(r'id="([^"]+)"', inner))
    for i in ids:
        inner = re.sub(rf'(id="|url\(#|href="#){re.escape(i)}([")])', rf"\g<1>{uid}-{i}\g<2>", inner)
    return inner


def simple_glyph(ref):
    svg = fetch(f"https://cdn.simpleicons.org/{ref}", CACHE / f"simple-{ref}.svg")
    path = re.search(r'<path d="([^"]+)"', svg).group(1)
    m = re.search(r'fill="(#[0-9a-fA-F]{6})"', svg)
    color = m.group(1) if m else "#ffffff"
    if _luminance(color) < 0.25:  # too dark to read on the dark tile
        color = "#f0f6fc"
    return path, color


def tile(key, x, y, s, uid):
    caption, source, ref = ICONS[key]
    if source == "skill":
        body = f'<svg x="{x}" y="{y}" width="{s}" height="{s}" viewBox="0 0 256 256">{skill_inner(ref, uid)}</svg>'
    else:
        r = s * 60 / 256
        bg = f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{r:.1f}" fill="{TILE_BG}"/>'
        if source == "simple":
            path, color = simple_glyph(ref)
            g = s * 0.56
            body = bg + (f'<g transform="translate({x + (s - g) / 2:.2f} {y + (s - g) / 2:.2f}) scale({g / 24:.4f})">'
                         f'<path d="{path}" fill="{color}"/></g>')
        else:
            fs = s * (0.36 if len(ref) <= 2 else 0.3)
            body = bg + (f'<text x="{x + s / 2}" y="{y + s / 2 + fs * 0.36:.1f}" text-anchor="middle" '
                         f'font-family="{MONO}" font-weight="500" font-size="{fs:.1f}" fill="#c9d1ff">{escape(ref)}</text>')
    return body, caption


def row(name, keys, s=48, gap=14, cap=11.5):
    cells, x = [], 0
    for i, key in enumerate(keys):
        caption = ICONS[key][0]
        cw = max(s, width(caption, "inter-500", cap))
        body, _ = tile(key, x + (cw - s) / 2, 0, s, f"{name}{i}")
        cells.append(body + f'<text x="{x + cw / 2:.1f}" y="{s + 18}" text-anchor="middle" font-family="{SANS}" '
                            f'font-weight="500" font-size="{cap}" fill="#8b949e">{escape(caption)}</text>')
        x += cw + gap
    W, H = round(x - gap), s + 24
    label = ", ".join(ICONS[k][0] for k in keys)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(label)}">
  <title>{escape(label)}</title>
  <style>{font_css("inter-500", "mono-500")}</style>
  {"".join(cells)}
</svg>
"""


def main():
    for name, keys in ROWS.items():
        write(f"stack-{name}.svg", row(name, keys))


if __name__ == "__main__":
    main()
