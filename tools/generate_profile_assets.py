"""Generate the Jango Labs organization-profile SVG assets.

Static, self-contained SVG: no scripts, no external fonts or images, system font stack only.
Run: python3 gen.py <output assets dir>
"""
import math, random, sys
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)

NAVY, GRAPHITE, NAVY2 = "#0B1424", "#111827", "#13273D"
BLUE, CYAN, WHITE, MUTED = "#478BC9", "#6CB1C6", "#F2F6FC", "#A9BED0"
HAIR = "#22374F"
FONT = "'SF Pro Display','SF Pro Text','Helvetica Neue','Segoe UI',Helvetica,Arial,sans-serif"
MONO = "'SF Mono','Menlo','Consolas','Liberation Mono',monospace"


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(title)}" font-family="{FONT}">\n<title>{escape(title)}</title>\n{body}\n</svg>\n')


def t(x, y, s, size, fill=WHITE, weight=400, anchor="start", ls=0, opacity=1, family=None, extra=""):
    # letter-spacing adds trailing space after the last glyph; shift centred text back by half of it
    dx = f' dx="{ls/2:.1f}"' if anchor == "middle" and ls else ""
    fam = f' font-family="{family}"' if family else ""
    op = f' opacity="{opacity}"' if opacity != 1 else ""
    lsa = f' letter-spacing="{ls}"' if ls else ""
    return (f'<text x="{x}" y="{y}"{dx} font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}"{lsa}{op}{fam}{extra}>{escape(s)}</text>')


def background(w, h, rx, gid, glow=(0.5, 0.0, 0.55), glow2=None):
    gx, gy, gr = glow
    s = f'''<defs>
  <linearGradient id="{gid}bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{NAVY}"/><stop offset="0.6" stop-color="#0D1829"/><stop offset="1" stop-color="{GRAPHITE}"/>
  </linearGradient>
  <radialGradient id="{gid}glow" cx="{gx}" cy="{gy}" r="{gr}">
    <stop offset="0" stop-color="{BLUE}" stop-opacity="0.22"/><stop offset="0.55" stop-color="{BLUE}" stop-opacity="0.05"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/>
  </radialGradient>'''
    if glow2:
        hx, hy, hr = glow2
        s += f'''
  <radialGradient id="{gid}glow2" cx="{hx}" cy="{hy}" r="{hr}">
    <stop offset="0" stop-color="{CYAN}" stop-opacity="0.14"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/>
  </radialGradient>'''
    s += f'''
  <pattern id="{gid}grid" width="40" height="40" patternUnits="userSpaceOnUse">
    <path d="M40 0H0V40" fill="none" stroke="{WHITE}" stroke-opacity="0.025" stroke-width="1"/>
  </pattern>
  <clipPath id="{gid}clip"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>
</defs>
<g clip-path="url(#{gid}clip)">
<rect width="{w}" height="{h}" fill="url(#{gid}bg)"/>
<rect width="{w}" height="{h}" fill="url(#{gid}grid)"/>
<rect width="{w}" height="{h}" fill="url(#{gid}glow)"/>'''
    if glow2:
        s += f'\n<rect width="{w}" height="{h}" fill="url(#{gid}glow2)"/>'
    return s


def frame(w, h, rx):
    return (f'</g>\n<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="{rx}" fill="none" stroke="{HAIR}" stroke-width="1"/>')


# ---------------------------------------------------------------- adaptive theme
# Every asset is drawn once in the dark palette; its light twin (<name>-light.svg) swaps colours only,
# so both themes share one layout. READMEs pick the twin with <picture> + prefers-color-scheme.
LIGHT = {
    "#0B1424": "#F7FAFD", "#0D1829": "#F1F5FA", "#111827": "#EAF0F7",   # background gradient
    "#13273D": "#E3EBF4", "#16324E": "#D6E5F3", "#22374F": "#CBD7E4",   # panels, accent panel, hairline
    "#F2F6FC": "#0F1E33", "#FFFFFF": "#0F1E33", "#C8D7E8": "#2E4A6B",   # primary type
    "#A9BED0": "#46617E", "#93A9BE": "#4B6076",                         # secondary type (>= 5.6:1 on light cards)
    "#478BC9": "#2F6FAE", "#6CB1C6": "#216A80",                         # blue and cyan accents (>= 4.6:1 / 5.3:1)
}


