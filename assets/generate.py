"""Builds the animated profile card: assets/profile-{,mobile-}{dark,light}.svg

The card is words on the left and one picture on the right: a silicon wafer seen from above.
Orders cross it as streaks of light, along the streets between its chips, to the chip that
matches them. The status line and the log follow along: one order is refused by the risk
check, and one is matched while the engine is being redeployed.

Regenerate: python3 assets/generate.py
Icons in assets/icons/ come from skillicons.dev (MIT).
"""
import math, os, random, re

OUT = os.path.dirname(os.path.abspath(__file__))
ICONS = os.path.join(OUT, "icons")

THEMES = {
    "dark": dict(card="#0d1117", border="#30363d", fg="#e6edf3", muted="#8b949e", rule="#21262d", name2="#9fd6f2",
                 accent="#2C96C7", green="#3fb950", amber="#d29922", red="#f85149",
                 # the wafer: bare silicon, the streets between its chips, the marks etched on each chip (color, strength), its rim
                 silicon="#121a26", street="#070b11", etch=("#ffffff", .06), rim=("#7d92ad", "#232f3f"),
                 # the colors that pool on it and how strongly, the beam of reflected light, the shadow towards its edge
                 # (color, strength), the glow behind it, the bright head of a streak of light, and how strongly the
                 # matching chip glows and other chips glint
                 spectrum=["#10d8b6", "#2a8cf2", "#7465fc", "#c955e0", "#fb5c9c"], tint=.85, shine=.028, shade=("#03060a", .6),
                 halo=.17, spark="#ffffff", lamp=1, glint=.12),
    "light": dict(card="#ffffff", border="#d0d7de", fg="#1f2328", muted="#656d76", rule="#e4e8ec", name2="#1F7FAF",
                  accent="#1F7FAF", green="#1a7f37", amber="#9a6700", red="#cf222e",
                  silicon="#e3e8ee", street="#ffffff", etch=("#1f2328", .055), rim=("#8e9dad", "#c9d2dc"),
                  spectrum=["#35dcc0", "#55a9f6", "#8d83fc", "#d98ae6", "#fc8fb8"], tint=.75, shine=.022, shade=("#5b6b7d", .16),
                  halo=.09, spark="#0b4f75", lamp=.45, glint=.4),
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

STATS = [  # (count-up frames ending on the final value, label)
    (["0", "3", "6", "8", "10"], "countries"),
    (["0", "1,200", "3,800", "6,500", "8,700", "9000+"], "anime episodes"),
    (["#99", "#80", "#61", "#50", "#43"], "ranked dining"),
    (["0", "1", "99", "∞"], "fashion &amp; style"),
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
AUTH, RISK, ENGINE = .9, 1.8, 3.6  # seconds into a run that the order passes its first check, reaches the risk check, and arrives at the chip
REJECT, GONE = 2.0, 3.5            # a bad order is refused at the risk check, and has faded away by now
FILL, LAND = 5.2, 6.4              # a good order is matched, and has settled
SHIP = 7.2                         # in a deploy run, the new engine is fully rolled out by now
START = 2.2                        # the first run waits for the card to finish loading in
LOOP = sum(run[2] for run in RUNS)

QUOTES = [  # (symbol, last, change) shown one at a time in the footer; a leading + or - sets the color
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
    """What the status line says about the current order and when: (start, end, number, word, color)."""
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
            out += [(S, "DEPLOY", "engine v4.8 rolling out, market open"), (S + RISK, "ORDER", f"#{num} {order}"),
                    (S + FILL, "FILL", f"#{num} {fill}"), (S + SHIP, "DEPLOY", "engine v4.8 live · 0 orders dropped")]
        else:
            done = f"#{num} settled · {SIGN_OFF}" if E >= LOOP else f"#{num} settled and booked"
            out += [(S, "ORDER", f"#{num} {order}"), (S + ENGINE, "MATCH", f"#{num} working in the engine"),
                    (S + FILL, "FILL", f"#{num} {fill}"), (S + LAND, "OK", done)]
    return out


# ── the wafer ─────────────────────────────────────────────────────────────────
def wafer(t, cx, cy, R):
    """A silicon wafer seen from above: a disc of chips that light plays across, and the streets
    between them that orders travel as streaks of light. Returns (svg, css)."""
    z, p = R / 228, R / 8  # z scales what is measured in pixels; p is the width of one chip
    edge = R - 9 * z       # chips are only printed this far out
    filled, refused, shipped = runs("fill", "deploy"), runs("reject"), runs("deploy")
    accent, green, amber, red = t["accent"], "#3fb950", "#e3b341", "#f85149"
    css = []

    notch = 5 * z
    dip = math.sqrt(R * R - notch * notch)
    disc = (f"M{cx - notch:.1f} {cy + dip:.1f}A{R:.1f} {R:.1f} 0 1 1 {cx + notch:.1f} {cy + dip:.1f}"
            f"A{notch:.1f} {notch:.1f} 0 0 0 {cx - notch:.1f} {cy + dip:.1f}Z")
    here = f'cx="{cx:.1f}" cy="{cy:.1f}"'

    # light on the silicon: soft pools of color that circle the disc slowly, and over them a pale bow-tie of
    # reflected light through the centre that swings back and forth
    pools = "".join(f'<circle cx="{x * R:.1f}" cy="{y * R:.1f}" r="{r * R:.1f}" fill="url(#pool{k})"/>'
                    for k, (x, y, r) in enumerate(((-.42, -.56, .9), (.4, -.52, .95), (.62, .16, .95), (.12, .64, .92), (-.5, .52, .72))))
    spread = [math.radians(3 + 1.9 * k) for k in range(13)]  # nested wedges, each a little wider, add up to a soft-edged beam
    beam = "".join(f"M0 0L{s * 1.05 * R * math.cos(a):.1f} {s * 1.05 * R * math.sin(a):.1f}L{s * 1.05 * R * math.cos(a):.1f} {-s * 1.05 * R * math.sin(a):.1f}Z"
                   for a in spread for s in (1, -1))
    sheen = (f'<g transform="translate({cx:.1f} {cy:.1f})"><g class="sheen">{pools}</g>'
             f'<g transform="rotate(-58)"><path class="swing" d="{beam}" fill="#fff" fill-opacity="{t["shine"]}"/></g></g>'
             f'<circle {here} r="{R:.1f}" fill="url(#shade)"/><circle {here} r="{R:.1f}" fill="url(#gloss)"/>')

    # the chips: every whole square that fits on the disc, each etched with the same small pattern
    chips = [(i, j) for j in range(-8, 9) for i in range(-8, 9) if math.hypot((abs(i) + .5) * p, (abs(j) + .5) * p) <= edge]

    def corner(i, j):
        return cx + (i - .5) * p, cy + (j - .5) * p

    def box(x, y, w, h):
        return f"M{x:.1f} {y:.1f}h{w:.1f}v{h:.1f}h{-w:.1f}z"
    tiles = "".join(box(*corner(i, j), p, p) for i, j in chips)
    marks = "".join(box(x + .17 * p, y + .17 * p, .3 * p, .3 * p) + box(x + .57 * p, y + .17 * p, .26 * p, .16 * p) + box(x + .17 * p, y + .6 * p, .66 * p, .23 * p)
                    for x, y in (corner(i, j) for i, j in chips))
    ink, strength = t["etch"]
    grid = (f'<path d="{tiles}" fill="{ink}" fill-opacity="{strength * .45:.3f}"/><path d="{marks}" fill="{ink}" fill-opacity="{strength:.3f}"/>'
            f'<path d="{tiles}" fill="none" stroke="{t["street"]}" stroke-width="{1.8 * z:.2f}"/>')
    rnd = random.Random(7)
    glints = ""
    for i, j in rnd.sample(chips, len(chips) // 9):  # a few chips catch the light now and then
        x, y = corner(i, j)
        pace = f"animation-delay:{-rnd.uniform(0, 9):.1f}s;animation-duration:{rnd.uniform(5, 9):.1f}s"
        glints += f'<rect class="glint live" style="{pace}" x="{x + z:.1f}" y="{y + z:.1f}" width="{p - 2 * z:.1f}" height="{p - 2 * z:.1f}" fill="#fff" opacity="0"/>'

    def streak(d, color, attrs):
        """A streak of light running along the path d, from its end to its start: a bright head and a fading tail."""
        tail = mix(color, t["spark"], .3)
        layers = ((26, tail, .35, 2), (12, tail, .85, 2), (4, color, .3, 7), (3, t["spark"], 1, 2.2))
        return (f'<g {attrs} fill="none" stroke-linecap="round">'
                + "".join(f'<path d="{d}" pathLength="100" stroke="{c}" stroke-opacity="{o}" stroke-width="{w * z:.2f}" stroke-dasharray="{n} {400 - n}"/>' for n, c, o, w in layers) + '</g>')

    # stray light running along the streets
    reach = {j: max(abs(i) for i, row in chips if row == j) for j in range(-7, 8)}
    idle = ""
    for k in rnd.sample(range(-7, 7), 8):
        half, at = (max(reach[k], reach[k + 1]) + .5) * p, (k + .5) * p
        a, b = rnd.choice([(-half, half), (half, -half)])
        d = f"M{cx + b:.1f} {cy + at:.1f}H{cx + a:.1f}" if rnd.random() < .5 else f"M{cx + at:.1f} {cy + b:.1f}V{cy + a:.1f}"
        idle += streak(d, accent, f'class="zip live" opacity=".6" style="animation-delay:{-rnd.uniform(0, 12):.1f}s;animation-duration:{rnd.uniform(8, 13):.1f}s"')

    # the chip that matches orders, and the route an order takes to it from the rim: along a street, past two checks
    mx, my = corner(2, -1)
    stops = [(cx - 6.5 * p, cy + 2.5 * p), (cx - 2.5 * p, cy + 2.5 * p), (cx - 2.5 * p, cy - .5 * p), (mx, my + p)]  # the rim, the first check, the risk check, the chip
    legs = [abs(bx - ax) + abs(by - ay) for (ax, ay), (bx, by) in zip(stops, stops[1:])]
    left = [100 * sum(legs[k:]) / sum(legs) for k in range(len(stops))]  # how much of the route is still ahead at each stop
    route = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in stops[::-1])
    path = f'<path d="{route}" fill="none" stroke="{t["spark"]}" stroke-width="{2 * z:.2f}" stroke-linejoin="round" stroke-opacity=".28"/>'

    def head(ahead):
        return {"stroke-dashoffset": f"{400 - ahead:.1f}"}
    ride, ease = [], {"animation-timing-function": "ease-in-out"}
    for S, _, _, kind in runs():
        ride += [(S, {"opacity": 0, **head(100)}), (S + .2, {"opacity": 1, **head(98)}), (S + AUTH, {"opacity": 1, **head(left[1]), **ease}), (S + RISK, {"opacity": 1, **head(left[2]), **ease})]
        if kind == "reject":
            ride += [(S + REJECT + .5, {"opacity": 1, **head(left[2]), **ease}), (S + GONE, {"opacity": 0, **head(left[2] + 16)})]
        else:
            ride += [(S + ENGINE, {"opacity": 1, **head(0)}), (S + ENGINE + .5, {"opacity": 0, **head(-32)})]
    css += [keyframes("order", ride + [(LOOP, {"opacity": 0, **head(100)})]),
            windows("spoiled", [(S + REJECT, S + GONE + .2) for S, *_ in refused], .12, .1)]
    order = f'<g {on_story("order")}>{streak(route, accent, "")}{streak(route, red, on_story("spoiled"))}</g>'

    # the two checks: dots where the route turns, green as an order passes and red when the second one refuses it
    checks = ""
    for k, when in ((1, AUTH), (2, RISK)):
        x, y = stops[k]
        dot = f'cx="{x:.1f}" cy="{y:.1f}" r="{3.6 * z:.1f}"'
        passed = [S + when for S, _, _, kind in runs() if kind != "reject" or k == 1]
        css.append(windows(f"pass{k}", [(a - .1, a + 1.3) for a in passed], .12, .6))
        checks += f'<circle {dot} fill="{t["street"]}" stroke="{mix(accent, t["spark"], .4)}" stroke-width="{1.4 * z:.2f}"/><circle {dot} fill="{green}" stroke="{green}" stroke-width="{1.4 * z:.2f}" {on_story(f"pass{k}")}/>'
        if k == 2 and refused:
            css.append(windows("deny", [(S + REJECT, S + GONE + 1.3) for S, *_ in refused], .1, .6))
            checks += f'<circle {dot} fill="{red}" stroke="{red}" stroke-width="{1.4 * z:.2f}" {on_story("deny")}/>'

    # the chip itself: lit while it works on an order, and brighter still the moment it fills it
    css += [windows("work", [(S + ENGINE, S + FILL + .1) for S, *_ in filled], .2, .15),
            windows("done", [(S + FILL - .05, S + FILL + 1.6) for S, *_ in filled], .12, .7)]
    seat = f'x="{mx + z:.1f}" y="{my + z:.1f}" width="{p - 2 * z:.1f}" height="{p - 2 * z:.1f}" rx="{1.5 * z:.1f}"'
    engine = (f'<rect {seat} fill="{t["spark"]}" fill-opacity=".16" stroke="{t["spark"]}" stroke-opacity=".9" stroke-width="{1.5 * z:.2f}"/><rect class="breathe live" {seat} fill="{t["spark"]}" opacity=".22"/>'
              + "".join(f'<rect {seat} fill="{c}" fill-opacity=".6" stroke="{c}" stroke-width="{1.5 * z:.2f}" {on_story(name)}/>' for name, c in (("work", amber), ("done", green))))
    lamp = f'cx="{mx + p / 2:.1f}" cy="{my + p / 2:.1f}" r="{p * 2.1:.1f}"'
    glow = f'<circle {lamp} fill="url(#lamp-idle)"/>' + "".join(f'<circle {lamp} fill="url(#lamp-{name})" {on_story(name)}/>' for name in ("work", "done"))

    # what an event does to the whole wafer, drawn under the streets so each chip seems to light in turn:
    # a fill sends a ring out from the chip, a refusal a smaller red one from the risk check, and a deploy sweeps across
    def ring(name, x, y, color, times, size, seconds, peak=.5):
        rest = {"opacity": 0, "transform": "scale(.06)"}
        pts = [(0, rest)]
        for s in times:
            pts += [(s, rest), (s + .1, {"opacity": peak, "transform": "scale(.08)", "animation-timing-function": "ease-out"}), (s + seconds, {"opacity": 0, "transform": "scale(1)"})]
        css.append(keyframes(name, pts + [(LOOP, rest)]))
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{size:.1f}" fill="none" stroke="{color}" stroke-width="{size * .09:.1f}" class="sy ringbox hid" style="animation-name:{name}"/>'
    waves = ring("fill", mx + p / 2, my + p / 2, green, [S + FILL for S, *_ in filled], R * 1.5, 2.2)
    if refused:
        waves += ring("alarm", *stops[2], red, [S + REJECT for S, *_ in refused], R * .55, 1.6, .8)
    if shipped:
        wide, far = 90 * z, 2 * R + 90 * z
        css.append(keyframes("wipe", [pt for S, *_ in shipped for pt in ((S + .5, {"opacity": 0, "transform": "translateX(0)"}), (S + .9, {"opacity": 1}), (S + SHIP - .5, {"opacity": 1}),
                                                                           (S + SHIP, {"opacity": 0, "transform": f"translateX({far:.0f}px)"}))]
                             + [(0, {"opacity": 0, "transform": "translateX(0)"}), (LOOP, {"opacity": 0, "transform": f"translateX({far:.0f}px)"})]))
        waves += (f'<g {on_story("wipe")}><rect x="{cx - R - wide:.1f}" y="{cy - R:.1f}" width="{wide:.1f}" height="{2 * R:.1f}" fill="url(#wipe)"/>'
                  f'<rect x="{cx - R - 1.5 * z:.1f}" y="{cy - R:.1f}" width="{1.5 * z:.1f}" height="{2 * R:.1f}" fill="#fff" opacity=".75"/></g>')

    svg = (f'<circle {here} r="{R * 1.45:.0f}" fill="url(#halo)"/><clipPath id="disc"><path d="{disc}"/></clipPath><path d="{disc}" fill="{t["silicon"]}"/>'
           f'<g clip-path="url(#disc)">{sheen}{glow}{waves}{grid}{glints}{idle}{path}{order}{checks}{engine}'
           f'<circle {here} r="{R - 3 * z:.1f}" fill="none" stroke="#fff" stroke-opacity=".1" stroke-width="{z:.2f}"/></g>'
           f'<path d="{disc}" fill="none" stroke="url(#rim)" stroke-width="{1.5 * z:.2f}"/>')
    return svg, css


# ── the words around it ───────────────────────────────────────────────────────
def intro(t, theme, x, name=46):
    """Who this is and where to find them."""
    k = name / 40
    out = [
        mono(x, 44, f'~ $ {typed("whoami", .2)}<tspan class="cursor" fill="{t["accent"]}"> ▍</tspan>', t, 13),
        f'<text x="{x - 2}" y="{round(48 + 40 * k)}" class="sans rise d1" font-size="{name}" font-weight="700" fill="url(#namegrad)" letter-spacing="-1">{NAME}</text>',
        f'<text x="{x}" y="{round(77 + 40 * k)}" class="sans rise d2" font-size="{round(17 * k ** .5)}" fill="{t["accent"]}" font-weight="600">{ROLE}</text>',
        mono(x, round(101 + 40 * k), TAGLINE, t, 12.5 if name > 40 else 12, cls="mono rise d3"),
    ]
    top = round(119 + 40 * k)
    for i, (logo_, handle) in enumerate(CONNECT):  # two to a line
        cx, cy, d = x + (i % 2) * 176, top + (i // 2) * 28, f"animation-delay:{1.15 + i*.1:.2f}s"
        out.append(logo(logo_, theme, cx, cy, 20, "rise", d))
        out.append(f'<text x="{cx+28}" y="{cy + 15}" class="mono rise" style="{d}" font-size="11.5" fill="{t["muted"]}">{handle}</text>')
    return out, []


def status(t, x, y, w):
    """What the system is doing right now. The headline follows the story: a refused order, then a deploy with the market open."""
    out, css = [], []

    def state(dot, text, attrs):
        return (f'<g {attrs}>{ping_dot(x + 5, y - 5, 4.5, dot)}'
                f'<text x="{x + 19}" y="{y}" class="sans" font-size="14.5" font-weight="600" fill="{t["fg"]}">{text}</text></g>')
    refused, shipped = runs("reject"), runs("deploy")
    acts = []  # (name, dot color, headline, when)
    if refused:
        acts += [("s-trip", t["amber"], "Risk check tripped", [(S + REJECT + .1, S + GONE + .3) for S, *_ in refused]),
                 ("s-safe", t["green"], "Blocked · zero market impact", [(S + GONE + .3, E - .15) for S, E, *_ in refused])]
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
        out.append(f'<text x="{x + 19}" y="{y + 21}" {on_story(f"st{n}", "mono hid", n == len(states) - 1)} font-size="11.5" fill="{t["muted"]}">'
                   f'order #{num} · <tspan fill="{color}">{word}</tspan></text>')
    out.append(mono(x + w, y + 21, "p99 1.2 ms", t, 11.5, anchor="end"))
    return [f'<g class="rise d2">{"".join(out)}</g>'], css


def toolbox(t, theme, x, y, size=34, step=42):
    """The tools, as two rows of logos."""
    out, k = [cmd(x, y, "ls ~/toolbox", t, 1.3)], 0
    for r, names in enumerate(TOOLBOX):
        for c, name in enumerate(names):
            out.append(logo(name, theme, x + c * step, y + 14 + r * step, size, "pop", f"animation-delay:{1.6 + k*.05:.2f}s"))
            k += 1
    return out, []


def career(t, x, y, size=11.5):
    """Where the tools have been used, as a two-line git log."""
    out = [cmd(x, y, "git log --oneline", t, 1.7)]
    for n, (sha, role) in enumerate(CAREER):
        mark = f' <tspan fill="{t["accent"]}">(HEAD)</tspan>' if n == 0 else ""
        out.append(f'<text x="{x}" y="{y + 20 + n * 17}" class="mono rise" style="animation-delay:{2.2 + n*.15:.2f}s" font-size="{size}" fill="{t["fg"]}">'
                   f'<tspan fill="{t["amber"]}">{sha}</tspan> {role}{mark}</text>')
    return out, []


def stats(t, x, y, cols=4, step=None):
    """Life off-call, as four numbers that count up: in one row with a rule between them, or on a grid `step` wide."""
    out, cx = [], x
    for i, (frames, label) in enumerate(STATS):
        start, cy = 2.4 + i * .12, y + (i // cols) * 56
        if step:
            cx = x + (i % cols) * step
        rule = f'<line x1="{cx - 18}" x2="{cx - 18}" y1="{cy - 18}" y2="{cy + 20}" stroke="{t["rule"]}"/>' if i % cols else ""
        out.append(f'<g class="rise" style="animation-delay:{start:.2f}s">{rule}{countup(frames, cx, cy, start + .1, t, 21)}'
                   f'<text x="{cx}" y="{cy + 18}" class="sans" font-size="11" fill="{t["muted"]}">{label}</text></g>')
        cx += len(label.replace("&amp;", "&")) * 5.6 + 36  # where the next one starts, past this label and the rule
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


def footer(t, x, y, w, size=11.5, stacked=False):
    """Under a rule: the log, one line at a time, and the market's pulse beside a quote that changes.
    Returns (svg, css, the span of the pulse)."""
    colors = dict(ORDER=t["accent"], MATCH=t["amber"], FILL=t["green"], OK=t["green"], RISK=t["red"], DEPLOY=t["accent"])
    lines, css = story_log(), []
    out = [f'<line x1="{x}" x2="{x + w}" y1="{y}" y2="{y}" stroke="{t["rule"]}" class="rise d3"/>']
    hidden, shown = {"opacity": 0, "transform": "translateY(6px)"}, {"opacity": 1, "transform": "translateY(0)"}
    for n, (a, level, msg) in enumerate(lines):
        b = lines[n + 1][0] if n + 1 < len(lines) else LOOP
        # slide up into place, hold, then slide up and out as the next line arrives
        css.append(keyframes(f"log{n}", [(0, hidden), (a, hidden), (a + .25, shown), (b - .2, shown),
                                         (b, {"opacity": 0, "transform": "translateY(-6px)"}), (LOOP, hidden)]))
        out.append(f'<g {on_story(f"log{n}", final=n == len(lines) - 1)}><text x="{x}" y="{y + 28}" class="mono" font-size="{size}" fill="{t["muted"]}">'
                   f'<tspan fill="{colors[level]}">[{level}]</tspan> {msg}</text></g>')

    # the pulse: a trace that scrolls, and turns amber while the bad order is being handled
    qy = y + (56 if stacked else 28)
    x0, x1 = (x, x + w - 150) if stacked else (x + w - 300, x + w - 140)
    window = f'x="{x0}" y="{qy - 20}" width="{x1 - x0}" height="32"'
    out.append(f'<mask id="beat" maskUnits="userSpaceOnUse" {window}><path class="scroll" d="{heartbeat(x0, x1, qy - 4, 10)}" fill="none" stroke="#fff" stroke-width="1.5" stroke-linejoin="round"/></mask>'
               f'<rect {window} fill="url(#trace)" mask="url(#beat)" class="rise d3"/>')
    refused = runs("reject")
    if refused:
        css.append(windows("beat-alarm", [(S + REJECT, S + GONE + .5) for S, *_ in refused], .25, .5))
        out.append(f'<rect {window} fill="{t["amber"]}" mask="url(#beat)" {on_story("beat-alarm")}/>')
    share = LOOP / len(QUOTES)
    for n, (sym, price, move) in enumerate(QUOTES):
        up = not move.startswith("-")
        css.append(windows(f"quote{n}", [(n * share, (n + 1) * share)], .3, .3))
        out.append(f'<text x="{x + w}" y="{qy}" text-anchor="end" {on_story(f"quote{n}", "mono hid", n == 0)} font-size="{size}">'
                   f'<tspan fill="{t["fg"]}" font-weight="700">{sym}</tspan> <tspan fill="{t["muted"]}">{price}</tspan> '
                   f'<tspan fill="{t["green"] if up else t["red"]}">{"▲" if up else "▼"}{move[1:]}</tspan></text>')
    return out, css, (x0, x1)


def border_light(t, w, h):
    """A light that travels round the card's border: a short bright head with a faint tail."""
    edge = f'x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="none" stroke="{t["accent"]}" stroke-linecap="round" pathLength="100"'
    return (f'<rect class="beam" {edge} stroke-width="1.4" stroke-dasharray="9 91" opacity=".3"/>'
            f'<rect class="beam" {edge} stroke-width="1.6" stroke-dasharray="2.5 97.5" stroke-dashoffset="-6.5" opacity=".95"/>')


# ── the two cards ─────────────────────────────────────────────────────────────
def desktop(t, theme):
    """900px wide: the words down the left, the wafer on the right under its status line."""
    w, h, x = 900, 640, 56
    scene, css = wafer(t, 624, 322, 228)
    foot, extra, pulse = footer(t, x, 572, w - 2 * x)
    parts = [f'<g class="rise" style="animation-delay:.35s">{scene}</g>'] + foot
    css += extra
    for body, extra in (intro(t, theme, x), status(t, 580, 52, 264), toolbox(t, theme, x, 272), career(t, x, 412), stats(t, x, 506)):
        parts += body
        css += extra
    return w, h, pulse, parts, css


def mobile(t, theme):
    """400px wide for phones: the same pieces in one column, with the type kept large."""
    w, m, r = 400, 24, 172
    cy = 286 + r
    scene, css = wafer(t, w / 2, cy, r)
    ty = cy + r + 44
    foot, extra, pulse = footer(t, m, ty + 330, w - 2 * m, 10.5, stacked=True)
    parts = [f'<g class="rise" style="animation-delay:.35s">{scene}</g>'] + foot
    css += extra
    for body, extra in (intro(t, theme, m, 36), status(t, m, 240, w - 2 * m), toolbox(t, theme, m + 19, ty, 44, 54),
                        career(t, m, ty + 160), stats(t, m, ty + 240, 2, 176)):
        parts += body
        css += extra
    return w, ty + 330 + 56 + 26, pulse, parts, css


def card(theme, layout):
    t = THEMES[theme]
    w, h, (tx0, tx1), parts, css = layout(t, theme)
    tools = ", ".join(TOOL_NAMES.get(n, n.title()) for row in TOOLBOX for n in row)
    story = " In the loop, one oversized order is refused by the risk check, and the engine is redeployed with the market open."
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{NAME}, {ROLE}. A silicon wafer seen from above, its chips shimmering as light moves across them, with orders travelling the streets between the chips as streaks of light to the chip that matches them.{story} Status: market open, all systems go. Toolbox: {tools}. Career: Staff Software Engineer at Alpaca, previously Infrastructure Engineer at Monoceros. Off-call: 10 countries, 9000+ anime episodes, world #43 dining, fashion and style.">
  <defs>
    <linearGradient id="namegrad" x1="0" x2="1">
      <stop offset=".6" stop-color="{t['fg']}"/><stop offset="1" stop-color="{t['name2']}"/>
    </linearGradient>
    <linearGradient id="trace" x1="{tx0}" x2="{tx1}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{t['accent']}" stop-opacity="0"/><stop offset=".25" stop-color="{t['accent']}"/>
      <stop offset=".75" stop-color="{t['green']}"/><stop offset="1" stop-color="{t['green']}" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="halo">
      <stop offset=".45" stop-color="{t['accent']}" stop-opacity="{t['halo']}"/><stop offset="1" stop-color="{t['accent']}" stop-opacity="0"/>
    </radialGradient>
{chr(10).join(f'    <radialGradient id="pool{k}"><stop offset="0" stop-color="{c}" stop-opacity="{t["tint"]}"/><stop offset=".4" stop-color="{c}" stop-opacity="{t["tint"] * .8:.2f}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>' for k, c in enumerate(t["spectrum"]))}
    <radialGradient id="shade">
      <stop offset=".5" stop-color="{t['shade'][0]}" stop-opacity="0"/><stop offset="1" stop-color="{t['shade'][0]}" stop-opacity="{t['shade'][1]}"/>
    </radialGradient>
    <linearGradient id="gloss" x1=".15" y1=".1" x2=".7" y2=".8">
      <stop offset="0" stop-color="#fff" stop-opacity=".16"/><stop offset=".55" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="rim" x1=".2" y1="0" x2=".8" y2="1">
      <stop offset="0" stop-color="{t['rim'][0]}"/><stop offset="1" stop-color="{t['rim'][1]}"/>
    </linearGradient>
    <radialGradient id="lamp-idle"><stop offset="0" stop-color="{t['accent']}" stop-opacity="{.4 * t['lamp']:.2f}"/><stop offset="1" stop-color="{t['accent']}" stop-opacity="0"/></radialGradient>
    <radialGradient id="lamp-work"><stop offset="0" stop-color="#e3b341" stop-opacity="{.6 * t['lamp']:.2f}"/><stop offset="1" stop-color="#e3b341" stop-opacity="0"/></radialGradient>
    <radialGradient id="lamp-done"><stop offset="0" stop-color="#3fb950" stop-opacity="{.7 * t['lamp']:.2f}"/><stop offset="1" stop-color="#3fb950" stop-opacity="0"/></radialGradient>
    <linearGradient id="wipe" x1="0" x2="1">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity=".32"/>
    </linearGradient>
    <style>
      .sans {{ font-family: {SANS}; }}
      .mono {{ font-family: {MONO}; }}
      .rise {{ opacity: 0; animation: rise .8s ease-out forwards; }}
      .d1 {{ animation-delay: .75s; }} .d2 {{ animation-delay: .9s; }} .d3 {{ animation-delay: 1.05s; }}
      .ty {{ fill-opacity: 0; animation: ty .01s linear forwards; }}
      .pop {{ opacity: 0; transform-box: fill-box; transform-origin: center; animation: pop .5s cubic-bezier(.3,1.4,.6,1) forwards; }}
      .ping {{ transform-box: fill-box; transform-origin: center; animation: ping 2s ease-out infinite; }}
      .cursor {{ animation: blink 1.1s steps(1) infinite; }}
      .scroll {{ animation: scroll 1.9s linear infinite; }}
      .sheen {{ animation: turn 70s linear infinite; }}
      .swing {{ animation: swing 16s ease-in-out infinite alternate; }}
      .glint {{ animation: glint 7s ease-in-out infinite; }}
      .breathe {{ animation: breathe 2.6s ease-in-out infinite; }}
      .zip {{ animation: zip 10s linear infinite; }}
      .beam {{ animation: beam 16s linear infinite; }}
      .sy {{ animation-duration: {LOOP}s; animation-timing-function: linear; animation-delay: {START}s; animation-iteration-count: infinite; }}
      .hid {{ opacity: 0; }}
      .ringbox {{ transform-box: fill-box; transform-origin: center; }}
      @keyframes rise {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: none; }} }}
      @keyframes ty {{ to {{ fill-opacity: 1; }} }}
      @keyframes pop {{ from {{ opacity: 0; transform: scale(.6); }} to {{ opacity: 1; transform: none; }} }}
      @keyframes ping {{ 0% {{ transform: scale(1); opacity: .6; }} 100% {{ transform: scale(3.2); opacity: 0; }} }}
      @keyframes blink {{ 50% {{ opacity: 0; }} }}
      @keyframes scroll {{ to {{ transform: translateX(-150px); }} }}
      @keyframes turn {{ to {{ transform: rotate(360deg); }} }}
      @keyframes swing {{ from {{ transform: rotate(-26deg); }} to {{ transform: rotate(34deg); }} }}
      @keyframes glint {{ 0%, 60%, 100% {{ opacity: 0; }} 80% {{ opacity: {t['glint']}; }} }}
      @keyframes breathe {{ 50% {{ opacity: 0; }} }}
      @keyframes zip {{ 0% {{ stroke-dashoffset: 300; }} 30%, 100% {{ stroke-dashoffset: 432; }} }}
      @keyframes beam {{ to {{ stroke-dashoffset: -100; }} }}
{chr(10).join("      " + c for c in css)}
      @media (prefers-reduced-motion: reduce) {{
        * {{ animation: none !important; }}
        .rise, .pop, .rm {{ opacity: 1 !important; }}
        .ty {{ fill-opacity: 1 !important; }}
        .live, .beam {{ display: none; }}
      }}
    </style>
  </defs>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="{t['card']}" stroke="{t['border']}"/>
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
