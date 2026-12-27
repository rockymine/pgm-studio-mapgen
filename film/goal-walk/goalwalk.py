#!/usr/bin/env python3
"""A short film of one walk to a goal: the board from above with the player moving, then the player's own eye
along the same walk, with the moment the goal comes into sight marked and the goal checks explained.

    PGM_STUDIO_API=http://localhost:<port>/api film/goal-walk/goalwalk.py film/goal-walk/videos/<name>.json [--out DIR]

Every number comes from the studio: the walk, how far along it each location is and what each sees from
`GET /map/{slug}/goals?stations=1`, its pillars and drops from `GET /map/{slug}/walk`, the checks a goal raised and the
range each is held to from `GET /map/{slug}/preflight`, what each check means from `GET /rules`, and every picture
from `GET /map/{slug}/render/eye`. This script only frames, draws the overlays and joins the pictures with ffmpeg.
The studio is the one `tools/drive.py` resolves and signs in to. The video file states which boards to film;
README.md beside it says how one is written.
"""
import json
import math
import os
import shutil
import subprocess
import sys
import urllib.parse
from io import BytesIO

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools"))
import drive  # noqa: E402

W, H = 1280, 720
FPS = 30                # the film's frame rate
EYE_FPS = 15            # pictures of the eye per second of film; each is shown twice
FOV = 70
FONT_DIR = "/usr/share/fonts/opentype/inter"

SEEN = (52, 208, 88)        # an eye facing the way ahead sees the goal
AROUND = (245, 166, 35)     # only an eye turning round does
HIDDEN = (229, 83, 75)      # nothing on the way to it is clear
INK = (245, 245, 245)
PANEL = (16, 18, 24)

GOAL_RULES = {"monument": ["OB40", "OB41", "OB42", "OB43"], "core": ["OB40", "OB41", "OB42", "OB43"],
              "wool room": ["WL23", "WL24"]}


def font(size, weight="Regular"):
    """Inter, or the font Pillow brings where the machine has no Inter."""
    try:
        return ImageFont.truetype(f"{FONT_DIR}/Inter-{weight}.otf", size)
    except OSError:
        return ImageFont.load_default(size)


def ffmpeg():
    """The machine's ffmpeg, or the one of the package `imageio-ffmpeg`."""
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:
        import imageio_ffmpeg
    except ImportError:
        raise SystemExit("no ffmpeg: install it, or `pip install imageio-ffmpeg`")
    return imageio_ffmpeg.get_ffmpeg_exe()


# ---------------------------------------------------------------- the studio

def get(path, raw=False):
    """One read of the studio, through `drive`'s request layer: found by `GET /api/health`, signed by
    `studio_token`, and asked again after a 429's `Retry-After`."""
    status, payload, _ = drive._exchange("GET", path, None)
    if status >= 300:
        raise SystemExit(f"GET {path}: {status} {payload[:600]}")
    return payload if raw else json.loads(payload)


_rules = None
_preflights = {}


def rule(rule_id):
    """The row of `GET /rules` with this id, or None where the studio has no such rule. Criteria split from one
    rule share its id and its meaning; the list is read once a run."""
    global _rules
    if _rules is None:
        _rules = {entry["rule"]: entry for entry in get("/rules") if "rule" in entry}
    return _rules.get(rule_id)


def preflight(slug):
    """The board's preflight findings, read once a board."""
    if slug not in _preflights:
        _preflights[slug] = get(f"/map/{slug}/preflight")["findings"]
    return _preflights[slug]


def eye_picture(slug, camera, width=W, height=H):
    x, y, z, yaw, pitch, fov = camera
    query = urllib.parse.urlencode({"eye": f"{x:.3f},{y:.3f},{z:.3f}", "yaw": f"{yaw:.2f}",
                                    "pitch": f"{pitch:.2f}", "fov": f"{fov:.1f}", "width": width, "height": height})
    return Image.open(BytesIO(get(f"/map/{slug}/render/eye?{query}", raw=True))).convert("RGB")


def read_goal(segment, aim):
    """The goal and the walk a segment films: `walk` is `attack` (the default), `defend`, or `sky`, the walk
    from the goal out to the nearest open sky."""
    goals = get(f"/map/{segment['slug']}/goals?stations=1&aim={aim}")
    goal = next((g for g in goals if g["name"] == segment["goal"]), None)
    if goal is None:
        raise SystemExit(f"{segment['slug']} has no goal named {segment['goal']!r}: {[g['name'] for g in goals]}")
    kind = segment.get("walk", "attack")
    if kind == "sky":
        steps = goal.get("skyWay") or []
        if not steps:
            raise SystemExit(f"{segment['goal']} has no walk to open sky")
        return goal, {"team": goal["owner"], "attacks": False, "length": goal["skyWalk"], "stations": steps,
                      "seenAhead": None, "seenTurningRound": None, "sky": True}
    journeys = goal["journeys"]
    journey = next((j for j in journeys if j["team"] == segment.get("team")), None) \
        or next(j for j in journeys if j["attacks"] == (kind == "attack"))
    return goal, journey


def measured_here(goal, rule_id):
    """The number the goals read states for `goal` under `rule_id`, the one a finding of that rule measures."""
    attacker = next((j for j in goal["journeys"] if j["attacks"]), None)
    return {"OB40": goal["skyWalk"], "WL24": goal["skyWalk"], "OB41": goal["seenFrom"],
            "OB42": None if attacker is None else (attacker["seenAhead"] if attacker["seenAhead"] is not None else 1),
            "WL23": sum(1 for face in goal.get("faces") or [] if face["onVoid"])}.get(rule_id)


def read_findings(segment, goal):
    """The findings raised on `goal`, and what each of its kind's rules means. A finding is the goal's when its
    `subjects` name the goal and its `measured` value is the one the goals read states for it, which tells two
    mirrored goals of one name apart wherever their numbers differ."""
    rules = [r for r in GOAL_RULES.get(goal["kind"], []) if rule(r)]

    def ours(finding):
        if goal["name"] not in (finding.get("subjects") or []):
            return False
        value = (finding.get("measured") or {}).get("value")
        here = measured_here(goal, finding.get("rule"))
        return value is None or here is None or abs(value - here) < 1e-3

    raised = [f for f in preflight(segment["slug"]) if f.get("rule") in rules and ours(f)]
    return raised, {r: rule(r)["means"] for r in rules}


