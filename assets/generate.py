"""Builds the animated profile card: assets/profile-{dark,light}.svg

The card is a small isometric world: a trading platform where each order rides a conveyor
through auth, risk and routing, is matched at the exchange and settles, while the engine
behind it gets deployed without closing the market.

Regenerate: python3 assets/generate.py
Icons in assets/icons/ come from skillicons.dev (MIT).
"""
import math, os, random, re

OUT = os.path.dirname(os.path.abspath(__file__))
ICONS = os.path.join(OUT, "icons")

THEMES = {
    "dark": dict(card="#0d1117", border="#30363d", fg="#e6edf3", muted="#8b949e", faint="#21262d", tile="#161b22",
                 edge=("#3d4652", "#21262d"), name2="#9fd6f2", wire="#3b4a5c", sphere=("#1b2a3a", "#0d1117"),
                 accent="#2C96C7", green="#3fb950", amber="#d29922", red="#f85149", purple="#a371f7", pink="#db61a2",
                 # the world: how far faces lighten and darken, and its base colors
                 lit="#ffffff", shade="#03060a", up=.16, down=.4, outline=None,
                 deck=("#1c2634", "#141c27", "#0d131b"), base=("#121923", "#0e141c", "#090e14"), grid="#283648",
                 block="#2d3a4a", rack="#1d2632", belt="#0c1118",
                 glow=".30", aurora=".13", cast=("#04070b", ".42"),
                 tape=("#05080d", "#e6edf3", "#8b949e"), gold=("#e3b341", "#9e6a03", "#f2cc60")),
    "light": dict(card="#ffffff", border="#d0d7de", fg="#1f2328", muted="#656d76", faint="#eaeef2", tile="#f6f8fa",
                  edge=("#eaeef2", "#d0d7de"), name2="#1F7FAF", wire="#c2ccd7", sphere=("#ffffff", "#eaf1f6"),
                  accent="#1F7FAF", green="#1a7f37", amber="#9a6700", red="#cf222e", purple="#8250df", pink="#bf3989",
                  lit="#ffffff", shade="#6d7d8e", up=.55, down=.2, outline="#b9c4d0",
                  deck=("#f4f7fa", "#e3e9f0", "#d3dbe4"), base=("#e7ecf2", "#dce3eb", "#ccd5df"), grid="#dfe5ec",
                  block="#f1f4f7", rack="#e3e9f0", belt="#d6dde6",
                  glow=".14", aurora=".07", cast=("#5d6d7e", ".13"),
                  tape=("#1b2430", "#f0f6fc", "#9aa7b4"), gold=("#eac54f", "#bf8700", "#d4a72c")),
}

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

# ── content ───────────────────────────────────────────────────────────────────
NAME = "Vishesh Gupta"
ROLE = "Staff Software Engineer at Alpaca"
TAGLINE = "cloud architecture · devops · site reliability"

CONNECT = [
    ("linkedin", "in/vishesh-gupta"),
    ("github", "@vishesh-gupta"),
    ("web", "visheshgupta.me"),
]

TOOLBOX = [
    ["aws", "gcp", "kubernetes", "docker", "terraform", "linux"],
    ["python", "go", "bash", "prometheus", "grafana", "githubactions"],
]

TOOL_NAMES = {  # spoken names for the screen-reader description
    "aws": "AWS", "gcp": "Google Cloud", "githubactions": "GitHub Actions",
}

CAREER = [  # newest first: (hash, role)
    ("a1f9c2e", "Staff Software Engineer @ Alpaca"),
    ("7c3e81b", "Infrastructure Engineer @ Monoceros"),
]

STATS = [  # (icon, color, count-up frames ending on the final value, label)
    ("globe", "accent", ["0", "3", "6", "8", "10"], "countries"),
    ("play", "purple", ["0", "1,200", "3,800", "6,500", "8,700", "9000+"], "anime episodes"),
    ("cloche", "amber", ["#99", "#80", "#61", "#50", "#43"], "ranked dining"),
    ("hanger", "pink", ["0", "1", "99", "∞"], "fashion &amp; style"),
]

REGIONS = [  # (latitude, longitude) of the dots on the globe: roughly where the big cloud regions are
    (38, -78), (45, -122), (53, -6), (50, 8), (19, 73), (1, 104), (35, 139), (-23, -46), (-34, 151),
]

# The story the whole card follows, on a loop. Orders flow through the system; one is a fat-finger
# order that the risk check refuses, and during another the matching engine is redeployed while
# the market stays open. Each run: (order number, kind, seconds, the order, how it filled).
RUNS = [
    ("4815", "fill", 10, "buy 10 VISH @ market", "10 VISH @ 42.07 · 1.2 ms"),
    ("4816", "reject", 8, "buy 1,000,000 VISH @ market", ""),
    ("4817", "deploy", 12, "sell 5 COFFEE @ limit 12.00", "5 COFFEE @ 12.00 · 1.3 ms"),
    ("4818", "fill", 10, "buy 3 ANIME @ market", "3 ANIME @ 9000.00 · 1.1 ms"),
]
STAGES = ["order", "auth", "risk", "route", "match", "settle"]  # painted along the conveyor
ARRIVE = [0, .9, 1.8, 2.7, 3.6]    # seconds into a run that the order is placed, then reaches auth, risk, route, the exchange
REJECT, GONE = 2.0, 3.5            # a bad order is refused at the risk gate, and has been sent back by now
FILL, LEAVE, LAND = 5.2, 5.6, 6.4  # a good order is matched, leaves the exchange, and settles
SHIP = 7.2                         # in a deploy run, the new engine is fully rolled out by now
START = 2.2                        # the first run waits for the card to finish loading in
LOOP = sum(run[2] for run in RUNS)

TICKER = [  # (symbol, last, change) on the tape along the platform's edge; a leading + or - sets the color
    ("VISH", "42.07", "+4.2%"), ("UPTIME", "99.99", "+0.01"), ("COFFEE", "12.00", "-3.40"), ("SLEEP", "4.20", "-42%"),
    ("ANIME", "9000", "+12"), ("TRAVEL", "10", "+1"), ("DEPLOYS", "4818", "+4"),
]
SIGN_OFF = "thanks for stopping by"

# ── helpers ───────────────────────────────────────────────────────────────────
WEB_ICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" fill="none">'
            '<rect width="256" height="256" rx="60" fill="{bg}"/>'
            '<g stroke="{fg}" stroke-width="14" stroke-linecap="round" stroke-linejoin="round">'
            '<circle cx="128" cy="128" r="76"/><path d="M52 128h152"/>'
            '<path d="M128 52c22 22 32 48 32 76s-10 54-32 76c-22-22-32-48-32-76s10-54 32-76z"/></g></svg>')
# tile colors match the skillicons dark/light tiles
TILE_COLORS = {"dark": dict(bg="#242938", fg="#fff"), "light": dict(bg="#F4F2ED", fg="#242938")}
INLINE_ICONS = {"web": lambda theme: WEB_ICON.format(**TILE_COLORS[theme])}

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


def mono(x, y, text, t, size=12, color=None, anchor="start", cls="mono", style=""):
    style = f' style="{style}"' if style else ""
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{cls}"{style} font-size="{size}" '
            f'fill="{color or t["muted"]}">{text}</text>')


def typed(text, start, step=.09, chunk=1):
    """Reveal text a few characters at a time, like typing."""
    parts = [text[i:i + chunk] for i in range(0, len(text), chunk)]
    return "".join(f'<tspan class="ty" style="animation-delay:{start + i*step:.2f}s">{p}</tspan>' for i, p in enumerate(parts))


def cmd(x, y, command, t, start, size=11.5):
    """A `$ command` label that types itself in when its section loads."""
    return mono(x, y, "$ " + typed(command, start, .04, 2), t, size)


def countup(frames, x, y, start, t, size, step=.14):
    """Stack each frame and flash them in turn; the last one stays."""
    out = []
    for k, f in enumerate(frames):
        last = k == len(frames) - 1
        hold = 'fill="freeze"' if last else f'dur="{step:.2f}s"'
        cls = "sans rm" if last else "sans"  # the final value still shows when motion is off
        out.append(f'<text x="{x}" y="{y}" opacity="0" class="{cls}" font-size="{size}" font-weight="700" fill="{t["fg"]}" letter-spacing="-.3">'
                   f'{f}<set attributeName="opacity" to="1" begin="{start + k*step:.2f}s" {hold}/></text>')
    return "".join(out)


def icon(kind, cx, cy, c, s=1):
    """Small line icons for the stats, drawn around (cx, cy)."""
    a = f'fill="none" stroke="{c}" stroke-width="{1.7 / s:.2f}" stroke-linecap="round" stroke-linejoin="round"'
    body = {
        "globe": '<circle r="11"/><ellipse rx="4.5" ry="11"><animate attributeName="rx" values="11;1;11" dur="6s" repeatCount="indefinite"/></ellipse>'
                 '<path d="M-11 0h22M-9.5 -5.5h19M-9.5 5.5h19"/>',
        "play": f'<rect x="-12" y="-9" width="24" height="17" rx="3"/><path d="M-3 -4v8l6.5-4z" fill="{c}"/><path d="M-5 12h10"/>',
        "cloche": f'<path d="M-12 6h24M-10 6a10 10 0 0 1 20 0"/><circle cy="-6" r="1.6" fill="{c}"/><path d="M-9 10h18"/>',
        "hanger": '<path d="M-3 -8a3 3 0 1 1 3 3v2.5"/><path d="M0 -2.5l-12 8.5a1.5 1.5 0 0 0 1 2.7h22a1.5 1.5 0 0 0 1-2.7z"/>',
    }[kind]
    return f'<g transform="translate({cx} {cy}) scale({s})" {a}>{body}</g>'


