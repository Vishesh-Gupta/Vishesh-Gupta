"""Builds the animated profile card: assets/profile-{,mobile-}{dark,light}.svg

The card is a status page laid out on a silicon wafer seen from above. The whole surface is the
wafer: a grid of chips that colors pool on and that streaks of light run across. Every section
sits on it as a pane of dark glass covering a whole block of chips, so the silicon shows around
and between all of them.

Regenerate: python3 assets/generate.py
Icons in assets/icons/ come from skillicons.dev (MIT).
"""
import math, os, random, re

OUT = os.path.dirname(os.path.abspath(__file__))
ICONS = os.path.join(OUT, "icons")

THEMES = {
    "dark": dict(card="#0d1117", border="#30363d", fg="#e6edf3", muted="#8b949e",
                 faint="#21262d", sheen=("#e6edf3", ".22"),
                 accent="#2C96C7", green="#3fb950", amber="#d29922", red="#f85149", purple="#a371f7", pink="#db61a2",
                 # the silicon the card is made of: its bare color, the streets between chips, the marks etched on each
                 # chip (color, strength), the colors that pool on it and how strongly, and the bright head of a streak
                 silicon="#121a26", street="#070b11", etch=("#ffffff", .07), spectrum=["#10d8b6", "#2a8cf2", "#7465fc", "#c955e0", "#fb5c9c"], tint=.66,
                 spark="#ffffff",
                 # the panes of glass laid over it: how solid they are and their edge (color, strength); then the rim of
                 # the small wafer in the header
                 glass=.84, pane=("#ffffff", .1), rim=("#8ea3bd", "#2a3748")),
    "light": dict(card="#ffffff", border="#d0d7de", fg="#1f2328", muted="#656d76",
                  faint="#eaeef2", sheen=("#ffffff", ".75"),
                  accent="#1F7FAF", green="#1a7f37", amber="#9a6700", red="#cf222e", purple="#8250df", pink="#bf3989",
                  silicon="#e3e8ee", street="#ffffff", etch=("#1f2328", .06), spectrum=["#35dcc0", "#55a9f6", "#8d83fc", "#d98ae6", "#fc8fb8"], tint=.75,
                  spark="#0b4f75",
                  glass=.86, pane=("#1f2328", .12), rim=("#8e9dad", "#c9d2dc")),
}

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
W = 900
CHIP = 20  # the width of one chip on the wafer; every section covers a whole number of them

# ── content ───────────────────────────────────────────────────────────────────
NAME = "Vishesh Gupta"
ROLE = "Staff Software Engineer at Alpaca"
TAGLINE = "cloud architecture · devops · site reliability"

CONNECT = [
    ("linkedin", "in/vishesh-gupta"),
    ("github", "@vishesh-gupta"),
    ("web", "visheshgupta.me"),
]

TOOLBOX = [  # two rows of logos in the header, wired together as a little cluster
    ["aws", "gcp", "kubernetes", "docker", "terraform", "linux"],
    ["python", "go", "bash", "prometheus", "grafana", "githubactions"],
]

TOOL_NAMES = {  # spoken names for the screen-reader description
    "aws": "AWS", "gcp": "Google Cloud", "githubactions": "GitHub Actions",
}

ROWS = [  # (component, uptime)
    ("Cloud Architecture", "99.99%"),
    ("DevOps &amp; SRE", "99.98%"),
    ("Kubernetes &amp; Containers", "99.97%"),
    ("Infrastructure as Code", "100%"),
    ("Observability", "99.99%"),
]

SLOS = [  # (title, percent, color)
    ("Error budget", 97, "green"),
    ("Toil automated", 90, "accent"),
    ("Alerts actionable", 100, "purple"),
    ("Coffee reserves", 12, "amber"),
]

PIPELINE = [  # (stage, duration)
    ("commit", "0s"), ("lint", "4s"), ("test", "38s"), ("build", "51s"),
    ("canary 5%", "5m"), ("canary 50%", "10m"), ("production", "✓"),
]

CAREER = [  # newest first: (hash, refs, message); hash None is the live, uncommitted entry
    (None, "working tree", "wip: building what's next"),
    ("a1f9c2e", "HEAD -> main", "feat: Staff Software Engineer @ Alpaca"),
    ("7c3e81b", "", "feat: Infrastructure Engineer @ Monoceros"),
]

PODS = [  # (name, ready, status, restarts); status None cycles through a crash loop
    ("coffee-maker-7d4f9", "1/1", "Running", "0"),
    ("pager-5c8e2x", "1/1", "Running", "3"),
    ("side-project-x2k9q", "1/1", "Running", "12"),
    ("curiosity-9f1a3", "1/1", "Running", "0"),
    ("sleep-6b7d1", "0/1", None, "42"),
]

TILES = [  # (icon, color, count-up frames ending on the final value, label)
    ("globe", "accent", ["0", "3", "6", "8", "10"], "countries explored"),
    ("play", "purple", ["0", "1,200", "3,800", "6,500", "8,700", "9000+"], "anime episodes"),
    ("cloche", "amber", ["#99", "#80", "#61", "#50", "#43"], "world-ranked dining"),
    ("hanger", "pink", ["0", "1", "99", "∞"], "fashion &amp; style"),
]

LOGS = [  # (level, message) for the footer ticker
    ("OK", "pager quiet for 72h"),
    ("INFO", "coffee v12.3 rolled out to prod"),
    ("WARN", "sleep below SLO threshold"),
    ("INFO", "3 anime episodes queued"),
    ("OK", "terraform plan: no changes"),
    ("INFO", "new stamp added to passport"),
    ("OK", "thanks for stopping by · exit 0"),
]

# ── helpers ───────────────────────────────────────────────────────────────────
EMAIL_ICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" fill="none">'
              '<rect width="256" height="256" rx="60" fill="#0078D4"/>'
              '<rect x="48" y="72" width="160" height="112" rx="16" stroke="#fff" stroke-width="16"/>'
              '<path d="M56 84l72 56 72-56" stroke="#fff" stroke-width="16" stroke-linejoin="round" stroke-linecap="round"/></svg>')
WEB_ICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" fill="none">'
            '<rect width="256" height="256" rx="60" fill="{bg}"/>'
            '<g stroke="{fg}" stroke-width="14" stroke-linecap="round" stroke-linejoin="round">'
            '<circle cx="128" cy="128" r="76"/><path d="M52 128h152"/>'
            '<path d="M128 52c22 22 32 48 32 76s-10 54-32 76c-22-22-32-48-32-76s10-54 32-76z"/></g></svg>')