def held_to(slug, rule_id):
    """The range a rule holds its number to, `(low, high)`, from any finding of it on the board; the studio
    states a rule's range on the findings it raises and nowhere else, so a board raising none has no range."""
    for finding in preflight(slug):
        if finding.get("rule") == rule_id and finding.get("measured"):
            return finding["measured"].get("low"), finding["measured"].get("high")
    return None


# ---------------------------------------------------------------- the camera

def lens(camera):
    x, y, z, yaw, pitch, fov = camera
    a, p = math.radians(yaw), math.radians(pitch)
    forward = (-math.sin(a) * math.cos(p), -math.sin(p), math.cos(a) * math.cos(p))
    right = (-math.cos(a), 0.0, -math.sin(a))
    up = (right[1] * forward[2] - right[2] * forward[1],
          right[2] * forward[0] - right[0] * forward[2],
          right[0] * forward[1] - right[1] * forward[0])
    if up[1] < 0:
        up = tuple(-c for c in up)
    return forward, right, up, math.tan(math.radians(fov) / 2)


def project(camera, point, width=W, height=H):
    """The pixel `point` lands on in the eye's picture, as the studio's renderer draws it; None behind the eye."""
    forward, right, up, half = lens(camera)
    d = (point[0] - camera[0], point[1] - camera[1], point[2] - camera[2])
    depth = sum(d[i] * forward[i] for i in range(3))
    if depth <= 0.05:
        return None
    sideways = sum(d[i] * right[i] for i in range(3)) / depth
    lift = sum(d[i] * up[i] for i in range(3)) / depth
    return ((sideways / half + 1) / 2 * width, (1 - lift / (half * height / width)) / 2 * height, depth)


def yaw_to(dx, dz):
    return math.degrees(math.atan2(-dx, dz))


def overhead(points, ground):
    """A camera straight above that frames `points` (x, z), the longer side across the picture."""
    xs, zs = [p[0] for p in points], [p[1] for p in points]
    margin = 14
    min_x, max_x, min_z, max_z = min(xs) - margin, max(xs) + margin, min(zs) - margin, max(zs) + margin
    across_z = (max_z - min_z) >= (max_x - min_x)
    yaw = -90.0 if across_z else 180.0          # -90: south to the right, east up; 180: east right, north up
    wide, high = (max_z - min_z, max_x - min_x) if across_z else (max_x - min_x, max_z - min_z)
    fov = 35.0
    half = math.tan(math.radians(fov) / 2)
    distance = max(wide / 2 / half, high / 2 / (half * H / W)) * 1.08
    return ((min_x + max_x) / 2, ground + distance, (min_z + max_z) / 2, yaw, 90.0, fov)


# ---------------------------------------------------------------- the walk

def block_span(first, last):
    """Where the blocks `first..last` stand in space: from `first` to one past `last`. PGM counts a block by its
    centre, so block n fills n to n + 1 and is tested at n + 0.5; a region's `max` is one past its last block.
    The goals read states its boxes and locations as blocks and serves no edge or centre, so this is the one
    place a block becomes a coordinate."""
    return first, last + 1


def centre(block):
    low, high = block_span(block, block)
    return (low + high) / 2


def place_of(step):
    """Where the player stands at a location of a walk, as block `(x, y, z)`, the feet in block y."""
    x, y, z = step["at"]
    return x, y, z


class Walk:
    def __init__(self, steps, length, steepest=None):
        self.steps = steps
        self.steepest = steepest
        self.places = [place_of(s) for s in steps]
        self.points = [(centre(x), y, centre(z)) for x, y, z in self.places]
        self.length = float(length)
        self.dist = [s["along"] * self.length for s in steps]
        self.grade = [s["grade"] for s in steps]
        n = len(steps)
        # stairs are smoothed; a pillar or a drop is not, so the eye never passes through what it climbs past
        self.feet = []
        for i in range(n):
            near = [self.points[j][1] for j in range(max(0, i - 3), min(n, i + 4))
                    if abs(self.points[j][1] - self.points[i][1]) <= 2]
            self.feet.append(sum(near) / len(near))
        self.heading = []
        for i in range(n):
            vx = vz = 0.0
            for j in range(max(0, i - 6), min(n, i + 7)):
                a = math.radians(steps[j]["facing"])
                vx += -math.sin(a)
                vz += math.cos(a)
            self.heading.append(yaw_to(vx, vz))

    def index(self, s):
        s = max(0.0, min(s, self.length))
        lo, hi = 0, len(self.dist) - 1
        while lo < hi - 1:
            mid = (lo + hi) // 2
            if self.dist[mid] <= s:
                lo = mid
            else:
                hi = mid
        span = self.dist[hi] - self.dist[lo]
        return lo, hi, 0.0 if span == 0 else (s - self.dist[lo]) / span

    def at(self, s):
        lo, hi, f = self.index(s)
        a, b = self.points[lo], self.points[hi]
        feet = self.feet[lo] + (self.feet[hi] - self.feet[lo]) * f
        ya, yb = self.heading[lo], self.heading[hi]
        turn = (yb - ya + 180) % 360 - 180
        return (a[0] + (b[0] - a[0]) * f, feet, a[2] + (b[2] - a[2]) * f, ya + turn * f), (lo if f < 0.5 else hi)

    def first(self, key):
        return next((i for i, s in enumerate(self.steps) if s[key]), None)


def grade_colour(degrees):
    """Level ground grey, a climb yellow to red by 45 degrees, a descent blue."""
    if degrees <= -8:
        return (70, 140, 230)
    if degrees < 8:
        return (120, 124, 136)
    t = min(1.0, (degrees - 8) / 37)
    return (250, int(220 - 160 * t), int(70 - 30 * t))


def grade_words(degrees):
    if degrees >= 1:
        return f"grade {degrees}\u00b0 up"
    if degrees <= -1:
        return f"grade {-degrees}\u00b0 down"
    return "level"