def to_light(svg_text):
    import re
    return re.sub(r"#[0-9A-Fa-f]{6}\b", lambda m: LIGHT.get(m.group(0).upper(), m.group(0)), svg_text)


def write_themed(out, files):
    """Write each asset (dark palette) and its light twin."""
    for name, content in files.items():
        (out / name).write_text(content)
        (out / name.replace(".svg", "-light.svg")).write_text(to_light(content))


def overline(x, y, s, anchor="start", fill=CYAN):
    return t(x, y, s.upper(), 15, fill, 600, anchor, ls=4.2)


# ---------------------------------------------------------------- hero
def hero():
    W, H = 1600, 480
    rnd = random.Random(7)
    b = [background(W, H, 18, "h", glow=(0.5, 0.42, 0.62), glow2=(0.86, 0.2, 0.35))]
    cx, cy = 800, 252
    # orbital system
    for i, (rx, ry, rot, op, dash) in enumerate([(700, 168, -7, .10, ""), (600, 134, -7, .16, ""), (500, 102, -7, .09, "2 7"),
                                                 (760, 196, 9, .06, ""), (420, 78, 9, .08, "1 9")]):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        b.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" transform="rotate({rot} {cx} {cy})" fill="none" '
                 f'stroke="{CYAN if i % 2 else BLUE}" stroke-opacity="{op}" stroke-width="1"{da}/>')
    # nodes travelling on the orbits
    for rx, ry, rot, ang, r, col in [(700, 168, -7, 200, 3.2, CYAN), (600, 134, -7, 335, 2.6, BLUE), (760, 196, 9, 20, 2.4, CYAN),
                                     (600, 134, -7, 150, 2.2, WHITE), (500, 102, -7, 255, 2.0, CYAN), (760, 196, 9, 160, 2.8, BLUE)]:
        a = math.radians(ang); ro = math.radians(rot)
        x0, y0 = rx * math.cos(a), ry * math.sin(a)
        x = cx + x0 * math.cos(ro) - y0 * math.sin(ro); y = cy + x0 * math.sin(ro) + y0 * math.cos(ro)
        b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r*4}" fill="{col}" fill-opacity="0.08"/>'
                 f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}" fill-opacity="0.9"/>')
    # constellations at the edges (keep centre clear for type)
    for side in (0, 1):
        pts = []
        for _ in range(11):
            x = rnd.uniform(70, 330) if side == 0 else rnd.uniform(1270, 1530)
            pts.append((x, rnd.uniform(60, 420)))
        for i, p in enumerate(pts):
            near = sorted(pts, key=lambda q: (q[0]-p[0])**2 + (q[1]-p[1])**2)[1:3]
            for q in near:
                b.append(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{BLUE}" stroke-opacity="0.22" stroke-width="1"/>')
        for p in pts:
            b.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="1.8" fill="{CYAN}" fill-opacity="0.65"/>')
    # fine horizon lines
    b.append(f'<line x1="0" y1="{cy}" x2="{W}" y2="{cy}" stroke="{WHITE}" stroke-opacity="0.035"/>')
    b.append(f'<line x1="{cx}" y1="0" x2="{cx}" y2="{H}" stroke="{WHITE}" stroke-opacity="0.03"/>')
    # soft plate behind the type
    b.append(f'<defs><radialGradient id="hplate" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{NAVY}" stop-opacity="0.85"/>'
             f'<stop offset="1" stop-color="{NAVY}" stop-opacity="0"/></radialGradient>'
             f'<linearGradient id="htype" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#C8D7E8"/></linearGradient></defs>')
    b.append(f'<ellipse cx="{cx}" cy="{cy}" rx="560" ry="150" fill="url(#hplate)"/>')
    b.append(t(cx, 236, "JANGO LABS", 92, "url(#htype)", 600, "middle", ls=30))
    b.append(f'<line x1="{cx-34}" y1="272" x2="{cx+34}" y2="272" stroke="{CYAN}" stroke-opacity="0.8" stroke-width="1.5"/>')
    b.append(t(cx, 312, "INTELLIGENCE WITH PURPOSE", 19, CYAN, 600, "middle", ls=9))
    b.append(t(cx, 352, "Building intelligent systems for real-world challenges", 22, MUTED, 300, "middle", ls=0.3))
    b.append(frame(W, H, 18))
    return svg(W, H, "\n".join(b), "Jango Labs — Intelligence with purpose. Building intelligent systems for real-world challenges.")


# ---------------------------------------------------------------- section title strip
def section(name, kicker, title, sub):
    W, H = 1600, 190
    b = [f'<rect width="{W}" height="{H}" fill="none"/>']
    b.append(f'<line x1="0" y1="40" x2="{W}" y2="40" stroke="{BLUE}" stroke-opacity="0.35"/>')
    b.append(f'<rect x="0" y="38" width="120" height="4" fill="{CYAN}"/>')
    b.append(t(0, 92, kicker.upper(), 15, BLUE, 600, ls=4.2))
    b.append(t(0, 140, title, 40, MUTED, 300, ls=-0.3))
    if sub:
        b.append(t(0, 176, sub, 19, "#93A9BE", 400))
    return name, svg(W, H, "\n".join(b), f"{kicker}: {title}")


# ---------------------------------------------------------------- AI Universe flagship
AGENTS = ["Schedule", "Travel", "Home", "Knowledge", "Photography", "Meals", "Health", "Admin", "Purchases", "Money"]


def universe_hero():
    W, H = 1600, 640
    b = [background(W, H, 18, "u", glow=(0.74, 0.5, 0.5), glow2=(0.1, 0.05, 0.4))]
    x = 88
    b.append(overline(x, 120, "Flagship platform"))
    b.append(t(x, 196, "AI Universe", 74, WHITE, 600, ls=-1))
    for i, line in enumerate(["A private, multi-agent AI ecosystem for everyday",
                              "life. One orchestrator routes each request to a",
                              "specialist; one gateway checks every action;",
                              "the owner approves what matters."]):
        b.append(t(x, 254 + i * 36, line, 25, MUTED, 300))
    # stats
    stats = [("10", "specialist agents"), ("1", "safety gateway"), ("445", "automated tests"), ("Local", "AI model by default")]
    for i, (n, l) in enumerate(stats):
        sx = x + i * 172
        b.append(f'<line x1="{sx}" y1="448" x2="{sx+136}" y2="448" stroke="{BLUE}" stroke-opacity="0.45"/>')
        b.append(t(sx, 504, n, 46, WHITE, 500, ls=-0.5))
        b.append(t(sx, 534, l, 16, MUTED, 400))
    b.append(t(x, 590, "In active use  ·  Community Edition v1.0.0-rc.1  ·  MIT  ·  Node.js 24 · SQLite · Ollama · MCP", 16, "#93A9BE", 500, ls=0.6))
    # orbital agent diagram
    cx, cy = 1170, 320
    for r, op, dash in [(250, .10, ""), (205, .22, ""), (118, .35, "3 6"), (60, .5, "")]:
        da = f' stroke-dasharray="{dash}"' if dash else ""
        b.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{CYAN if r==118 else BLUE}" stroke-opacity="{op}"{da}/>')
    b.append(f'<defs><radialGradient id="ucore"><stop offset="0" stop-color="{BLUE}" stop-opacity="0.55"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></radialGradient></defs>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="110" fill="url(#ucore)"/>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="44" fill="{NAVY2}" stroke="{CYAN}" stroke-width="1.5"/>')
    b.append(t(cx, cy + 4, "ORCHESTRATOR", 11, WHITE, 600, "middle", ls=1.6))
    b.append(t(cx, cy - 126, "SAFETY GATEWAY", 11, CYAN, 600, "middle", ls=2.4, opacity=0.9))
    for i, name in enumerate(AGENTS):
        a = math.radians(-90 + i * 36)
        ax, ay = cx + 205 * math.cos(a), cy + 205 * math.sin(a)
        ix, iy = cx + 60 * math.cos(a), cy + 60 * math.sin(a)
        b.append(f'<line x1="{ix:.1f}" y1="{iy:.1f}" x2="{ax:.1f}" y2="{ay:.1f}" stroke="{BLUE}" stroke-opacity="0.28"/>')
        b.append(f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="16" fill="{CYAN}" fill-opacity="0.10"/>')
        b.append(f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="6" fill="{NAVY}" stroke="{CYAN}" stroke-width="1.5"/>')
        lx, ly = cx + 240 * math.cos(a), cy + 240 * math.sin(a) + 5
        anchor = "middle" if abs(math.cos(a)) < 0.3 else ("start" if math.cos(a) > 0 else "end")
        if anchor == "middle":
            ly += 8 if math.sin(a) > 0 else -4
        b.append(t(round(lx, 1), round(ly, 1), name, 15, WHITE, 500, anchor, opacity=0.92))
    b.append(frame(W, H, 18))
    return svg(W, H, "\n".join(b), "AI Universe — flagship platform: a private multi-agent AI ecosystem with ten specialist agents, one safety gateway and 445 automated tests.")


def universe_arch():
    W, H = 1600, 820
    b = [background(W, H, 18, "a", glow=(0.5, 0.52, 0.6))]
    b.append(overline(88, 92, "Architecture"))
    b.append(t(88, 140, "Every action passes one checkpoint", 40, WHITE, 500, ls=-0.4))
    b.append(t(88, 176, "The model reasons; code enforces the rules; the owner decides.", 20, MUTED, 300))
    L, R = 88, 1340  # main column; right rail for the approval loop
    cw = R - L

    def band(y, h, label, detail, accent=False):
        fill = "#16324E" if accent else NAVY2
        so = 0.9 if accent else 0.35
        col = CYAN if accent else BLUE
        out = [f'<rect x="{L}" y="{y}" width="{cw}" height="{h}" rx="12" fill="{fill}" fill-opacity="{0.9 if accent else 0.55}" stroke="{col}" stroke-opacity="{so}"/>',
               t(L + 28, y + h / 2 + 7, label.upper(), 15, CYAN if accent else WHITE, 600, ls=2.6)]
        out.append(t(L + 300, y + h / 2 + 7, detail, 18, MUTED if not accent else WHITE, 400, opacity=1 if accent else 0.95))
        return out

    def arrow(y1, y2, x=None):
        x = x or (L + cw / 2)
        return [f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2-7}" stroke="{CYAN}" stroke-opacity="0.6" stroke-width="1.5"/>',
                f'<path d="M{x-5} {y2-9} L{x} {y2-1} L{x+5} {y2-9}" fill="none" stroke="{CYAN}" stroke-opacity="0.8" stroke-width="1.5"/>']

    y = 220
    b += band(y, 64, "Owner", "Dashboard  ·  Ask box on every page  ·  Claude apps via MCP")
    b += arrow(y + 64, y + 96)
    y = 316
    b += band(y, 64, "Orchestrator", "Intent routing  ·  least-context prompts  ·  overclaim check")
    b += arrow(y + 64, y + 96)
    # agents row
    y = 412
    b.append(f'<rect x="{L}" y="{y}" width="{cw}" height="92" rx="12" fill="{NAVY2}" fill-opacity="0.35" stroke="{BLUE}" stroke-opacity="0.25" stroke-dasharray="3 5"/>')
    b.append(t(L + 28, y + 28, "TEN SPECIALIST AGENTS", 13, MUTED, 600, ls=2.4))
    pw, gap = 112, 9.8
    for i, name in enumerate(AGENTS):
        px = L + 28 + i * (pw + gap)
        b.append(f'<rect x="{px:.1f}" y="{y+42}" width="{pw}" height="34" rx="17" fill="{NAVY}" stroke="{CYAN}" stroke-opacity="0.45"/>')
        b.append(t(round(px + pw / 2, 1), y + 64, name, 14, WHITE, 500, "middle"))
    b += arrow(y + 92, y + 124)
    y = 536
    b += band(y, 72, "Gateway", "Tool allow-list  ·  approvals  ·  capped standing permissions  ·  hash-chained audit  ·  undo", accent=True)
    b += arrow(y + 72, y + 104)
    y = 640
    b += band(y, 64, "Shared services", "Calendar & tasks  ·  review queue  ·  encrypted document vault  ·  memory  ·  scheduler")
    # bottom foundations
    y = 736
    found = [("SQLite stores", "on the owner's Mac"), ("macOS Keychain", "secrets · backup key"),
             ("Local model", "Ollama, by default"), ("Claude", "optional; health & money blocked")]
    fw = (cw - 3 * 16) / 4
    for i, (a, d) in enumerate(found):
        fx = L + i * (fw + 16)
        b.append(f'<rect x="{fx:.1f}" y="{y}" width="{fw:.1f}" height="56" rx="10" fill="{NAVY}" stroke="{BLUE}" stroke-opacity="0.3"/>')
        b.append(t(round(fx + 22, 1), y + 25, a, 16, WHITE, 600))
        b.append(t(round(fx + 22, 1), y + 45, d, 14, MUTED, 400))
    # connector from services to foundations
    b.append(f'<line x1="{L}" y1="{y-16}" x2="{R}" y2="{y-16}" stroke="{BLUE}" stroke-opacity="0.18"/>')
    # approval loop on right rail
    rx = R + 70
    b.append(f'<path d="M{R} {536+36} H{rx} V{220+32} H{R+8}" fill="none" stroke="{CYAN}" stroke-opacity="0.75" stroke-width="1.5" stroke-dasharray="5 5"/>')
    b.append(f'<path d="M{R+15} {220+27} L{R+7} {220+32} L{R+15} {220+37}" fill="none" stroke="{CYAN}" stroke-width="1.5"/>')
    b.append(t(rx + 20, 398, "APPROVAL", 13, CYAN, 600, ls=2.4))
    b.append(t(rx + 20, 420, "REQUIRED", 13, CYAN, 600, ls=2.4))
    b.append(t(rx + 20, 450, "Proposals wait", 15, MUTED, 400))
    b.append(t(rx + 20, 470, "for the owner;", 15, MUTED, 400))
    b.append(t(rx + 20, 490, "they expire in 24 h.", 15, MUTED, 400))
    b.append(frame(W, H, 18))
    return svg(W, H, "\n".join(b), "AI Universe architecture: owner, orchestrator, ten specialist agents, a gateway that checks every action, shared services, and local storage and models.")


# ---------------------------------------------------------------- project cards
def glyph(kind, gx, gy):
    s = []
    if kind == "oracle":   # knowledge graph in a hexagon
        pts = [(gx + 62 * math.cos(math.radians(a)), gy + 62 * math.sin(math.radians(a))) for a in range(-90, 270, 60)]
        s.append('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f'" fill="none" stroke="{BLUE}" stroke-opacity="0.45"/>')
        inner = [(gx + 30 * math.cos(math.radians(a)), gy + 30 * math.sin(math.radians(a))) for a in range(-60, 300, 120)]
        for p in pts:
            for q in inner:
                if (p[0]-q[0])**2 + (p[1]-q[1])**2 < 62**2:
                    s.append(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{CYAN}" stroke-opacity="0.35"/>')
        for q in inner:
            s.append(f'<line x1="{gx}" y1="{gy}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{CYAN}" stroke-opacity="0.5"/>')
        for x, y in pts + inner:
            s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="{NAVY}" stroke="{CYAN}" stroke-width="1.4"/>')
        s.append(f'<circle cx="{gx}" cy="{gy}" r="6" fill="{CYAN}"/>')
    elif kind == "gdi":    # wireframe globe
        r = 64
        s.append(f'<circle cx="{gx}" cy="{gy}" r="{r}" fill="{BLUE}" fill-opacity="0.06" stroke="{BLUE}" stroke-opacity="0.6"/>')
        for k in (0.3, 0.62, 0.88):
            s.append(f'<ellipse cx="{gx}" cy="{gy}" rx="{r*k:.1f}" ry="{r}" fill="none" stroke="{CYAN}" stroke-opacity="0.3"/>')
        for dy in (-40, -18, 0, 18, 40):
            hw = math.sqrt(r*r - dy*dy)
            s.append(f'<ellipse cx="{gx}" cy="{gy+dy}" rx="{hw:.1f}" ry="{hw*0.12:.1f}" fill="none" stroke="{CYAN}" stroke-opacity="0.25"/>')
        s.append(f'<ellipse cx="{gx}" cy="{gy}" rx="{r+22}" ry="22" transform="rotate(-18 {gx} {gy})" fill="none" stroke="{CYAN}" stroke-opacity="0.55" stroke-dasharray="2 5"/>')
        for dx, dy in [(-20, -26), (28, 8), (-6, 34), (40, -30)]:
            s.append(f'<circle cx="{gx+dx}" cy="{gy+dy}" r="3" fill="{CYAN}"/><circle cx="{gx+dx}" cy="{gy+dy}" r="9" fill="{CYAN}" fill-opacity="0.15"/>')
    elif kind == "geo":    # stacked fused layers
        for i, op in enumerate([0.25, 0.4, 0.6, 0.9]):
            y = gy + 36 - i * 24
            s.append(f'<path d="M{gx-64} {y} L{gx} {y-28} L{gx+64} {y} L{gx} {y+28} Z" fill="{BLUE}" fill-opacity="{0.05+i*0.03:.2f}" stroke="{CYAN if i==3 else BLUE}" stroke-opacity="{op}"/>')
        s.append(f'<circle cx="{gx+14}" cy="{gy-36}" r="4" fill="{CYAN}"/><circle cx="{gx+14}" cy="{gy-36}" r="12" fill="none" stroke="{CYAN}" stroke-opacity="0.6"/>')
        s.append(f'<line x1="{gx+14}" y1="{gy-24}" x2="{gx+14}" y2="{gy+44}" stroke="{CYAN}" stroke-opacity="0.5" stroke-dasharray="2 4"/>')
    elif kind == "govcon":  # six-factor radar
        r = 62
        for k in (1, 0.66, 0.33):
            pts = [(gx + r*k*math.cos(math.radians(a)), gy + r*k*math.sin(math.radians(a))) for a in range(-90, 270, 60)]
            s.append('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f'" fill="none" stroke="{BLUE}" stroke-opacity="{0.25+0.2*k:.2f}"/>')
        for a in range(-90, 270, 60):
            s.append(f'<line x1="{gx}" y1="{gy}" x2="{gx+r*math.cos(math.radians(a)):.1f}" y2="{gy+r*math.sin(math.radians(a)):.1f}" stroke="{BLUE}" stroke-opacity="0.3"/>')
        vals = [0.9, 0.62, 0.75, 0.55, 0.8, 0.45]
        pts = [(gx + r*v*math.cos(math.radians(-90+i*60)), gy + r*v*math.sin(math.radians(-90+i*60))) for i, v in enumerate(vals)]
        s.append('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f'" fill="{CYAN}" fill-opacity="0.16" stroke="{CYAN}" stroke-width="1.6"/>')
        for x, y in pts:
            s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{CYAN}"/>')
    elif kind == "photo":  # aperture
        r = 62
        hexp = [(gx + 22*math.cos(math.radians(a)), gy + 22*math.sin(math.radians(a))) for a in range(0, 360, 60)]
        s.append(f'<defs><clipPath id="apclip"><circle cx="{gx}" cy="{gy}" r="{r-8}"/></clipPath></defs>')
        s.append('<g clip-path="url(#apclip)">')
        for i, (x, y) in enumerate(hexp):
            a = math.radians(i * 60 + 90)
            ex, ey = x + 70*math.cos(a), y + 70*math.sin(a)
            s.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{CYAN}" stroke-opacity="0.45"/>')
        s.append('</g>')
        s.append(f'<circle cx="{gx}" cy="{gy}" r="{r}" fill="none" stroke="{BLUE}" stroke-opacity="0.6"/>')
        s.append(f'<circle cx="{gx}" cy="{gy}" r="{r-8}" fill="none" stroke="{BLUE}" stroke-opacity="0.2"/>')
        s.append('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in hexp) + f'" fill="{CYAN}" fill-opacity="0.15" stroke="{CYAN}" stroke-width="1.6"/>')
    elif kind == "prompt":  # stacked prompt sheets
        for i in range(3):
            o = (2 - i) * 12
            op = [0.25, 0.45, 0.95][i]
            s.append(f'<rect x="{gx-52+o}" y="{gy-58+o}" width="96" height="108" rx="10" fill="{NAVY}" stroke="{CYAN if i==2 else BLUE}" stroke-opacity="{op}"/>')
        x0, y0 = gx - 28, gy - 22
        s.append(t(x0 + 10, y0 + 8, ">", 22, CYAN, 600, family=MONO))
        for k, w in enumerate([52, 40, 56, 30]):
            s.append(f'<rect x="{x0+30 if k==0 else x0+10}" y="{y0+k*16:.0f}" width="{w-(20 if k==0 else 0)}" height="4" rx="2" fill="{WHITE if k==0 else MUTED}" fill-opacity="{0.9 if k==0 else 0.45}"/>')
    return "\n".join(s)


def wrap(text, n):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n and cur:
            lines.append(cur); cur = w
        else:
            cur = f"{cur} {w}".strip()
    lines.append(cur)
    return lines


def card(fname, kind, kicker, title, desc, feats, status, meta, alt, title_size=46):
    W, H = 800, 600
    gid = fname.split("-")[0][:4]
    titles = title if isinstance(title, list) else [title]
    b = [background(W, H, 22, gid, glow=(0.85, 0.12, 0.6))]
    b.append(glyph(kind, 652, 128))
    x = 52
    b.append(overline(x, 82, kicker))
    for i, line in enumerate(titles):
        b.append(t(x, 140 + i * (title_size + 6), line, title_size, WHITE, 600, ls=-0.6))
    dl = wrap(desc, 50)
    dy = 140 + (len(titles) - 1) * (title_size + 6) + 50
    for i, line in enumerate(dl):
        b.append(t(x, dy + i * 31, line, 21, MUTED, 300))
    assert dy + (len(dl) - 1) * 31 < 372, (fname, "description too long")
    # fixed lower block so paired cards line up
    b.append(f'<line x1="{x}" y1="388" x2="{W-52}" y2="388" stroke="{BLUE}" stroke-opacity="0.22"/>')
    for i, f in enumerate(feats):
        yy = 428 + i * 34
        b.append(f'<rect x="{x}" y="{yy-8}" width="10" height="2" fill="{CYAN}"/>')
        b.append(t(x + 24, yy, f, 19, WHITE, 400, opacity=0.92))
    by = H - 42
    sw = 14 + len(status) * 8.6
    b.append(f'<rect x="{x}" y="{by-22}" width="{sw:.0f}" height="34" rx="17" fill="{BLUE}" fill-opacity="0.16" stroke="{BLUE}" stroke-opacity="0.6"/>')
    b.append(t(round(x + sw / 2, 1), by, status, 14, WHITE, 600, "middle", ls=0.6))
    b.append(t(round(x + sw + 18, 1), by, meta, 15, "#93A9BE", 500, ls=0.3))
    b.append(t(W - 52, by, "VIEW  →", 13, CYAN, 600, "end", ls=2.2))
    b.append(frame(W, H, 22))
    return fname, svg(W, H, "\n".join(b), alt)


CARDS = [
    card("oracle-card.svg", "oracle", "AI second brain", "The Oracle",
         "A private, local-first memory: capture what you already receive, let a local model file the facts, and get answers that arrive with their evidence.",
         ["Immutable originals, plain-Markdown vault", "Hybrid retrieval with cited answers", "Uncertain facts wait for owner review"],
         "IN ACTIVE USE", "v1.0.0-rc.1  ·  Community Edition  ·  313 tests",
         "The Oracle — AI second brain. Local-first knowledge with cited answers. In active use; Community Edition release candidate v1.0.0-rc.1, 313 tests."),
    card("gdi-card.svg", "gdi", "Defense & security intelligence", ["Global Defense", "Intelligence"],
         "Public defense reporting organised by country and domain on an interactive 3D globe, with a daily briefing in which every statement is cited.",
         ["Statement-level citation validation", "Evidence levels for market intelligence", "Multilingual intake with provenance"],
         "IN ACTIVE USE", "v1.0.0-rc.1  ·  Community Edition  ·  262 tests",
         "Global Defense Intelligence — cited defense reporting on a 3D globe. In active use; Community Edition release candidate v1.0.0-rc.1, 262 tests.", title_size=42),
    card("geofusion-card.svg", "geo", "Geospatial data fusion", "GeoFusion AI",
         "Fuses public aviation, maritime, weather, hazard and infrastructure data. Deterministic analysis computes the answer; a local model explains it.",
         ["Eight investigation scenarios", "Live aviation with flight analysis", "AI execution trace for every answer"],
         "PUBLIC DEMONSTRATION EDITION", "v1.1.0  ·  138 tests",
         "GeoFusion AI — local geospatial data fusion with deterministic analysis. Public Demonstration Edition v1.1.0, 138 tests."),
    card("govcon-card.svg", "govcon", "Federal opportunity intelligence", ["GovCon Intelligence", "Agent"],
         "Finds U.S. federal contracting opportunities in free public sources, detects what changed and scores each with a transparent six-factor model.",
         ["New, changed and recompete detection", "Daily seven-sheet Excel report", "Plain-English questions, answered from data"],
         "IN ACTIVE USE", "v1.0.0-rc.1  ·  Release Candidate  ·  38 tests",
         "GovCon Intelligence Agent — federal contracting opportunities scored with a transparent six-factor model. In active use; public release candidate v1.0.0-rc.1, 38 tests.", title_size=42),
    card("photovault-card.svg", "photo", "Photography library", "AI PhotoVault",
         "A private, self-hosted photography library with meaning-based search and intelligent curation. Originals are never modified.",
         ["Natural-language and visual-similarity search", "AI Curator with plain-language reasons", "Duplicates, versions and offline map"],
         "IN ACTIVE USE", "v1.0.0  ·  Stable Release  ·  530 tests",
         "AI PhotoVault — self-hosted photography library with semantic search and curation. In active use; stable release v1.0.0, 530 tests."),
    card("prompt-library-card.svg", "prompt", "Prompt management", "AI Prompt Library",
         "Keep the prompts that work and find them in seconds with forgiving search. No cloud, no account, no tracking.",
         ["Full-text search with typo tolerance", "JSON and CSV import with duplicate checks", "Copy straight into Claude, ChatGPT or Gemini"],
         "IN ACTIVE USE", "v1.0.0  ·  Stable Release  ·  Next.js · SQLite",
         "AI Prompt Library — private, local prompt manager with forgiving search. In active use; stable release v1.0.0."),
]


# ---------------------------------------------------------------- design philosophy
def philosophy():
    W, H = 1600, 560
    b = [background(W, H, 18, "p", glow=(0.5, 1.0, 0.7))]
    b.append(overline(88, 100, "Design principles"))
    b.append(t(88, 150, "How every Jango Labs system is built", 42, WHITE, 500, ls=-0.4))
    cols = [("01", "Local first", ["Services bind to 127.0.0.1.", "AI runs on local models", "unless the owner chooses", "otherwise."]),
            ("02", "Evidence before eloquence", ["Numbers come from code.", "AI explains and cites its", "sources, or says it does", "not know."]),
            ("03", "People decide", ["Nothing is sent, bought,", "deleted or published", "without the owner's", "approval."]),
            ("04", "Honest status", ["Every project separates", "what is implemented and", "tested from what is", "only planned."])]
    cw = (W - 176 - 3 * 32) / 4
    for i, (n, h, lines) in enumerate(cols):
        x = 88 + i * (cw + 32)
        b.append(f'<rect x="{x:.1f}" y="206" width="{cw:.1f}" height="290" rx="16" fill="{NAVY2}" fill-opacity="0.45" stroke="{BLUE}" stroke-opacity="0.28"/>')
        b.append(f'<rect x="{x:.1f}" y="206" width="{cw:.1f}" height="3" fill="{CYAN if i==0 else BLUE}" fill-opacity="{0.9 if i==0 else 0.5}"/>')
        b.append(t(round(x + 30, 1), 268, n, 15, CYAN, 600, ls=3, family=MONO))
        b.append(t(round(x + 30, 1), 318, h, 26 if len(h) < 16 else 23, WHITE, 500, ls=-0.2))
        for k, ln in enumerate(lines):
            b.append(t(round(x + 30, 1), 368 + k * 29, ln, 19, MUTED, 300))
    b.append(frame(W, H, 18))
    return svg(W, H, "\n".join(b), "Design principles: local first; evidence before eloquence; people decide; honest status.")


def footer():
    W, H = 1600, 260
    b = [background(W, H, 18, "f", glow=(0.5, 1.2, 0.8))]
    cx = 800
    for rx, op in [(420, .10), (300, .16)]:
        b.append(f'<ellipse cx="{cx}" cy="{H+40}" rx="{rx}" ry="{rx*0.32:.0f}" fill="none" stroke="{CYAN}" stroke-opacity="{op}"/>')
    b.append(t(cx, 96, "JANGO LABS", 26, WHITE, 600, "middle", ls=12))
    b.append(f'<line x1="{cx-22}" y1="120" x2="{cx+22}" y2="120" stroke="{CYAN}" stroke-opacity="0.8"/>')
    b.append(t(cx, 158, "An independent portfolio of applied-AI systems by Jango Unwalla", 19, MUTED, 300, "middle"))
    b.append(t(cx, 192, "Conceived and directed by a person  ·  built with AI-assisted development  ·  MIT licensed", 15, "#93A9BE", 500, "middle", ls=0.6))
    b.append(frame(W, H, 18))
    return svg(W, H, "\n".join(b), "Jango Labs — an independent portfolio of applied-AI systems by Jango Unwalla. Conceived and directed by a person, built with AI-assisted development. MIT licensed.")


files = {"jango-labs-hero.svg": hero(), "ai-universe-hero.svg": universe_hero(),
         "ai-universe-architecture.svg": universe_arch(), "design-philosophy.svg": philosophy(), "footer.svg": footer()}
for name, content in CARDS:
    files[name] = content
for name, content in [section("section-flagship.svg", "01 — Flagship", "The platform at the centre", ""),
                      section("section-portfolio.svg", "02 — Portfolio", "Systems built for specific problems", ""),
                      section("section-principles.svg", "03 — Principles", "What does not change between projects", "")]:
    files[name] = content
write_themed(OUT, files)
print("\n".join(sorted(files)))
