#!/usr/bin/env python3
"""A short film of one walk to a goal: the board from above with the player moving, then the player's own eye
along the same walk, with the moment the goal comes into sight marked and the goal checks explained.

    PGM_STUDIO_API=http://localhost:<port>/api film/goal-walk/goalwalk.py film/goal-walk/videos/<name>.json [--out DIR]

Every number comes from the studio: the walk and what each of its locations sees from
`GET /map/{slug}/goals?steps=1`, the checks a goal raised from `GET /map/{slug}/preflight`, what each check means
from `GET /rules`, and every picture from `GET /map/{slug}/render/eye`. This script only frames, draws the
overlays and joins the pictures with ffmpeg. The video file states which boards to film; README.md beside it says
how one is written.
"""
import json
import math
import os
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
from io import BytesIO

from PIL import Image, ImageDraw, ImageFont

API = os.environ.get("PGM_STUDIO_API", "http://localhost:7894/api").rstrip("/")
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
    return ImageFont.truetype(f"{FONT_DIR}/Inter-{weight}.otf", size)


# ---------------------------------------------------------------- the studio

def get(path, raw=False):
    with urllib.request.urlopen(API + path, timeout=300) as response:
        body = response.read()
    return body if raw else json.loads(body)


def eye_picture(slug, camera):
    x, y, z, yaw, pitch, fov = camera
    query = urllib.parse.urlencode({"eye": f"{x:.3f},{y:.3f},{z:.3f}", "yaw": f"{yaw:.2f}",
                                    "pitch": f"{pitch:.2f}", "fov": f"{fov:.1f}", "width": W, "height": H})
    return Image.open(BytesIO(get(f"/map/{slug}/render/eye?{query}", raw=True))).convert("RGB")


def read_segment(segment):
    slug = segment["slug"]
    goals = get(f"/map/{slug}/goals?steps=1")
    goal = next((g for g in goals if g["name"] == segment["goal"]), None)
    if goal is None:
        raise SystemExit(f"{slug} has no goal named {segment['goal']!r}: {[g['name'] for g in goals]}")
    journeys = goal["journeys"]
    journey = next((j for j in journeys if j["team"] == segment.get("team")), None) \
        or next(j for j in journeys if j["attacks"])
    box = goal["box"]
    named = f"({box[0]}, {box[1]}, {box[2]})"
    rules = GOAL_RULES.get(goal["kind"], [])
    raised = [f for f in get(f"/map/{slug}/preflight")["findings"]
              if f["rule"] in rules and (goal["name"] in (f.get("subjects") or []) or named in f["message"])]
    means = {r: get(f"/rules?rule={r}")[0]["means"] for r in rules}
    return goal, journey, raised, means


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


def project(camera, point):
    """The pixel `point` lands on in the eye's picture, as the studio's renderer draws it; None behind the eye."""
    forward, right, up, half = lens(camera)
    d = (point[0] - camera[0], point[1] - camera[1], point[2] - camera[2])
    depth = sum(d[i] * forward[i] for i in range(3))
    if depth <= 0.05:
        return None
    sideways = sum(d[i] * right[i] for i in range(3)) / depth
    lift = sum(d[i] * up[i] for i in range(3)) / depth
    return ((sideways / half + 1) / 2 * W, (1 - lift / (half * H / W)) / 2 * H, depth)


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

class Walk:
    def __init__(self, steps):
        self.steps = steps
        self.points = [(s["at"][0] + 0.5, s["at"][1], s["at"][2] + 0.5) for s in steps]
        self.dist = [0.0]
        for a, b in zip(self.points, self.points[1:]):
            self.dist.append(self.dist[-1] + math.hypot(b[0] - a[0], b[2] - a[2]))
        self.length = self.dist[-1]
        n = len(steps)
        self.feet = [sum(self.points[j][1] for j in range(max(0, i - 3), min(n, i + 4)))
                     / (min(n, i + 4) - max(0, i - 3)) for i in range(n)]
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