def state_colour(step):
    return SEEN if step["seenAhead"] else AROUND if step["seenTurningRound"] else HIDDEN


# ---------------------------------------------------------------- drawing

def text_box(draw, xy, text, size=26, weight="SemiBold", fill=INK, back=PANEL, alpha=210, pad=10, anchor="la"):
    f = font(size, weight)
    box = draw.textbbox(xy, text, font=f, anchor=anchor)
    draw.rounded_rectangle((box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad), radius=8, fill=back + (alpha,))
    draw.text(xy, text, font=f, fill=fill, anchor=anchor)
    return box


def wrap(text, f, width):
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if line and f.getlength(trial) > width:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line] if line else lines


def caption(draw, lines):
    if not lines:
        return
    f = font(28, "Medium")
    height = 26 + 40 * len(lines)
    draw.rectangle((0, H - height, W, H), fill=PANEL + (200,))
    for k, line in enumerate(lines):
        draw.text((W / 2, H - height + 20 + 40 * k), line, font=f, fill=INK, anchor="ma")


def dashed(draw, a, b, fill, width, dash=9):
    length = math.hypot(b[0] - a[0], b[1] - a[1])
    if length == 0:
        return
    k = 0.0
    while k < length:
        e = min(k + dash, length)
        draw.line((a[0] + (b[0] - a[0]) * k / length, a[1] + (b[1] - a[1]) * k / length,
                   a[0] + (b[0] - a[0]) * e / length, a[1] + (b[1] - a[1]) * e / length), fill=fill, width=width)
        k += dash * 2


def trail(draw, walk, upto, to_pixel, width=5, edge=None):
    upto = min(upto + 1, len(walk.points))
    if edge is not None:
        for i in range(1, upto):
            a, b = to_pixel(walk.points[i - 1]), to_pixel(walk.points[i])
            draw.line((a[0], a[1], b[0], b[1]), fill=edge + (255,), width=width + 6)
    for i in range(1, upto):
        a, b = to_pixel(walk.points[i - 1]), to_pixel(walk.points[i])
        colour = state_colour(walk.steps[i]) + (255,)
        if walk.steps[i]["roofed"]:
            dashed(draw, a, b, colour, width, dash=4)
        else:
            draw.line((a[0], a[1], b[0], b[1]), fill=colour, width=width)


def goal_spans(goal):
    """The goal's box in space, one `(low, high)` per axis."""
    b = goal["box"]
    return [block_span(b[axis], b[axis + 3]) for axis in range(3)]


def goal_middle(goal):
    return tuple((low + high) / 2 for low, high in goal_spans(goal))


def box_corners(goal):
    xs, ys, zs = goal_spans(goal)
    return [(x, y, z) for x in xs for y in ys for z in zs]


def mark_goal_overhead(draw, goal, to_pixel, label):
    pixels = [to_pixel(c) for c in box_corners(goal)]
    xs, ys = [p[0] for p in pixels], [p[1] for p in pixels]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    r = max(14, (max(xs) - min(xs)) / 2 + 8, (max(ys) - min(ys)) / 2 + 8)
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, 255), width=4)
    text_box(draw, (cx, cy - r - 12), label, size=20, anchor="md")


def player_dot(draw, at, yaw, to_pixel, camera_yaw, radius=9, cone=46, fill=(255, 255, 255)):
    px = to_pixel((at[0], at[1], at[2]))
    # the view cone, drawn in the overhead picture's own turn
    a = math.radians(yaw)
    for side in (-FOV / 2, FOV / 2):
        s = math.radians(yaw + side)
        tip = to_pixel((at[0] - math.sin(s) * 7, at[1], at[2] + math.cos(s) * 7))
        dx, dy = tip[0] - px[0], tip[1] - px[1]
        n = math.hypot(dx, dy) or 1
        draw.line((px[0], px[1], px[0] + dx / n * cone, px[1] + dy / n * cone), fill=(255, 255, 255, 200), width=2)
    draw.ellipse((px[0] - radius, px[1] - radius, px[0] + radius, px[1] + radius), fill=fill + (255,),
                 outline=(0, 0, 0, 255), width=2)


def legend(draw, y, ways=()):
    x = 24
    for colour, words in ((SEEN, "seen ahead"), (AROUND, "seen turning round"), (HIDDEN, "hidden")):
        draw.line((x, y, x + 34, y), fill=colour + (255,), width=6)
        text_box(draw, (x + 44, y), words, size=18, weight="Medium", anchor="lm", pad=5, alpha=150)
        x += 60 + font(18, "Medium").getlength(words)
    dashed(draw, (x, y), (x + 34, y), INK + (255,), 5, dash=4)
    text_box(draw, (x + 44, y), "under a roof", size=18, weight="Medium", anchor="lm", pad=5, alpha=150)
    for k, way in enumerate(ways):
        row = y + 38 * (k + 1)
        draw.line((24, row, 58, row), fill=way.edge + (255,), width=11)
        draw.line((24, row, 58, row), fill=(150, 150, 150, 255), width=5)
        text_box(draw, (68, row), way.title, size=18, weight="Medium", anchor="lm", pad=5, alpha=170)


# ---------------------------------------------------------------- the parts

AIMS = {
    "travel": ("the shortest way, building up where shorter", (255, 255, 255)),
    "reach": ("the way placing the fewest blocks", (0, 190, 255)),
    "comfort": ("the way keeping off the edges", (255, 120, 220)),
}
HALF_W, HALF_H = 640, 360       # one walk's picture when two are shown side by side
HALF_Y = 150


class Way:
    """One walk to the goal: the journey the goals read answers for one aim, and the steps along it that the
    walk read names as more than a plain walk, keyed by the cell they land on."""

    def __init__(self, segment, aim):
        self.aim = aim
        self.goal, self.journey = read_goal(segment, aim)
        climb = self.journey.get("climb")
        self.walk = Walk(self.journey["stations"], self.journey["length"], climb and climb["degrees"])
        self.title, self.edge = AIMS[aim]
        (fx, fy, fz), (tx, ty, tz) = self.walk.places[0], self.walk.places[-1]
        moves = get(f"/map/{segment['slug']}/walk?from={fx},{fz},{fy}&to={tx},{tz},{ty}&aim={aim}")
        self.moves = {(step["x"], step["z"]): step for step in moves.get("steps", [])}