def panel(x, y, w, h, t, rx=10, extra=""):
    """A tile with a lit edge: brighter along the top in dark mode, shaded along the bottom in light."""
    return f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="{rx}" fill="{t["tile"]}" stroke="url(#edge)"{extra}/>'


def mix(a, b, f):
    """Blend hex color a towards b by fraction f."""
    pa, pb = (tuple(int(c.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)) for c in (a, b))
    return "#" + "".join(f"{round(x + (y - x) * f):02x}" for x, y in zip(pa, pb))


# ── the story clock ───────────────────────────────────────────────────────────
def keyframes(name, points):
    """@keyframes across the story loop from [(seconds, {property: value})], linear between points."""
    rows = []
    for sec, props in sorted(points, key=lambda p: p[0]):
        pct = f"{min(100.0, max(0.0, sec / LOOP * 100)):.3f}".rstrip("0").rstrip(".")
        rows.append(f"{pct}% {{ " + " ".join(f"{k}: {v};" for k, v in props.items()) + " }")
    return f"@keyframes {name} {{ {' '.join(rows)} }}"


def windows(name, spans, fade_in=.15, fade_out=.25, lo=0, hi=1):
    """Opacity keyframes: `hi` during each (start, end) span of the loop and `lo` the rest of the time."""
    pts = [(0, lo)]
    for a, b in spans:
        pts += [(a, lo), (min(a + fade_in, b), hi), (max(b - fade_out, a), hi), (b, lo)]
    pts.append((LOOP, lo))
    return keyframes(name, [(s, {"opacity": v}) for s, v in pts])


def pulses(name, times, grow=3):
    """A ring that expands and fades once at each of the given moments in the loop."""
    rest, big = {"opacity": 0, "transform": "scale(1)"}, {"opacity": 0, "transform": f"scale({grow})"}
    pts = [(0, rest)]
    for s in times:
        pts += [(s, rest), (s + .06, {"opacity": .8, "transform": "scale(1)"}), (s + 1.1, big)]
    return keyframes(name, pts + [(LOOP, big)])


def on_story(name, cls="hid", final=False):
    """Attributes that put an element on the story clock; `final` ones stay visible when motion is off."""
    return f'class="sy {cls}{" rm" if final else ""}" style="animation-name:{name}"'


def runs(*kinds):
    """(start, end, order number, kind) of every run in the loop, or only the runs of the given kinds."""
    out, S = [], 0
    for num, kind, seconds, *_ in RUNS:
        if not kinds or kind in kinds:
            out.append((S, S + seconds, num, kind))
        S += seconds
    return out


def merged(spans):
    """Join spans that touch, so nothing flickers back between them."""
    out = []
    for a, b in sorted(spans):
        if out and a - out[-1][1] < .5:
            out[-1] = (out[-1][0], b)
        else:
            out.append((a, b))
    return out


def run_states(t):
    """What the status panel says about the current order and when: (start, end, number, word, color)."""
    out = []
    for S, E, num, kind in runs():
        verdict = (REJECT, "rejected", t["red"]) if kind == "reject" else (FILL, "filled", t["green"])
        out += [(S, S + verdict[0], num, "working…", t["amber"]), (S + verdict[0], E - .1, num, *verdict[1:])]
    return out


def story_log():
    """The log line shown at each moment of the loop: [(start, level, message)]."""
    out = []
    for (S, E, num, kind), (*_, order, fill) in zip(runs(), RUNS):
        if kind == "reject":
            out += [(S, "ORDER", f"#{num} {order}"), (S + REJECT, "RISK", f"#{num} rejected · over the order size limit"),
                    (S + GONE + .1, "OK", "fat-finger blocked · zero market impact")]
        elif kind == "deploy":
            out += [(S, "DEPLOY", "engine v4.8 rolling out, market open"), (S + ARRIVE[2], "ORDER", f"#{num} {order}"),
                    (S + FILL, "FILL", f"#{num} {fill}"), (S + SHIP, "DEPLOY", "engine v4.8 live · 0 orders dropped")]
        else:
            done = f"#{num} settled · {SIGN_OFF}" if E >= LOOP else f"#{num} settled and booked"
            out += [(S, "ORDER", f"#{num} {order}"), (S + ARRIVE[4], "MATCH", f"#{num} working at the exchange"),
                    (S + FILL, "FILL", f"#{num} {fill}"), (S + LAND, "OK", done)]
    return out


# ── isometric drawing ─────────────────────────────────────────────────────────
class Iso:
    """2:1 isometric projection. i runs down and to the right, j down and to the left, k straight up."""

    def __init__(self, ox, oy, u, v):
        self.ox, self.oy, self.u, self.v = ox, oy, u, v

    def __call__(self, i, j, k=0):
        return self.ox + (i - j) * self.u, self.oy + (i + j) * self.u / 2 - k * self.v


def pts(points):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


def faces(base, t):
    """(top, left, right) shades of a base color: lit from above, the right side in shadow."""
    return mix(base, t["lit"], t["up"]), base, mix(base, t["shade"], t["down"])


def poly(points, fill, t, extra=""):
    stroke = t["outline"] or fill  # dark mode closes seams with the face's own color; light mode draws outlines
    return f'<polygon points="{pts(points)}" fill="{fill}" stroke="{stroke}" stroke-width=".6" stroke-linejoin="round"{extra}/>'


def box(P, t, i, j, k, w, d, h, shades, rim=True):
    """A block with its far corner at (i, j), sitting at height k."""
    top = [P(i, j, k + h), P(i + w, j, k + h), P(i + w, j + d, k + h), P(i, j + d, k + h)]
    left = [P(i, j + d, k + h), P(i + w, j + d, k + h), P(i + w, j + d, k), P(i, j + d, k)]
    right = [P(i + w, j, k + h), P(i + w, j + d, k + h), P(i + w, j + d, k), P(i + w, j, k)]
    out = poly(left, shades[1], t) + poly(right, shades[2], t) + poly(top, shades[0], t)
    if rim and not t["outline"]:  # a thin highlight along the top's two near edges
        out += (f'<polyline points="{pts([top[3], top[2], top[1]])}" fill="none" stroke="{mix(shades[0], t["lit"], .3)}" '
                f'stroke-width=".8" stroke-linejoin="round" stroke-linecap="round" opacity=".85"/>')
    return out


def top_patch(P, i, j, k, w, d, fill, extra=""):
    """A flat patch lying on a surface at height k."""
    return f'<polygon points="{pts([P(i, j, k), P(i + w, j, k), P(i + w, j + d, k), P(i, j + d, k)])}" fill="{fill}"{extra}/>'


def left_strip(P, i0, i1, j, k0, k1, fill, extra=""):
    """A flat strip on a block's left face (the face at depth j), between i0..i1 and heights k0..k1."""
    return f'<polygon points="{pts([P(i0, j, k1), P(i1, j, k1), P(i1, j, k0), P(i0, j, k0)])}" fill="{fill}"{extra}/>'


def right_strip(P, i, j0, j1, k0, k1, fill, extra=""):
    """A flat strip on a block's right face (the face at depth i), between j0..j1 and heights k0..k1."""
    return f'<polygon points="{pts([P(i, j0, k1), P(i, j1, k1), P(i, j1, k0), P(i, j0, k0)])}" fill="{fill}"{extra}/>'


def floor_text(P, i, j, text, size, fill, tracking=1.5, opacity=1, cls="sans"):
    """Text lying flat on the floor, reading along the i axis."""
    x, y = P(i, j)
    return (f'<text transform="matrix(.894 .447 -.894 .447 {x:.1f} {y:.1f})" class="{cls}" font-size="{size}" font-weight="700" '
            f'letter-spacing="{tracking}" fill="{fill}" opacity="{opacity}">{text}</text>')


def on_wall(P, i, j, k, body):
    """Draw `body` flat on a wall that faces the viewer's left: its x runs along i in pixels, its y
    straight down, from the wall's top-left corner at (i, j, k). Inside, shapes are plain rectangles."""
    x, y = P(i, j, k)
    return f'<g transform="matrix(.894 .447 0 1 {x:.1f} {y:.1f})">{body}</g>'


