"""Builds the animated profile card: assets/profile-{,mobile-}{dark,light}.svg

The card's centrepiece is a silicon wafer seen from above with one of its chips enlarged: a
trading system on a chip. Each order comes in by a pad, passes the auth, risk and route gates,
is matched by a nine-core engine and settles, while that engine gets redeployed without
closing the market.

Regenerate: python3 assets/generate.py
Icons in assets/icons/ come from skillicons.dev (MIT).
"""
import math, os, random, re

OUT = os.path.dirname(os.path.abspath(__file__))
ICONS = os.path.join(OUT, "icons")

THEMES = {
    "dark": dict(card="#0d1117", border="#30363d", fg="#e6edf3", muted="#8b949e", tile="#161b22",
                 edge=("#3d4652", "#21262d"), name2="#9fd6f2", lit="#ffffff",
                 accent="#2C96C7", green="#3fb950", amber="#d29922", red="#f85149", purple="#a371f7", pink="#db61a2",
                 # the wafer: its disc from centre to edge, its rim, and the small chips printed on it (fill, outline)
                 wafer=("#243349", "#111a25"), rim="#566b88", bevel="#2b3b50", cell=("#1b2738", "#31435a"), sheen=.5,
                 # the enlarged chip: its surface (two shades and an outline), then what is drawn on it
                 die=("#172231", "#0a1017", "#5a7089"), seal="#26364c", track="#152030", trace="#34475e",
                 block=("#152030", "#374b63"), core="#213044", cast=("#010409", 1.6),
                 aurora=".13", tape=("#05080d", "#e6edf3", "#8b949e"), gold=("#e3b341", "#9e6a03", "#f2cc60")),
    "light": dict(card="#ffffff", border="#d0d7de", fg="#1f2328", muted="#656d76", tile="#f6f8fa",
                  edge=("#eaeef2", "#d0d7de"), name2="#1F7FAF", lit="#ffffff",
                  accent="#1F7FAF", green="#1a7f37", amber="#9a6700", red="#cf222e", purple="#8250df", pink="#bf3989",
                  wafer=("#f6f8fa", "#dde4eb"), rim="#94a4b5", bevel="#cdd6df", cell=("#eff3f6", "#c6d0db"), sheen=.38,
                  die=("#ffffff", "#edf1f5", "#7f93a8"), seal="#d3dbe4", track="#eef2f6", trace="#b1becb",
                  block=("#f7f9fb", "#b3c0cd"), core="#e8edf3", cast=("#5d6d7e", .55),
                  aurora=".07", tape=("#1b2430", "#f0f6fc", "#9aa7b4"), gold=("#eac54f", "#bf8700", "#d4a72c")),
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

# The story the whole card follows, on a loop. Orders flow through the system; one is a fat-finger
# order that the risk check refuses, and during another the matching engine is redeployed while
# the market stays open. Each run: (order number, kind, seconds, the order, how it filled).
RUNS = [
    ("4815", "fill", 10, "buy 10 VISH @ market", "10 VISH @ 42.07 · 1.2 ms"),
    ("4816", "reject", 8, "buy 1,000,000 VISH @ market", ""),
    ("4817", "deploy", 12, "sell 5 COFFEE @ limit 12.00", "5 COFFEE @ 12.00 · 1.3 ms"),
    ("4818", "fill", 10, "buy 3 ANIME @ market", "3 ANIME @ 9000.00 · 1.1 ms"),
]
STAGES = ["order", "auth", "risk", "route", "match", "settle"]  # printed under each stop on the chip
ARRIVE = [0, .9, 1.8, 2.7, 3.6]    # seconds into a run that the order is placed, then reaches auth, risk, route, the engine
REJECT, GONE = 2.0, 3.5            # a bad order is refused at the risk gate, and has been sent back by now
FILL, LEAVE, LAND = 5.2, 5.6, 6.4  # a good order is matched, leaves the engine, and settles
SHIP = 7.2                         # in a deploy run, the new engine is fully rolled out by now
START = 2.2                        # the first run waits for the card to finish loading in
LOOP = sum(run[2] for run in RUNS)

TICKER = [  # (symbol, last, change) on the tape along the chip's bottom edge; a leading + or - sets the color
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
            out += [(S, "ORDER", f"#{num} {order}"), (S + ARRIVE[4], "MATCH", f"#{num} working in the engine"),
                    (S + FILL, "FILL", f"#{num} {fill}"), (S + LAND, "OK", done)]
    return out


# ── drawing ───────────────────────────────────────────────────────────────────
def rect(x, y, w, h, fill, rx=0, extra=""):
    rx = f' rx="{rx:g}"' if rx else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}"{rx} fill="{fill}"{extra}/>'


def label(x, y, text, t, size=7, anchor="start"):
    """Small capitals printed on the chip, like the markings on a real one."""
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" class="sans" font-size="{size:.1f}" font-weight="700" '
            f'letter-spacing=".7" fill="{t["muted"]}">{text}</text>')