class Segment:
    def __init__(self, video, spec, work):
        self.spec = spec
        self.slug = spec["slug"]
        self.work = work
        aim = spec.get("aim", video.get("aim", "reach"))
        self.ways = [Way(spec, aim)]
        compare = spec.get("compare", video.get("compare"))
        if compare and compare != aim:
            self.ways.append(Way(spec, compare))
        main = self.ways[0]
        self.goal, self.journey, self.walk = main.goal, main.journey, main.walk
        self.raised, self.means = read_findings(spec, self.goal)
        self.team = spec.get("teamLabel", self.journey["team"].replace("-team", "").capitalize())
        self.label = spec.get("label", self.goal["name"])
        self.kind = spec.get("walk", "attack")
        self.doing = (f"walking out of {self.label} to the nearest open sky" if self.kind == "sky"
                      else f"walking to {self.label}")
        points = [p for way in self.ways for p in way.walk.points]
        ground = sorted(p[1] for p in points)[len(points) // 2]
        corners = [(c[0], c[2]) for c in box_corners(self.goal)]
        self.top = overhead([(p[0], p[2]) for p in points] + corners, ground)
        self.top_image = eye_picture(self.slug, self.top)
        self.speed = spec.get("speed", video.get("speed", 8.0))
        # where the walks part: the first location they do not share
        self.split = None
        if len(self.ways) > 1:
            a, b = self.ways[0].walk.steps, self.ways[1].walk.steps
            same = next((i for i in range(min(len(a), len(b))) if place_of(a[i]) != place_of(b[i])),
                        min(len(a), len(b)))
            if same < max(len(a), len(b)):
                self.split = self.walk.dist[max(same - 1, 0)]

    def to_top(self, point):
        p = project(self.top, point)
        return (p[0], p[1]) if p else (-100, -100)

    def notes_at(self, share):
        """The captions the video file states for this share of the walk."""
        lines = []
        for note in self.spec.get("notes", []):
            if note["from"] <= share < note.get("to", note["from"] + 0.12):
                lines = note["text"]
        return lines

    def edges(self):
        return [way.edge if len(self.ways) > 1 else None for way in self.ways]

    # -- title card
    def title_frames(self, emit, seconds=4.0):
        image = Image.new("RGB", (W, H), PANEL)
        draw = ImageDraw.Draw(image, "RGBA")
        draw.text((80, 150), self.spec.get("board", self.slug), font=font(30, "Medium"), fill=(170, 175, 190))
        draw.text((80, 200), self.label, font=font(64, "Bold"), fill=INK)
        kind = self.goal["kind"]
        walked = ("walked out of to the nearest open sky" if self.kind == "sky" else
                  f"walked to by team {self.journey['team'].replace('-team', '')}"
                  + (" defending it" if self.kind == "defend" else ""))
        draw.text((80, 290), f"a {kind} of team {self.goal['owner'].replace('-team', '')}, {walked}",
                  font=font(30, "Regular"), fill=(200, 204, 214))
        verdict = self.spec.get("verdict")
        if verdict:
            colour = SEEN if verdict == "fine" else HIDDEN
            text_box(draw, (80, 380), f"Author's verdict: {verdict}", size=30, weight="Bold", back=colour, alpha=255)
        y = 470
        for line in self.spec.get("intro", []):
            draw.text((80, y), line, font=font(28, "Regular"), fill=INK)
            y += 42
        for _ in range(int(seconds * FPS)):
            emit(image)

    # -- from above
    def overhead_frames(self, emit):
        longest = max(way.walk.length for way in self.ways)
        seconds = min(12.0, max(6.0, longest / 22))
        count = int(seconds * FPS)
        hold = int(2.0 * FPS)
        target = goal_middle(self.goal)
        for k in range(count + hold):
            s = longest * min(1.0, k / count)
            image = self.top_image.copy()
            draw = ImageDraw.Draw(image, "RGBA")
            placed = []
            for way, edge in zip(self.ways, self.edges()):
                at, i = way.walk.at(s)
                trail(draw, way.walk, i, self.to_top, edge=edge)
                placed.append((way, at, i))
            mark_goal_overhead(draw, self.goal, self.to_top, self.label)
            self.mark_climb(draw, s)
            start = self.to_top(self.walk.points[0])
            if self.kind != "sky":
                text_box(draw, (start[0], start[1] + 22), f"{self.team} spawn", size=20, anchor="ma")
            else:
                end = self.to_top(self.walk.points[-1])
                text_box(draw, (end[0], end[1] + 22), "open sky", size=20, anchor="ma")
            for way, at, i in placed:
                step = way.walk.steps[i]
                if step["seenTurningRound"]:
                    p, g = self.to_top((at[0], at[1] + 1.62, at[2])), self.to_top(target)
                    draw.line((p[0], p[1], g[0], g[1]), fill=state_colour(step) + (230,), width=3)
            for way, at, i in reversed(placed):
                player_dot(draw, at, at[3], self.to_top, self.top[3], fill=way.edge)
            text_box(draw, (24, 24), f"From above  ·  {self.team} {self.doing.replace('walking', 'walks', 1)}", size=26)
            text_box(draw, (24, 76), f"{min(s, self.walk.length):.0f} of {self.walk.length:.0f} blocks", size=22,
                     weight="Medium")
            legend(draw, 132, self.ways if len(self.ways) > 1 else ())
            default = (["The two walks part where the white and the blue edge split.",
                        "Each is coloured by what a player standing on it can see of the goal."]
                       if self.split is not None else
                       ["Both kinds of walk take the same way here.",
                        "Coloured by what a player standing there can see of the goal."]
                       if len(self.ways) > 1 else
                       ["The walk the goal checks take: the way from the spawn placing the fewest blocks.",
                        "Coloured by what a player standing there can see of the goal."])
            if self.kind == "sky" and self.split is None:
                default = ["The walk OB40 measures: from the goal to the nearest ground under open sky.",
                           "Open sky is the first location with nothing over it, however deep it lies."]
            caption(draw, self.notes_at(s / max(self.walk.length, 1)) or default)
            emit(image)

    def climb_span(self):
        """The first and last location of the way's steepest climb, as the goals read names it, or None."""
        climb = self.journey.get("climb")
        if not climb:
            return None
        places = self.walk.places
        start, end = tuple(climb["from"]), tuple(climb["to"])
        if start not in places or end not in places:
            return None
        return places.index(start), places.index(end)

    def mark_climb(self, draw, s):
        """Rings the steepest climb from above once the player has reached it."""
        span = self.climb_span()
        if span is None or self.walk.dist[span[0]] > s:
            return
        a, b = span
        for i in range(a + 1, b + 1):
            p, q = self.to_top(self.walk.points[i - 1]), self.to_top(self.walk.points[i])
            draw.line((p[0], p[1], q[0], q[1]), fill=(255, 255, 255, 140), width=16)
        top = self.to_top(self.walk.points[b])
        degrees = self.journey["climb"]["degrees"]
        text_box(draw, (top[0] + 16, top[1]), f"steepest climb {degrees}\u00b0, up {self.walk.places[b][1] - self.walk.places[a][1]}",
                 size=18, weight="Bold", back=grade_colour(degrees), fill=PANEL, anchor="lm", pad=6)

    # -- the steep stretch, from the side
    def steep_stretch(self, steepest=30):
        """The way's steepest climb as the goals read names it, as first and last location, where it is
        `steepest` degrees or more; a gentler climb is not worth a view from the side."""
        if (self.journey.get("climb") or {"degrees": 0})["degrees"] < steepest:
            return None
        return self.climb_span()

    def side_camera(self, a, b, flip=False):
        """A camera off to the side of the stretch, on the side the way came up from (the other with `flip`),
        looking at its middle, and the compass side it stands on."""
        points = self.walk.points[a:b + 1]
        mid = tuple(sum(p[c] for p in points) / len(points) for c in range(3))
        dx, dz = points[-1][0] - points[0][0], points[-1][2] - points[0][2]
        n = math.hypot(dx, dz) or 1.0
        perp = (-dz / n, dx / n)
        below = [p for p in self.walk.points[:a] if p[1] < points[0][1] + 2] or self.walk.points[:1]
        bx = sum(p[0] for p in below) / len(below) - mid[0]
        bz = sum(p[2] for p in below) / len(below) - mid[2]
        if (perp[0] * bx + perp[1] * bz < 0) != flip:
            perp = (-perp[0], -perp[1])
        span = max(math.dist(points[0], points[-1]), 12)
        out = span * 1.3 + 10
        eye = (mid[0] + perp[0] * out - dx / n * 4, mid[1] + span * 0.35 + 6, mid[2] + perp[1] * out - dz / n * 4)
        yaw = yaw_to(mid[0] - eye[0], mid[2] - eye[2])
        pitch = math.degrees(math.atan2(eye[1] - mid[1], math.hypot(mid[0] - eye[0], mid[2] - eye[2])))
        side = (("east" if perp[0] > 0 else "west") if abs(perp[0]) >= abs(perp[1])
                else ("south" if perp[1] > 0 else "north"))
        return (eye[0], eye[1], eye[2], yaw, pitch, 60.0), side

    def side_frames(self, emit, seconds=6.0):
        """The way's steepest climb seen from either side, the player climbing it, its grade beside it.
        Both sides are shown because a stair cut into the far face is hidden from the near one."""
        if self.kind == "sky" or (stretch := self.steep_stretch()) is None:
            return
        for flip in (False, True):
            self.side_view(emit, *stretch, flip, seconds)

    def side_view(self, emit, a, b, flip, seconds):
        camera, side = self.side_camera(a, b, flip)
        path = os.path.join(self.work, f"side-{side}.png")
        if os.path.exists(path):
            picture = Image.open(path).convert("RGB")
        else:
            os.makedirs(self.work, exist_ok=True)
            picture = eye_picture(self.slug, camera)
            picture.save(path)
        walk = self.walk
        rise = walk.places[b][1] - walk.places[a][1]
        run = walk.dist[b] - walk.dist[a]
        degrees = self.journey["climb"]["degrees"]
        on = lambda point: project(camera, (point[0], point[1] + 0.1, point[2]))
        count = int(seconds * FPS)
        for k in range(count + FPS):
            image = picture.copy()
            draw = ImageDraw.Draw(image, "RGBA")
            for i in range(max(1, a - 20), min(len(walk.points), b + 21)):
                p, q = on(walk.points[i - 1]), on(walk.points[i])
                if p is None or q is None:
                    continue
                inside = a < i <= b
                draw.line((p[0], p[1], q[0], q[1]), fill=(0, 0, 0, 200), width=9 if inside else 5)
                draw.line((p[0], p[1], q[0], q[1]), fill=grade_colour(walk.grade[i - 1]) + (255,), width=5 if inside else 3)
            s = walk.dist[a] + (walk.dist[b] - walk.dist[a]) * min(1.0, k / count)
            at, i = walk.at(s)
            if (dot := on((at[0], at[1], at[2]))) is not None:
                head = on((at[0], at[1] + 1.8, at[2]))
                draw.line((dot[0], dot[1], head[0], head[1]), fill=(255, 255, 255, 255), width=5)
                draw.ellipse((head[0] - 6, head[1] - 6, head[0] + 6, head[1] + 6), fill=(255, 255, 255, 255))
            text_box(draw, (24, 24), f"From the {side}  ·  the steepest climb of {self.team}'s way", size=26)
            text_box(draw, (24, 78), f"{rise} blocks up over {run:.0f} blocks of way, graded {degrees}\u00b0", size=22,
                     weight="Medium")
            grade = walk.grade[i]
            text_box(draw, (24, 128), grade_words(grade), size=22, weight="Bold", back=grade_colour(grade),
                     fill=PANEL if grade >= 8 else INK)
            a_at, b_at = walk.places[a], walk.places[b]
            caption(draw, [
                f"From ({a_at[0]}, {a_at[1]}, {a_at[2]}) to ({b_at[0]}, {b_at[1]}, {b_at[2]}):",
                "the way drawn by its grade over the blocks, whether they hide it or not."])
            emit(image)

    # -- the player's eye
    def eye_camera(self, way, s, end_turn=0.0):
        at, i = way.walk.at(s)
        yaw, pitch = at[3], 4.0
        if end_turn > 0:
            target = goal_middle(self.goal)
            eye_y = at[1] + 1.62
            want = yaw_to(target[0] - at[0], target[2] - at[2])
            want_pitch = -math.degrees(math.atan2(target[1] - eye_y, math.hypot(target[0] - at[0], target[2] - at[2])))
            turn = (want - yaw + 180) % 360 - 180
            yaw += turn * end_turn
            pitch += (max(-40, min(40, want_pitch)) - pitch) * end_turn
        return (at[0], at[1] + 1.62, at[2], yaw, pitch, FOV), i

    def picture(self, way, k, camera, width, height):
        folder = os.path.join(self.work, "eye" if width == W else f"eye-{way.aim}")
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, f"{k:05d}.png")
        if os.path.exists(path):
            return Image.open(path).convert("RGB")
        picture = eye_picture(self.slug, camera, width, height)
        picture.save(path)
        return picture

    def eye_frames(self, emit, minimap):
        turn = int(1.5 * EYE_FPS)
        hold = int(1.5 * EYE_FPS)
        counts = [int(way.walk.length / self.speed * EYE_FPS) for way in self.ways]
        total = max(counts) + turn + hold
        parted_at = None
        for k in range(total):
            states = []
            for way, count in zip(self.ways, counts):
                s = way.walk.length * min(1.0, k / max(count, 1))
                # a monument is turned to at the end; a wool room is already ahead, through its door
                end_turn = 0.0 if k <= count or self.goal["kind"] == "wool room" or self.kind == "sky" \
                    else min(1.0, (k - count) / turn)
                camera, i = self.eye_camera(way, s, end_turn)
                states.append((way, s, camera, i))
            s_main = states[0][1]
            if self.split is None or s_main < self.split:
                way, s, camera, i = states[0]
                image = self.picture(way, k, camera, W, H).copy()
                draw = ImageDraw.Draw(image, "RGBA")
                step = way.walk.steps[i]
                self.mark_goal_in_eye(draw, camera, step, (0, 0, W, H))
                self.hud(draw, image, step, s, i, minimap, camera)
            else:
                parted_at = k if parted_at is None else parted_at
                image = Image.new("RGB", (W, H), PANEL)
                draw = ImageDraw.Draw(image, "RGBA")
                for n, (way, s, camera, i) in enumerate(states):
                    self.half(image, draw, n, way, s, camera, i, k)
                lines = ["The walks part here."] if k - parted_at < 2 * EYE_FPS else \
                    self.notes_at(s_main / max(self.walk.length, 1))
                caption(draw, lines)
            for _ in range(FPS // EYE_FPS):
                emit(image)
            if k % 60 == 0:
                print(f"    eye {k}/{total}", flush=True)

    def half(self, image, draw, n, way, s, camera, i, k):
        x0 = n * HALF_W
        image.paste(self.picture(way, k, camera, HALF_W, HALF_H), (x0, HALF_Y))
        step = way.walk.steps[i]
        self.mark_goal_in_eye(draw, camera, step, (x0, HALF_Y, HALF_W, HALF_H), small=True)
        draw.rectangle((x0 + 2, HALF_Y, x0 + HALF_W - 2, HALF_Y + HALF_H), outline=way.edge + (255,), width=4)
        text_box(draw, (x0 + 20, 22), way.title, size=20, back=(40, 44, 56), pad=7)
        status, colour = status_of(step)
        text_box(draw, (x0 + 20, 70), status, size=22, weight="Bold", back=colour, alpha=235, pad=7)
        sky = "under a roof" if step["roofed"] else "open sky"
        box = text_box(draw, (x0 + 20, 112), sky, size=18, weight="Medium", back=(70, 70, 80) if step["roofed"] else (40, 110, 190), pad=6)
        grade = way.walk.grade[i]
        box = text_box(draw, (box[2] + 22, 112), grade_words(grade), size=18, weight="Bold",
                       back=grade_colour(grade), fill=PANEL if grade >= 8 else INK, pad=6)
        if move := move_of(way, i):
            text_box(draw, (box[2] + 22, 112), move, size=18, weight="Bold", back=(150, 90, 20), pad=6)
        self.bar(draw, way.walk, s, x0 + 30, x0 + HALF_W - 30, HALF_Y + HALF_H + 40)

    def mark_goal_in_eye(self, draw, camera, step, view, small=False):
        x0, y0, width, height = view
        colour = state_colour(step) if step["seenTurningRound"] else (220, 220, 220)
        middle = project(camera, goal_middle(self.goal), width, height)
        pixels = [p for p in (project(camera, c, width, height) for c in box_corners(self.goal)) if p is not None]
        if middle is not None and pixels:
            xs, ys = [p[0] for p in pixels], [p[1] for p in pixels]
            left, right = max(min(xs) - 6, 4), min(max(xs) + 6, width - 4)
            top, bottom = max(min(ys) - 6, 4), min(max(ys) + 6, height - 4)
            if right > left and bottom > top and right > 0 and left < width and bottom > 0 and top < height:
                box = (x0 + left, y0 + top, x0 + right, y0 + bottom)
                if step["seenTurningRound"]:
                    draw.rectangle(box, outline=colour + (255,), width=3 if small else 4)
                else:
                    for a, b in (((box[0], box[1]), (box[2], box[1])), ((box[2], box[1]), (box[2], box[3])),
                                 ((box[2], box[3]), (box[0], box[3])), ((box[0], box[3]), (box[0], box[1]))):
                        dashed(draw, a, b, colour + (230,), 3, dash=8)
                to_go = (1 - step["along"]) * self.journey["length"]
                words = f"{self.label}  {to_go:.0f} blocks of way" + ("" if step["seenTurningRound"] else "  (behind blocks)")
                floor = y0 + (24 if small else 190)
                text_box(draw, ((box[0] + box[2]) / 2, max(box[1] - 10, floor)), words, size=16 if small else 18,
                         anchor="md", pad=5)
                return
        # off the picture: an arrow at the edge, pointing the way the goal lies
        target = goal_middle(self.goal)
        _, right, _, _ = lens(camera)
        side = 1 if (target[0] - camera[0]) * right[0] + (target[2] - camera[2]) * right[2] >= 0 else -1
        x = x0 + (width - 50 if side > 0 else 50)
        y = y0 + height / 2
        tip = x + 24 * side
        draw.polygon([(tip, y), (x - 8 * side, y - 20), (x - 8 * side, y + 20)], fill=colour + (230,))
        text_box(draw, (x - 16 * side, y + 36), self.label, size=16, anchor="ra" if side > 0 else "la", pad=5)

    def bar(self, draw, walk, s, left, right, bar_y):
        share = s / max(walk.length, 1)
        draw.rounded_rectangle((left - 12, bar_y - 30, right + 12, bar_y + 58), radius=8, fill=PANEL + (190,))
        for j in range(1, len(walk.steps)):
            a = left + (right - left) * walk.dist[j - 1] / max(walk.length, 1)
            b = left + (right - left) * walk.dist[j] / max(walk.length, 1)
            draw.rectangle((a, bar_y - 6, b + 1, bar_y + 6), fill=state_colour(walk.steps[j]) + (255,))
            draw.rectangle((a, bar_y + 9, b + 1, bar_y + 17), fill=grade_colour(walk.grade[j - 1]) + (255,))
        late = held_to(self.slug, "OB42") if self.goal["kind"] != "wool room" and self.kind == "attack" else None
        if late and late[1] is not None:
            limit = left + (right - left) * late[1]
            draw.line((limit, bar_y - 16, limit, bar_y + 16), fill=(255, 255, 255, 255), width=3)
            draw.text((limit, bar_y - 18), f"{round(late[1] * 100)} %: OB42's limit", font=font(15, "Medium"),
                      fill=INK, anchor="md")
        cursor = left + (right - left) * share
        draw.polygon([(cursor, bar_y + 20), (cursor - 8, bar_y + 34), (cursor + 8, bar_y + 34)], fill=(255, 255, 255, 255))
        draw.text((left, bar_y - 18), f"{s:.0f} / {walk.length:.0f} blocks", font=font(15, "Medium"), fill=INK, anchor="ld")
        steepest = "" if walk.steepest is None else f", steepest climb {walk.steepest}\u00b0"
        draw.text((left, bar_y + 54), f"lower strip: grade of the way ahead{steepest}",
                  font=font(14, "Medium"), fill=(200, 204, 214), anchor="ld")

    def hud(self, draw, image, step, s, i, minimap, camera):
        walk = self.walk
        share = s / max(walk.length, 1)
        text_box(draw, (24, 24), f"{self.team}'s eye  ·  {self.doing}", size=24)
        status, colour = status_of(step)
        text_box(draw, (24, 78), status, size=30, weight="Bold", back=colour, alpha=235)
        sky = "under a roof" if step["roofed"] else "open sky"
        box = text_box(draw, (24, 136), sky, size=22, weight="Medium", back=(70, 70, 80) if step["roofed"] else (40, 110, 190))
        grade = walk.grade[i]
        box = text_box(draw, (box[2] + 30, 136), grade_words(grade), size=22, weight="Bold",
                       back=grade_colour(grade), fill=PANEL if grade >= 8 else INK)
        if move := move_of(self.ways[0], i):
            text_box(draw, (box[2] + 30, 136), move, size=22, weight="Bold", back=(150, 90, 20))

        # the minimap, top right
        mw, mh = minimap.size
        mx, my = W - mw - 20, 20
        image.paste(minimap, (mx, my))
        scale = mw / W

        def to_mini(point):
            p = self.to_top(point)
            return (mx + p[0] * scale, my + p[1] * scale)
        for way, edge in zip(self.ways, self.edges()):
            if way is not self.ways[0]:
                trail(draw, way.walk, len(way.walk.steps), to_mini, width=2, edge=edge)
        trail(draw, walk, i, to_mini, width=3, edge=self.edges()[0])
        at, _ = walk.at(s)
        g = to_mini(goal_middle(self.goal))
        draw.ellipse((g[0] - 7, g[1] - 7, g[0] + 7, g[1] + 7), outline=(255, 255, 255, 255), width=3)
        player_dot(draw, (at[0], at[1], at[2]), camera[3], to_mini, self.top[3], radius=5, cone=20)
        draw.rectangle((mx, my, mx + mw, my + mh), outline=(255, 255, 255, 200), width=2)

        lines = self.notes_at(share)
        bar_y = H - (26 + 40 * len(lines)) - 78 if lines else H - 78
        self.bar(draw, walk, s, 40, W - 40, bar_y)
        caption(draw, lines)

    # -- what the checks say
    def verdict_frames(self, emit, seconds=9.0):
        goal, journey = self.goal, self.journey
        image = Image.new("RGB", (W, H), PANEL)
        draw = ImageDraw.Draw(image, "RGBA")
        draw.text((80, 60), f"{self.label}: what the goal checks measure", font=font(40, "Bold"), fill=INK)
        raised = {f.get("rule") for f in self.raised}
        rows = []
        pct = lambda v: "never" if v is None else f"{round(v * 100)} %"
        if goal["kind"] == "wool room":
            faces = sum(1 for f in goal.get("faces") or [] if f["onVoid"])
            rows.append(("WL24", "walk to open sky", "none" if goal["skyWalk"] is None else f"{goal['skyWalk']} blocks"))
            rows.append(("WL23", "faces on the void", f"{faces} of 4"))
        else:
            roofed = goal["roof"] is not None
            rows.append(("OB40", "walk to open sky", "none" if goal["skyWalk"] is None else f"{goal['skyWalk']} blocks"))
            rows.append(("OB41", "seen from the ground around", pct(goal["seenFrom"])))
            attacker = next((j for j in goal["journeys"] if j["attacks"]), journey)
            rows.append(("OB42", f"{attacker['team'].replace('-team', '')} first sees it ahead", pct(attacker["seenAhead"])))
            rows.append(("OB43", "roof and ways in", f"{'roofed' if roofed else 'open'}, {len(goal['ways'])} in"))
        y = 150
        draw.text((80, y), "check", font=font(22, "SemiBold"), fill=(150, 155, 170))
        draw.text((200, y), "what is measured", font=font(22, "SemiBold"), fill=(150, 155, 170))
        draw.text((520, y), "here", font=font(22, "SemiBold"), fill=(150, 155, 170))
        draw.text((700, y), "raised when", font=font(22, "SemiBold"), fill=(150, 155, 170))
        y += 44
        means = font(17, "Regular")
        for rule, what, value in rows:
            if rule not in self.means:
                continue
            hit = rule in raised
            colour = HIDDEN if hit else SEEN
            draw.rounded_rectangle((70, y - 6, 180, y + 34), radius=6, fill=colour + (255,))
            draw.text((125, y + 14), rule, font=font(22, "Bold"), fill=(255, 255, 255), anchor="mm")
            draw.text((200, y), what, font=font(24, "Regular"), fill=INK)
            draw.text((520, y), value, font=font(24, "Bold"), fill=colour)
            lines = wrap(self.means[rule], means, W - 760)
            for n, line in enumerate(lines):
                draw.text((700, y + 22 * n), line, font=means, fill=(200, 204, 214))
            y += max(56, 22 * len(lines) + 14)
        for way in self.ways[1:]:
            j = way.journey
            words = (f"Out to open sky by {way.title}: {j['length']} blocks." if self.kind == "sky" else
                     f"Along {way.title}: {j['length']} blocks, first seen ahead at {pct(j['seenAhead'])}.")
            draw.text((80, y), words, font=font(21, "Regular"), fill=way.edge)
            y += 36
        if self.kind != "sky" and (span := self.climb_span()):
            a, b = (self.walk.places[k] for k in span)
            draw.text((80, y), f"Steepest climb {self.journey['climb']['degrees']}\u00b0, from {a[0]} {a[1]} {a[2]}"
                      f" to {b[0]} {b[1]} {b[2]}; no check judges it.", font=font(21, "Regular"),
                      fill=grade_colour(self.journey["climb"]["degrees"]))
            y += 36
        y += 12
        if raised:
            draw.text((80, y), "Raised: " + ", ".join(sorted(raised)), font=font(28, "Bold"), fill=HIDDEN)
            y += 46
        else:
            draw.text((80, y), "Nothing raised.", font=font(28, "Bold"), fill=SEEN)
            y += 46
        verdict = self.spec.get("verdict")
        if verdict:
            met = (verdict == "fine") == (not raised)
            draw.text((80, H - 56), f"Author's verdict: {verdict}.  The checks {'agree' if met else 'disagree'}.",
                      font=font(28, "SemiBold"), fill=SEEN if met else HIDDEN)
        for _ in range(int(seconds * FPS)):
            emit(image)


def move_of(way, i, reach=3):
    """The step within `reach` locations of `i` that the walk read names as more than a plain walk, in its
    own word and rise, or None."""
    places = way.walk.places
    for j in range(max(1, i - reach), min(len(places), i + reach + 1)):
        if (step := way.moves.get((places[j][0], places[j][2]))) is not None:
            return f"{step['word']}, {abs(step['rise'])} {'up' if step['rise'] > 0 else 'down'}"
    return None


def status_of(step):
    if step["seenAhead"]:
        return "IN SIGHT AHEAD", SEEN
    if step["seenTurningRound"]:
        return "IN SIGHT ONLY TURNING ROUND", AROUND
    return "NOT IN SIGHT", HIDDEN


class Reel:
    """Frames written straight into an ffmpeg pipe."""

    def __init__(self, path):
        self.process = subprocess.Popen(
            [ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
             "-pix_fmt", "yuv420p", "-movflags", "+faststart", path], stdin=subprocess.PIPE)
        self.frames = 0

    def __call__(self, image):
        self.process.stdin.write(image.convert("RGB").tobytes())
        self.frames += 1

    def close(self):
        self.process.stdin.close()
        self.process.wait()


def opening(video, emit, seconds=5.0):
    image = Image.new("RGB", (W, H), PANEL)
    draw = ImageDraw.Draw(image, "RGBA")
    draw.text((80, 120), video["title"], font=font(66, "Bold"), fill=INK)
    y = 230
    for line in video.get("intro", []):
        draw.text((80, y), line, font=font(28, "Regular"), fill=(210, 214, 224))
        y += 44
    legend(draw, H - 60)
    for _ in range(int(seconds * FPS)):
        emit(image)


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    with open(sys.argv[1]) as handle:
        video = json.load(handle)
    name = os.path.splitext(os.path.basename(sys.argv[1]))[0]
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join("out", "goal-walk")
    work = os.path.join(out, name + ".work")
    os.makedirs(work, exist_ok=True)
    target = os.path.join(out, name + ".mp4")
    reel = Reel(target)
    opening(video, reel)
    for n, spec in enumerate(video["segments"]):
        print(f"== {spec['slug']}: {spec['goal']}", flush=True)
        segment = Segment(video, spec, os.path.join(work, f"{n}-{spec['slug']}-{spec['goal']}".replace(" ", "_")))
        j = segment.journey
        print(f"   {j['team']} {'attacks' if j['attacks'] else 'defends'}, {segment.walk.length:.0f} blocks, "
              f"seen ahead {j['seenAhead']}, raised {[f.get('name') for f in segment.raised]}", flush=True)
        minimap = segment.top_image.resize((W // 4, H // 4), Image.LANCZOS)
        segment.title_frames(reel)
        segment.overhead_frames(reel)
        segment.side_frames(reel)
        segment.eye_frames(reel, minimap)
        segment.verdict_frames(reel)
    reel.close()
    print(f"wrote {target} ({reel.frames / FPS:.0f} s)")
    if "--keep" not in sys.argv:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