def trail(draw, walk, upto, to_pixel, width=5):
    for i in range(1, min(upto + 1, len(walk.points))):
        a, b = to_pixel(walk.points[i - 1]), to_pixel(walk.points[i])
        colour = state_colour(walk.steps[i]) + (255,)
        if walk.steps[i]["roofed"]:
            dashed(draw, a, b, colour, width, dash=4)
        else:
            draw.line((a[0], a[1], b[0], b[1]), fill=colour, width=width)


def goal_middle(goal):
    b = goal["box"]
    return ((b[0] + b[3] + 1) / 2, (b[1] + b[4] + 1) / 2, (b[2] + b[5] + 1) / 2)


def box_corners(goal):
    b = goal["box"]
    return [(x, y, z) for x in (b[0], b[3] + 1) for y in (b[1], b[4] + 1) for z in (b[2], b[5] + 1)]


def mark_goal_overhead(draw, goal, to_pixel, label):
    pixels = [to_pixel(c) for c in box_corners(goal)]
    xs, ys = [p[0] for p in pixels], [p[1] for p in pixels]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    r = max(14, (max(xs) - min(xs)) / 2 + 8, (max(ys) - min(ys)) / 2 + 8)
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, 255), width=4)
    text_box(draw, (cx, cy - r - 12), label, size=20, anchor="md")


def player_dot(draw, at, yaw, to_pixel, camera_yaw, radius=9, cone=46):
    px = to_pixel((at[0], at[1], at[2]))
    # the view cone, drawn in the overhead picture's own turn
    a = math.radians(yaw)
    for side in (-FOV / 2, FOV / 2):
        s = math.radians(yaw + side)
        tip = to_pixel((at[0] - math.sin(s) * 7, at[1], at[2] + math.cos(s) * 7))
        dx, dy = tip[0] - px[0], tip[1] - px[1]
        n = math.hypot(dx, dy) or 1
        draw.line((px[0], px[1], px[0] + dx / n * cone, px[1] + dy / n * cone), fill=(255, 255, 255, 200), width=2)
    draw.ellipse((px[0] - radius, px[1] - radius, px[0] + radius, px[1] + radius), fill=(255, 255, 255, 255),
                 outline=(0, 0, 0, 255), width=2)


def legend(draw, y):
    x = 24
    for colour, words in ((SEEN, "seen ahead"), (AROUND, "seen turning round"), (HIDDEN, "hidden")):
        draw.line((x, y, x + 34, y), fill=colour + (255,), width=6)
        text_box(draw, (x + 44, y), words, size=18, weight="Medium", anchor="lm", pad=5, alpha=150)
        x += 60 + font(18, "Medium").getlength(words)
    dashed(draw, (x, y), (x + 34, y), INK + (255,), 5, dash=4)
    text_box(draw, (x + 44, y), "under a roof", size=18, weight="Medium", anchor="lm", pad=5, alpha=150)


# ---------------------------------------------------------------- the parts

