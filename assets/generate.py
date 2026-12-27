"""Builds the animated profile card: assets/profile-{,mobile-}{dark,light}.svg

The card is one silicon chip seen from above, and the chip is a trading platform. Its blocks are
the parts of that platform: a gateway, a risk check, a matching engine and a ledger on the path
every order takes, a monitor, and the deploy pipeline and infrastructure it all runs on. A story
plays across it on a loop: orders travel the path, one oversized order is refused by the risk
check, and the engine is redeployed, core by core, while an order is still being matched.

Regenerate: python3 assets/generate.py
Icons in assets/icons/ come from skillicons.dev (MIT).
"""
import math, os, random, re

OUT = os.path.dirname(os.path.abspath(__file__))
ICONS = os.path.join(OUT, "icons")

THEMES = {
    "dark": dict(card="#0d1117", border="#30363d", fg="#e6edf3", muted="#8b949e", faint="#21262d", name2="#9fd6f2",
                 accent="#2C96C7", green="#3fb950", amber="#d29922", red="#f85149",
                 # the silicon: the colors that pool on it and how strongly, and the color of everything laid on it in
                 # metal (pads, wiring, the head of a streak of light)
                 spectrum=["#10d8b6", "#2a8cf2", "#7465fc", "#c955e0", "#fb5c9c"], tint=.62, metal="#ffffff",
                 # the blocks: how solid their glass is, and its edge (color, strength)
                 glass=.86, pane=("#ffffff", .1)),
    "light": dict(card="#ffffff", border="#d0d7de", fg="#1f2328", muted="#656d76", faint="#e4e8ec", name2="#1F7FAF",
                  accent="#1F7FAF", green="#1a7f37", amber="#9a6700", red="#cf222e",
                  spectrum=["#35dcc0", "#55a9f6", "#8d83fc", "#d98ae6", "#fc8fb8"], tint=.7, metal="#1b3a57",
                  glass=.86, pane=("#1f2328", .13)),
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
STATIONS = ["gateway", "risk", "engine", "ledger"]  # the blocks on the path every order takes
ARRIVE = [.3, 1.2, 2.6, 5.9]       # seconds into a run that the order reaches each of them
AUTH, RISK, FILL, LAND = .9, 1.8, 5.2, 6.4  # and that each is done with it: accepted, cleared, matched, settled
ENGINE = ARRIVE[2]
REJECT, GONE = 2.0, 3.5            # a bad order is refused at the risk check, and has faded away by now
DEPLOY = [("commit", .5), ("lint", 1.2), ("test", 2.0), ("build", 2.9), ("canary 5%", 3.9), ("canary 50%", 5.2), ("production", 7.2)]
SHIP = DEPLOY[-1][1]               # in a deploy run, each stage is done by its time, and the new engine is fully out by the last
START = 2.2                        # the first run waits for the card to finish loading in
LOOP = sum(run[2] for run in RUNS)

QUOTES = [  # (symbol, last, change) shown one at a time on the monitor; a leading + or - sets the color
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


# ── the chip ──────────────────────────────────────────────────────────────────
DONE = [AUTH, RISK, FILL, LAND]                  # when each station on the order path is finished with the order
LEAVE = [AUTH, RISK + .4, FILL + .3, LAND + .1]  # and when the order moves on from it to the next


def pane(t, x, y, w, h):
    """A block of the chip: a pane of dark glass over the silicon."""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{t["card"]}" fill-opacity="{t["glass"]}" '
            f'stroke="{t["pane"][0]}" stroke-opacity="{t["pane"][1]}"/>')


def streak(d, length, color, t, attrs):
    """A streak of light that runs the path d from its end to its start: a bright head and a fading tail."""
    lap, tail = length + 300, mix(color, t["metal"], .3)
    layers = ((90, tail, .3, 1.6), (40, tail, .85, 1.6), (12, color, .3, 6), (9, t["metal"], 1, 1.8))
    return (f'<g {attrs} fill="none" stroke-linecap="round">'
            + "".join(f'<path d="{d}" stroke="{c}" stroke-opacity="{o}" stroke-width="{w}" stroke-dasharray="{n} {lap - n}"/>' for n, c, o, w in layers) + '</g>')


def silicon(t, w, h, rows, ports, css, ring):
    """The chip's surface and what is laid on it in metal. Colors pool on the silicon and drift. Round the edge
    runs a ring of bond pads; inside it, wiring follows the channels between the blocks (`rows` of rectangles),
    and streaks of light travel along it. `ports` are the pads that orders come in and go out by: (x, y, color)."""
    r, metal = max(w, h) * .6, t["metal"]
    pools = "".join(f'<circle class="drift a{k % 3}" style="animation-delay:-{k * 5}s" cx="{x * w:.0f}" cy="{y * h:.0f}" r="{r:.0f}" fill="url(#pool{k})"/>'
                    for k, (x, y) in enumerate(((.1, .14), (.88, .08), (.98, .52), (.56, .98), (.02, .72))))
    grain = "".join(f"M0 {y}H{w}" for y in range(2, h, 4))  # fine lines across the surface, like the grain of a real die

    # wiring: one line down the middle of every channel, joined to the ring that runs inside the pads
    ys = [ring] + [(a[0][1] + a[0][3] + b[0][1]) / 2 for a, b in zip(rows, rows[1:])] + [h - ring]
    wires, joints = [f"M{ring} {y}H{w - ring}" for y in ys[1:-1]], [(x, y) for y in ys[1:-1] for x in (ring, w - ring)]
    for k, row in enumerate(rows):
        for a, b in zip(row, row[1:]):
            x = (a[0] + a[2] + b[0]) / 2
            wires.append(f"M{x} {ys[k]}V{ys[k + 1]}")
            joints += [(x, ys[k]), (x, ys[k + 1])]

    # bond pads round the edge, each wired to the ring
    edge = ring / 2 + 1
    across = [40 + k * (w - 80) / round((w - 80) / 22) for k in range(round((w - 80) / 22) + 1)]
    down = [40 + k * (h - 80) / round((h - 80) / 22) for k in range(round((h - 80) / 22) + 1)]
    pads = [(x, y) for x in across for y in (edge, h - edge)] + [(x, y) for y in down for x in (edge, w - edge)]
    pads = [(x, y) for x, y in pads if all(abs(x - px) + abs(y - py) > 12 for px, py, _ in ports)]
    squares = "".join(f"M{x - 3.5:.1f} {y - 3.5:.1f}h7v7h-7z" for x, y in pads)
    stubs = ("".join(f"M{x:.1f} {edge + 3.5}V{ring}M{x:.1f} {h - edge - 3.5}V{h - ring}" for x in across)
             + "".join(f"M{edge + 3.5} {y:.1f}H{ring}M{w - edge - 3.5} {y:.1f}H{w - ring}" for y in down))
    marks = "".join(f"M{x - 4} {y}h8M{x} {y - 4}v8" for x in (edge + 5, w - edge - 5) for y in (edge + 5, h - edge - 5))
    line = f'fill="none" stroke="{metal}" stroke-linecap="round"'
    metalwork = (f'<path d="{grain}" {line} stroke-opacity=".035"/>'
                 f'<rect x="{ring}" y="{ring}" width="{w - 2 * ring}" height="{h - 2 * ring}" rx="5" {line} stroke-opacity=".2"/>'
                 f'<path d="{"".join(wires)}{stubs}" {line} stroke-opacity=".2"/><path d="{marks}" {line} stroke-opacity=".4"/>'
                 f'<path d="{squares}" fill="{metal}" fill-opacity=".2" stroke="{metal}" stroke-opacity=".45" stroke-width=".9" stroke-linejoin="round"/>'
                 + "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="{metal}" fill-opacity=".45"/>' for x, y in joints)
                 + "".join(f'<rect x="{x - 4.5}" y="{y - 4.5}" width="9" height="9" rx="2" fill="{c}"/><circle class="ping live" cx="{x}" cy="{y}" r="4.5" fill="{c}"/>' for x, y, c in ports))

    rnd, lit = random.Random(7), ""
    runs_x = [(f"M{b} {y}H{a}", w - 2 * ring) for y in rnd.sample(ys, min(len(ys), 6)) for a, b in [rnd.choice([(ring, w - ring), (w - ring, ring)])]]
    runs_y = [(f"M{x} {b}V{a}", h - 2 * ring) for x in (ring, w - ring) for a, b in [rnd.choice([(ring, h - ring), (h - ring, ring)])]]
    for name, lines in (("zipx", runs_x), ("zipy", runs_y)):
        if lines:
            css.append(f"@keyframes {name} {{ 0% {{ stroke-dashoffset: 300; }} 26%, 100% {{ stroke-dashoffset: {lines[0][1] + 420}; }} }}")
        for d, span in lines:
            lit += streak(d, span, t["accent"], t, f'class="zip live" style="animation-name:{name};animation-delay:{-rnd.uniform(0, 14):.1f}s;animation-duration:{rnd.uniform(9, 15):.1f}s"')
    return pools + metalwork + lit


def node(t, x, y, k, bad=False):
    """A station on a path: a ring that turns amber while it works, then green with a tick, or red with a cross."""
    at = f'cx="{x}" cy="{y}" r="8"'
    out = (f'<circle {at} fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1.5"/>'
           f'<circle {at} fill="{t["card"]}" stroke="{t["amber"]}" stroke-width="2" stroke-dasharray="3 3" {on_story(f"at{k}")}/>'
           f'<g {on_story(f"ok{k}", final=True)}><circle {at} fill="{t["green"]}"/><path d="M{x - 3.6} {y}l2.5 2.5 4.8-5.2" fill="none" stroke="{t["card"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></g>')
    if bad:
        out += (f'<g {on_story("no")}><circle {at} fill="{t["red"]}"/><path d="M{x - 3} {y - 3}l6 6M{x + 3} {y - 3}l-6 6" fill="none" stroke="{t["card"]}" stroke-width="2" stroke-linecap="round"/></g>')
    return out


def order_path(t, boxes, points, heads, css):
    """The path every order takes across the chip: in at one end, through a station on the edge of each of the four
    blocks, and out at the other. `points` are those six places; `heads` is where each block's heading starts."""
    all_runs, good, bad = runs(), runs("fill", "deploy"), runs("reject")
    dist = [0]
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        dist.append(dist[-1] + abs(bx - ax) + abs(by - ay))
    route = "M" + "L".join(f"{x} {y}" for x, y in points)

    def at(k):
        return f"translate({points[k][0] - points[0][0]}px, {points[k][1] - points[0][1]}px)"

    def drawn(k):
        return f"{100 - 100 * dist[k] / dist[-1]:.2f}"
    go, trail, ease = [], [], {"animation-timing-function": "ease-in-out"}
    for S, E, _, kind in all_runs:
        go += [(S, {"opacity": 0, "transform": at(0)}), (S + .1, {"opacity": 1, "transform": at(0), **ease})]
        trail += [(S, {"opacity": 0, "stroke-dashoffset": drawn(0)}), (S + .1, {"opacity": 1, "stroke-dashoffset": drawn(0), **ease})]
        for k in range(1, 3 if kind == "reject" else 5):
            leave = S + (GONE - .4 if kind == "reject" and k == 2 else LEAVE[k - 1])
            go += [(S + ARRIVE[k - 1], {"opacity": 1, "transform": at(k)}), (leave, {"opacity": 1, "transform": at(k), **ease})]
            trail += [(S + ARRIVE[k - 1], {"opacity": 1, "stroke-dashoffset": drawn(k)}), (leave, {"opacity": 1, "stroke-dashoffset": drawn(k), **ease})]
        if kind == "reject":
            go.append((S + GONE, {"opacity": 0, "transform": at(2)}))
            trail += [(S + GONE + .6, {"opacity": 1, "stroke-dashoffset": drawn(2)}), (S + GONE + 1.2, {"opacity": 0, "stroke-dashoffset": drawn(2)})]
        else:
            go.append((S + LAND + .7, {"opacity": 0, "transform": at(5)}))
            trail += [(S + LAND + .7, {"opacity": 1, "stroke-dashoffset": drawn(5)}), (E - .7, {"opacity": 1, "stroke-dashoffset": drawn(5)}), (E - .2, {"opacity": 0, "stroke-dashoffset": drawn(5)})]
    css += [keyframes("order", go + [(LOOP, {"opacity": 0, "transform": at(0)})]),
            keyframes("trail", trail + [(LOOP, {"opacity": 0, "stroke-dashoffset": drawn(0)})]),
            windows("spoiled", [(S + REJECT, E - .3) for S, E, *_ in bad], .12, .3)]
    wire = f'd="{route}" fill="none" stroke-linecap="round" stroke-linejoin="round"'
    drawing = 'pathLength="100" stroke-dasharray="100 100"'
    out = [f'<path {wire} stroke="{t["metal"]}" stroke-opacity=".28" stroke-width="2.5"/>',
           f'<g {on_story("trail")}><path {wire} {drawing} stroke="url(#pipegrad)" stroke-width="2.5"/>'
           f'<path {wire} {drawing} stroke="{t["red"]}" stroke-width="2.5" {on_story("spoiled")}/></g>']

    for k, (name, (bx, by, bw, bh), (ox, py)) in enumerate(zip(STATIONS, boxes, heads)):
        px, oy = points[k + 1][0], py + 20
        reach = [(S, E, kind) for S, E, _, kind in all_runs if kind != "reject" or k < 2]
        css += [windows(f"at{k}", [(S + ARRIVE[k], S + (REJECT if kind == "reject" and k == 1 else DONE[k])) for S, E, kind in reach], .12, .1),
                windows(f"ok{k}", [(S + DONE[k], E - .5) for S, E, kind in reach if kind != "reject" or k == 0], .12, .3)]
        out.append(node(t, px, points[k + 1][1], k, bad=k == 1 and bool(bad)) + mono(ox, py, name, t, 11.5))
        tag = bx + bw - 16  # a short note at the right of the block's heading

        def lines(states, x, y, size, weight=""):
            """Words that take turns in one place: (name, text, color, spans); `None` spans means whenever no other is
            showing. The last one is what a still frame shows."""
            busy = merged([span for _, _, _, spans in states if spans for span in spans])
            shown = ""
            for name_, text, color, spans in states:
                if spans is None:
                    css.append(windows(name_, busy, .1, .3, lo=1, hi=0))
                    attrs = on_story(name_, "mono gone")
                else:
                    css.append(windows(name_, spans, .12, .3))
                    attrs = on_story(name_, "mono hid", final=name_ == states[-1][0])
                shown += f'<text x="{x}" y="{y}" {attrs} font-size="{size}"{weight} fill="{color}">{text}</text>'
            return shown

        if name == "gateway":  # the order as it came in
            for n, ((S, E, num, kind), (*_, order, _fill)) in enumerate(zip(all_runs, RUNS)):
                css.append(windows(f"ord{n}", [(S + .05, E - .15)], .12, .12))
                what, how = order.split(" @ ")
                out.append(f'<g {on_story(f"ord{n}", final=n == len(RUNS) - 1)}>{mono(tag, py, "#" + num, t, 11, anchor="end")}'
                           f'{mono(ox, oy + 14, what, t, 13.5, t["fg"])}{mono(ox, oy + 32, "@ " + how, t, 11)}</g>')
        elif name == "risk":  # three checks before anything reaches the market
            out.append(mono(tag, py, "pre-trade", t, 11, anchor="end") + mono(ox, oy + 14, "size · price · funds", t, 11))
            out.append(lines([("risk-idle", "armed", t["muted"], None),
                              ("risk-busy", "checking…", t["amber"], [(S + ARRIVE[1], S + (REJECT if kind == "reject" else RISK)) for S, E, _, kind in all_runs]),
                              ("risk-no", "rejected", t["red"], [(S + REJECT, E - .5) for S, E, *_ in bad]),
                              ("risk-ok", "cleared", t["green"], [(S + RISK, E - .5) for S, E, *_ in good])], ox, oy + 34, 13, ' font-weight="700"'))
            if bad:
                css.append(windows("no", [(S + REJECT, E - .5) for S, E, *_ in bad], .12, .3))
        elif name == "engine":  # nine cores that match orders, and are replaced one by one in a deploy
            ship = [S + SHIP for S, *_ in runs("deploy")]
            for v, (name_, shown) in enumerate((("was", 1), ("now", 0))):
                css.append(keyframes(name_, [(0, {"opacity": shown})] + [pt for s in ship for pt in ((s - .1, {"opacity": shown}), (s + .1, {"opacity": 1 - shown}))] + [(LOOP, {"opacity": 1 - shown if ship else shown})]))
                out.append(mono(tag, py, f"v4.{7 + v}", t, 11, anchor="end", cls="sy mono" + (" hid rm" if v else " gone"), style=f"animation-name:{name_}"))
            css += [windows("matched", [(S + FILL, S + FILL + 1.2) for S, *_ in good], .1, .7)]
            for n in range(9):
                cx, cy = ox + n % 3 * 16, oy - 4 + n // 3 * 16
                core = f'x="{cx}" y="{cy}" width="12" height="12" rx="2.5"'
                scan = [(S + ENGINE + .2 + .22 * n, S + ENGINE + .75 + .22 * n) for S, *_ in good]
                swap = [(S + DEPLOY[4][1] + .36 * n, S + DEPLOY[4][1] + .36 * n + .4) for S, *_ in runs("deploy")]
                css.append(windows(f"scan{n}", scan, .1, .35))
                out.append(f'<rect {core} fill="{t["accent"]}" fill-opacity=".55"/><rect {core} fill="{mix(t["accent"], "#ffffff", .7)}" {on_story(f"scan{n}")}/>')
                out.append(f'<rect {core} fill="{t["green"]}" {on_story("matched")}/>')
                if swap:
                    css.append(windows(f"swap{n}", swap, .1, .15))
                    out.append(f'<rect {core} fill="{t["amber"]}" {on_story(f"swap{n}")}/>')
            out.append(lines([("eng-idle", "idle", t["muted"], None),
                              ("eng-busy", "matching…", t["amber"], [(S + ENGINE, S + FILL) for S, *_ in good]),
                              ("eng-done", "filled", t["green"], [(S + FILL, E - .5) for S, E, *_ in good])], ox + 56, oy + 9, 13, ' font-weight="700"'))
            for n, ((S, E, num, kind), (*_, fill)) in enumerate(zip(all_runs, RUNS)):
                if fill:
                    css.append(windows(f"fill{n}", [(S + FILL, E - .5)], .12, .3))
                    price, took = fill.split(" @ ")[1].split(" · ")
                    out.append(f'<g {on_story(f"fill{n}", final=n == len(RUNS) - 1)}>{mono(ox + 56, oy + 26, "@ " + price, t, 11)}{mono(ox + 56, oy + 41, took, t, 11)}</g>')
        else:  # the ledger: a chain of blocks, one more appended each time an order settles
            out.append(mono(tag, py, "T+0", t, 11, anchor="end"))
            there = {"opacity": 1, "transform": "translateY(0)"}
            for n in range(3 + len(good)):
                x = ox + n * 20
                link = f'<path d="M{x - 7} {oy + 6.5}h7" stroke="{t["accent"]}" stroke-width="1.2"/>' if n else ""
                cube = link + f'<rect x="{x}" y="{oy}" width="13" height="13" rx="2.5" fill="{t["card"]}" stroke="{t["accent"]}" stroke-width="1.1"/><rect x="{x + 3.5}" y="{oy + 3.5}" width="6" height="6" rx="1.2" fill="{t["accent"]}"/>'
                if n >= 3:
                    S = good[n - 3][0]
                    drop = {"opacity": 0, "transform": "translateY(-6px)"}
                    css.append(keyframes(f"block{n}", [(0, drop), (S + LAND, drop), (S + LAND + .3, there), (LOOP - .7, there), (LOOP - .3, {"opacity": 0, "transform": "translateY(0)"}), (LOOP, drop)]))
                    cube = f'<g {on_story(f"block{n}", final=True)}>{cube}</g>'
                out.append(cube)
            booked = [("led-idle", "append-only", t["muted"], None)]
            booked += [(f"led{n}", f"#{num} settled", t["green"], [(S + LAND, E - .3)]) for n, (S, E, num, _) in enumerate(good)]
            out.append(lines(booked, ox, oy + 34, 11.5))

    # the order itself: a point of light that steps along the path from station to station
    x0, y0 = points[0]
    dot = lambda c: f'<circle cx="{x0}" cy="{y0}" r="9" fill="{c}" opacity=".3"/><circle cx="{x0}" cy="{y0}" r="4" fill="{c}" stroke="{mix(c, "#ffffff", .7)}" stroke-width="1.2"/>'
    out.append(f'<g {on_story("order")}>{dot(t["accent"])}<g {on_story("spoiled")}>{dot(t["red"])}</g></g>')
    return out


def deploy(t, x, y, w, css, labels=None, inset=60):
    """The pipeline that ships the engine. It sits finished until the deploy run, then walks through its stages
    while orders keep flowing; the canaries are the engine's cores being replaced."""
    shipping = runs("deploy")
    S = shipping[0][0] if shipping else LOOP
    n, cy, x0, x1 = len(DEPLOY), y + 48, x + inset, x + w - inset
    out = [cmd(x + 16, y + 24, "git push origin main", t, 1.5)]
    states = [("dep-old", f'engine v4.7 · <tspan fill="{t["green"]}">deployed</tspan>', [(0, 1), (S - .1, 1), (S + .1, 0), (LOOP, 0)], False),
              ("dep-run", f'engine v4.8 · <tspan fill="{t["amber"]}">rolling out…</tspan>', [(0, 0), (S - .1, 0), (S + .1, 1), (S + SHIP - .1, 1), (S + SHIP + .1, 0), (LOOP, 0)], False),
              ("dep-new", f'engine v4.8 · <tspan fill="{t["green"]}">deployed</tspan>', [(0, 0), (S + SHIP - .1, 0), (S + SHIP + .1, 1), (LOOP, 1)], True)]
    for name, text, when, final in states if shipping else states[:1]:
        css.append(keyframes(name, [(s, {"opacity": v}) for s, v in when]))
        out.append(mono(x + w - 16, y + 24, text, t, 11.5, anchor="end", cls="sy mono" + (" rm" if final else " gone" if shipping else "") + ("" if when[0][1] else " hid"), style=f"animation-name:{name}"))
    wire = f'd="M{x0} {cy}H{x1}" fill="none" stroke-width="3" stroke-linecap="round"'
    grow = [(0, {"opacity": 1, "stroke-dashoffset": 0}), (S - .3, {"opacity": 1, "stroke-dashoffset": 0}), (S - .05, {"opacity": 0, "stroke-dashoffset": 0}), (S, {"opacity": 0, "stroke-dashoffset": 100}), (S + .1, {"opacity": 1, "stroke-dashoffset": 100})]
    grow += [(S + when, {"opacity": 1, "stroke-dashoffset": f"{100 - 100 * k / (n - 1):.1f}"}) for k, (_, when) in enumerate(DEPLOY)] + [(LOOP, {"opacity": 1, "stroke-dashoffset": 0})]
    css.append(keyframes("ship", grow))
    out.append(f'<path {wire} stroke="{t["faint"]}"/><path {wire} pathLength="100" stroke-dasharray="100 100" stroke="url(#pipegrad)" class="sy" style="animation-name:ship"/>')
    for k, (stage, when) in enumerate(DEPLOY):
        cx, before = x0 + (x1 - x0) * k / (n - 1), DEPLOY[k - 1][1] if k else 0
        at = f'cx="{cx:.1f}" cy="{cy}" r="8"'
        css += [windows(f"run{k}", [(S + before, S + when)] if shipping else [], .1, .1),
                keyframes(f"done{k}", [(0, {"opacity": 1}), (S - .2, {"opacity": 1}), (S, {"opacity": 0}), (S + when - .01, {"opacity": 0}), (S + when + .15, {"opacity": 1}), (LOOP, {"opacity": 1})])]
        out.append(f'<circle {at} fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1.5"/>'
                   f'<circle {at} fill="{t["card"]}" stroke="{t["amber"]}" stroke-width="2" stroke-dasharray="3 3" {on_story(f"run{k}")}/>'
                   f'<g class="sy" style="animation-name:done{k}"><circle {at} fill="{t["green"]}"/><path d="M{cx - 3.6:.1f} {cy}l2.5 2.5 4.8-5.2" fill="none" stroke="{t["card"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></g>'
                   f'<text x="{cx:.1f}" y="{cy + 25}" text-anchor="middle" class="sans" font-size="11.5" font-weight="600" fill="{t["fg"]}">{(labels or [s for s, _ in DEPLOY])[k]}</text>')
    return out


def link(t, x, y0, y1, color, name=None):
    """A short run of wiring between two blocks, with pulses flowing along it; `name` puts the pulses on the story clock."""
    flow = f'<path class="flow live" d="M{x} {y0}V{y1}" fill="none" stroke="{color}" stroke-width="2" stroke-dasharray="3 5" stroke-linecap="round"/>'
    return (f'<path d="M{x} {y0}V{y1}" fill="none" stroke="{t["metal"]}" stroke-opacity=".3" stroke-width="2"/>'
            + (f'<g {on_story(name)}>{flow}</g>' if name else flow)
            + "".join(f'<circle cx="{x}" cy="{y}" r="3" fill="{t["card"]}" stroke="{color}" stroke-width="1.3"/>' for y in (y0, y1)))


# ── what the blocks hold ──────────────────────────────────────────────────────
def ident(t, theme, x, y, w, name=40, wrap=False):
    """Who this is and where to find them, with the chip's own marking in the corner."""
    k = name / 40
    out = [
        mono(x + 16, y + 30, f'~ $ {typed("whoami", .2)}<tspan class="cursor" fill="{t["accent"]}"> ▍</tspan>', t, 13),
        f'<text x="{x + 14}" y="{y + round(30 + 42 * k)}" class="sans rise d1" font-size="{name}" font-weight="700" fill="url(#namegrad)" letter-spacing="-1">{NAME}</text>',
        f'<text x="{x + 16}" y="{y + round(58 + 42 * k)}" class="sans rise d2" font-size="{round(17 * k ** .5)}" fill="{t["accent"]}" font-weight="600">{ROLE}</text>',
        mono(x + 16, y + round(81 + 42 * k), TAGLINE, t, 12.5 if name >= 40 else 11.5, cls="mono rise d3"),
        mono(x + w - 16, y + 30, f"VISH-1 · rev 0x{int(RUNS[-1][0]):04X}", t, 10, anchor="end", style="opacity:.7"),
    ]
    top, cx = y + round(94 + 42 * k), x + 16
    for i, (logo_, handle) in enumerate(CONNECT):
        if wrap:  # two to a line
            cx, cy = x + 16 + (i % 2) * 168, top + (i // 2) * 28
        else:
            cy = top
        d = f"animation-delay:{1.15 + i*.1:.2f}s"
        out.append(logo(logo_, theme, cx, cy, 20, "rise", d))
        out.append(f'<text x="{cx+28}" y="{cy + 15}" class="mono rise" style="{d}" font-size="11.5" fill="{t["muted"]}">{handle}</text>')
        cx += 28 + len(handle) * 7 + 20
    return out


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


def monitor(t, x, y, w, h, css):
    """The readout: a headline that follows the story, the current order, the latency trace, and a quote that changes.
    Returns (svg, the span of the trace)."""
    out = []

    def state(dot, text, attrs):
        return (f'<g {attrs}>{ping_dot(x + 21, y + 27, 4.5, dot)}'
                f'<text x="{x + 35}" y="{y + 32}" class="sans" font-size="14.5" font-weight="600" fill="{t["fg"]}">{text}</text></g>')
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
        out.append(f'<text x="{x + 16}" y="{y + 56}" {on_story(f"st{n}", "mono hid", n == len(states) - 1)} font-size="11.5" fill="{t["muted"]}">'
                   f'order #{num} · <tspan fill="{color}">{word}</tspan></text>')
    out.append(mono(x + w - 16, y + 56, "p99 1.2 ms", t, 11.5, anchor="end"))

    # the trace scrolls, and turns amber while the bad order is being handled
    x0, x1, mid = x + 16, x + w - 16, y + (h + 44) / 2
    window = f'x="{x0}" y="{mid - 24}" width="{x1 - x0}" height="40"'
    out.append(f'<mask id="beat" maskUnits="userSpaceOnUse" {window}><path class="scroll" d="{heartbeat(x0, x1, mid, 14)}" fill="none" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></mask>'
               f'<rect {window} fill="url(#trace)" mask="url(#beat)"/>')
    if refused:
        css.append(windows("beat-alarm", [(S + REJECT, S + GONE + .5) for S, *_ in refused], .25, .5))
        out.append(f'<rect {window} fill="{t["amber"]}" mask="url(#beat)" {on_story("beat-alarm")}/>')
    out.append(mono(x + 16, y + h - 18, "market data", t, 11.5))
    share = LOOP / len(QUOTES)
    for n, (sym, price, move) in enumerate(QUOTES):
        up = not move.startswith("-")
        css.append(windows(f"quote{n}", [(n * share, (n + 1) * share)], .3, .3))
        out.append(f'<text x="{x + w - 16}" y="{y + h - 18}" text-anchor="end" {on_story(f"quote{n}", "mono hid", n == 0)} font-size="11.5">'
                   f'<tspan fill="{t["fg"]}" font-weight="700">{sym}</tspan> <tspan fill="{t["muted"]}">{price}</tspan> '
                   f'<tspan fill="{t["green"] if up else t["red"]}">{"▲" if up else "▼"}{move[1:]}</tspan></text>')
    return [f'<g class="rise d2">{"".join(out)}</g>'], (x0, x1)


def toolbox(t, theme, x, y, size=30, step=38):
    """The infrastructure it all runs on, as two rows of logos."""
    out, k = [cmd(x, y, "ls ~/toolbox", t, 1.3)], 0
    for r, names in enumerate(TOOLBOX):
        for c, name in enumerate(names):
            out.append(logo(name, theme, x + c * step, y + 14 + r * step, size, "pop", f"animation-delay:{1.6 + k*.05:.2f}s"))
            k += 1
    return out


def career(t, x, y, size=11, lead=22):
    """Where the tools have been used, as a short git log with the uncommitted future on top."""
    out = [cmd(x, y, "git log --oneline", t, 1.7),
           f'<text x="{x}" y="{y + 30}" class="mono rise" style="animation-delay:2.05s" font-size="{size}" fill="{t["muted"]}">••••••• '
           f'<tspan font-style="italic">wip: building what\'s next</tspan><tspan class="cursor" fill="{t["accent"]}"> ▍</tspan></text>']
    for n, (sha, role) in enumerate(CAREER):
        mark = f' <tspan fill="{t["accent"]}">(HEAD)</tspan>' if n == 0 else ""
        out.append(f'<text x="{x}" y="{y + 30 + (n + 1) * lead}" class="mono rise" style="animation-delay:{2.2 + n*.15:.2f}s" font-size="{size}" fill="{t["fg"]}">'
                   f'<tspan fill="{t["amber"]}">{sha}</tspan> {role}{mark}</text>')
    return out


def stats(t, x, y, step, drop=44):
    """Life off-call, as four numbers that count up, two to a line."""
    out = []
    for i, (frames, label) in enumerate(STATS):
        cx, cy, start = x + (i % 2) * step, y + (i // 2) * drop, 2.4 + i * .12
        out.append(f'<g class="rise" style="animation-delay:{start:.2f}s">{countup(frames, cx, cy, start + .1, t, 19)}'
                   f'<text x="{cx}" y="{cy + 15}" class="sans" font-size="10.5" fill="{t["muted"]}">{label}</text></g>')
    return out


def logline(t, x, y, w, css, size=11.5, label=True):
    """The log, one line at a time, each replacing the last as the story moves on."""
    colors = dict(ORDER=t["accent"], MATCH=t["amber"], FILL=t["green"], OK=t["green"], RISK=t["red"], DEPLOY=t["accent"])
    lines, out = story_log(), []
    if label:
        out.append(mono(x + w - 16, y + 19.5, "tail -f vish.log", t, 10.5, anchor="end", style="opacity:.7"))
    hidden, shown = {"opacity": 0, "transform": "translateY(6px)"}, {"opacity": 1, "transform": "translateY(0)"}
    for n, (a, level, msg) in enumerate(lines):
        b = lines[n + 1][0] if n + 1 < len(lines) else LOOP
        # slide up into place, hold, then slide up and out as the next line arrives
        css.append(keyframes(f"log{n}", [(0, hidden), (a, hidden), (a + .25, shown), (b - .2, shown),
                                         (b, {"opacity": 0, "transform": "translateY(-6px)"}), (LOOP, hidden)]))
        out.append(f'<g {on_story(f"log{n}", final=n == len(lines) - 1)}><text x="{x + 16}" y="{y + 19.5}" class="mono" font-size="{size}" fill="{t["muted"]}">'
                   f'<tspan fill="{colors[level]}">[{level}]</tspan> {msg}</text></g>')
    return out


# ── the two cards ─────────────────────────────────────────────────────────────
def desktop(t, theme):
    """900px wide: who and how it is doing on top, then the order path, the deploy pipeline, and what it runs on."""
    w, ring, x0, x1 = 900, 24, 32, 868
    top, path, ship, base, log = (32, 172), (226, 104), (352, 84), (458, 112), (592, 30)  # (y, height) of each row of blocks
    h = log[0] + log[1] + x0
    rows = [[(x0, top[0], 488, top[1]), (542, top[0], 326, top[1])],
            [(x0 + k * 215, path[0], 191, path[1]) for k in range(4)],
            [(x0, ship[0], x1 - x0, ship[1])],
            [(x0, base[0], 252, base[1]), (306, base[0], 340, base[1]), (668, base[0], 200, base[1])],
            [(x0, log[0], x1 - x0, log[1])]]
    rail = path[0]
    ports = [(ring / 2 + 1, rail, t["accent"]), (w - ring / 2 - 1, rail, t["green"])]
    css = []
    parts = [silicon(t, w, h, rows, ports, css, ring)] + [pane(t, *box) for row in rows for box in row]
    engine = rows[1][2]
    mid = engine[0] + engine[2] / 2
    css.append(windows("rollout", [(S + DEPLOY[4][1] - .2, S + SHIP + .5) for S, *_ in runs("deploy")], .2, .4))
    parts.append(link(t, mid, path[0] + path[1], ship[0], t["amber"], "rollout"))
    points = [(ports[0][0], rail)] + [(box[0] + 26, rail) for box in rows[1]] + [(ports[1][0], rail)]
    parts += order_path(t, rows[1], points, [(box[0] + 16, rail + 28) for box in rows[1]], css)
    seen, pulse = monitor(t, *rows[0][1], css)
    parts += seen + ident(t, theme, *rows[0][0][:3]) + deploy(t, x0, ship[0], x1 - x0, css)
    parts += toolbox(t, theme, x0 + 16, base[0] + 24) + career(t, 322, base[0] + 24) + stats(t, 684, base[0] + 40, 92)
    parts += logline(t, x0, log[0], x1 - x0, css)
    return w, h, pulse, parts, css


def mobile(t, theme):
    """400px wide for phones: the same blocks in one column, with the order path running down the card."""
    w, ring, x0, bw = 400, 16, 22, 356
    heights = [190, 152, 104, 104, 104, 104, 92, 148, 104, 108, 30]  # who, monitor, the four stations, deploy, toolbox, career, off-call, log
    ys = [x0 + sum(heights[:k]) + 18 * k for k in range(len(heights))]
    h = ys[-1] + heights[-1] + x0
    rows = [[(x0, y, bw, hh)] for y, hh in zip(ys, heights)]
    boxes = [row[0] for row in rows[2:6]]
    css, rail = [], x0
    parts = [silicon(t, w, h, rows, [], css, ring)] + [pane(t, *row[0]) for row in rows]
    points = [(rail, boxes[0][1] - 9)] + [(rail, box[1] + 24) for box in boxes] + [(rail, boxes[-1][1] + boxes[-1][3] + 9)]
    parts += order_path(t, boxes, points, [(rail + 20, box[1] + 28) for box in boxes], css)
    seen, pulse = monitor(t, *rows[1][0], css)
    parts += seen + ident(t, theme, x0, ys[0], bw, 34, wrap=True)
    parts += deploy(t, x0, ys[6], bw, css, ["commit", "lint", "test", "build", "5%", "50%", "prod"], 30)
    parts += toolbox(t, theme, x0 + 16, ys[7] + 26, 44, 56) + career(t, x0 + 16, ys[8] + 26, 11, 19) + stats(t, x0 + 20, ys[9] + 38, 170, 46)
    parts += logline(t, x0, ys[10], bw, css, 10, label=False)
    return w, h, pulse, parts, css


def card(theme, layout):
    t = THEMES[theme]
    w, h, (tx0, tx1), parts, css = layout(t, theme)
    tools = ", ".join(TOOL_NAMES.get(n, n.title()) for row in TOOLBOX for n in row)
    story = " In the loop, one oversized order is refused by the risk check, and the engine is redeployed with the market open."
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{NAME}, {ROLE}. The card is a silicon chip seen from above, drawn as a trading platform: bond pads round its edge, and blocks for a gateway, a risk check, a nine-core matching engine and a ledger, which each order passes through in turn, beside a monitor, a deploy pipeline and the infrastructure it runs on.{story} Status: market open, all systems go. Toolbox: {tools}. Career: Staff Software Engineer at Alpaca, previously Infrastructure Engineer at Monoceros. Off-call: 10 countries, 9000+ anime episodes, world #43 dining, fashion and style.">
  <defs>
    <linearGradient id="namegrad" x1="0" x2="1">
      <stop offset=".6" stop-color="{t['fg']}"/><stop offset="1" stop-color="{t['name2']}"/>
    </linearGradient>
    <linearGradient id="trace" x1="{tx0}" x2="{tx1}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{t['accent']}" stop-opacity="0"/><stop offset=".25" stop-color="{t['accent']}"/>
      <stop offset=".75" stop-color="{t['green']}"/><stop offset="1" stop-color="{t['green']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="pipegrad" x1="0" x2="{w}" y1="0" y2="{h if w < 600 else 0}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{t['accent']}"/><stop offset="1" stop-color="{t['green']}"/>
    </linearGradient>
{chr(10).join(f'    <radialGradient id="pool{k}"><stop offset="0" stop-color="{c}" stop-opacity="{t["tint"]}"/><stop offset=".4" stop-color="{c}" stop-opacity="{t["tint"] * .8:.2f}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>' for k, c in enumerate(t["spectrum"]))}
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
      .scroll {{ animation: scroll 1.9s linear infinite; }}
      .flow {{ animation: flow 1s linear infinite; }}
      .zip {{ animation: zipx 12s linear infinite; }}
      .drift {{ animation: drift0 22s ease-in-out infinite alternate; }}
      .drift.a1 {{ animation-name: drift1; animation-duration: 26s; }}
      .drift.a2 {{ animation-name: drift2; animation-duration: 30s; }}
      .sy {{ animation-duration: {LOOP}s; animation-timing-function: linear; animation-delay: {START}s; animation-iteration-count: infinite; }}
      .hid {{ opacity: 0; }}
      @keyframes rise {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: none; }} }}
      @keyframes ty {{ to {{ fill-opacity: 1; }} }}
      @keyframes pop {{ from {{ opacity: 0; transform: scale(.6); }} to {{ opacity: 1; transform: none; }} }}
      @keyframes ping {{ 0% {{ transform: scale(1); opacity: .6; }} 100% {{ transform: scale(3.2); opacity: 0; }} }}
      @keyframes blink {{ 50% {{ opacity: 0; }} }}
      @keyframes scroll {{ to {{ transform: translateX(-150px); }} }}
      @keyframes flow {{ to {{ stroke-dashoffset: 16; }} }}
      @keyframes drift0 {{ to {{ transform: translate(120px, 40px); }} }}
      @keyframes drift1 {{ to {{ transform: translate(-140px, 60px); }} }}
      @keyframes drift2 {{ to {{ transform: translate(80px, -70px); }} }}
{chr(10).join("      " + c for c in css)}
      @media (prefers-reduced-motion: reduce) {{
        * {{ animation: none !important; }}
        .rise, .pop, .rm {{ opacity: 1 !important; }}
        .ty {{ fill-opacity: 1 !important; }}
        .live {{ display: none; }}
        .gone {{ opacity: 0 !important; }}
      }}
    </style>
  </defs>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="{t['card']}" stroke="{t['border']}"/>
  <g clip-path="url(#clip)">{parts[0]}</g>
  {chr(10).join(parts[1:])}
</svg>
"""


for theme in THEMES:
    for prefix, layout in (("", desktop), ("mobile-", mobile)):
        _uid = 0
        with open(os.path.join(OUT, f"profile-{prefix}{theme}.svg"), "w") as f:
            f.write(card(theme, layout))
print("ok")