def candles(t, w, h, n=11):
    """A candlestick chart w by h whose last candle is still trading."""
    rnd, price, rows = random.Random(4), .3, []
    for _ in range(n):
        o = price
        c = min(.9, max(.1, o + rnd.uniform(-.12, .17)))
        rows.append((o, c, min(.97, max(o, c) + rnd.uniform(.02, .08)), max(.03, min(o, c) - rnd.uniform(.02, .08))))
        price = c

    def Y(p):
        return h - 3 - p * (h - 6)
    pitch = w / n
    bw = pitch * .56
    out = [f'<line x1="0" x2="{w:.1f}" y1="{h * f:.1f}" y2="{h * f:.1f}" stroke="{t["accent"]}" stroke-opacity=".2" stroke-width=".6"/>' for f in (.25, .5, .75)]
    for k, (o, c, hi, lo) in enumerate(rows):
        x, col = k * pitch + pitch / 2, t["green"] if c >= o else t["red"]
        out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{Y(hi):.1f}" y2="{Y(lo):.1f}" stroke="{col}" stroke-width=".9"/>')
        if k < n - 1:
            out.append(f'<rect x="{x - bw / 2:.1f}" y="{Y(max(o, c)):.1f}" width="{bw:.1f}" height="{max(1.2, abs(Y(o) - Y(c))):.1f}" fill="{col}"/>')
    # the live candle: its close wanders around its open, changing color as it crosses
    o, x = rows[-1][0], (n - 1) * pitch + pitch / 2
    moves = [.1, .15, .06, 0, -.07, -.03, 0, .09, .1]
    tops = ";".join(f"{Y(o + max(m, 0)):.1f}" for m in moves)
    sizes = ";".join(f"{max(1.2, abs(m) * (h - 6)):.1f}" for m in moves)
    fills = ";".join(t["green"] if (a + b) >= 0 else t["red"] for a, b in zip(moves, moves[1:] + moves[:1]))
    last = ";".join(f"{Y(o + m):.1f}" for m in moves)
    clock = 'dur="8s" repeatCount="indefinite"'
    out.append(f'<g class="live"><rect x="{x - bw / 2:.1f}" width="{bw:.1f}" y="{Y(o + moves[0]):.1f}" height="{moves[0] * (h - 6):.1f}" fill="{t["green"]}">'
               f'<animate attributeName="y" values="{tops}" {clock}/><animate attributeName="height" values="{sizes}" {clock}/>'
               f'<animate attributeName="fill" values="{fills}" calcMode="discrete" {clock}/></rect>'
               f'<line x1="0" x2="{w:.1f}" stroke="{t["fg"]}" stroke-width=".7" stroke-dasharray="2 2" opacity=".75">'
               f'<animate attributeName="y1" values="{last}" {clock}/><animate attributeName="y2" values="{last}" {clock}/></line></g>')
    out.append(f'<rect class="still" x="{x - bw / 2:.1f}" width="{bw:.1f}" y="{Y(o + moves[0]):.1f}" height="{moves[0] * (h - 6):.1f}" fill="{t["green"]}"/>')
    return "".join(out)


# ── the wafer and the chip ────────────────────────────────────────────────────
DIE_W, DIE_H = 324, 264  # the chip, in its own units; the wafer's radius decides how large a unit is drawn
MID = DIE_H // 2         # each order crosses the chip along this line, from a pad on its left edge to one on its right
STOPS = [11, 46, 88, 130, 205, 274, DIE_W - 11]  # x of: the pad an order enters by, auth, risk, route, the engine, settlement, the pad it leaves by
AND = "M-6 -6H0A6 6 0 0 1 0 6H-6ZM-10 -3H-6M-10 3H-6M6 0H10"  # the symbol for a logic gate that passes a signal only if every check holds
MUX = "M-5 -4L5 -7V7L-5 4ZM-10 0H-5M5 -4H10M5 4H10"           # and for one that steers a signal onto one of several lines