def candles(t, w, h, n=11):
    """A candlestick chart w by h pixels whose last candle is still trading."""
    rnd, price, rows = random.Random(4), .3, []
    for _ in range(n):
        o = price
        c = min(.9, max(.1, o + rnd.uniform(-.12, .17)))
        rows.append((o, c, min(.97, max(o, c) + rnd.uniform(.02, .08)), max(.03, min(o, c) - rnd.uniform(.02, .08))))
        price = c

    def Y(p):
        return h - 4 - p * (h - 8)
    pitch = (w - 8) / n
    bw = pitch * .56
    out = [f'<rect width="{w:.1f}" height="{h:.1f}" rx="3" fill="{t["accent"]}" fill-opacity=".08" stroke="{t["accent"]}" stroke-opacity=".55"/>']
    out += [f'<line x1="3" x2="{w - 3:.1f}" y1="{h * f:.1f}" y2="{h * f:.1f}" stroke="{t["accent"]}" stroke-opacity=".16" stroke-width=".6"/>' for f in (.25, .5, .75)]
    for k, (o, c, hi, lo) in enumerate(rows):
        x, col = 4 + k * pitch + pitch / 2, t["green"] if c >= o else t["red"]
        out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{Y(hi):.1f}" y2="{Y(lo):.1f}" stroke="{col}" stroke-width=".9"/>')
        if k < n - 1:
            out.append(f'<rect x="{x - bw / 2:.1f}" y="{Y(max(o, c)):.1f}" width="{bw:.1f}" height="{max(1.2, abs(Y(o) - Y(c))):.1f}" fill="{col}"/>')
    # the live candle: its close wanders around its open, changing color as it crosses
    o, x = rows[-1][0], 4 + (n - 1) * pitch + pitch / 2
    moves = [.1, .15, .06, 0, -.07, -.03, 0, .09, .1]
    tops = ";".join(f"{Y(o + max(m, 0)):.1f}" for m in moves)
    sizes = ";".join(f"{max(1.2, abs(m) * (h - 8)):.1f}" for m in moves)
    fills = ";".join(t["green"] if (a + b) >= 0 else t["red"] for a, b in zip(moves, moves[1:] + moves[:1]))
    last = ";".join(f"{Y(o + m):.1f}" for m in moves)
    clock = 'dur="8s" repeatCount="indefinite"'
    out.append(f'<g class="live"><rect x="{x - bw / 2:.1f}" width="{bw:.1f}" y="{Y(o + moves[0]):.1f}" height="{moves[0] * (h - 8):.1f}" fill="{t["green"]}">'
               f'<animate attributeName="y" values="{tops}" {clock}/><animate attributeName="height" values="{sizes}" {clock}/>'
               f'<animate attributeName="fill" values="{fills}" calcMode="discrete" {clock}/></rect>'
               f'<line x1="2" x2="{w - 2:.1f}" stroke="{t["fg"]}" stroke-width=".7" stroke-dasharray="2 2" opacity=".75">'
               f'<animate attributeName="y1" values="{last}" {clock}/><animate attributeName="y2" values="{last}" {clock}/></line></g>')
    out.append(f'<rect class="still" x="{x - bw / 2:.1f}" width="{bw:.1f}" y="{Y(o + moves[0]):.1f}" height="{moves[0] * (h - 8):.1f}" fill="{t["green"]}"/>')
    return "".join(out)


def coin(t, x, y, rx, th):
    """One coin lying flat, its top face centred on (x, y)."""
    top, side, rim = t["gold"]
    return (f'<ellipse cx="{x:.1f}" cy="{y + th:.1f}" rx="{rx:.1f}" ry="{rx / 2:.1f}" fill="{side}"/><rect x="{x - rx:.1f}" y="{y:.1f}" width="{2 * rx:.1f}" height="{th:.1f}" fill="{side}"/>'
            f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{rx / 2:.1f}" fill="{top}" stroke="{rim}" stroke-width=".7"/>')


def ring(P, i, j, r, k=0):
    """Centre and radii of a circle of radius r lying on the floor."""
    x, y = P(i, j, k)
    return f'cx="{x:.1f}" cy="{y:.1f}" rx="{r * P.u * math.sqrt(2):.1f}" ry="{r * P.u * math.sqrt(2) / 2:.1f}"'


def globe(t, cx, cy, R, spin=40):
    """A wireframe globe turning slowly, a plane circling it; the dots ride its surface."""
    tilt, roll = math.radians(20), math.radians(-12)
    ct, st, cr, sr = math.cos(tilt), math.sin(tilt), math.cos(roll), math.sin(roll)

    def project(lat, lon):
        x, y, z = math.cos(lat) * math.sin(lon), math.sin(lat), math.cos(lat) * math.cos(lon)
        y, z = y * ct - z * st, y * st + z * ct  # tip the north pole towards the viewer
        return cx + R * (x * cr - y * sr), cy - R * (x * sr + y * cr), z

    def path(points):
        return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y, _ in points)

    def meridian(lon, n=11):
        lo = math.atan(-math.cos(lon) * ct / st)  # the half-meridian is in view from here up to the pole
        return path(project(lo + (math.pi / 2 - lo) * i / (n - 1), lon) for i in range(n))

    def parallel(lat, n=30):
        c = -math.tan(lat) * st / ct  # in view where cos(longitude) > c
        half = math.pi if c <= -1 else math.acos(min(c, 1))
        return path(project(lat, -half + 2 * half * i / (n - 1)) for i in range(n))

    wire = f'fill="none" stroke="{t["wire"]}" stroke-width="1"'
    # the plane's orbit: its far half is drawn behind the globe and its near half in front
    rx, ry = R * 1.42, R * .4
    place = f'transform="translate({cx:.1f} {cy:.1f}) rotate(-20)"'
    far, near = f"M{-rx:.1f} 0A{rx:.1f} {ry:.1f} 0 0 1 {rx:.1f} 0", f"M{rx:.1f} 0A{rx:.1f} {ry:.1f} 0 0 1 {-rx:.1f} 0"
    fly = f'<animateMotion dur="12s" repeatCount="indefinite" rotate="auto" path="{far}{near[near.index("A"):]}"/>'
    plane = f'd="M{R * .2:.1f} 0L{-R * .14:.1f} {-R * .13:.1f}L{-R * .07:.1f} 0L{-R * .14:.1f} {R * .13:.1f}Z" fill="{t["fg"]}"'
    trail = f'fill="none" stroke="{t["wire"]}" stroke-width=".9" stroke-dasharray="1 4" stroke-linecap="round"'
    out = [f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R / .84:.1f}" fill="url(#halo)"/>',
           f'<g {place}><path d="{far}" {trail} opacity=".7"/><path class="live" {plane} opacity=".55">{fly}</path></g>',
           f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R:.1f}" fill="url(#sphere)" stroke="{t["wire"]}"/>',
           f'<path d="{" ".join(parallel(math.radians(a)) for a in (-40, -10, 20, 50, 75))}" {wire}/>']
    # twelve half-meridians, 30° apart: turning them 30° lands each on the next, so one short loop is a full spin
    step, live, still = math.radians(30), [], []
    for j in range(12):
        frames = [meridian(j * step + step * f / 3) for f in range(4)]
        still.append(frames[0])
        live.append(f'<path d="{frames[0]}" {wire}><animate attributeName="d" values="{";".join(frames)}" dur="{spin / 12:.2f}s" repeatCount="indefinite"/></path>')
    dots, N, r = [], 24, max(1.5, R * .07)
    for i, (lat, lon) in enumerate(REGIONS):
        c = t["green"] if i % 3 == 0 else t["accent"]
        ride = [project(math.radians(lat), math.radians(lon) + 2 * math.pi * k / N) for k in range(N + 1)]
        seen = [max(0.0, min(1.0, (z - .08) * 5)) for *_, z in ride]  # fade out towards the edge, hidden on the far side
        dot = f'<circle class="blip" style="animation-delay:{-i * .7:.1f}s" r="{r:.1f}" fill="{c}"/><circle r="{r:.1f}" fill="{c}"/>'
        live.append(f'<g opacity="0"><animateTransform attributeName="transform" type="translate" values="{";".join(f"{x:.1f},{y:.1f}" for x, y, _ in ride)}" dur="{spin}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" values="{";".join(f"{o:.2f}".rstrip("0").rstrip(".") for o in seen)}" dur="{spin}s" repeatCount="indefinite"/>{dot}</g>')
        if seen[0] > .3:
            dots.append(f'<circle cx="{ride[0][0]:.1f}" cy="{ride[0][1]:.1f}" r="{r:.1f}" fill="{c}"/>')
    out.append(f'<g class="live">{"".join(live)}</g>')
    out.append(f'<g class="still"><path d="{" ".join(still)}" {wire}/>{"".join(dots)}</g>')  # shown instead when motion is off
    out.append(f'<g {place}><path d="{near}" {trail}/><path class="live" {plane} opacity="0">{fly}'
               f'<animate attributeName="opacity" values="0;1" keyTimes="0;0.5" calcMode="discrete" dur="12s" repeatCount="indefinite"/></path></g>')
    return "".join(out)


# ── the world ─────────────────────────────────────────────────────────────────
LANE = 5.2  # the conveyor runs along i at this j
STOPS = [.9, 2.7, 4.5, 6.3, 8.3, 10.4]  # where along the conveyor each stage sits