# tile colors match the skillicons dark/light tiles
TILE_COLORS = {"dark": dict(bg="#242938", fg="#fff"), "light": dict(bg="#F4F2ED", fg="#242938")}
INLINE_ICONS = {"email": lambda theme: EMAIL_ICON, "web": lambda theme: WEB_ICON.format(**TILE_COLORS[theme])}

_uid = 0


def logo(name, theme, x, y, size, cls="", style=""):
    """Inline a 256x256 icon as a nested <svg>, prefixing ids so gradients don't collide."""
    global _uid
    _uid += 1
    inline = INLINE_ICONS.get(name)
    src = inline(theme) if inline else open(os.path.join(ICONS, f"{name}-{theme}.svg")).read()
    p = f"i{_uid}_"
    src = re.sub(r'id="([^"]+)"', rf'id="{p}\1"', src)
    src = re.sub(r'url\(#([^)]+)\)', rf'url(#{p}\1)', src)
    src = re.sub(r'href="#([^"]+)"', rf'href="#{p}\1"', src)
    src = re.sub(r'<svg\b[^>]*>', f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 256 256" fill="none">', src, count=1)
    return f'<g class="{cls}" style="{style}">{src}</g>'


def ping_dot(cx, cy, r, color):
    return (f'<circle class="ping" cx="{cx}" cy="{cy}" r="{r}" fill="{color}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}"/>')


def pill(x, y, w, label, t, color):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="13" fill="none" stroke="{t["border"]}"/>'
            + ping_dot(x + 16, y + 13, 3.5, color)
            + f'<text x="{x+27}" y="{y+17.5}" class="mono" font-size="11.5" fill="{t["muted"]}">{label}</text>')


def mono(x, y, text, t, size=12, color=None, anchor="start", cls="mono"):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{cls}" font-size="{size}" '
            f'fill="{color or t["muted"]}">{text}</text>')


def typed(word, start, step=.09):
    """Reveal a word one character at a time."""
    return "".join(f'<tspan opacity="0">{ch}<set attributeName="opacity" to="1" begin="{start + i*step:.2f}s" fill="freeze"/></tspan>'
                   for i, ch in enumerate(word))


def countup(frames, x, y, start, t, size, step=.14):
    """Stack each frame and flash them in turn; the last one stays."""
    out = []
    for k, f in enumerate(frames):
        hold = 'fill="freeze"' if k == len(frames) - 1 else f'dur="{step:.2f}s"'
        out.append(f'<text x="{x}" y="{y}" opacity="0" class="sans" font-size="{size}" font-weight="700" fill="{t["fg"]}" letter-spacing="-.5">'
                   f'{f}<set attributeName="opacity" to="1" begin="{start + k*step:.2f}s" {hold}/></text>')
    return "".join(out)