def chip(t, cx, cy, r):
    """A silicon wafer seen from above, with one of its chips enlarged in the middle: a trading system on a chip.
    Returns (svg, css, where the status pad on the chip's top edge is)."""
    z = r / 218
    big = z > .9  # the phone card drops the smallest print
    W, H = DIE_W * z, DIE_H * z
    left, top = cx - W / 2, cy - H / 2
    filled, refused, shipped = runs("fill", "deploy"), runs("reject"), runs("deploy")
    green, amber, red, accent, gold = t["green"], t["amber"], t["red"], t["accent"], t["gold"]
    css, out = [], []

    def fs(size):
        """Print keeps its size on the phone card, where the chip itself is drawn smaller."""
        return size if big else size / z * .95

    # the wafer: a disc with a notch in its edge, printed with rows of small chips
    notch, gap = 5 * z, 3.5 * z
    dip = math.sqrt(r * r - notch * notch)
    disc = (f"M{cx - notch:.1f} {cy + dip:.1f}A{r:.1f} {r:.1f} 0 1 1 {cx + notch:.1f} {cy + dip:.1f}"
            f"A{notch:.1f} {notch:.1f} 0 0 0 {cx - notch:.1f} {cy + dip:.1f}Z")
    out.append(f'<clipPath id="disc"><path d="{disc}"/></clipPath><path d="{disc}" fill="url(#wafer)"/>')
    px, py = (W + gap) / 16, (H + gap) / 13  # the enlarged chip covers a block of 16 by 13 small ones
    sw, sh = px - gap, py - gap
    cells = []
    for j in range(-6, 19):
        for i in range(-6, 22):
            x, y = left + i * px, top + j * py
            covered = 0 <= i < 16 and 0 <= j < 13
            if not covered and all(math.hypot(a - cx, b - cy) < r - 5.5 * z for a in (x, x + sw) for b in (y, y + sh)):
                cells.append((x, y))
    small = "".join(f'<rect x="{x:.1f}" y="{y:.1f}" width="{sw:.1f}" height="{sh:.1f}" rx="{1.6 * z:.1f}"/>' for x, y in cells)
    cores = "".join(f"M{x + sw * .25:.1f} {y + sh * .25:.1f}h{sw * .5:.1f}v{sh * .5:.1f}h{-sw * .5:.1f}z" for x, y in cells)
    out.append(f'<g fill="{t["cell"][0]}" stroke="{t["cell"][1]}" stroke-width=".8">{small}<path d="{cores}" fill="none" stroke-width=".7"/></g>')
    rnd = random.Random(5)
    for x, y in cells:  # a few of them light up now and then, as if under test
        if rnd.random() < .2:
            c = rnd.choice([green, green, accent, amber, t["purple"]])
            pace = f"animation-delay:{-rnd.uniform(0, 6):.1f}s;animation-duration:{rnd.uniform(3, 7):.1f}s"
            out.append(f'<rect class="probe" style="{pace}" x="{x + sw * .25:.1f}" y="{y + sh * .25:.1f}" width="{sw * .5:.1f}" height="{sh * .5:.1f}" fill="{c}" opacity=".5"/>')

    # light catching the wafer: a bow-tie of rainbow wedges through its centre that sways slowly
    hues, n, half = [t["purple"], accent, green, amber, t["pink"]], 16, 19
    wedges = []
    for k in range(n):
        f = (k + .5) / n
        a0, a1 = (math.radians(-half + 2 * half * (k + e) / n) for e in (0, 1.04))  # a hair of overlap hides the seams
        at = f * (len(hues) - 1)
        c = mix(hues[int(at)], hues[min(int(at) + 1, len(hues) - 1)], at - int(at))
        (ax, ay), (bx, by) = ((1.05 * r * math.cos(a), 1.05 * r * math.sin(a)) for a in (a0, a1))
        wedges.append(f'<polygon points="0,0 {ax:.1f},{ay:.1f} {bx:.1f},{by:.1f} 0,0 {-ax:.1f},{-ay:.1f} {-bx:.1f},{-by:.1f}" '
                      f'fill="{c}" opacity="{t["sheen"] * math.sin(math.pi * f) ** 1.3:.3f}"/>')
    out.append(f'<g clip-path="url(#disc)"><g transform="translate({cx:.1f} {cy:.1f}) rotate(-90)"><g class="sheen">{"".join(wedges)}<g transform="rotate(90)" opacity=".4">{"".join(wedges)}</g></g></g>'
               f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r - 3.5 * z:.1f}" fill="none" stroke="{t["bevel"]}" stroke-width=".8"/></g>')
    out.append(f'<path d="{disc}" fill="none" stroke="{t["rim"]}" stroke-width="1.3"/>')
    out.append(mono(f"{cx:.1f}", f"{cy + r - 11.5 * z:.1f}", "LOT 4818 · 300mm", t, 7, anchor="middle", style="opacity:.75"))

    # the enlarged chip, lifted a little off the wafer
    tone, strength = t["cast"]
    for grow, dark in ((10, .1), (6, .14), (2.5, .2)):
        out.append(rect(left - grow * z, top - grow * z + 5 * z, W + 2 * grow * z, H + 2 * grow * z, tone, (7 + grow) * z, f' opacity="{dark * strength:.2f}"'))

    fill, line = t["block"]
    plate = f' stroke="{line}" stroke-width=".9"'
    wire = f'fill="none" stroke="{t["trace"]}" stroke-linejoin="round" stroke-linecap="round"'
    d = [f'<rect width="{DIE_W}" height="{DIE_H}" rx="7" fill="url(#die)" stroke="{t["die"][2]}" stroke-width="1.2"/>',
         f'<rect x="3.5" y="3.5" width="{DIE_W - 7}" height="{DIE_H - 7}" rx="4.5" fill="none" stroke="{t["seal"]}" stroke-width=".8"/>',
         f'<path d="{" ".join(f"M23 {y}H{DIE_W - 23}" for y in range(25, DIE_H - 22, 4))}" stroke="{t["track"]}" stroke-width=".7"/>',
         f'<rect x="18.5" y="18.5" width="{DIE_W - 37}" height="{DIE_H - 37}" rx="3" fill="none" stroke="{t["trace"]}" stroke-width=".9"/>']
    tags = []  # the words that appear over the chip as the story plays, drawn last

    def say(x, y, text, color, name, size=9):
        return mono(x, y, text, t, fs(size), color, "middle", "sy mono hid", f"animation-name:{name};font-weight:700")

    # the pads around its edge, each wired to the ring that carries power round the chip, and a mark in every corner
    across, down = [22 + k * 17.5 for k in range(17)], [24 + k * 18 for k in range(13)]
    pads = [(x, 11) for x in across] + [(x, DIE_H - 11) for x in across] + [(11, y) for y in down] + [(DIE_W - 11, y) for y in down]

    def squares(s):
        return "".join(f"M{x - s / 2:g} {y - s / 2:g}h{s}v{s}h-{s}z" for x, y in pads)
    stubs = ("".join(f"M{x:g} 15V18.5M{x:g} {DIE_H - 15}V{DIE_H - 18.5}" for x in across)
             + "".join(f"M15 {y}H18.5M{DIE_W - 15} {y}H{DIE_W - 18.5}" for y in down))
    marks = "".join(f"M{x - 3.5} {y}h7M{x} {y - 3.5}v7" for x in (11, DIE_W - 11) for y in (11, DIE_H - 11))
    d.append(f'<path d="{stubs}" {wire} stroke-width="1"/><path d="{marks}" fill="none" stroke="{t["muted"]}" stroke-width=".9" stroke-linecap="round"/>'
             f'<path d="{squares(7)}" fill="{gold[1]}" stroke="{gold[1]}" stroke-width="1.2" stroke-linejoin="round"/><path d="{squares(4.4)}" fill="{gold[0]}"/>')
    rnd = random.Random(9)
    for x, y in rnd.sample(pads, 9):  # a few of them glint
        d.append(rect(x - 2.2, y - 2.2, 4.4, 4.4, gold[2], 0, f' class="led" style="animation-delay:{-rnd.uniform(0, 4):.1f}s;animation-duration:{rnd.uniform(2, 5):.1f}s"'))
    for x, c in ((STOPS[0], accent), (STOPS[6], green)):  # the two pads that orders come in and go out by
        d.append(rect(x - 4.1, MID - 4.1, 8.2, 8.2, mix(c, t["card"], .35), 1.2) + rect(x - 2.2, MID - 2.2, 4.4, 4.4, mix(c, t["lit"], .25)))
    css.append(windows("paid", [(S + LAND + .45, S + LAND + 1.6) for S, *_ in filled], .15, .7))
    d.append(rect(STOPS[6] - 4.1, MID - 4.1, 8.2, 8.2, mix(green, t["lit"], .6), 1.2, " " + on_story("paid")))

    # wiring: the path an order takes from pad to pad, the bus that market data rides to the engine, and the links to the book and the ledger
    bus, book, chain = f"M78 74V81H175V{MID - 41}", "".join(f"M{x} 74V{MID - 45}" for x in (214, 219, 224, 229)), f"M297 {MID}V212.5H293"
    d.append(f'<path d="M15 {MID}H{DIE_W - 15}" {wire} stroke-width="3"/>'
             f'<path class="signal" d="M15 {MID}H{DIE_W - 15}" fill="none" stroke="{accent}" stroke-width="1.6" stroke-dasharray="3 11" stroke-linecap="round" opacity=".65"/>'
             f'<path d="{bus}" {wire} stroke-width="2.6"/><path d="{book}{chain}" {wire} stroke-width="1.2"/>'
             f'<path class="signal" d="{bus}" fill="none" stroke="{green}" stroke-width="1.2" stroke-dasharray="2 12" stroke-linecap="round" opacity=".5"/>'
             f'<circle cx="297" cy="{MID}" r="2" fill="{t["trace"]}"/>')
    for k, bit in enumerate("1011001"):  # the data itself: bits riding the bus into the engine
        d.append(f'<text class="live mono" x="-2" y="2.4" font-size="6.5" font-weight="700" fill="{green}">{bit}'
                 f'<animateMotion dur="7s" begin="{-k}s" repeatCount="indefinite" path="{bus}"/></text>')

    # market data: a price chart
    d.append(rect(22, 22, 112, 52, fill, 3, plate) + label(27, 31.5, "MKT DATA", t, fs(7)) + f'<g transform="translate(26 35)">{candles(t, 104, 36)}</g>')
    if big:
        d.append(mono(129, 31.5, f'VISH <tspan fill="{green}">42.07</tspan>', t, 7, anchor="end"))

    # the order book as a binary tree: matching an order walks it from the root down to a leaf
    d.append(rect(142, 22, 160, 52, fill, 3, plate) + label(147, 31.5, "ORDER BOOK", t, fs(7)))
    if big:
        d.append(mono(297, 31.5, "O(log n)", t, 7, anchor="end"))
    spots = [(142 + 160 * (2 * k + 1) / 2 ** (lv + 1), 35 + lv * 11) for lv in range(4) for k in range(2 ** lv)]
    limbs = " ".join(f"M{spots[(n - 1) // 2][0]:g} {spots[(n - 1) // 2][1]}L{spots[n][0]:g} {spots[n][1]}" for n in range(1, len(spots)))
    d.append(f'<path d="{limbs}" fill="none" stroke="{accent}" stroke-width="1" opacity=".6"/>')
    walks = {}
    for c, (S, *_) in enumerate(filled):
        n, path = (10, 8, 13, 11)[c % 4], []
        while n:
            path.append(n)
            n = (n - 1) // 2
        for depth, n in enumerate([0] + path[::-1]):
            walks.setdefault(n, []).append((S + ARRIVE[4] + .25 + depth * .35, S + FILL + 1.0))
    for n, (x, y) in enumerate(spots):
        at = f'cx="{x:g}" cy="{y}" r="{3.2 if n < 7 else 2.6}"'
        side = accent if n < 7 else green if n < 11 else red  # the leaves on the left are bids, those on the right asks
        d.append(f'<circle {at} fill="{fill}" stroke="{side}" stroke-width="1"/>')
        if n in walks:
            css.append(windows(f"node{n}", walks[n], .15, .5))
            d.append(f'<circle {at} fill="{green}" stroke="{green}" stroke-width="1" {on_story(f"node{n}")}/>')

    # three checks on the way in (auth, risk, route): logic gates that light up as each order is tested. Risk can also say no
    for g, (name, x) in enumerate(zip(STAGES[1:4], STOPS[1:4])):
        reach = [S + ARRIVE[g + 1] for S, _, _, kind in runs() if kind != "reject" or g < 2]
        passed = [S + ARRIVE[g + 1] for S, _, _, kind in runs() if kind != "reject" or g < 1]
        css += [windows(f"scan{g}", [(a - .5, a + .14) for a in reach], .15, .1),
                windows(f"ok{g}", [(a + .1, a + 1.7) for a in passed], .12, .5),
                windows(f"sweep{g}", [(a - .3, a + .45) for a in passed], .2, .3, hi=.3),
                windows(f"say-ok{g}", [(a + .15, a + 1.1) for a in passed], .12, .3)]
        body = f'x="{x - 15}" y="{MID - 13}" width="30" height="26" rx="3"'
        sign = f'<path transform="translate({x} {MID})" d="{MUX if g == 2 else AND}" fill="none" stroke-width="1.3" stroke-linejoin="round" stroke-linecap="round"'
        gate = f'<rect {body} fill="{fill}"{plate}/><rect {body} fill="{green}" {on_story(f"sweep{g}")}/>'
        lamps = [(t["muted"], ""), (amber, on_story(f"scan{g}")), (green, on_story(f"ok{g}"))]
        tags.append(say(x, MID - 19, "true", green, f"say-ok{g}"))  # each gate is a check that returns true...
        if g == 1 and refused:
            no = [S + REJECT for S, *_ in refused]
            css += [windows("deny", [(a, a + GONE - REJECT + 1.4) for a in no], .1, .6), windows("deny-sweep", [(a - .1, a + 1.0) for a in no], .1, .5, hi=.4),
                    pulses("alarm", no, 2.4), windows("say-no", [(a, a + GONE - REJECT + .9) for a in no], .12, .4)]
            gate += f'<rect {body} fill="{red}" {on_story("deny-sweep")}/>'
            lamps.append((red, on_story("deny")))
            d.append(f'<circle cx="{x}" cy="{MID}" r="16" fill="none" stroke="{red}" stroke-width="1.5" class="sy ringbox hid" style="animation-name:alarm"/>')
            tags.append(say(x, MID - 19, "false", red, "say-no"))  # ...or, for the fat-finger order, false
        d.append(gate + "".join(f'{sign} stroke="{c}" {attrs}/>' for c, attrs in lamps) + label(x, MID + 24, name.upper(), t, fs(8.5), anchor="middle"))

    # the matching engine: nine cores. They flash as each order is matched, and are replaced one by one in a deploy
    ex, ey = STOPS[4] - 41, MID - 41
    busy = [(S + ARRIVE[4], S + FILL + 1.5) for S, *_ in filled]
    css += [windows("work", [(S + ARRIVE[4], S + FILL + .1) for S, *_ in filled], .2, .15),
            windows("done", [(S + FILL - .05, S + FILL + 1.5) for S, *_ in filled], .12, .6),
            windows("say-work", [(S + ARRIVE[4] + .1, S + FILL) for S, *_ in filled], .15, .1),
            windows("say-done", [(S + FILL + .05, S + FILL + 1.4) for S, *_ in filled], .12, .3),
            windows("say-idle", merged(busy), .1, .3, lo=1, hi=0)]
    frame = f'x="{ex - 4}" y="{ey - 4}" width="90" height="90" rx="6"'
    d.append(f'<rect {frame} fill="{fill}" fill-opacity=".6" stroke="{line}" stroke-width=".9" stroke-dasharray="3 3"/>')
    d += [f'<rect {frame} fill="{c}" fill-opacity=".12" stroke="{c}" stroke-width="1.5" {on_story(name)}/>' for name, c in (("work", amber), ("done", green))]
    for n in range(9):
        x, y = ex + n % 3 * 30, ey + n // 3 * 30
        lid = f'x="{x + 5}" y="{y + 5}" width="12" height="12" rx="1.5"'
        core = rect(x, y, 22, 22, t["core"], 3, plate) + f'<rect {lid} fill="{accent}"/>'
        swap = [(S + .6 + .65 * n, S + .6 + .65 * n + .62) for S, *_ in shipped]
        flash = [(S + ARRIVE[4] + .3 + .1 * n, S + ARRIVE[4] + 1.1 + .1 * n) for S, *_ in runs("fill")] + [(a + .55, a + 1.5) for a, _ in swap]
        css.append(windows(f"flash{n}", sorted(flash), .12, .6))
        if swap:
            css.append(windows(f"swap{n}", swap, .1, .1))
            core += f'<rect {lid} fill="{amber}" {on_story(f"swap{n}")}/>'
        core += f'<rect {lid} fill="{mix(green, t["lit"], .45)}" {on_story(f"flash{n}")}/>'
        core += f'<circle class="led" style="animation-duration:3s;animation-delay:{-n * .4:.1f}s" cx="{x + 3.2}" cy="{y + 3.2}" r="1" fill="{green}"/>'
        d.append(core)
    d.append(f'<g {on_story("say-idle", "")}>{label(STOPS[4], MID + 56, STAGES[4].upper(), t, fs(8.5), anchor="middle")}</g>')
    tags += [say(STOPS[4], MID + 56, "matching…", amber, "say-work"), say(STOPS[4], MID + 56, "filled", green, "say-done")]

    # settlement: a vault that gains a coin each time an order settles, and is emptied when the loop restarts
    sx = STOPS[5]
    d.append(rect(sx - 13, MID - 13, 26, 26, fill, 3, plate) + label(sx, MID + 24, STAGES[5].upper(), t, fs(8.5), anchor="middle"))
    for c, (S, *_) in enumerate(filled):
        drop, there = {"opacity": 0, "transform": "translateY(-6px)"}, {"opacity": 1, "transform": "translateY(0)"}
        css.append(keyframes(f"coin{c}", [(0, drop), (S + LAND + .25, drop), (S + LAND + .55, there), (LOOP - .7, there), (LOOP - .3, {"opacity": 0, "transform": "translateY(0)"}), (LOOP, drop)]))
    for n, (x, y) in enumerate((sx + dx, MID + dy) for dy in (7, 0, -7) for dx in (-7, 0, 7)):
        slot = f'<circle cx="{x}" cy="{y}" r="2.5" fill="none" stroke="{line}" stroke-width=".8"/>'
        coin = f'<circle cx="{x}" cy="{y}" r="2.7" fill="{gold[0]}" stroke="{gold[2]}" stroke-width=".7"/>'
        d.append(coin if n < 3 else slot + f'<g {on_story(f"coin{n - 3}", final=True)}>{coin}</g>' if n - 3 < len(filled) else slot)
    css.append(pulses("landed", [S + LAND for S, *_ in filled], 2.4))
    d.append(f'<circle cx="{sx}" cy="{MID}" r="13" fill="none" stroke="{green}" stroke-width="1.5" class="sy ringbox hid" style="animation-name:landed"/>')

    if big:  # the chip's own marking, its revision in hex
        d.append(mono(27, 187, f"VISH-1 · rev 0x{int(RUNS[-1][0]):04X}", t, 6.5, style="opacity:.7"))

    # sleep: a process that keeps crashing and restarting
    states = (("ContainerCreating", amber), ("Running", green), ("CrashLoopBackOff", red))
    d.append(rect(22, 196, 90, 22, fill, 3, plate) + f'<circle cx="31" cy="207" r="3" fill="{line}"/>'
             + "".join(f'<circle class="cycle c{k}" cx="31" cy="207" r="3" fill="{c}"/>' for k, (_, c) in enumerate(states)))
    if big:
        d.append(mono(39, 205, "sleep-6b7d1", t, 7.5, t["fg"]) + "".join(mono(39, 214, word, t, 7, c, cls=f"mono cycle c{k}") for k, (word, c) in enumerate(states)))
    else:
        d.append(mono(39, 210, "sleep-6b7d1", t, fs(7.5), t["fg"]))

    # coffee: reserves at 12%
    d.append(label(124, 203.5, "COFFEE", t, fs(7)) + (mono(176, 203.5, "12%", t, 7, amber, "end") if big else "") + rect(124, 208, 52, 6, t["trace"], 3)
             + rect(124, 208, 7, 6, amber, 3, ' class="led" style="animation-duration:1.4s"'))

    # the ledger: a chain of blocks, one more appended each time an order settles
    d.append(label(186, 203.5, "LEDGER", t, fs(7)))
    for n in range(3 + len(filled)):
        x = 186 + n * 19
        link = f'<path d="M{x - 8} 212.5h8" stroke="{accent}" stroke-width="1.2"/>' if n else ""
        cube = link + rect(x, 207, 11, 11, fill, 2, f' stroke="{accent}" stroke-width=".9"') + rect(x + 3, 210, 5, 5, accent, 1)
        if n >= 3:
            d.append(rect(x, 207, 11, 11, "none", 2, f' stroke="{line}" stroke-width=".8" stroke-dasharray="2 2"'))
        d.append(f'<g {on_story(f"coin{n - 3}", final=True)}>{cube}</g>' if n >= 3 else cube)

    # a ticker tape along the bottom
    size = fs(8.5)
    bg, ink, dim = t["tape"]
    quotes, x = [], 0
    for sym, price, move in TICKER:
        up = not move.startswith("-")
        quotes.append((x, f'<tspan fill="{ink}" font-weight="700">{sym}</tspan> <tspan fill="{dim}">{price}</tspan> '
                          f'<tspan fill="{"#3fb950" if up else "#f85149"}">{"▲" if up else "▼"}{move[1:]}</tspan>'))
        x += (len(sym) + len(price) + len(move) + 2) * size * .62 + 14
    period = x
    words = "".join(f'<text x="{26 + at + lap * period:.1f}" y="{230.5 + size * .36:.1f}" class="mono" font-size="{size:.1f}">{q}</text>'
                    for lap in range(2 + int(280 // period)) for at, q in quotes)
    d.append(f'<clipPath id="tape"><rect x="24" y="224" width="276" height="13"/></clipPath>' + rect(22, 224, 280, 13, bg, 2.5)
             + f'<g clip-path="url(#tape)"><g class="tape">{words}</g></g>')
    css += [f".tape {{ animation: tape {period / 22:.1f}s linear infinite; }}", f"@keyframes tape {{ to {{ transform: translateX(-{period:.1f}px); }} }}"]

    # the order: one per run, stepping along its path from stop to stop
    def at_stop(x):
        return f"translate({x - STOPS[0]:g}px, 0)"
    ride, ease = [], {"animation-timing-function": "ease-in-out"}
    for S, _, _, kind in runs():
        ride += [(S, {"opacity": 0, "transform": at_stop(STOPS[0])}), (S + .25, {"opacity": 1, "transform": at_stop(STOPS[0]), **ease})]
        if kind == "reject":
            ride += [(S + ARRIVE[k], {"opacity": 1, "transform": at_stop(STOPS[k]), **ease}) for k in (1, 2)]
            ride += [(S + REJECT + .4, {"opacity": 1, "transform": at_stop(STOPS[2]), **ease}), (S + GONE, {"opacity": 0, "transform": at_stop(STOPS[2] - 21)})]
        else:
            ride += [(S + ARRIVE[k], {"opacity": 1, "transform": at_stop(STOPS[k]), **ease}) for k in range(1, 5)]
            ride += [(S + LEAVE, {"opacity": 1, "transform": at_stop(STOPS[4]), **ease}), (S + LAND, {"opacity": 1, "transform": at_stop(STOPS[5]), **ease}),
                     (S + LAND + .3, {"opacity": 1, "transform": at_stop(STOPS[5]), **ease}), (S + LAND + .95, {"opacity": 0, "transform": at_stop(STOPS[6])})]
    css += [keyframes("cargo", ride + [(LOOP, {"opacity": 0, "transform": at_stop(STOPS[0])})]),
            windows("spoiled", [(S + REJECT, S + GONE + .2) for S, *_ in refused], .12, .1)]

    def order(c):
        return (f'<circle cx="{STOPS[0]}" cy="{MID}" r="9.5" fill="{c}" opacity=".25"/>'
                + rect(STOPS[0] - 4.5, MID - 4.5, 9, 9, c, 2, f' stroke="{mix(c, t["lit"], .5)}" stroke-width="1"'))
    d.append(f'<g {on_story("cargo")}>{order(accent)}<g {on_story("spoiled")}>{order(red)}</g></g>')
    d += tags

    # the status pad on the top edge, which the readout above is wired to
    bx, by = across[13], 11
    d.append(ping_dot(f"{bx:g}", by, 3, green) + (f'<g {on_story("deny")}>{ping_dot(f"{bx:g}", by, 3, amber)}</g>' if refused else ""))

    scale = "" if z == 1 else f" scale({z:.3f})"
    out.append(f'<g transform="translate({left:.1f} {top:.1f}){scale}">{"".join(d)}</g>')
    return "\n".join(out), css, (left + bx * z, top + by * z)


# ── what sits around the wafer ────────────────────────────────────────────────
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
    """900px wide: the words down the left, the wafer on the right under its status readout."""
    w, h = 900, 640
    hx, hy, hw, hh = 594, 26, 266, 96
    scene, css, pad = chip(t, 644, 358, 222)
    parts = [f'<g class="rise" style="animation-delay:.35s">{scene}</g>',
             # a dashed line from the status pad on the chip up to the readout it feeds
             f'<g class="rise d3"><path class="flow" d="M{pad[0]:.1f} {pad[1] - 9:.1f}V{hy + hh + 5}" fill="none" stroke="{t["muted"]}" stroke-width=".9" stroke-dasharray="2 4" opacity=".8"/></g>']
    for body, extra in (intro(t, theme), hud(t, hx, hy, hw, hh), toolbox(t, theme, 48, 242), career(t, 48, 386),
                        stats(t, 48, 458, 148, 42), logtail(t, 40, h - 46, w - 80)):
        parts += body
        css += extra
    return w, h, (hx, hx + hw), parts, css


def mobile(t, theme):
    """400px wide for phones: the same pieces in one column, with the type kept large."""
    w, m = 400, 24
    hy, hh, r = 222, 84, 174
    cy = hy + hh + 18 + r
    scene, css, pad = chip(t, w / 2, cy, r)
    parts = [f'<g class="rise" style="animation-delay:.35s">{scene}</g>',
             f'<g class="rise d3"><path class="flow" d="M{pad[0]:.1f} {pad[1] - 8:.1f}V{hy + hh + 5}" fill="none" stroke="{t["muted"]}" stroke-width=".9" stroke-dasharray="2 4" opacity=".8"/></g>']
    ty = cy + r + 40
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
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{NAME}, {ROLE}. A silicon wafer seen from above with one of its chips enlarged: a trading system on a chip, with a candlestick chart, an order book drawn as a binary tree, logic gates for auth, risk and routing, a matching engine of nine cores, a settlement vault, a ledger and a ticker tape.{story} Status: market open, all systems go. Toolbox: {tools}. Career: Staff Software Engineer at Alpaca, previously Infrastructure Engineer at Monoceros. Off-call: 10 countries, 9000+ anime episodes, world #43 dining, fashion and style.">
  <defs>
    <radialGradient id="wafer" cx=".42" cy=".36" r=".75">
      <stop offset="0" stop-color="{t['wafer'][0]}"/><stop offset="1" stop-color="{t['wafer'][1]}"/>
    </radialGradient>
    <linearGradient id="die" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{t['die'][0]}"/><stop offset="1" stop-color="{t['die'][1]}"/>
    </linearGradient>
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
    <clipPath id="clip"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16"/></clipPath>
    <style>
      .sans {{ font-family: {SANS}; }}
      .mono {{ font-family: {MONO}; }}
      .rise {{ opacity: 0; animation: rise .8s ease-out forwards; }}
      .d1 {{ animation-delay: .75s; }} .d2 {{ animation-delay: .9s; }} .d3 {{ animation-delay: 1.05s; }}
      .ty {{ fill-opacity: 0; animation: ty .01s linear forwards; }}
      .pop {{ opacity: 0; transform-box: fill-box; transform-origin: center; animation: pop .5s cubic-bezier(.3,1.4,.6,1) forwards; }}
      .ping {{ transform-box: fill-box; transform-origin: center; animation: ping 2s ease-out infinite; }}
      .cursor {{ animation: blink 1.1s steps(1) infinite; }}
      .float {{ animation: float 4.5s ease-in-out infinite; }}
      .flow {{ animation: flow 1.2s linear infinite; }}
      .scroll {{ animation: scroll 1.9s linear infinite; }}
      .sheen {{ animation: sway 15s ease-in-out infinite alternate; }}
      .probe {{ animation: probe 5s ease-in-out infinite; }}
      .signal {{ animation: signal 1.1s linear infinite; }}
      .led {{ animation: led 2.4s steps(1) infinite; }}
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
      @keyframes blink {{ 50% {{ opacity: 0; }} }}
      @keyframes float {{ 50% {{ transform: translateY(-3px); }} }}
      @keyframes flow {{ to {{ stroke-dashoffset: -12; }} }}
      @keyframes scroll {{ to {{ transform: translateX(-150px); }} }}
      @keyframes sway {{ from {{ transform: rotate(-30deg); }} to {{ transform: rotate(30deg); }} }}
      @keyframes probe {{ 0%, 100% {{ opacity: .08; }} 50% {{ opacity: .85; }} }}
      @keyframes signal {{ to {{ stroke-dashoffset: -14; }} }}
      @keyframes led {{ 50% {{ opacity: .25; }} }}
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
        .live, .beam {{ display: none; }}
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