def world(t, ox, oy, u=27):
    """The floating platform and everything on it. Returns (svg, css, where the beacon on the racks is)."""
    v, z = u * 1.075, u / 27  # z scales the few things measured in pixels rather than grid units
    P = Iso(ox, oy, u, v)
    block, rack, deck = faces(t["block"], t), faces(t["rack"], t), t["deck"]
    plate = faces(mix(t["block"], t["shade"], .25), t)  # the slabs that pods stand on
    stone = faces(mix(t["block"], t["lit"], .5 if t["outline"] else .28), t)  # the exchange's columns
    lid = faces(t["accent"], t)[0]  # the lit top of a pod or a ledger block
    filled, refused, shipped = runs("fill", "deploy"), runs("reject"), runs("deploy")
    css = []
    back, far, near, front = [], [], [], []  # painted in this order, with the moving order between far and near

    def lamp(i, j, k, *states):
        """A light that shows the given (story name, color) states over a dim idle bulb."""
        x, y = P(i, j, k)
        at = f'cx="{x:.1f}" cy="{y:.1f}" r="{2.6 * z:.1f}"'
        return f'<circle {at} fill="{mix(t["block"], t["lit"], .3)}"/>' + "".join(f'<circle {at} fill="{c}" {on_story(name)}/>' for name, c in states)

    def shadow(i, j, w, d, h):
        """The shadow a block throws across the floor, away from the light."""
        reach = min(h * .42, 11.9 - i - w)
        return top_patch(P, i + w, j + .04, .005, reach, d - .04, t["cast"][0], f' opacity="{t["cast"][1]}"')

    def say(i, j, k, lift, text, color, name):
        """A small label floating above a spot, shown while its part of the story is happening."""
        x, y = P(i, j, k)
        return mono(f"{x:.1f}", f"{y - lift:.1f}", text, t, 9.5, color, "middle", "sy mono hid", f"animation-name:{name}")

    # the platform: a deck on a narrower foundation, floating over a pool of light
    gx, gy = P(6, 3.5, -3.4)
    floor = [f'<ellipse cx="{gx:.0f}" cy="{gy:.0f}" rx="{9.5 * u:.0f}" ry="{2.6 * u:.0f}" fill="url(#pool)"/>']
    isle = [box(P, t, .7, .6, -1.7, 10.6, 5.8, 1.25, t["base"], rim=False)]

    # a ticker tape running along the front of the foundation, under the deck's overhang
    length, tall, lip = 10.6 * u * 1.118, 1.25 * v, .6 * u / 2 + 2 * z
    size = max(7.5, 10.5 * z)
    bg, ink, dim = t["tape"]
    quotes, x = [], 0
    for sym, price, move in TICKER:
        up = not move.startswith("-")
        quotes.append((x, f'<tspan fill="{ink}" font-weight="700">{sym}</tspan> <tspan fill="{dim}">{price}</tspan> '
                          f'<tspan fill="{"#3fb950" if up else "#f85149"}">{"▲" if up else "▼"}{move[1:]}</tspan>'))
        x += (len(sym) + len(price) + len(move) + 2) * size * .62 + 22 * z
    period = x
    words = "".join(f'<text x="{at + lap * period:.1f}" y="{lip + (tall - lip) / 2 + size * .3:.1f}" class="mono" font-size="{size:.1f}">{q}</text>'
                    for lap in range(2 + int(length // period)) for at, q in quotes)
    window = f'x="{3 * z:.1f}" y="{lip:.1f}" width="{length - 6 * z:.1f}" height="{tall - lip - 3 * z:.1f}"'
    isle.append(on_wall(P, .7, 6.4, -.45, f'<clipPath id="tape"><rect {window}/></clipPath><rect {window} rx="2" fill="{bg}"/>'
                                          f'<g clip-path="url(#tape)"><g class="tape">{words}</g></g>'))
    css += [f".tape {{ animation: tape {period / 34:.1f}s linear infinite; }}", f"@keyframes tape {{ to {{ transform: translateX(-{period:.1f}px); }} }}"]

    isle.append(box(P, t, 0, 0, -.45, 12, 7, .45, deck))
    grid = [f"M{pts([P(i, 0)])} L{pts([P(i, 7)])}" for i in range(1, 12)] + [f"M{pts([P(0, j)])} L{pts([P(12, j)])}" for j in range(1, 7)]
    isle.append(f'<path d="{" ".join(grid)}" fill="none" stroke="{t["grid"]}" stroke-width=".7" opacity=".7"/>')

    # a cable from the racks to the engine, with market data running along it
    cable = f'M{pts([P(2.55, 1.5, .02)])} L{pts([P(2.55, 2.2, .02)])} L{pts([P(7.7, 2.2, .02)])} M{pts([P(5.95, 1.7, .02)])} L{pts([P(5.95, 2.2, .02)])}'
    isle.append(f'<path d="{cable}" fill="none" stroke="{t["deck"][2]}" stroke-width="{3 * z:.1f}" stroke-linejoin="round" stroke-linecap="round"/>')
    isle.append(f'<path class="belt" d="{cable}" fill="none" stroke="{t["green"]}" stroke-width="1.4" stroke-dasharray="2 12" stroke-linecap="round" opacity=".45"/>')
    wire = f'M{pts([P(2.55, 1.5, .02)])} L{pts([P(2.55, 2.2, .02)])} L{pts([P(7.7, 2.2, .02)])}'
    for n, bit in enumerate("1011001"):  # the data itself: bits lying on the floor, riding the cable to the engine
        isle.append(f'<g class="live"><animateMotion dur="7s" begin="{-n}s" repeatCount="indefinite" path="{wire}"/>'
                    f'<text transform="matrix(.894 .447 -.894 .447 0 0)" x="{-2.4 * z:.1f}" y="{2.8 * z:.1f}" class="mono" font-size="{8.5 * z:.1f}" font-weight="700" fill="{t["green"]}">{bit}</text></g>')

    # the conveyor, with its stage names painted on the floor in front of it
    j0, j1 = LANE - .45, LANE + .45
    isle.append(box(P, t, .25, j0, 0, 11.0, .9, .09, faces(t["belt"], t), rim=False))
    for j in (j0, j1):
        (ax, ay), (bx, by) = P(.25, j, .09), P(11.25, j, .09)
        isle.append(f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{mix(t["block"], t["lit"], .15)}" stroke-width="1.2"/>')
    (ax, ay), (bx, by) = P(.5, LANE, .09), P(11.0, LANE, .09)
    isle.append(f'<line class="belt" x1="{ax:.1f}" y1="{ay:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{t["accent"]}" stroke-width="2" stroke-dasharray="3 11" stroke-linecap="round" opacity=".55"/>')
    paint, track = (10.5, 1.5) if z > .85 else (8, .5)
    for name, at in zip(STAGES, STOPS):
        isle.append(floor_text(P, at - len(name) * (paint * .62 + track) / 2 / (u * 1.118), 6.55, name.upper(), paint, t["muted"], track))
    isle.append(top_patch(P, STOPS[0] - .5, j0 + .08, .095, 1.0, .74, t["accent"], ' opacity=".28"'))  # where each order comes in
    if z > .85:  # the deck's columns numbered in hex along the front edge, like addresses
        isle += [floor_text(P, c + .3, 6.94, f"{c:02X}", 7, t["muted"], .4, .6, "mono") for c in range(12)]

    # the order book as a binary tree on the floor: matching an order walks it from the root down to a leaf
    spots = [(3.1, 3.0), (2.2, 3.42), (4.0, 3.42), (1.75, 3.84), (2.65, 3.84), (3.55, 3.84), (4.45, 3.84)]
    limbs = " ".join(f"M{pts([P(*spots[(n - 1) // 2], .02)])} L{pts([P(*spots[n], .02)])}" for n in range(1, len(spots)))
    isle.append(f'<path d="{limbs}" fill="none" stroke="{t["accent"]}" stroke-width="1.1" opacity=".55"/>')
    walks = {}
    for c, (S, *_) in enumerate(filled):
        leaf = (5, 3, 6, 4)[c % 4]
        for depth, n in enumerate((0, (leaf - 1) // 2, leaf)):
            walks.setdefault(n, []).append((S + ARRIVE[4] + .25 + depth * .4, S + FILL + 1.0))
    for n, (i, j) in enumerate(spots):
        at = ring(P, i, j, .15, .02)
        isle.append(f'<ellipse {at} fill="{t["deck"][1]}" stroke="{t["accent"]}" stroke-width="1.1"/>')
        if n in walks:
            css.append(windows(f"node{n}", walks[n], .15, .5))
            isle.append(f'<ellipse {at} fill="{t["green"]}" stroke="{t["green"]}" stroke-width="1.1" {on_story(f"node{n}")}/>')
    if z > .85:
        isle.append(floor_text(P, 1.62, 2.74, "ORDER BOOK  O(log n)", 7.5, t["muted"], .6, .9))

    # server racks along the back. The tallest shows the order book and carries a beacon; the others blink
    rnd = random.Random(3)
    for n, (i, h) in enumerate(((.9, 2.2), (2.1, 2.75), (3.3, 1.9))):
        isle.append(shadow(i, .6, .9, .9, h))
        r = [box(P, t, i, .6, 0, .9, .9, h, rack)]
        if n == 1:
            wide, mid, most = .9 * u * 1.118, .45 * u * 1.118, .45 * u * 1.118 - 3.5 * z
            book = ""
            for row in range(int((h * v - 16 * z) / (7 * z))):
                y, pace = 10 * z + row * 7 * z, f"animation-delay:{-rnd.uniform(0, 3):.1f}s;animation-duration:{rnd.uniform(1.8, 3.4):.1f}s"
                book += (f'<rect class="bid" style="{pace}" x="{mid - .7 * z - most:.1f}" y="{y:.1f}" width="{most:.1f}" height="{3 * z:.1f}" fill="{t["green"]}"/>'
                         f'<rect class="ask" style="{pace}" x="{mid + .7 * z:.1f}" y="{y + 3.5 * z:.1f}" width="{most:.1f}" height="{3 * z:.1f}" fill="{t["red"]}"/>')
            r.append(on_wall(P, i, 1.5, h, f'<rect x="{2 * z:.1f}" y="{6 * z:.1f}" width="{wide - 4 * z:.1f}" height="{h * v - 12 * z:.1f}" rx="1.5" fill="{mix(t["rack"], t["shade"], .5)}"/>' + book))
            (mx, my), beacon = P(i + .45, 1.05, h), P(i + .45, 1.05, h + .75)
            at = (f"{beacon[0]:.1f}", f"{beacon[1]:.1f}", 3 * z)
            r.append(f'<line x1="{mx:.1f}" y1="{my:.1f}" x2="{at[0]}" y2="{at[1]}" stroke="{mix(t["block"], t["lit"], .3)}" stroke-width="1.4" stroke-linecap="round"/>')
            r.append(ping_dot(*at, t["green"]) + (f'<g {on_story("deny")}>{ping_dot(*at, t["amber"])}</g>' if refused else ""))
        else:
            for row in range(int(h / .34) - 1):
                k = .28 + row * .34
                c = rnd.choice([t["green"], t["green"], t["accent"], t["amber"]])
                r.append(left_strip(P, i + .14, i + .5, 1.5, k, k + .09, c, f' class="led" style="animation-delay:{-rnd.uniform(0, 4):.1f}s;animation-duration:{rnd.uniform(1.6, 4):.1f}s"'))
                r.append(left_strip(P, i + .58, i + .76, 1.5, k, k + .09, mix(t["rack"], t["lit"], .25)))
        back.append((i + .6, "".join(r)))

    # a globe projected above the deck
    (px, py), (gx, gy), R = P(5.95, 1.25, .04), P(5.95, 1.25, 2.75), 29 * z
    cone = f'{px - 17 * z:.1f},{py:.1f} {px + 17 * z:.1f},{py:.1f} {gx + R * .9:.1f},{gy + R * .5:.1f} {gx - R * .9:.1f},{gy + R * .5:.1f}'
    back.append((5.95 + 1.25, f'<ellipse {ring(P, 5.95, 1.25, .5, .04)} fill="{mix(t["rack"], t["shade"], .3)}" stroke="{t["accent"]}" stroke-width="1.2"/>'
                 f'<polygon points="{cone}" fill="url(#cone)"/>' + globe(t, gx, gy, R)))

    # a price chart projected behind the engine
    (ax, ay), (bx, by) = P(7.9, .32, .03), P(11.1, .32, .03)
    back.append((7.9, f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{t["accent"]}" stroke-width="1.2" opacity=".8"/>'
                 + left_strip(P, 7.9, 11.1, .32, .03, 1.2, "url(#cone)") + on_wall(P, 7.9, .32, 3.35, candles(t, 3.2 * u * 1.118, 2.15 * v))))

    # the matching engine: a node carrying nine pods. They flash as each order is matched, and are replaced one by one in a deploy
    isle.append(shadow(7.7, .5, 3.6, 3.6, .5))
    back.append((7.7 + .5, box(P, t, 7.7, .5, 0, 3.6, 3.6, .22, plate)))
    for r in range(3):
        for c in range(3):
            i, j, n = 8.03 + c * 1.14, .83 + r * 1.14, r * 3 + c
            top = pts([P(i + .12, j + .12, .82), P(i + .6, j + .12, .82), P(i + .6, j + .6, .82), P(i + .12, j + .6, .82)])
            pod = top_patch(P, i + .72, j + .05, .225, .2, .67, t["cast"][0], f' opacity="{t["cast"][1]}"')
            pod += box(P, t, i, j, .22, .72, .72, .6, block) + f'<polygon points="{top}" fill="{lid}"/>'
            swap = [(S + .6 + .65 * n, S + .6 + .65 * n + .62) for S, *_ in shipped]
            flash = [(S + ARRIVE[4] + .3 + .1 * n, S + ARRIVE[4] + 1.1 + .1 * n) for S, *_ in runs("fill")] + [(a + .55, a + 1.5) for a, _ in swap]
            css.append(windows(f"flash{n}", sorted(flash), .12, .6))
            if swap:
                css.append(windows(f"swap{n}", swap, .1, .1))
                pod += f'<polygon points="{top}" fill="{t["amber"]}" {on_story(f"swap{n}")}/>'
            pod += f'<polygon points="{top}" fill="{mix(t["green"], t["lit"], .45)}" {on_story(f"flash{n}")}/>'
            pod += left_strip(P, i + .12, i + .3, j + .72, .36, .46, t["green"], ' class="led" style="animation-duration:3s"')
            back.append((i + j + 1, pod))

    # sleep: a pod on its own little node that keeps crashing and restarting
    si, sj = .3, 2.6
    isle.append(shadow(si, sj, 1.1, 1.1, .6))
    nap = box(P, t, si, sj, 0, 1.1, 1.1, .18, plate) + box(P, t, si + .2, sj + .2, .18, .7, .7, .58, block)
    top = pts([P(si + .32, sj + .32, .76), P(si + .78, sj + .32, .76), P(si + .78, sj + .78, .76), P(si + .32, sj + .78, .76)])
    nap += "".join(f'<polygon class="cycle c{k}" points="{top}" fill="{c}"/>' for k, c in enumerate((t["amber"], t["green"], t["red"])))
    back.append((si + sj + 1, nap))
    lx, ly = P(si + .55, sj + .55, .76)
    ly -= 30
    tag = (f'<line x1="{lx:.1f}" y1="{ly + 5:.1f}" x2="{lx:.1f}" y2="{ly + 24:.1f}" stroke="{t["muted"]}" stroke-width=".8" stroke-dasharray="2 2"/>'
           + mono(f"{lx:.1f}", f"{ly - 10:.1f}", "sleep-6b7d1", t, 9.5, t["fg"], "middle")
           + "".join(mono(f"{lx:.1f}", f"{ly + 1:.1f}", label, t, 9, c, "middle", f"mono cycle c{k}")
                     for k, (label, c) in enumerate((("ContainerCreating", t["amber"]), ("Running", t["green"]), ("CrashLoopBackOff", t["red"])))))

    # the coffee machine: reserves at 12%, a cup steaming on its tray
    mi, mj, warm = 6.72, .75, faces(mix(t["amber"], t["rack"], .62), t)
    isle.append(shadow(mi, mj, .62, .62, .8))
    brew = box(P, t, mi, mj, 0, .62, .62, .8, warm) + left_strip(P, mi + .1, mi + .52, mj + .62, .46, .68, mix(t["rack"], t["shade"], .45))
    brew += left_strip(P, mi + .14, mi + .2, mj + .62, .5, .64, t["amber"], ' class="led" style="animation-duration:1.4s"')  # the low-reserves light
    brew += box(P, t, mi + .16, mj + .62, 0, .34, .3, .04, plate, rim=False)
    brew += box(P, t, mi + .25, mj + .7, .04, .16, .16, .18, faces(mix(t["fg"], t["card"], .1), t), rim=False)
    cx, cy = P(mi + .33, mj + .78, .25)
    brew += "".join(f'<path class="steam" style="animation-delay:{-n * 1.1:.1f}s" d="M{cx + dx * z:.1f} {cy:.1f}q{2 * z:.1f} {-3 * z:.1f} 0 {-6 * z:.1f}t0 {-6 * z:.1f}" '
                    f'fill="none" stroke="{t["fg"]}" stroke-width="1" stroke-linecap="round"/>' for n, dx in enumerate((-1.5, 1.5)))
    back.append((mi + mj + 1, brew))

    # three checks on the way in (auth, risk, route): gates that scan each order and turn green. Risk can also say no
    for g, at in enumerate(STOPS[1:4]):
        i = at - .07
        reach = [S + ARRIVE[g + 1] for S, _, _, kind in runs() if kind != "reject" or g < 2]
        passed = [S + ARRIVE[g + 1] for S, _, _, kind in runs() if kind != "reject" or g < 1]
        css += [windows(f"scan{g}", [(a - .5, a + .14) for a in reach], .15, .1),
                windows(f"ok{g}", [(a + .1, a + 1.7) for a in passed], .12, .5),
                windows(f"sweep{g}", [(a - .3, a + .45) for a in passed], .2, .3, hi=.3)]
        far.append(box(P, t, i, LANE - .66, 0, .14, .14, 1.0, block))
        gate = box(P, t, i, LANE + .52, 0, .14, .14, 1.0, block) + box(P, t, i - .02, LANE - .68, 1.0, .18, 1.36, .2, block)
        bar, curtain = (i + .16, LANE - .52, LANE + .52, 1.05, 1.15), (i + .07, LANE - .52, LANE + .52, .09, 1.0)
        gate += right_strip(P, *bar, mix(t["block"], t["shade"], .5))
        gate += right_strip(P, *bar, t["amber"], " " + on_story(f"scan{g}")) + right_strip(P, *bar, t["green"], " " + on_story(f"ok{g}"))
        gate += right_strip(P, *curtain, t["green"], " " + on_story(f"sweep{g}"))
        css.append(windows(f"say-ok{g}", [(a + .15, a + 1.1) for a in passed], .12, .3))
        front.append(say(at, LANE, 1.2, 10, "true", t["green"], f"say-ok{g}"))  # each gate is a check that returns true...
        if g == 1 and refused:
            no = [S + REJECT for S, *_ in refused]
            css += [windows("deny", [(a, a + GONE - REJECT + 1.4) for a in no], .1, .6), windows("deny-sweep", [(a - .1, a + 1.0) for a in no], .1, .5, hi=.4),
                    pulses("alarm", no, 2.4), windows("say-no", [(a, a + GONE - REJECT + .9) for a in no], .12, .4)]
            gate += right_strip(P, *bar, t["red"], " " + on_story("deny")) + right_strip(P, *curtain, t["red"], " " + on_story("deny-sweep"))
            isle.append(f'<ellipse {ring(P, at, LANE, .7, .1)} fill="none" stroke="{t["red"]}" stroke-width="1.5" class="sy ringbox hid" style="animation-name:alarm"/>')
            front.append(say(at, LANE, 1.2, 10, "false", t["red"], "say-no"))  # ...or, for the fat-finger order, false
        near.append(gate)

    # the exchange: a little portico over the belt, where an order waits until it is matched
    ci, a, b = STOPS[4], LANE - .8, LANE + .8
    css += [windows("work", [(S + ARRIVE[4], S + FILL + .1) for S, *_ in filled], .2, .15),
            windows("done", [(S + FILL - .05, S + FILL + 1.5) for S, *_ in filled], .12, .6),
            windows("say-work", [(S + ARRIVE[4] + .1, S + FILL) for S, *_ in filled], .15, .1),
            windows("say-done", [(S + FILL + .05, S + FILL + 1.4) for S, *_ in filled], .12, .3)]
    at = ring(P, ci, LANE, .78, .1)
    isle.append(f'<ellipse {at} fill="{t["accent"]}" fill-opacity=".06" stroke="{t["muted"]}" stroke-width="1.2" stroke-dasharray="3 4" opacity=".8"/>')
    for name, c in (("work", t["amber"]), ("done", t["green"])):
        isle.append(f'<ellipse {at} fill="{c}" fill-opacity=".16" stroke="{c}" stroke-width="1.6" {on_story(name)}/>')
    far.append("".join(box(P, t, i, a, 0, .13, .13, 1.12, stone) for i in (ci - .44, ci + .3)))
    hall = "".join(box(P, t, i, b - .13, 0, .13, .13, 1.12, stone) for i in (ci - .44, ci + .3)) + box(P, t, ci - .52, a - .05, 1.12, 1.0, 1.7, .15, stone)
    eave, apex = 1.27, 1.78
    hall += poly([P(ci - .52, b + .05, eave), P(ci + .48, b + .05, eave), P(ci + .48, LANE, apex), P(ci - .52, LANE, apex)], stone[1], t)  # the roof slope we can see
    hall += poly([P(ci + .48, a - .05, eave), P(ci + .48, b + .05, eave), P(ci + .48, LANE, apex)], stone[2], t)  # the gable
    hall += lamp(ci + .49, LANE, eave + .17, ("work", t["amber"]), ("done", t["green"]))
    near.append(hall)
    front.append(say(ci, LANE, apex, 9, "matching…", t["amber"], "say-work") + say(ci, LANE, apex, 9, "filled", t["green"], "say-done"))

    # settlement: where a filled order lands, lifting off the belt in a column of light and leaving a coin behind
    pi = STOPS[5]
    isle.append(top_patch(P, pi - .5, j0 + .08, .095, 1.0, .74, t["green"], ' opacity=".3"'))
    (bx, by) = P(pi, LANE, .1)
    css.append(windows("beam", [(S + LAND - .15, S + LAND + 1.0) for S, *_ in filled], .15, .6))
    near.append(f'<polygon points="{bx - 18 * z:.1f},{by - 9 * z:.1f} {bx + 18 * z:.1f},{by - 9 * z:.1f} {bx + 12 * z:.1f},{by - 84 * z:.1f} {bx - 12 * z:.1f},{by - 84 * z:.1f}" fill="url(#lift)" {on_story("beam")}/>')
    rx, th, vault = .2 * u * math.sqrt(2), .095 * v, ""
    for (i, j), high in (((11.62, 4.7), 4), ((11.6, 5.24), 2), ((11.66, 5.76), 1)):
        x, y = P(i, j)
        vault += "".join(coin(t, x, y - (c + 1) * th, rx, th) for c in range(high))
        if high == 2:  # the middle stack grows by one coin each time an order settles, and is emptied when the loop restarts
            for c, (S, *_) in enumerate(filled):
                drop, there = {"opacity": 0, "transform": f"translateY({-10 * z:.0f}px)"}, {"opacity": 1, "transform": "translateY(0)"}
                css.append(keyframes(f"coin{c}", [(0, drop), (S + LAND + .25, drop), (S + LAND + .55, there), (LOOP - .7, there), (LOOP - .3, {"opacity": 0, "transform": "translateY(0)"}), (LOOP, drop)]))
                vault += f'<g {on_story(f"coin{c}", final=True)}>{coin(t, x, y - (high + c + 1) * th, rx, th)}</g>'
    near.append(vault)

    # the ledger: a chain of blocks along the edge of the deck, one more appended each time an order settles
    li, cells = 11.56, [.8 + n * .6 for n in range(3 + len(filled))]
    for n, j in enumerate(cells):
        link = ""
        if n:
            (ax, ay), (bx, by) = P(li + .13, cells[n - 1] + .26, .02), P(li + .13, j, .02)
            link = f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{t["accent"]}" stroke-width="1.3"/>'
        cube = link + box(P, t, li, j, 0, .26, .26, .22, block) + top_patch(P, li + .05, j + .05, .225, .16, .16, lid)
        back.append((li + j + .3, f'<g {on_story(f"coin{n - 3}", final=True)}>{cube}</g>' if n >= 3 else cube))

    # the order: one per run, riding the belt from stop to stop
    def at_stop(i, lift=0):
        return f"translate({(i - STOPS[0]) * u:.1f}px, {(i - STOPS[0]) * u / 2 - lift:.1f}px)"
    ride, ease = [], {"animation-timing-function": "ease-in-out"}
    for S, _, _, kind in runs():
        ride += [(S, {"opacity": 0, "transform": at_stop(STOPS[0])}), (S + .25, {"opacity": 1, "transform": at_stop(STOPS[0]), **ease})]
        if kind == "reject":
            ride += [(S + ARRIVE[k], {"opacity": 1, "transform": at_stop(STOPS[k]), **ease}) for k in (1, 2)]
            ride += [(S + REJECT + .4, {"opacity": 1, "transform": at_stop(STOPS[2]), **ease}), (S + GONE, {"opacity": 0, "transform": at_stop(STOPS[2] - 1.3)})]
        else:
            ride += [(S + ARRIVE[k], {"opacity": 1, "transform": at_stop(STOPS[k]), **ease}) for k in range(1, 5)]
            ride += [(S + LEAVE, {"opacity": 1, "transform": at_stop(STOPS[4]), **ease}), (S + LAND, {"opacity": 1, "transform": at_stop(STOPS[5]), **ease}),
                     (S + LAND + .75, {"opacity": 0, "transform": at_stop(STOPS[5], 46 * z)})]
    css += [keyframes("cargo", ride + [(LOOP, {"opacity": 0, "transform": at_stop(STOPS[0])})]),
            windows("spoiled", [(S + REJECT, S + GONE + .2) for S, *_ in refused], .12, .1)]
    c0 = (STOPS[0] - .27, LANE - .27, .09, .54, .54, .5)
    cargo = (f'<g {on_story("cargo")}>{top_patch(P, c0[0] + .54, c0[1] + .05, .095, .2, .49, t["cast"][0], " opacity=" + chr(34) + t["cast"][1] + chr(34))}'
             f'{box(P, t, *c0, faces(t["accent"], t))}<g {on_story("spoiled")}>{box(P, t, *c0, faces(t["red"], t))}</g></g>')

    back.sort(key=lambda b: b[0])
    svg = "\n".join(floor + ['<g class="bob">'] + isle + [b for _, b in back] + far + [cargo] + near + front + [tag, '</g>'])
    return svg, css, beacon


# ── what sits around the world ────────────────────────────────────────────────
def intro(t, theme, x=48, name=40, cols=3):
    """Who this is and where to find them."""
    k = name / 40
    out = [
        mono(x, 44, f'~ $ {typed("whoami", .2)}<tspan class="cursor" fill="{t["accent"]}"> ▍</tspan>', t, 13),
        f'<text x="{x - 2}" y="{round(48 + 40 * k)}" class="sans rise d1" font-size="{name}" font-weight="700" fill="url(#namegrad)" letter-spacing="-1">{NAME}</text>',
        f'<text x="{x}" y="{round(77 + 40 * k)}" class="sans rise d2" font-size="{round(17 * k ** .5)}" fill="{t["accent"]}" font-weight="600">{ROLE}</text>',
        mono(x, round(101 + 40 * k), TAGLINE, t, 12.5 if cols == 3 else 12, cls="mono rise d3"),
    ]
    top, cx = round(118 + 40 * k), x
    for i, (logo_, handle) in enumerate(CONNECT):
        if cols != 3:  # the phone card wraps the handles onto two lines
            cx, cy = x + (i % cols) * 176, top + (i // cols) * 28
        else:
            cy = top
        d = f"animation-delay:{1.15 + i*.1:.2f}s"
        out.append(logo(logo_, theme, cx, cy, 20, "rise", d))
        out.append(f'<text x="{cx+28}" y="{cy + 15}" class="mono rise" style="{d}" font-size="11.5" fill="{t["muted"]}">{handle}</text>')
        cx += 28 + len(handle) * 7 + 20
    return out, []


def heartbeat(x0, x1, y0, amp, period=150):
    """One ECG period tiled from x0 to past x1, so it can scroll left by exactly one period."""
    rnd = random.Random(7)
    noise = [rnd.uniform(-1, 1) * amp * .08 for _ in range(period // 10)]
    pts_, x = [], x0
    while x < x1 + period * 2:
        for i, n in enumerate(noise):
            if i == 6:
                pts_ += [(x, y0), (x + 5, y0 - amp * .2), (x + 9, y0 + amp * .3), (x + 14, y0 - amp), (x + 19, y0 + amp * .45), (x + 24, y0 - amp * .1), (x + 30, y0)]
            elif not 6 < i < 9:
                pts_.append((x + i * 10, y0 + (0 if i == 0 else n)))
        x += period
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts_)


def hud(t, x, y, w, h):
    """The status readout. Its headline follows the story: a refused order, then a deploy with the market open."""
    out, css = [panel(x, y, w, h, t, 12, ' class="rise d2"')], []

    def state(dot, text, attrs):
        return (f'<g {attrs}>{ping_dot(x + 20, y + 25, 4.5, dot)}'
                f'<text x="{x + 34}" y="{y + 30}" class="sans" font-size="14.5" font-weight="600" fill="{t["fg"]}">{text}</text></g>')
    refused, shipped = runs("reject"), runs("deploy")
    acts = []  # (name, dot color, headline, when)
    if refused:
        acts += [("s-trip", t["amber"], "Risk check tripped", [(S + REJECT + .1, S + GONE + .3) for S, *_ in refused]),
                 ("s-safe", t["green"], "Blocked · zero market impact", [(S + GONE + .3, E - .15) for S, E, *_ in refused])]
        css.append(windows("beat-alarm", [(S + REJECT, S + GONE + .5) for S, *_ in refused], .25, .5))
    if shipped:
        acts += [("s-roll", t["accent"], "Deploying · market still open", [(S + .1, S + SHIP) for S, *_ in shipped]),
                 ("s-live", t["green"], "Deployed · 0 orders dropped", [(S + SHIP, E - .15) for S, E, *_ in shipped])]
    calm = "Market open · all systems go"
    if acts:
        busy = merged([(S + REJECT, E) for S, E, *_ in refused] + [(S, E) for S, E, *_ in shipped])
        css.append(windows("s-ok", busy, .12, .3, lo=1, hi=0))
        out.append(state(t["green"], calm, on_story("s-ok", "")))
        for name, dot, text, when in acts:
            css.append(windows(name, when, .15, .15))
            out.append(state(dot, text, on_story(name)))
    else:
        out.append(state(t["green"], calm, ""))
    states = run_states(t)
    for n, (a, b, num, word, color) in enumerate(states):
        css.append(windows(f"st{n}", [(a, b)], .12, .12 if word == "working…" else .4))
        out.append(f'<text x="{x + 20}" y="{y + 52}" {on_story(f"st{n}", "mono hid", n == len(states) - 1)} font-size="11.5" fill="{t["muted"]}">'
                   f'order #{num} · <tspan fill="{color}">{word}</tspan></text>')
    out.append(mono(x + w - 18, y + 52, "p99 1.2 ms", t, 11, anchor="end"))
    # a latency trace along the bottom of the panel, which turns amber while the bad order is being handled
    by, box_ = y + h - 20, f'x="{x + 14}" y="{y + h - 36}" width="{w - 28}" height="32"'
    out.append(f'<mask id="beat" maskUnits="userSpaceOnUse" {box_}><path class="scroll" d="{heartbeat(x + 14, x + w - 14, by, 12)}" fill="none" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></mask>')
    out.append(f'<rect {box_} fill="url(#trace)" mask="url(#beat)"/>')
    if refused:
        out.append(f'<rect {box_} fill="{t["amber"]}" mask="url(#beat)" {on_story("beat-alarm")}/>')
    return out, css


def toolbox(t, theme, x, y, size=34, step=42):
    """The tools, as two rows of logos."""
    out, k = [cmd(x, y, "ls ~/toolbox", t, 1.3)], 0
    for r, names in enumerate(TOOLBOX):
        for c, name in enumerate(names):
            out.append(f'<g class="float" style="animation-delay:{-k*.37:.2f}s">'
                       + logo(name, theme, x + c * step, y + 12 + r * step, size, "pop", f"animation-delay:{1.6 + k*.05:.2f}s") + '</g>')
            k += 1
    return out, []


def career(t, x, y, size=11):
    """Where the tools have been used, as a two-line git log."""
    out = [cmd(x, y, "git log --oneline", t, 1.7)]
    for n, (sha, role) in enumerate(CAREER):
        head = f' <tspan fill="{t["accent"]}">(HEAD)</tspan>' if n == 0 else ""
        out.append(f'<text x="{x}" y="{y + 18 + n * 16}" class="mono rise" style="animation-delay:{2.2 + n*.15:.2f}s" font-size="{size}" fill="{t["fg"]}">'
                   f'<tspan fill="{t["amber"]}">{sha}</tspan> {role}{head}</text>')
    return out, []


def stats(t, x, y, cw=114, ch=38):
    """Life off-call, as four numbers that count up."""
    out, gap = [], 8
    for i, (ic, col, frames, label) in enumerate(STATS):
        cx, cy, c, start = x + (i % 2) * (cw + gap), y + (i // 2) * (ch + gap), t[col], 2.4 + i * .12
        out.append(f'<g class="rise" style="animation-delay:{start:.2f}s">{panel(cx, cy, cw, ch, t, 9)}{icon(ic, cx + 18, cy + ch / 2, c, .78)}'
                   f'{countup(frames, cx + 35, cy + ch / 2 - 2, start + .1, t, 14)}'
                   f'<text x="{cx + 35}" y="{cy + ch / 2 + 11}" class="sans" font-size="9.5" font-weight="600" fill="{c}">{label}</text></g>')
    return out, []


def logtail(t, x, y, w, size=11, label=True):
    """The footer: one log line at a time, each replacing the last as the story moves on."""
    colors = dict(ORDER=t["accent"], MATCH=t["amber"], FILL=t["green"], OK=t["green"], RISK=t["red"], DEPLOY=t["purple"])
    lines, out, css = story_log(), [panel(x, y, w, 30, t, 9)], []
    if label:
        out.append(mono(x + w - 16, y + 19.5, "tail -f vish.log", t, 10.5, anchor="end", style="opacity:.7"))
    hidden, shown = {"opacity": 0, "transform": "translateY(7px)"}, {"opacity": 1, "transform": "translateY(0)"}
    for n, (a, level, msg) in enumerate(lines):
        b = lines[n + 1][0] if n + 1 < len(lines) else LOOP
        # slide up into place, hold, then slide up and out as the next line arrives
        css.append(keyframes(f"log{n}", [(0, hidden), (a, hidden), (a + .25, shown), (b - .2, shown),
                                         (b, {"opacity": 0, "transform": "translateY(-7px)"}), (LOOP, hidden)]))
        out.append(f'<g {on_story(f"log{n}", final=n == len(lines) - 1)}><text x="{x + 16}" y="{y + 19.5}" class="mono" font-size="{size}" fill="{t["muted"]}">'
                   f'<tspan fill="{colors[level]}">[{level}]</tspan> {msg}</text></g>')
    return out, css


def aurora(t, w, h):
    """Soft color fields drifting slowly behind everything (gradients, not blurs, so they stay cheap to repaint)."""
    blobs = [(w * .19, 90, 260, t["accent"], 0), (w * .84, 150, 240, t["green"], 1), (w * .78, h - 120, 260, t["purple"], 2)]
    op = float(t["aurora"])
    out = []
    for x, y, r, c, k in blobs:
        out.append(f'<radialGradient id="glow{k}"><stop offset="0" stop-color="{c}" stop-opacity="{op}"/>'
                   f'<stop offset=".45" stop-color="{c}" stop-opacity="{op * .75:.3f}"/>'
                   f'<stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
                   f'<circle class="drift a{k}" style="animation-delay:-{k*5}s" cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="url(#glow{k})"/>')
    return "".join(out)


def border_light(t, w, h):
    """A light that travels round the card's border: a short bright head with a faint tail."""
    edge = f'x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="none" stroke="{t["accent"]}" stroke-linecap="round" pathLength="100"'
    return (f'<rect class="beam" {edge} stroke-width="1.4" stroke-dasharray="9 91" opacity=".3"/>'
            f'<rect class="beam" {edge} stroke-width="1.6" stroke-dasharray="2.5 97.5" stroke-dashoffset="-6.5" opacity=".95"/>')


# ── the two cards ─────────────────────────────────────────────────────────────
def desktop(t, theme):
    """900px wide: the world in the middle, with a block of content in each corner."""
    w, h = 900, 640
    scene, css, beacon = world(t, 428, 238)
    hx, hy, hw, hh = 594, 26, 266, 96
    parts = [f'<g class="rise" style="animation-delay:.35s">{scene}</g>',
             # a dashed line from the beacon on the racks up to the readout it feeds
             f'<g class="rise d3"><path class="flow" d="M{beacon[0]:.1f} {beacon[1] - 10:.1f} V{hy + hh - 22} H{hx - 6}" fill="none" stroke="{t["muted"]}" stroke-width=".9" stroke-dasharray="2 4" opacity=".7"/></g>']
    for body, extra in (intro(t, theme), hud(t, hx, hy, hw, hh), toolbox(t, theme, 48, 418), career(t, 48, 536),
                        stats(t, w - 40 - 236, 500), logtail(t, 40, h - 46, w - 80)):
        parts += body
        css += extra
    return w, h, (hx, hx + hw), parts, css


def mobile(t, theme):
    """400px wide for phones: the same pieces in one column, with the type kept large."""
    w, m = 400, 24
    hy, hh = 222, 84
    oy = hy + hh + 56
    scene, css, beacon = world(t, m + 7 * 18.4 + 2, oy, 18.4)
    parts = [f'<g class="rise" style="animation-delay:.35s">{scene}</g>',
             f'<g class="rise d3"><path class="flow" d="M{beacon[0]:.1f} {beacon[1] - 8:.1f} V{hy + hh + 5}" fill="none" stroke="{t["muted"]}" stroke-width=".9" stroke-dasharray="2 4" opacity=".7"/></g>']
    ty = oy + 220
    for body, extra in (intro(t, theme, m, 36, 2), hud(t, m, hy, w - 2 * m, hh), toolbox(t, theme, m + 19, ty, 44, 54),
                        stats(t, m, ty + 138, (w - 2 * m - 8) / 2, 42), career(t, m, ty + 256, 11.5),
                        logtail(t, m, ty + 310, w - 2 * m, 10.5, label=False)):
        parts += body
        css += extra
    return w, ty + 310 + 30 + 20, (m, w - m), parts, css


def card(theme, layout):
    t = THEMES[theme]
    w, h, (tx0, tx1), parts, css = layout(t, theme)
    tools = ", ".join(TOOL_NAMES.get(n, n.title()) for row in TOOLBOX for n in row)
    story = " In the loop, one oversized order is refused by the risk check, and the engine is redeployed with the market open."
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{NAME}, {ROLE}. An isometric model of a trading platform: server racks showing an order book, a globe, a candlestick chart, a ticker tape, and a conveyor carrying each order through auth, risk and routing to an exchange and on to settlement, beside a matching engine of nine pods.{story} Status: market open, all systems go. Toolbox: {tools}. Career: Staff Software Engineer at Alpaca, previously Infrastructure Engineer at Monoceros. Off-call: 10 countries, 9000+ anime episodes, world #43 dining, fashion and style.">
  <defs>
    <radialGradient id="pool">
      <stop offset="0" stop-color="{t['accent']}" stop-opacity="{t['glow']}"/><stop offset="1" stop-color="{t['accent']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="namegrad" x1="0" x2="1">
      <stop offset=".6" stop-color="{t['fg']}"/><stop offset="1" stop-color="{t['name2']}"/>
    </linearGradient>
    <linearGradient id="edge" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{t['edge'][0]}"/><stop offset="1" stop-color="{t['edge'][1]}"/>
    </linearGradient>
    <linearGradient id="trace" x1="{tx0}" x2="{tx1}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{t['accent']}" stop-opacity="0"/><stop offset=".25" stop-color="{t['accent']}"/>
      <stop offset=".75" stop-color="{t['green']}"/><stop offset="1" stop-color="{t['green']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="cone" x1="0" y1="1" x2="0" y2="0">
      <stop offset="0" stop-color="{t['accent']}" stop-opacity=".34"/><stop offset="1" stop-color="{t['accent']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="lift" x1="0" y1="1" x2="0" y2="0">
      <stop offset="0" stop-color="{t['green']}" stop-opacity=".55"/><stop offset="1" stop-color="{t['green']}" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="sphere" cx=".36" cy=".3" r=".8">
      <stop offset="0" stop-color="{t['sphere'][0]}"/><stop offset="1" stop-color="{t['sphere'][1]}"/>
    </radialGradient>
    <radialGradient id="halo">
      <stop offset=".7" stop-color="{t['accent']}" stop-opacity="0"/><stop offset=".84" stop-color="{t['accent']}" stop-opacity=".3"/><stop offset="1" stop-color="{t['accent']}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="clip"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16"/></clipPath>
    <style>
      .sans {{ font-family: {SANS}; }}
      .mono {{ font-family: {MONO}; }}
      .rise {{ opacity: 0; animation: rise .8s ease-out forwards; }}
      .d1 {{ animation-delay: .75s; }} .d2 {{ animation-delay: .9s; }} .d3 {{ animation-delay: 1.05s; }}
      .ty {{ fill-opacity: 0; animation: ty .01s linear forwards; }}
      .pop {{ opacity: 0; transform-box: fill-box; transform-origin: center; animation: pop .5s cubic-bezier(.3,1.4,.6,1) forwards; }}
      .ping {{ transform-box: fill-box; transform-origin: center; animation: ping 2s ease-out infinite; }}
      .blip {{ transform-box: fill-box; transform-origin: center; animation: blip 3.4s ease-out infinite; }}
      .cursor {{ animation: blink 1.1s steps(1) infinite; }}
      .float {{ animation: float 4.5s ease-in-out infinite; }}
      .flow {{ animation: flow 1.2s linear infinite; }}
      .scroll {{ animation: scroll 1.9s linear infinite; }}
      .bob {{ animation: bob 7s ease-in-out infinite; }}
      .belt {{ animation: belt 1.1s linear infinite; }}
      .led {{ animation: led 2.4s steps(1) infinite; }}
      .steam {{ opacity: 0; animation: steam 2.2s ease-out infinite; }}
      .bid, .ask {{ transform-box: fill-box; transform-origin: right; animation: depth 2.6s ease-in-out infinite; }}
      .ask {{ transform-origin: left; }}
      .drift {{ animation: drift0 22s ease-in-out infinite alternate; }}
      .drift.a1 {{ animation-name: drift1; animation-duration: 26s; }}
      .drift.a2 {{ animation-name: drift2; animation-duration: 30s; }}
      .cycle {{ opacity: 0; animation: cycle 7.5s steps(1) infinite 3s; }}
      .cycle.c1 {{ animation-name: cycle1; }} .cycle.c2 {{ animation-name: cycle2; }}
      .beam {{ animation: beam 16s linear infinite; }}
      .sy {{ animation-duration: {LOOP}s; animation-timing-function: linear; animation-delay: {START}s; animation-iteration-count: infinite; }}
      .hid {{ opacity: 0; }}
      .ringbox {{ transform-box: fill-box; transform-origin: center; }}
      .still {{ display: none; }}
      @keyframes rise {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: none; }} }}
      @keyframes ty {{ to {{ fill-opacity: 1; }} }}
      @keyframes pop {{ from {{ opacity: 0; transform: scale(.6); }} to {{ opacity: 1; transform: none; }} }}
      @keyframes ping {{ 0% {{ transform: scale(1); opacity: .6; }} 100% {{ transform: scale(3.2); opacity: 0; }} }}
      @keyframes blip {{ 0% {{ transform: scale(1); opacity: .55; }} 60%, 100% {{ transform: scale(2.8); opacity: 0; }} }}
      @keyframes blink {{ 50% {{ opacity: 0; }} }}
      @keyframes float {{ 50% {{ transform: translateY(-3px); }} }}
      @keyframes flow {{ to {{ stroke-dashoffset: -12; }} }}
      @keyframes scroll {{ to {{ transform: translateX(-150px); }} }}
      @keyframes bob {{ 50% {{ transform: translateY(-5px); }} }}
      @keyframes belt {{ to {{ stroke-dashoffset: -14; }} }}
      @keyframes led {{ 50% {{ opacity: .25; }} }}
      @keyframes depth {{ 0%, 100% {{ transform: scaleX(.25); }} 30% {{ transform: scaleX(1); }} 55% {{ transform: scaleX(.45); }} 80% {{ transform: scaleX(.8); }} }}
      @keyframes steam {{ 0% {{ opacity: 0; transform: translateY(2px); }} 30% {{ opacity: .8; }} 100% {{ opacity: 0; transform: translateY(-7px); }} }}
      @keyframes drift0 {{ to {{ transform: translate(90px, 40px); }} }}
      @keyframes drift1 {{ to {{ transform: translate(-110px, 50px); }} }}
      @keyframes drift2 {{ to {{ transform: translate(-80px, -60px); }} }}
      @keyframes cycle {{ 0% {{ opacity: 1; }} 20%, 100% {{ opacity: 0; }} }}
      @keyframes cycle1 {{ 0% {{ opacity: 0; }} 20% {{ opacity: 1; }} 33%, 100% {{ opacity: 0; }} }}
      @keyframes cycle2 {{ 0%, 33% {{ opacity: 0; }} 34%, 100% {{ opacity: 1; }} }}
      @keyframes beam {{ to {{ stroke-dashoffset: -100; }} }}
{chr(10).join("      " + c for c in css)}
      @media (prefers-reduced-motion: reduce) {{
        * {{ animation: none !important; }}
        .rise, .pop, .cycle.c2, .rm {{ opacity: 1 !important; }}
        .ty {{ fill-opacity: 1 !important; }}
        .live, .beam, .steam {{ display: none; }}
        .still {{ display: inline; }}
      }}
    </style>
  </defs>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="{t['card']}" stroke="{t['border']}"/>
  <g clip-path="url(#clip)">{aurora(t, w, h)}</g>
  {border_light(t, w, h)}
  {chr(10).join(parts)}
</svg>
"""


for theme in THEMES:
    for prefix, layout in (("", desktop), ("mobile-", mobile)):
        _uid = 0
        with open(os.path.join(OUT, f"profile-{prefix}{theme}.svg"), "w") as f:
            f.write(card(theme, layout))
print("ok")