def heartbeat(y0, period=300, tall=.7):
    """One ECG period tiled so the path scrolls seamlessly by exactly one period; `tall` scales its height."""
    rnd = random.Random(7)
    noise = [rnd.uniform(-2, 2) for _ in range(period // 12)]
    pts = []
    periods = (W + period * 2) // period
    for k in range(periods):
        base = k * period
        for i, n in enumerate(noise):
            x = base + i * 12
            if i == 12:
                pts += [(x, y0), (x + 8, y0 - 5 * tall), (x + 14, y0 + 8 * tall), (x + 22, y0 - 25 * tall),
                        (x + 30, y0 + 11 * tall), (x + 38, y0 - 3 * tall), (x + 46, y0)]
            elif not 12 < i < 17:
                pts.append((x, y0 + (0 if i == 0 else n * tall)))
    pts.append((periods * period, y0))
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def icon(kind, cx, cy, c):
    s = f'fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"'
    return {
        "globe": f'<g {s}><circle cx="{cx}" cy="{cy}" r="11"/><ellipse cx="{cx}" cy="{cy}" rx="4.5" ry="11">'
                 f'<animate attributeName="rx" values="11;1;11" dur="6s" repeatCount="indefinite"/></ellipse>'
                 f'<path d="M{cx-11} {cy}h22M{cx-9.5} {cy-5.5}h19M{cx-9.5} {cy+5.5}h19"/></g>',
        "play": f'<g {s}><rect x="{cx-12}" y="{cy-9}" width="24" height="17" rx="3"/>'
                f'<path d="M{cx-3} {cy-4}v8l6.5-4z" fill="{c}"/><path d="M{cx-5} {cy+12}h10"/></g>',
        "cloche": f'<g {s}><path d="M{cx-12} {cy+6}h24M{cx-10} {cy+6}a10 10 0 0 1 20 0"/>'
                  f'<circle cx="{cx}" cy="{cy-6}" r="1.6" fill="{c}"/><path d="M{cx-9} {cy+10}h18"/></g>',
        "hanger": f'<g {s}><path d="M{cx-3} {cy-8}a3 3 0 1 1 3 3v2.5"/>'
                  f'<path d="M{cx} {cy-2.5}l-12 8.5a1.5 1.5 0 0 0 1 2.7h22a1.5 1.5 0 0 0 1-2.7z"/></g>',
    }[kind]


def mix(a, b, f):
    """Blend hex color a towards b by fraction f."""
    pa, pb = (tuple(int(c.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)) for c in (a, b))
    return "#" + "".join(f"{round(x + (y - x) * f):02x}" for x, y in zip(pa, pb))


# ── the silicon ───────────────────────────────────────────────────────────────
def wafer(t, cx, cy, R):
    """The whole wafer, small: the disc that the card's surface is a close-up of."""
    p, notch = R / 5.5, R * .05
    dip = math.sqrt(R * R - notch * notch)
    disc = (f"M{cx - notch:.1f} {cy + dip:.1f}A{R} {R} 0 1 1 {cx + notch:.1f} {cy + dip:.1f}"
            f"A{notch:.1f} {notch:.1f} 0 0 0 {cx - notch:.1f} {cy + dip:.1f}Z")
    pools = "".join(f'<circle cx="{x * R:.1f}" cy="{y * R:.1f}" r="{r * R:.1f}" fill="url(#pool{k})"/>'
                    for k, (x, y, r) in enumerate(((-.42, -.56, .9), (.4, -.52, .95), (.62, .16, .95), (.12, .64, .92), (-.5, .52, .72))))
    chips = [(i, j) for j in range(-6, 7) for i in range(-6, 7) if math.hypot((abs(i) + .5) * p, (abs(j) + .5) * p) <= R - 3]
    tiles = "".join(f"M{cx + (i - .5) * p:.1f} {cy + (j - .5) * p:.1f}h{p:.1f}v{p:.1f}h{-p:.1f}z" for i, j in chips)
    return (f'<g class="rise d2"><clipPath id="disc"><path d="{disc}"/></clipPath><path d="{disc}" fill="{t["silicon"]}"/>'
            f'<g clip-path="url(#disc)"><g transform="translate({cx} {cy})"><g class="turn">{pools}</g></g>'
            f'<path d="{tiles}" fill="{t["etch"][0]}" fill-opacity="{t["etch"][1]}" stroke="{t["street"]}" stroke-width="1.1"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#shade)"/></g>'
            f'<path d="{disc}" fill="none" stroke="url(#rim)" stroke-width="1.3"/></g>')


def streak(d, length, color, t, attrs):
    """A streak of light that runs the path d from its end to its start: a bright head and a fading tail."""
    lap, tail = length + 300, mix(color, t["spark"], .3)
    layers = ((90, tail, .3, 1.6), (40, tail, .85, 1.6), (12, color, .3, 6), (9, t["spark"], 1, 1.8))
    return (f'<g {attrs} fill="none" stroke-linecap="round">'
            + "".join(f'<path d="{d}" stroke="{c}" stroke-opacity="{o}" stroke-width="{w}" stroke-dasharray="{n} {lap - n}"/>' for n, c, o, w in layers) + '</g>')


def silicon(t, H, panes, css):
    """The surface of the card, edge to edge: a wafer seen from above. Colors pool on the silicon and drift,
    under a grid of chips, and streaks of light run the streets between them. `panes` are the rectangles
    (x0, y0, x1, y1) that sections cover; the chips left showing around them are etched in full."""
    cols, rows = W // CHIP, H // CHIP
    r = max(W, H) * .56
    pools = "".join(f'<circle class="drift a{k % 3}" style="animation-delay:-{k * 5}s" cx="{x * W:.0f}" cy="{y * H:.0f}" r="{r:.0f}" fill="url(#pool{k})"/>'
                    for k, (x, y) in enumerate(((.1, .14), (.88, .08), (.98, .52), (.56, .98), (.02, .72))))

    def box(x, y, w, h):
        return f"M{x:.1f} {y:.1f}h{w:.1f}v{h:.1f}h{-w:.1f}z"

    def covered(x, y):
        return any(x0 <= x and x + CHIP <= x1 and y0 <= y and y + CHIP <= y1 for x0, y0, x1, y1 in panes)
    bare = [(i * CHIP, j * CHIP) for j in range(rows) for i in range(cols) if not covered(i * CHIP, j * CHIP)]
    marks = "".join(box(x + .17 * CHIP, y + .17 * CHIP, .3 * CHIP, .3 * CHIP) + box(x + .57 * CHIP, y + .17 * CHIP, .26 * CHIP, .16 * CHIP)
                    + box(x + .17 * CHIP, y + .6 * CHIP, .66 * CHIP, .23 * CHIP) for x, y in bare)
    streets = "".join(f"M{i * CHIP} 0V{H}" for i in range(cols + 1)) + "".join(f"M0 {j * CHIP}H{W}" for j in range(rows + 1))
    ink, strength = t["etch"]
    grid = (f'<rect width="{W}" height="{H}" fill="{ink}" fill-opacity="{strength * .5:.3f}"/><path d="{marks}" fill="{ink}" fill-opacity="{strength:.3f}"/>'
            f'<path d="{streets}" fill="none" stroke="{t["street"]}" stroke-width="1.6"/>')
    rnd = random.Random(7)
    lit = "".join(f'<rect class="glint" style="animation-delay:{-rnd.uniform(0, 9):.1f}s;animation-duration:{rnd.uniform(5, 9):.1f}s" '
                  f'x="{x + 1}" y="{y + 1}" width="{CHIP - 2}" height="{CHIP - 2}" fill="#fff" opacity="0"/>' for x, y in rnd.sample(bare, len(bare) // 10))
    # streaks along the streets that border the sections, each way
    edges = sorted({y for _, y0, _, y1 in panes for y in (y0, y1)})
    sides = sorted({x for x0, _, x1, _ in panes for x in (x0, x1)})
    for name, lines, span in (("zipx", edges, W), ("zipy", sides, H)):
        css.append(f"@keyframes {name} {{ 0% {{ stroke-dashoffset: 300; }} 26%, 100% {{ stroke-dashoffset: {span + 420}; }} }}")
        for at in rnd.sample(lines, min(len(lines), 6 if name == "zipx" else 3)):
            a, b = rnd.choice([(0, span), (span, 0)])
            d = f"M{b} {at}H{a}" if name == "zipx" else f"M{at} {b}V{a}"
            lit += streak(d, span, t["accent"], t, f'class="zip" style="animation-name:{name};animation-delay:{-rnd.uniform(0, 14):.1f}s;animation-duration:{rnd.uniform(9, 15):.1f}s"')
    return pools + grid + lit


def glass(x0, x1, h, t):
    """A pane of dark glass laid over the silicon, which a section sits on."""
    return f'<rect x="{x0}" y="0" width="{x1 - x0}" height="{h}" rx="10" fill="{t["card"]}" fill-opacity="{t["glass"]}" stroke="{t["pane"]}"/>'


# ── sections: each returns (panes, height, extra css). A pane is (x0, x1, svg); its svg is drawn in the
#    pane's own coordinates, with y = 0 at its top edge ─────────────────────────────────────────────────
def header(t, theme):
    out = [
        mono(46, 34, f'~ $ {typed("whoami", .25)}<tspan class="cursor" fill="{t["accent"]}"> ▍</tspan>', t, 13),
        f'<text x="44" y="78" class="sans rise d1" font-size="40" font-weight="700" fill="{t["fg"]}" letter-spacing="-1">{NAME}</text>',
        f'<text x="46" y="106" class="sans rise d2" font-size="17" fill="{t["accent"]}" font-weight="600">{ROLE}</text>',
        mono(46, 129, TAGLINE, t, 12.5, cls="mono rise d3"),
        f'<g class="rise d3">{pill(W - 40 - 78, 14, 78, "online", t, t["green"])}</g>',
        wafer(t, 496, 78, 44),
    ]
    size, step, row_y = 36, 46, (52, 98)
    x0 = W - 40 - 5 * step - size
    k = 0
    for r, names in enumerate(TOOLBOX):
        for c, name in enumerate(names):
            out.append(f'<g class="float" style="animation-delay:{-k*.37:.2f}s">'
                       + logo(name, theme, x0 + c * step, row_y[r], size, "pop", f"animation-delay:{.9 + k*.05:.2f}s") + '</g>')
            k += 1
    x = 46
    for i, (name, handle) in enumerate(CONNECT):
        d = f"animation-delay:{.6 + i*.1:.2f}s"
        out.append(logo(name, theme, x, 141, 22, "rise", d))
        out.append(f'<text x="{x+31}" y="157" class="mono rise" style="{d}" font-size="12" fill="{t["muted"]}">{handle}</text>')
        x += 31 + len(handle) * 7.3 + 26
    # the heartbeat runs along the foot of the pane
    out.append(f'<rect x="{CHIP + 1}" y="{BEAT}" width="{W - 2 * CHIP - 2}" height="40" fill="url(#trace)" mask="url(#beat)"/>')
    return [(CHIP, W - CHIP, "\n  ".join(out))], BEAT + 40, ""


def status_and_slos(t):
    top, rowh, bars_x, n, bw, gap = 50, 28, 236, 38, 4, 3.4
    split = 600
    out = [
        ping_dot(46, 28, 4.5, t["green"]),
        f'<text x="60" y="33" class="sans" font-size="15" font-weight="600" fill="{t["fg"]}">All systems operational</text>',
        mono(split - 20, 33, "vish.status · 48w", t, 11.5, anchor="end"),
    ]
    for i, (label, metric) in enumerate(ROWS):
        y = top + i * rowh
        rnd = random.Random(i * 31 + 3)
        out.append(f'<text x="40" y="{y+17}" class="sans" font-size="13" font-weight="600" fill="{t["fg"]}">{label}</text>')
        for b in range(n):
            c = t["amber"] if rnd.random() < .03 else t["green"]
            out.append(f'<rect class="bar" style="animation-delay:{.8 + b*.012 + i*.05:.3f}s" x="{bars_x + b*(bw+gap):.1f}" y="{y+4}" width="{bw}" height="18" rx="1.2" fill="{c}"/>')
        out.append(mono(split - 20, y + 17, metric, t, 11.5, t["green"], "end"))
        if i < len(ROWS) - 1:
            out.append(f'<line x1="40" x2="{split - 20}" y1="{y+rowh-1}" y2="{y+rowh-1}" stroke="{t["faint"]}" stroke-dasharray="2 4"/>')
    bars_w, bars_h = n * (bw + gap) - gap, rowh * len(ROWS)
    out.append(f'<clipPath id="bars"><rect x="{bars_x}" y="{top}" width="{bars_w:.1f}" height="{bars_h}"/></clipPath>'
               f'<g clip-path="url(#bars)"><rect class="shimmer" x="{bars_x - 110}" y="{top}" width="110" height="{bars_h}" fill="url(#sheen)"/></g>')
    css = f"@keyframes shimmer {{ 0% {{ transform: translateX(0); }} 45%, 100% {{ transform: translateX({bars_w + 110:.0f}px); }} }}"
    height = top + bars_h + 10

    # SLO gauges, 2x2, on a pane of their own
    gx = split + CHIP + 20
    slo = [mono(gx, 33, "$ slo report --30d", t, 11.5)]
    cw, r = (W - 40 - gx) / 2, 16
    for i, (title, pct, col) in enumerate(SLOS):
        cx, cy = gx + (i % 2) * cw + cw / 2, 76 + (i // 2) * 74
        c, begin = t[col], 1.4 + i * .15
        anim = (f'<animate attributeName="stroke-dasharray" from="0 100" to="{pct} 100" dur="1.6s" begin="{begin:.2f}s" fill="freeze" '
                f'calcMode="spline" keyTimes="0;1" keySplines=".2 .8 .2 1"/>')
        if pct < 25:  # low reserves keep draining and topping back up
            anim += (f'<animate attributeName="stroke-dasharray" values="{pct} 100;{pct/3:.0f} 100;{pct} 100" dur="9s" '
                     f'begin="{begin + 1.6:.2f}s" repeatCount="indefinite"/>')
        slo.append(
            f'<g class="rise" style="animation-delay:{begin:.2f}s">'
            f'<circle class="spin" cx="{cx}" cy="{cy}" r="{r + 5}" fill="none" stroke="{t["border"]}" stroke-dasharray="1 4"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["faint"]}" stroke-width="4.5"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{c}" stroke-width="4.5" stroke-linecap="round" pathLength="100" '
            f'stroke-dasharray="0 100" transform="rotate(-90 {cx} {cy})">{anim}</circle>'
            f'<text x="{cx}" y="{cy + 3.5}" text-anchor="middle" class="mono" font-size="9" font-weight="700" fill="{t["fg"]}">{pct}%</text>'
            f'<text x="{cx}" y="{cy + r + 22}" text-anchor="middle" class="sans" font-size="11.5" font-weight="600" fill="{t["fg"]}">{title}</text></g>')
    return [(CHIP, split, "\n  ".join(out)), (split + CHIP, W - CHIP, "\n  ".join(slo))], height, css


def pipeline(t):
    """A release walking through CI/CD stages on a loop."""
    n, T, travel, hold = len(PIPELINE), 10, .7, .93
    x0, x1, cy = 80, W - 80, 46
    out = [
        mono(40, 22, "$ git push origin main", t, 11.5),
        mono(W - 106, 22, "run #4815 ·", t, 11.5, anchor="end"),
        mono(W - 40, 22, "running…", t, 11.5, t["amber"], "end", "mono running"),
        mono(W - 40, 22, "deployed", t, 11.5, t["green"], "end", "mono deployed"),
        f'<line x1="{x0}" x2="{x1}" y1="{cy}" y2="{cy}" stroke="{t["faint"]}" stroke-width="3" stroke-linecap="round"/>',
        f'<line class="pipe" x1="{x0}" x2="{x1}" y1="{cy}" y2="{cy}" stroke="url(#pipegrad)" stroke-width="3" stroke-linecap="round"/>',
    ]
    css = []
    for k, (stage, dur) in enumerate(PIPELINE):
        cx = x0 + (x1 - x0) * k / (n - 1)
        reach = travel * k / (n - 1) * 100
        run = max(reach - 6, 0)
        css.append(f"@keyframes run{k} {{ 0%, {run:.1f}% {{ opacity: 0; }} {run + .1:.1f}%, {reach:.1f}% {{ opacity: 1; }} {reach + .1:.1f}%, 100% {{ opacity: 0; }} }}")
        css.append(f"@keyframes done{k} {{ 0%, {reach:.1f}% {{ opacity: 0; }} {reach + .1:.1f}%, {hold*100:.0f}% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}")
        out.append(f'<circle cx="{cx:.1f}" cy="{cy}" r="9" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1.5"/>')
        out.append(f'<circle style="animation: run{k} {T}s linear infinite 1.5s; opacity: 0" cx="{cx:.1f}" cy="{cy}" r="9" fill="{t["card"]}" stroke="{t["amber"]}" stroke-width="2" stroke-dasharray="3 3"/>')
        out.append(f'<g style="animation: done{k} {T}s linear infinite 1.5s; opacity: 0"><circle cx="{cx:.1f}" cy="{cy}" r="9" fill="{t["green"]}"/>'
                   f'<path d="M{cx-3.8:.1f} {cy}l2.6 2.6 5-5.4" fill="none" stroke="{t["card"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></g>')
        out.append(f'<text x="{cx:.1f}" y="{cy + 25}" text-anchor="middle" class="sans" font-size="11.5" font-weight="600" fill="{t["fg"]}">{stage}'
                   f'<tspan class="mono" font-weight="400" font-size="10.5" fill="{t["muted"]}"> {dur}</tspan></text>')
    css += [
        f".pipe {{ transform-box: fill-box; transform-origin: left; transform: scaleX(0); animation: pipe {T}s linear infinite 1.5s; }}",
        f"@keyframes pipe {{ 0% {{ transform: scaleX(0); opacity: 1; }} {travel*100:.0f}%, {hold*100:.0f}% {{ transform: scaleX(1); opacity: 1; }} 100% {{ transform: scaleX(1); opacity: 0; }} }}",
        f".deployed {{ opacity: 0; animation: dep {T}s linear infinite 1.5s; }}",
        f"@keyframes dep {{ 0%, {travel*100:.0f}% {{ opacity: 0; }} {travel*100 + 1:.0f}%, {hold*100:.0f}% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}",
        f".running {{ animation: runlabel {T}s linear infinite 1.5s; }}",
        f"@keyframes runlabel {{ 0%, {travel*100:.0f}% {{ opacity: 1; }} {travel*100 + 1:.0f}%, {hold*100:.0f}% {{ opacity: 0; }} 100% {{ opacity: 1; }} }}",
    ]
    return [(CHIP, W - CHIP, "\n  ".join(out))], cy + 34, "\n      ".join(css)


def git_log(t, x, y0, step, size=(10.5, 12.5), prefix=True):
    """The career as a short git graph, newest first, with the uncommitted future on top."""
    out, gx = [], x + 12
    ys = [y0 + k * step for k in range(len(CAREER))]
    committed = [i for i, c in enumerate(CAREER) if c[0]]
    head_y = ys[committed[0]]
    out.append(f'<line x1="{gx}" x2="{gx}" y1="{head_y - 4}" y2="{ys[committed[-1]] - 4}" stroke="{t["border"]}" stroke-width="2"/>')
    for i, (sha, refs, msg) in enumerate(CAREER):
        y, d = ys[i], f"animation-delay:{2.0 + i*.15:.2f}s"
        if sha is None:
            dots = "••••••• " if prefix else ""
            out.append(f'<line class="flow" x1="{gx}" x2="{gx}" y1="{y - 4}" y2="{head_y - 4}" stroke="{t["accent"]}" stroke-width="2" stroke-dasharray="3 4"/>')
            out.append(f'<g class="rise" style="{d}"><circle class="breathe" cx="{gx}" cy="{y-4}" r="4" fill="{t["card"]}" stroke="{t["accent"]}" stroke-width="1.6" stroke-dasharray="2 2"/>'
                       f'<text x="{gx + 18}" y="{y}" class="mono" font-size="{size[0]}" fill="{t["muted"]}">{dots}<tspan fill="{t["accent"]}">({refs})</tspan></text>'
                       f'<text x="{gx + 18}" y="{y + size[1] + 2.5}" class="sans" font-size="{size[1]}" font-style="italic" fill="{t["muted"]}">{msg}<tspan class="cursor" fill="{t["accent"]}"> ▍</tspan></text></g>')
            continue
        dot = ping_dot(gx, y - 4, 4, t["accent"]) if i == committed[0] else f'<circle cx="{gx}" cy="{y-4}" r="3.6" fill="{t["card"]}" stroke="{t["muted"]}" stroke-width="1.6"/>'
        ref = f' <tspan fill="{t["accent"]}">({refs})</tspan>' if refs else ""
        out.append(f'<g class="rise" style="{d}">{dot}'
                   f'<text x="{gx + 18}" y="{y}" class="mono" font-size="{size[0]}" fill="{t["amber"]}">{sha}{ref}</text>'
                   f'<text x="{gx + 18}" y="{y + size[1] + 2.5}" class="sans" font-size="{size[1]}" fill="{t["fg"]}">{msg if prefix else msg.replace("feat: ", "")}</text></g>')
    return out


def pods(t, cols, y0, step, size=10.5, ready=True):
    """Life as a kubectl table; the last pod keeps crash-looping."""
    heads = ("NAME", "READY", "STATUS", "RESTARTS") if ready else ("NAME", "STATUS", "RESTARTS")
    out = [mono(x, y0, h, t, size - .5, anchor="end" if h == "RESTARTS" else "start") for x, h in zip(cols, heads)]
    for i, (name, rdy, st, restarts) in enumerate(PODS):
        y, d = y0 + step + 1 + i * step, f"animation-delay:{2.2 + i*.18:.2f}s"
        if st is None:
            cells = "".join(f'<text class="cycle c{k}" x="{cols[-2]}" y="{y}" font-size="{size}" fill="{c}">{label}</text>'
                            for k, (label, c) in enumerate((("ContainerCreating", t["amber"]), ("Running", t["green"]), ("CrashLoopBackOff", t["red"]))))
        else:
            cells = f'<text x="{cols[-2]}" y="{y}" font-size="{size}" fill="{t["green"]}">{st}</text>'
        if ready:
            cells = f'<text x="{cols[1]}" y="{y}" font-size="{size}" fill="{t["muted"]}">{rdy}</text>' + cells
        out.append(f'<g class="rise mono" style="{d}">'
                   f'<text x="{cols[0]}" y="{y}" font-size="{size}" fill="{t["fg"]}">{name}</text>{cells}'
                   f'<text x="{cols[-1]}" y="{y}" text-anchor="end" font-size="{size}" fill="{t["muted"]}">{restarts}</text></g>')
    return out


def journey(t):
    """Career as a git log, life as kubectl pods, side by side."""
    mid = W // 2 - CHIP // 2
    left = [mono(40, 24, "$ git log --graph --oneline career", t, 11.5)] + git_log(t, 40, 50, 32)
    rx = mid + CHIP + 20
    right = [mono(rx, 24, "$ kubectl get pods -n life", t, 11.5)] + pods(t, [rx, rx + 140, rx + 180, W - 40], 46, 17)
    return [(CHIP, mid, "\n  ".join(left)), (mid + CHIP, W - CHIP, "\n  ".join(right))], 138, ""


def flight(t, p0, p1, p2, p3, stars, box):
    """A plane crossing a dotted arc, stamping each stop as it passes, over a few faint stars."""
    arc = f"M{p0[0]} {p0[1]} C {p1[0]} {p1[1]}, {p2[0]} {p2[1]}, {p3[0]} {p3[1]}"
    out, rnd = [], random.Random(5)
    for _ in range(stars):
        out.append(f'<circle class="twinkle" style="animation-delay:{rnd.uniform(0, 6):.1f}s;animation-duration:{rnd.uniform(3, 6):.1f}s" '
                   f'cx="{rnd.uniform(box[0], box[1]):.0f}" cy="{rnd.uniform(box[2], box[3]):.0f}" r="{rnd.uniform(.7, 1.3):.1f}" fill="{t["muted"]}"/>')
    out.append(f'<path d="{arc}" fill="none" stroke="{t["border"]}" stroke-width="1.4" stroke-dasharray="2 6" stroke-linecap="round"/>')
    for i in range(10):
        u = (i + .5) / 10
        x, y = ((1-u)**3*a + 3*(1-u)**2*u*b + 3*(1-u)*u**2*c + u**3*d for a, b, c, d in zip(p0, p1, p2, p3))
        out.append(f'<circle class="stamp" style="animation-delay:{9*u:.2f}s" cx="{x:.1f}" cy="{y:.1f}" r="3.4" fill="{t["card"]}" stroke="{t["accent"]}" stroke-width="1.4"/>')
    out.append(f'<g><path d="M-8 0 L8 0 M2 -6 L5.5 0 L2 6 M-6 -2.6 L-4.5 0 L-6 2.6" fill="none" stroke="{t["fg"]}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>'
               f'<animateMotion dur="9s" repeatCount="indefinite" rotate="auto" path="{arc}"/></g>')
    return out


def stat(t, i, x, y, w, size=22):
    """One number about life off-call: an icon, a count-up and a label."""
    ic, col, frames, label = TILES[i]
    c, extra = t[col], ""
    if ic == "play":
        extra = (f'<rect x="{x + 40}" y="{y + 26}" width="{w - 64}" height="2.5" rx="1.2" fill="{t["faint"]}"/>'
                 f'<rect class="progress" x="{x + 40}" y="{y + 26}" width="{w - 64}" height="2.5" rx="1.2" fill="{c}"/>')
    return (f'<g class="rise" style="animation-delay:{1.8 + i*.12:.2f}s">{icon(ic, x + 14, y, c)}'
            f'{countup(frames, x + 40, y + 1, 1.9 + i*.12, t, size)}'
            f'<text x="{x + 40}" y="{y + 17}" class="sans" font-size="11.5" font-weight="600" fill="{c}">{label}</text>{extra}</g>')


def offcall(t):
    out = [mono(40, 24, "$ systemctl status life --off-call", t, 11.5)]
    out += flight(t, (330, 34), (460, 0), (720, 0), (850, 34), 16, (310, 860, 8, 36))
    w = (W - 2 * CHIP) / len(TILES)
    for i in range(len(TILES)):
        x = CHIP + i * w
        if i:
            out.append(f'<line x1="{x:.0f}" x2="{x:.0f}" y1="50" y2="92" stroke="{t["faint"]}"/>')
        out.append(stat(t, i, round(x) + 22, 66, w))
    return [(CHIP, W - CHIP, "\n  ".join(out))], 100, ""


def ticker(t, size=11, char=6.6):
    """Log lines drifting right to left in a slim pane of their own; positions are explicit so the loop is seamless."""
    colors = dict(OK=t["green"], INFO=t["accent"], WARN=t["amber"])
    items, x = [], 0
    for level, msg in LOGS:
        items.append((x, level, msg))
        x += (len(level) + len(msg) + 3) * char + 44
    period = x
    out = ['<g mask="url(#tickerfade)"><g class="ticker">']
    for r in range(3):
        for ix, level, msg in items:
            out.append(f'<text x="{CHIP + 16 + ix + r*period:.1f}" y="{CHIP / 2 + size * .36:.1f}" class="mono" font-size="{size}" fill="{t["muted"]}">'
                       f'<tspan fill="{colors[level]}">[{level}]</tspan> {msg}</text>')
    out.append('</g></g>')
    css = (f".ticker {{ animation: ticker {period/22:.1f}s linear infinite; }}\n"
           f"      @keyframes ticker {{ to {{ transform: translateX(-{period:.1f}px); }} }}")
    return [(CHIP, W - CHIP, "\n  ".join(out))], CHIP, css


# ── phone layout: one column, larger type, so it stays readable at ~360px ────
MW, MM = 400, 34  # phone card width, and how far its content sits in from the edge


def m_header(t, theme):
    out = [
        mono(MM, 36, f'~ $ {typed("whoami", .25)}<tspan class="cursor" fill="{t["accent"]}"> ▍</tspan>', t, 14),
        f'<g class="rise d3">{pill(MW - MM - 78, 16, 78, "online", t, t["green"])}</g>',
        f'<text x="{MM - 2}" y="78" class="sans rise d1" font-size="34" font-weight="700" fill="{t["fg"]}" letter-spacing="-1">{NAME}</text>',
        f'<text x="{MM}" y="105" class="sans rise d2" font-size="15.5" fill="{t["accent"]}" font-weight="600">{ROLE}</text>',
        mono(MM, 128, TAGLINE, t, 11.5, cls="mono rise d3"),
    ]
    size, step = 44, 54
    x0 = (MW - (5 * step + size)) / 2
    k = 0
    for r, names in enumerate(TOOLBOX):
        for c, name in enumerate(names):
            out.append(f'<g class="float" style="animation-delay:{-k*.37:.2f}s">'
                       + logo(name, theme, round(x0 + c * step), 148 + r * 54, size, "pop", f"animation-delay:{.9 + k*.05:.2f}s") + '</g>')
            k += 1
    # connect: two columns, wrapping onto a second line
    colw = (MW - 2 * MM) / 2
    for i, (name, handle) in enumerate(CONNECT):
        x, y = MM + (i % 2) * colw, 270 + (i // 2) * 30
        d = f"animation-delay:{.6 + i*.1:.2f}s"
        out.append(logo(name, theme, round(x), y, 22, "rise", d))
        out.append(f'<text x="{x + 29:.0f}" y="{y + 16}" class="mono rise" style="{d}" font-size="12" fill="{t["muted"]}">{handle}</text>')
    out.append(f'<rect x="{CHIP + 1}" y="{M_BEAT}" width="{MW - 2 * CHIP - 2}" height="40" fill="url(#trace)" mask="url(#beat)"/>')
    return [(CHIP, MW - CHIP, "\n  ".join(out))], M_BEAT + 40, ""


def m_status(t):
    top, rowh, n = 48, 40, 44
    gap = 2
    bw = (MW - 2 * MM - (n - 1) * gap) / n
    out = [ping_dot(MM + 6, 25, 4.5, t["green"]),
           f'<text x="{MM + 20}" y="30" class="sans" font-size="16" font-weight="600" fill="{t["fg"]}">All systems operational</text>']
    for i, (label, metric) in enumerate(ROWS):
        y = top + i * rowh
        rnd = random.Random(i * 31 + 3)
        out.append(f'<text x="{MM}" y="{y+14}" class="sans" font-size="13.5" font-weight="600" fill="{t["fg"]}">{label}</text>')
        out.append(mono(MW - MM, y + 14, metric, t, 12.5, t["green"], "end"))
        for b in range(n):
            c = t["amber"] if rnd.random() < .03 else t["green"]
            out.append(f'<rect class="bar" style="animation-delay:{.8 + b*.012 + i*.05:.3f}s" x="{MM + b*(bw+gap):.1f}" y="{y+21}" width="{bw:.1f}" height="9" rx="1" fill="{c}"/>')
    return [(CHIP, MW - CHIP, "\n  ".join(out))], top + rowh * len(ROWS) + 2, ""


def m_slos(t):
    out = [mono(MM, 27, "$ slo report --30d", t, 12.5)]
    cw, ch, r = (MW - 2 * MM) / 2, 92, 21
    for i, (title, pct, col) in enumerate(SLOS):
        cx, cy = MM + (i % 2) * cw + cw / 2, 42 + (i // 2) * ch + 30
        c, begin = t[col], 1.4 + i * .15
        anim = (f'<animate attributeName="stroke-dasharray" from="0 100" to="{pct} 100" dur="1.6s" begin="{begin:.2f}s" fill="freeze" '
                f'calcMode="spline" keyTimes="0;1" keySplines=".2 .8 .2 1"/>')
        if pct < 25:
            anim += (f'<animate attributeName="stroke-dasharray" values="{pct} 100;{pct/3:.0f} 100;{pct} 100" dur="9s" '
                     f'begin="{begin + 1.6:.2f}s" repeatCount="indefinite"/>')
        out.append(
            f'<g class="rise" style="animation-delay:{begin:.2f}s">'
            f'<circle class="spin" cx="{cx}" cy="{cy}" r="{r + 6}" fill="none" stroke="{t["border"]}" stroke-dasharray="1 4"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["faint"]}" stroke-width="5"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{c}" stroke-width="5" stroke-linecap="round" pathLength="100" '
            f'stroke-dasharray="0 100" transform="rotate(-90 {cx} {cy})">{anim}</circle>'
            f'<text x="{cx}" y="{cy + 4}" text-anchor="middle" class="mono" font-size="11" font-weight="700" fill="{t["fg"]}">{pct}%</text>'
            f'<text x="{cx}" y="{cy + r + 24}" text-anchor="middle" class="sans" font-size="13" font-weight="600" fill="{t["fg"]}">{title}</text></g>')
    return [(CHIP, MW - CHIP, "\n  ".join(out))], 42 + 2 * ch + 6, ""


def m_career(t):
    out = [mono(MM, 27, "$ git log --oneline career", t, 12.5)] + git_log(t, MM - 4, 56, 38, (11.5, 13), prefix=False)
    return [(CHIP, MW - CHIP, "\n  ".join(out))], 56 + 38 * len(CAREER) - 10, ""


def m_pods(t):
    out = [mono(MM, 27, "$ kubectl get pods -n life", t, 12.5)] + pods(t, [MM, MM + 162, MW - MM], 52, 20, 12, ready=False)
    return [(CHIP, MW - CHIP, "\n  ".join(out))], 52 + 21 + 20 * len(PODS) - 6, ""


def m_offcall(t):
    out = [mono(MM, 27, "$ systemctl status life", t, 12.5)]
    out += flight(t, (MM + 6, 68), (120, 38), (280, 38), (MW - MM - 6, 68), 12, (MM, MW - MM, 36, 74))
    w = (MW - 2 * CHIP) / 2
    for i in range(len(TILES)):
        out.append(stat(t, i, CHIP + (i % 2) * w + 16, 108 + (i // 2) * 60, w, 21))
    out.append(f'<line x1="{MW / 2}" x2="{MW / 2}" y1="90" y2="196" stroke="{t["faint"]}"/>')
    return [(CHIP, MW - CHIP, "\n  ".join(out))], 204, ""


# ── assembly ──────────────────────────────────────────────────────────────────
BEAT, M_BEAT = 160, 332  # where the heartbeat band starts in the header pane, on the desktop card and the phone card


def layouts(t, theme):
    """(width, where the heartbeat band starts, section builders) for each card variant."""
    desktop = (900, BEAT, (lambda: header(t, theme), lambda: status_and_slos(t), lambda: pipeline(t),
                           lambda: journey(t), lambda: offcall(t), lambda: ticker(t)))
    mobile = (MW, M_BEAT, (lambda: m_header(t, theme), lambda: m_status(t), lambda: m_slos(t), lambda: m_career(t),
                           lambda: m_pods(t), lambda: m_offcall(t), lambda: ticker(t)))
    return {"": desktop, "mobile-": mobile}


def profile(theme, layout):
    global W
    t = THEMES[theme]
    P = 300
    W, beat_y, sections = layout
    parts, css, panes, y = [], [], [], CHIP  # a ring one chip wide is left showing round the edge of the card
    for build in sections:
        row, h, extra = build()
        h = math.ceil(h / CHIP) * CHIP  # every pane covers whole chips, with one row of them showing before the next
        for x0, x1, body in row:
            parts.append(f'<g transform="translate(0 {y})">\n  {glass(x0, x1, h, t)}\n  {body}\n  </g>')
            panes.append((x0, y, x1, y + h))
        if extra:
            css.append(extra)
        y += h + CHIP
    H = y
    surface = silicon(t, H, panes, css)
    tools = ", ".join(TOOL_NAMES.get(n, n.title()) for row in TOOLBOX for n in row)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{NAME}, {ROLE}. Toolbox: {tools}. All systems operational. SLOs: 97% error budget left, 90% toil automated, 100% actionable alerts, 12% coffee. Career: Staff Software Engineer at Alpaca, previously Infrastructure Engineer at Monoceros. Off-call: 10 countries, 9000+ anime episodes, world #43 dining, fashion and style.">
  <defs>
    <linearGradient id="trace" x1="0" x2="{W}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{t['accent']}" stop-opacity="0"/>
      <stop offset=".3" stop-color="{t['accent']}"/>
      <stop offset=".8" stop-color="{t['green']}"/>
      <stop offset="1" stop-color="{t['green']}" stop-opacity="0"/>
    </linearGradient>
{chr(10).join(f'    <radialGradient id="pool{k}"><stop offset="0" stop-color="{c}" stop-opacity="{t["tint"]}"/><stop offset=".4" stop-color="{c}" stop-opacity="{t["tint"] * .8:.2f}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>' for k, c in enumerate(t["spectrum"]))}
    <radialGradient id="shade">
      <stop offset=".55" stop-color="{t['card']}" stop-opacity="0"/><stop offset="1" stop-color="{t['card']}" stop-opacity=".45"/>
    </radialGradient>
    <linearGradient id="rim" x1=".2" y1="0" x2=".8" y2="1">
      <stop offset="0" stop-color="{t['rim'][0]}"/><stop offset="1" stop-color="{t['rim'][1]}"/>
    </linearGradient>
    <linearGradient id="sheen" x1="0" x2="1">
      <stop offset="0" stop-color="{t['sheen'][0]}" stop-opacity="0"/><stop offset=".5" stop-color="{t['sheen'][0]}" stop-opacity="{t['sheen'][1]}"/><stop offset="1" stop-color="{t['sheen'][0]}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="pipegrad" x1="0" x2="1">
      <stop offset="0" stop-color="{t['accent']}"/><stop offset="1" stop-color="{t['green']}"/>
    </linearGradient>
    <linearGradient id="edgefade" x1="0" x2="1">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".06" stop-color="#fff"/><stop offset=".94" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <mask id="tickerfade" maskUnits="userSpaceOnUse" x="{CHIP}" y="0" width="{W - 2 * CHIP}" height="{CHIP}"><rect x="{CHIP}" y="0" width="{W - 2 * CHIP}" height="{CHIP}" fill="url(#edgefade)"/></mask>
    <mask id="beat" maskUnits="userSpaceOnUse" x="0" y="{beat_y}" width="{W}" height="40">
      <g class="scroll"><path d="{heartbeat(beat_y + 24, P)}" fill="none" stroke="#fff" stroke-width="2" stroke-linejoin="round"/></g>
    </mask>
    <clipPath id="clip"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16"/></clipPath>
    <style>
      .sans {{ font-family: {SANS}; }}
      .mono {{ font-family: {MONO}; }}
      .rise {{ opacity: 0; animation: rise .8s ease-out forwards; }}
      .d1 {{ animation-delay: .15s; }} .d2 {{ animation-delay: .3s; }} .d3 {{ animation-delay: .45s; }}
      .pop {{ opacity: 0; transform-box: fill-box; transform-origin: center; animation: pop .5s cubic-bezier(.3,1.4,.6,1) forwards; }}
      .ping {{ transform-box: fill-box; transform-origin: center; animation: ping 2s ease-out infinite; }}
      .bar {{ opacity: 0; animation: in .35s ease-out forwards; }}
      .scroll {{ animation: scroll 2.6s linear infinite; }}
      .cursor {{ animation: blink 1.1s steps(1) infinite; }}
      .stamp {{ animation: stamp 9s ease-out infinite; }}
      .progress {{ transform-box: fill-box; transform-origin: left; animation: load 4s ease-in-out infinite; }}
      .spin {{ transform-box: fill-box; transform-origin: center; animation: spin 40s linear infinite; }}
      .flow {{ animation: flow 1.2s linear infinite; }}
      .float {{ animation: float 4.5s ease-in-out infinite; }}
      .breathe {{ transform-box: fill-box; transform-origin: center; animation: breathe 4s ease-in-out infinite; }}
      .shimmer {{ animation: shimmer 7s ease-in-out infinite 2.5s; }}
      .twinkle {{ opacity: .1; animation: twinkle 4s ease-in-out infinite; }}
      .turn {{ animation: turn 70s linear infinite; }}
      .zip {{ animation: zipx 12s linear infinite; }}
      .glint {{ animation: glint 7s ease-in-out infinite; }}
      .drift {{ animation: drift0 22s ease-in-out infinite alternate; }}
      .drift.a1 {{ animation-name: drift1; animation-duration: 26s; }}
      .drift.a2 {{ animation-name: drift2; animation-duration: 30s; }}
      .cycle {{ opacity: 0; animation: cycle 7.5s steps(1) infinite 3s; }}
      .cycle.c1 {{ animation-name: cycle1; }} .cycle.c2 {{ animation-name: cycle2; }}
      @keyframes rise {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: none; }} }}
      @keyframes pop {{ from {{ opacity: 0; transform: scale(.6); }} to {{ opacity: 1; transform: none; }} }}
      @keyframes ping {{ 0% {{ transform: scale(1); opacity: .6; }} 100% {{ transform: scale(3.2); opacity: 0; }} }}
      @keyframes in {{ to {{ opacity: .9; }} }}
      @keyframes scroll {{ from {{ transform: translateX(0); }} to {{ transform: translateX(-{P}px); }} }}
      @keyframes blink {{ 50% {{ opacity: 0; }} }}
      @keyframes stamp {{ 0%, 4% {{ fill: {t['card']}; }} 8%, 100% {{ fill: {t['accent']}; }} }}
      @keyframes load {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
      @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
      @keyframes flow {{ to {{ stroke-dashoffset: -14; }} }}
      @keyframes float {{ 50% {{ transform: translateY(-3px); }} }}
      @keyframes breathe {{ 50% {{ transform: scale(1.25); }} }}
      @keyframes twinkle {{ 50% {{ opacity: .7; }} }}
      @keyframes turn {{ to {{ transform: rotate(360deg); }} }}
      @keyframes glint {{ 0%, 60%, 100% {{ opacity: 0; }} 80% {{ opacity: .14; }} }}
      @keyframes drift0 {{ to {{ transform: translate(120px, 40px); }} }}
      @keyframes drift1 {{ to {{ transform: translate(-140px, 60px); }} }}
      @keyframes drift2 {{ to {{ transform: translate(80px, -70px); }} }}
      @keyframes cycle {{ 0% {{ opacity: 1; }} 20%, 100% {{ opacity: 0; }} }}
      @keyframes cycle1 {{ 0% {{ opacity: 0; }} 20% {{ opacity: 1; }} 33%, 100% {{ opacity: 0; }} }}
      @keyframes cycle2 {{ 0%, 33% {{ opacity: 0; }} 34%, 100% {{ opacity: 1; }} }}
{chr(10).join("      " + c for c in css)}
      @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} .rise, .pop, .bar, .cycle.c2 {{ opacity: 1 !important; }} .zip {{ display: none; }} }}
    </style>
  </defs>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="{t['card']}" stroke="{t['border']}"/>
  <g clip-path="url(#clip)">{surface}</g>
  {chr(10).join(parts)}
</svg>
'''


for theme in THEMES:
    for prefix, layout in layouts(THEMES[theme], theme).items():
        _uid = 0
        with open(os.path.join(OUT, f"profile-{prefix}{theme}.svg"), "w") as f:
            f.write(profile(theme, layout))
print("ok")