class Segment:
    def __init__(self, video, spec, work):
        self.spec = spec
        self.slug = spec["slug"]
        self.work = work
        self.goal, self.journey, self.raised, self.means = read_segment(spec)
        self.walk = Walk(self.journey["steps"])
        self.team = spec.get("teamLabel", self.journey["team"].replace("-team", "").capitalize())
        self.label = spec.get("label", self.goal["name"])
        ground = sorted(p[1] for p in self.walk.points)[len(self.walk.points) // 2]
        corners = [(c[0], c[2]) for c in box_corners(self.goal)]
        self.top = overhead([(p[0], p[2]) for p in self.walk.points] + corners, ground)
        self.top_image = eye_picture(self.slug, self.top)
        self.speed = spec.get("speed", video.get("speed", 8.0))
        self.first_ahead = self.walk.first("seenAhead")
        self.first_around = self.walk.first("seenTurningRound")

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

    # -- title card
    def title_frames(self, emit, seconds=4.0):
        image = Image.new("RGB", (W, H), PANEL)
        draw = ImageDraw.Draw(image, "RGBA")
        draw.text((80, 150), self.spec.get("board", self.slug), font=font(30, "Medium"), fill=(170, 175, 190))
        draw.text((80, 200), self.label, font=font(64, "Bold"), fill=INK)
        kind = self.goal["kind"]
        draw.text((80, 290), f"a {kind} of team {self.goal['owner'].replace('-team', '')}, "
                             f"walked to by team {self.journey['team'].replace('-team', '')}",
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
        walk = self.walk
        seconds = min(12.0, max(6.0, walk.length / 22))
        count = int(seconds * FPS)
        hold = int(2.0 * FPS)
        for k in range(count + hold):
            s = walk.length * min(1.0, k / count)
            at, i = walk.at(s)
            share = s / max(walk.length, 1)
            image = self.top_image.copy()
            draw = ImageDraw.Draw(image, "RGBA")
            trail(draw, walk, i, self.to_top)
            mark_goal_overhead(draw, self.goal, self.to_top, self.label)
            start = self.to_top(walk.points[0])
            text_box(draw, (start[0], start[1] + 22), f"{self.team} spawn", size=20, anchor="ma")
            step = walk.steps[i]
            target = goal_middle(self.goal)
            if step["seenTurningRound"]:
                p = self.to_top((at[0], at[1] + 1.62, at[2]))
                g = self.to_top(target)
                draw.line((p[0], p[1], g[0], g[1]), fill=state_colour(step) + (230,), width=3)
            player_dot(draw, at, at[3], self.to_top, self.top[3])
            text_box(draw, (24, 24), f"From above  ·  {self.team} walks to {self.label}", size=26)
            text_box(draw, (24, 76), f"{s:.0f} of {walk.length:.0f} blocks", size=22, weight="Medium")
            legend(draw, 132)
            caption(draw, self.notes_at(share) or [
                "The walk the goal checks take: the shortest way from the spawn to the goal.",
                "Coloured by what a player standing there can see of the goal."])
            emit(image)

    # -- the player's eye
    def eye_camera(self, s, end_turn=0.0):
        at, i = self.walk.at(s)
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

    def eye_frames(self, emit, minimap):
        walk = self.walk
        count = int(walk.length / self.speed * EYE_FPS)
        turn = int(1.5 * EYE_FPS)
        hold = int(1.5 * EYE_FPS)
        cache = os.path.join(self.work, "eye")
        os.makedirs(cache, exist_ok=True)
        for k in range(count + turn + hold):
            s = walk.length * min(1.0, k / max(count, 1))
            # a monument is turned to at the end; a wool room is already ahead, through its door
            end_turn = 0.0 if k <= count or self.goal["kind"] == "wool room" else min(1.0, (k - count) / turn)
            camera, i = self.eye_camera(s, end_turn)
            path = os.path.join(cache, f"{k:05d}.png")
            if os.path.exists(path):
                picture = Image.open(path).convert("RGB")
            else:
                picture = eye_picture(self.slug, camera)
                picture.save(path)
            image = picture.copy()
            draw = ImageDraw.Draw(image, "RGBA")
            step = walk.steps[i]
            self.mark_goal_in_eye(draw, camera, step)
            self.hud(draw, image, step, s, i, minimap, camera)
            for _ in range(FPS // EYE_FPS):
                emit(image)
            if k % 60 == 0:
                print(f"    eye {k}/{count + turn + hold}", flush=True)

    def mark_goal_in_eye(self, draw, camera, step):
        colour = state_colour(step) if step["seenTurningRound"] else (220, 220, 220)
        middle = project(camera, goal_middle(self.goal))
        pixels = [p for p in (project(camera, c) for c in box_corners(self.goal)) if p is not None]
        if middle is not None and pixels:
            xs, ys = [p[0] for p in pixels], [p[1] for p in pixels]
            left, right = max(min(xs) - 6, 4), min(max(xs) + 6, W - 4)
            top, bottom = max(min(ys) - 6, 4), min(max(ys) + 6, H - 4)
            if right > left and bottom > top and right > 0 and left < W and bottom > 0 and top < H:
                if step["seenTurningRound"]:
                    draw.rectangle((left, top, right, bottom), outline=colour + (255,), width=4)
                else:
                    for a, b in (((left, top), (right, top)), ((right, top), (right, bottom)),
                                 ((right, bottom), (left, bottom)), ((left, bottom), (left, top))):
                        dashed(draw, a, b, colour + (230,), 3, dash=8)
                distance = math.dist(goal_middle(self.goal), camera[:3])
                words = f"{self.label}  {distance:.0f} blocks" + ("" if step["seenTurningRound"] else "  (behind blocks)")
                text_box(draw, ((left + right) / 2, max(top - 10, 190)), words, size=18, anchor="md", pad=5)
                return
        # off the picture: an arrow at the edge, pointing the way the goal lies
        target = goal_middle(self.goal)
        _, right, _, _ = lens(camera)
        side = 1 if (target[0] - camera[0]) * right[0] + (target[2] - camera[2]) * right[2] >= 0 else -1
        x = W - 70 if side > 0 else 70
        y = H / 2
        tip = x + 30 * side
        draw.polygon([(tip, y), (x - 10 * side, y - 26), (x - 10 * side, y + 26)], fill=colour + (230,))
        text_box(draw, (x - 20 * side, y + 44), f"{self.label}", size=18, anchor="ra" if side > 0 else "la", pad=5)

    def hud(self, draw, image, step, s, i, minimap, camera):
        walk = self.walk
        share = s / max(walk.length, 1)
        text_box(draw, (24, 24), f"{self.team}'s eye  ·  walking to {self.label}", size=24)
        if step["seenAhead"]:
            status, colour = "IN SIGHT AHEAD", SEEN
        elif step["seenTurningRound"]:
            status, colour = "IN SIGHT ONLY TURNING ROUND", AROUND
        else:
            status, colour = "NOT IN SIGHT", HIDDEN
        text_box(draw, (24, 78), status, size=30, weight="Bold", back=colour, alpha=235)
        sky = "under a roof" if step["roofed"] else "open sky"
        text_box(draw, (24, 136), sky, size=22, weight="Medium", back=(70, 70, 80) if step["roofed"] else (40, 110, 190))

        # the minimap, top right
        mw, mh = minimap.size
        mx, my = W - mw - 20, 20
        image.paste(minimap, (mx, my))
        scale = mw / W

        def to_mini(point):
            p = self.to_top(point)
            return (mx + p[0] * scale, my + p[1] * scale)
        trail(draw, walk, i, to_mini, width=3)
        at, _ = walk.at(s)
        g = to_mini(goal_middle(self.goal))
        draw.ellipse((g[0] - 7, g[1] - 7, g[0] + 7, g[1] + 7), outline=(255, 255, 255, 255), width=3)
        player_dot(draw, (at[0], at[1], at[2]), camera[3], to_mini, self.top[3], radius=5, cone=20)
        draw.rectangle((mx, my, mx + mw, my + mh), outline=(255, 255, 255, 200), width=2)

        # the walk as a bar along the bottom
        lines = self.notes_at(share)
        bar_y = H - (26 + 40 * len(lines)) - 46 if lines else H - 46
        left, right = 40, W - 40
        draw.rounded_rectangle((left - 12, bar_y - 30, right + 12, bar_y + 26), radius=8, fill=PANEL + (190,))
        n = len(walk.steps)
        for j in range(1, n):
            a = left + (right - left) * walk.dist[j - 1] / max(walk.length, 1)
            b = left + (right - left) * walk.dist[j] / max(walk.length, 1)
            draw.rectangle((a, bar_y - 6, b + 1, bar_y + 6), fill=state_colour(walk.steps[j]) + (255,))
        if self.goal["kind"] != "wool room":
            limit = left + (right - left) * 0.6
            draw.line((limit, bar_y - 16, limit, bar_y + 16), fill=(255, 255, 255, 255), width=3)
            draw.text((limit, bar_y - 18), "60 %: OB42's limit", font=font(15, "Medium"), fill=INK, anchor="md")
        cursor = left + (right - left) * share
        draw.polygon([(cursor, bar_y + 8), (cursor - 8, bar_y + 22), (cursor + 8, bar_y + 22)], fill=(255, 255, 255, 255))
        draw.text((left, bar_y - 18), f"{s:.0f} / {walk.length:.0f} blocks", font=font(15, "Medium"), fill=INK, anchor="ld")
        caption(draw, lines)

    # -- what the checks say
    def verdict_frames(self, emit, seconds=9.0):
        goal, journey = self.goal, self.journey
        image = Image.new("RGB", (W, H), PANEL)
        draw = ImageDraw.Draw(image, "RGBA")
        draw.text((80, 60), f"{self.label}: what the goal checks measure", font=font(40, "Bold"), fill=INK)
        raised = {f["rule"] for f in self.raised}
        rows = []
        pct = lambda v: "never" if v is None else f"{round(v * 100)} %"
        if goal["kind"] == "wool room":
            faces = sum(1 for f in goal.get("faces") or [] if f["onVoid"])
            rows.append(("WL24", "walk to open sky", "none" if goal["skyWalk"] is None else f"{goal['skyWalk']} blocks",
                         "at most 20, or roofed by an enclosure"))
            rows.append(("WL23", "faces on the void", f"{faces} of 4", "at least 2"))
        else:
            roofed = goal["roof"] is not None
            rows.append(("OB40", "walk to open sky", "none" if goal["skyWalk"] is None else f"{goal['skyWalk']} blocks",
                         "at most 20"))
            rows.append(("OB41", "seen from the ground around", pct(goal["seenFrom"]), "at least 15 %"))
            rows.append(("OB42", f"{self.journey['team'].replace('-team', '')} first sees it ahead", pct(journey["seenAhead"]),
                         "by 60 % of the walk"))
            rows.append(("OB43", "roof and ways in", f"{'roofed' if roofed else 'open'}, {len(goal['ways'])} in",
                         "open sky, or two ways in"))
        y = 150
        draw.text((80, y), "check", font=font(22, "SemiBold"), fill=(150, 155, 170))
        draw.text((200, y), "what is measured", font=font(22, "SemiBold"), fill=(150, 155, 170))
        draw.text((560, y), "here", font=font(22, "SemiBold"), fill=(150, 155, 170))
        draw.text((800, y), "fine when", font=font(22, "SemiBold"), fill=(150, 155, 170))
        y += 44
        for rule, what, value, limit in rows:
            hit = rule in raised
            colour = HIDDEN if hit else SEEN
            draw.rounded_rectangle((70, y - 6, 180, y + 34), radius=6, fill=colour + (255,))
            draw.text((125, y + 14), rule, font=font(22, "Bold"), fill=(255, 255, 255), anchor="mm")
            draw.text((200, y), what, font=font(24, "Regular"), fill=INK)
            draw.text((560, y), value, font=font(24, "Bold"), fill=colour)
            draw.text((800, y), limit, font=font(20, "Regular"), fill=(200, 204, 214))
            y += 56
        y += 20
        if raised:
            draw.text((80, y), "Raised: " + ", ".join(sorted(raised)), font=font(28, "Bold"), fill=HIDDEN)
            y += 46
            for rule in sorted(raised):
                for line in wrap(f"{rule}: {self.means[rule]}", font(21, "Regular"), W - 160):
                    draw.text((80, y), line, font=font(21, "Regular"), fill=INK)
                    y += 30
                y += 6
        else:
            draw.text((80, y), "Nothing raised.", font=font(28, "Bold"), fill=SEEN)
            y += 46
        verdict = self.spec.get("verdict")
        if verdict:
            met = (verdict == "fine") == (not raised)
            draw.text((80, H - 80), f"Author's verdict: {verdict}.  The checks {'agree' if met else 'disagree'}.",
                      font=font(28, "SemiBold"), fill=SEEN if met else HIDDEN)
        for _ in range(int(seconds * FPS)):
            emit(image)


class Reel:
    """Frames written straight into an ffmpeg pipe."""

    def __init__(self, path):
        self.process = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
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
              f"seen ahead {j['seenAhead']}, raised {[f['rule'] for f in segment.raised]}", flush=True)
        minimap = segment.top_image.resize((W // 4, H // 4), Image.LANCZOS)
        segment.title_frames(reel)
        segment.overhead_frames(reel)
        segment.eye_frames(reel, minimap)
        segment.verdict_frames(reel)
    reel.close()
    print(f"wrote {target} ({reel.frames / FPS:.0f} s)")
    if "--keep" not in sys.argv:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
