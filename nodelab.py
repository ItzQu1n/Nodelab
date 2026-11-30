#!/usr/bin/env python3
"""NodeLab v0.7 - a 2D node-network idle game.
Download files -> process them -> upload them for money. Research unlocks more. Phones come later."""
import json
import math
import os
import random
import sys
import time

import pygame

START_W, START_H, SIDE = 1100, 700, 200
MIN_W, MIN_H = 900, 660
OFFLINE_CAP = 7200
CRITICS = ["PocketTech", "Gadget Gazette", "ByteBeat", "The Screen Report"]
NW, NH = 120, 64
def _data_dir():
    if sys.platform == "win32":
        return os.environ.get("APPDATA", os.path.expanduser("~"))
    if sys.platform == "darwin":
        return os.path.expanduser("~/Library/Application Support")
    return os.environ.get("XDG_DATA_HOME", os.path.expanduser("~/.local/share"))


SAVE = os.path.join(_data_dir(), "nodelab", "save.json")

TYPES = {
    "download": dict(name="Downloader", cost=50, color=(70, 150, 255), inp=False, out=True,
                     desc="Pulls files in"),
    "compress": dict(name="Compressor", cost=120, color=(90, 200, 140), inp=True, out=True,
                     desc="Halves file size"),
    "encrypt": dict(name="Encryptor", cost=300, color=(190, 110, 240), inp=True, out=True,
                    desc="Doubles file value"),
    "upload": dict(name="Uploader", cost=80, color=(255, 170, 60), inp=True, out=False,
                   desc="Uploads for cash"),
    "split": dict(name="Splitter", cost=60, color=(240, 100, 120), inp=True, out=True,
                  desc="One in, many out"),
    "merge": dict(name="Merger", cost=60, color=(120, 220, 220), inp=True, out=True,
                  desc="Many in, one out"),
    "filter": dict(name="Filter", cost=150, color=(240, 220, 90), inp=True, out=True,
                   desc="Routes by file type"),
    "buffer": dict(name="Buffer", cost=200, color=(160, 160, 210), inp=True, out=True,
                   desc="Stores bursts of files"),
    "chipfab": dict(name="Chip Fab", cost=1500, color=(240, 210, 80), inp=False, out=True,
                    desc="Makes chips ($10 each)"),
    "screenmaker": dict(name="Screen Maker", cost=1500, color=(120, 230, 230), inp=False, out=True,
                        desc="Makes screens ($15 each)"),
    "assembler": dict(name="Assembler", cost=2500, color=(200, 200, 255), inp=True, out=True,
                      desc="Chip + screen = phone"),
    "tester": dict(name="Tester", cost=1200, color=(140, 255, 170), inp=True, out=True,
                   desc="Tests phones: +50% value"),
    "shop": dict(name="Phone Shop", cost=800, color=(255, 120, 90), inp=True, out=False,
                 desc="Sells phones for cash"),
    "batterymaker": dict(name="Battery Maker", cost=1200, color=(140, 230, 100), inp=False, out=True,
                         desc="Makes batteries ($12)"),
    "casemaker": dict(name="Case Maker", cost=1000, color=(170, 175, 210), inp=False, out=True,
                      desc="Makes cases ($8)"),
    "cameramaker": dict(name="Camera Maker", cost=2000, color=(200, 140, 255), inp=False, out=True,
                        desc="Makes cameras ($25)"),
    "speakermaker": dict(name="Speaker Maker", cost=1200, color=(255, 160, 130), inp=False, out=True,
                         desc="Makes speakers ($10)"),
}
ORDER = ["download", "compress", "encrypt", "split", "merge", "filter", "buffer", "upload"]
ORDER_PARTS = ["chipfab", "screenmaker", "batterymaker", "casemaker", "cameramaker", "speakermaker"]
ORDER_PHONE = ["assembler", "tester", "shop"]
TAB_LISTS = {"data": ORDER, "parts": ORDER_PARTS, "phone": ORDER_PHONE}
SOURCES = ("download", "chipfab", "screenmaker", "batterymaker", "casemaker", "cameramaker", "speakermaker")
FILE_NODES = ("download", "compress", "encrypt")
PART_NODES = ("chipfab", "screenmaker", "batterymaker", "casemaker", "cameramaker", "speakermaker")
PHONE_NODES = ("assembler", "tester")
PART_DEF = {"chipfab": dict(kind="chip", cost=10, time=6.0, size=1),
            "screenmaker": dict(kind="screen", cost=15, time=6.0, size=2),
            "batterymaker": dict(kind="battery", cost=12, time=6.0, size=1),
            "casemaker": dict(kind="case", cost=8, time=6.0, size=2),
            "cameramaker": dict(kind="camera", cost=25, time=8.0, size=1),
            "speakermaker": dict(kind="speaker", cost=10, time=6.0, size=1)}
PART_COST = {pd["kind"]: pd["cost"] for pd in PART_DEF.values()}
PART_KINDS = ("chip", "screen", "battery", "case", "camera", "speaker")
RECIPES = [
    dict(name="Basic", needs=["chip", "screen"], value=120, q=50, need_research=None),
    dict(name="Plus", needs=["chip", "screen", "battery", "case"], value=220, q=55, need_research="parts1"),
    dict(name="Pro", needs=["chip", "screen", "battery", "case", "camera", "speaker"], value=360, q=62,
         need_research="parts2"),
]
DEV_ROWS = [("Money +$1k", "m1k"), ("Money +$100k", "m100k"), ("Money +$10M", "m10m"), ("Money -$1k", "mm1k"),
            ("Money = $0", "m0"), ("RP +100", "rp100"), ("RP -100", "rpm100"), ("Unlock all research", "unlock"),
            ("Max selected node", "maxnode"), ("Speed", "speed"), ("Reset market", "market"),
            ("Simulate +1h away", "sim1h"), ("Clear stuck items", "clear")]
UNLOCK = {"compress": "compress", "encrypt": "encrypt", "split": "routing", "merge": "routing",
          "filter": "filtering", "buffer": "caching", "chipfab": "phones", "screenmaker": "phones",
          "assembler": "phones", "tester": "phones", "shop": "phones", "batterymaker": "parts1",
          "casemaker": "parts1", "cameramaker": "parts2", "speakermaker": "parts2"}
MODES = {"split": ["Round-robin", "Overflow"],
         "assembler": ["Basic recipe", "Plus recipe", "Pro recipe"],
         "filter": ["Big files", "Small files", "High value", "Docs & images", "Audio & video", "Programs"]}
MODE_TAG = {"split": ["RR", "OVF"], "filter": ["BIG", "SMALL", "VALUE", "DOC", "MEDIA", "PROG"]}
KINDS = {
    "text": dict(name="Document", size=1, value=3, color=(225, 225, 240)),
    "image": dict(name="Image", size=2, value=7, color=(120, 200, 255)),
    "audio": dict(name="Audio", size=3, value=12, color=(130, 230, 140)),
    "program": dict(name="Program", size=4, value=20, color=(240, 160, 90)),
    "video": dict(name="Video", size=5, value=30, color=(240, 100, 200)),
}
ITEM_COLORS = {"chip": (240, 210, 80), "screen": (120, 230, 230), "phone": (255, 255, 255),
               "battery": (140, 230, 100), "case": (170, 175, 210), "camera": (200, 140, 255),
               "speaker": (255, 160, 130)}
WEIGHTS = {"text": 45, "image": 30, "audio": 15, "program": 7, "video": 3}
WEIGHTS_BETTER = {"text": 25, "image": 30, "audio": 25, "program": 12, "video": 8}


STAT_ROWS = [(k, dict(kd, detail="size %g   base $%d" % (kd["size"], kd["value"]))) for k, kd in KINDS.items()]
STAT_ROWS.append(("phone", dict(name="Phone", color=(255, 255, 255), detail="Basic $120, Plus $220, Pro $360, tested +50%")))
for _k, _kd in KINDS.items():
    ITEM_COLORS[_k] = _kd["color"]


SIGNS = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]
FACES = [((0, 3, 2, 1), (0, 0, -1)), ((4, 5, 6, 7), (0, 0, 1)), ((0, 4, 7, 3), (-1, 0, 0)),
         ((1, 2, 6, 5), (1, 0, 0)), ((0, 1, 5, 4), (0, -1, 0)), ((3, 7, 6, 2), (0, 1, 0))]
LIGHT = (0.35, 0.55, 0.75)


def _rot(p, yaw, pitch):
    x, y, z = p
    cy, sy = math.cos(yaw), math.sin(yaw)
    x, z = x * cy + z * sy, -x * sy + z * cy
    cp, sp = math.cos(pitch), math.sin(pitch)
    y, z = y * cp - z * sp, y * sp + z * cp
    return x, y, z


def render_boxes(surf, area, boxes, yaw, pitch):
    """Tiny software 3D: perspective-projected shaded boxes, drawn far to near."""
    dist = 6.0
    scale = min(area.w, area.h) * 0.36
    cx, cy = area.center
    ln = math.sqrt(sum(c * c for c in LIGHT))
    faces = []
    for box in boxes:
        c, size, col = box[0], box[1], box[2]
        att = box[3] if len(box) > 3 else None
        if att and _rot((0, 0, -1 if att == "back" else 1), yaw, pitch)[2] <= 0.05:
            continue  # parts glued to one side are only drawn while that side faces the viewer
        hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
        rv = [_rot((c[0] + sx * hx, c[1] + sy * hy, c[2] + sz * hz), yaw, pitch) for sx, sy, sz in SIGNS]
        for idx, nrm in FACES:
            rn = _rot(nrm, yaw, pitch)
            pts = [rv[i] for i in idx]
            fc = [sum(p[k] for p in pts) / 4 for k in range(3)]
            if rn[0] * -fc[0] + rn[1] * -fc[1] + rn[2] * (dist - fc[2]) <= 0:
                continue
            lum = max(0.0, (rn[0] * LIGHT[0] + rn[1] * LIGHT[1] + rn[2] * LIGHT[2]) / ln)
            shade = 0.45 + 0.55 * lum
            colr = tuple(min(255, int(ch * shade)) for ch in col)
            poly = [(cx + p[0] * scale * dist / (dist - p[2]), cy - p[1] * scale * dist / (dist - p[2]))
                    for p in pts]
            faces.append((fc[2], poly, colr))
    faces.sort(key=lambda f: f[0])
    for _, poly, colr in faces:
        pygame.draw.polygon(surf, colr, poly)
        pygame.draw.polygon(surf, (15, 18, 26), poly, 1)


def phone_boxes(idx, exploded):
    needs = RECIPES[idx]["needs"]
    body_col = [(150, 155, 170), (70, 140, 225), (225, 185, 75)][idx]
    out = []
    if exploded:
        sep = 0.5
        zb, zbat, zchip, zscr = -1.5 * sep, -0.5 * sep, 0.5 * sep, 1.5 * sep
        out.append(((0, 0, zb), (1.0, 2.0, 0.06), body_col))
        back_z = zb - 0.03
        if "battery" in needs:
            out.append(((0, -0.1, zbat), (0.72, 1.1, 0.06), (120, 220, 100)))
        out.append(((0, 0.2, zchip), (0.8, 1.2, 0.03), (40, 110, 70)))
        out.append(((0, 0.35, zchip + 0.03), (0.28, 0.28, 0.04), (235, 205, 80)))
        out.append(((0, 0, zscr), (0.92, 1.86, 0.03), (28, 36, 58)))
        scr_z = zscr + 0.02
    else:
        thick = 0.18 if "case" in needs else 0.12
        out.append(((0, 0, 0), (1.0, 2.0, thick), body_col))
        back_z = -thick / 2
        scr_z = thick / 2 + 0.015
        out.append(((0, 0, scr_z), (0.92, 1.86, 0.03), (28, 36, 58)))
        scr_z += 0.02
    out.append(((0, 0, scr_z), (0.84, 1.74, 0.01), (70, 120, 190)))
    if "camera" in needs:
        out.append(((-0.22, 0.72, back_z - 0.03), (0.42, 0.42, 0.06), (30, 32, 40), "back"))
        out.append(((-0.22, 0.72, back_z - 0.07), (0.2, 0.2, 0.04), (90, 140, 220), "back"))
    if "speaker" in needs:
        for i in (-1, 0, 1):
            out.append(((i * 0.09, 0.955, scr_z + 0.005), (0.05, 0.03, 0.02), (20, 22, 28), "front"))
    return out


def matches(mode, it):
    k = it.get("kind")
    if mode == 0:
        return it["size"] >= 3
    if mode == 1:
        return it["size"] < 3
    if mode == 2:
        return it["value"] >= 12
    if mode == 3:
        return k in ("text", "image")
    if mode == 4:
        return k in ("audio", "video")
    return k == "program"


def cycle_mode(n):
    if n.type in MODES:
        n.mode = (n.mode + 1) % len(MODES[n.type])
RESEARCH = {
    "compress": dict(name="Compression", cost=10, req=[], pos=(0, 0), desc="Unlocks Compressor"),
    "encrypt": dict(name="Encryption", cost=40, req=["compress"], pos=(1, 0), desc="Unlocks Encryptor"),
    "wires": dict(name="Fast Wires", cost=15, req=[], pos=(0, 1), desc="Files travel 50% faster"),
    "buffers": dict(name="Bigger Buffers", cost=25, req=["wires"], pos=(1, 1), desc="Node queues hold 8"),
    "discount": dict(name="Bulk Discount", cost=30, req=[], pos=(0, 2), desc="Nodes cost 15% less"),
    "routing": dict(name="Routing", cost=20, req=[], pos=(0, 3), desc="Unlocks Splitter, Merger"),
    "filtering": dict(name="Filtering", cost=35, req=["routing"], pos=(1, 3), desc="Unlocks Filter"),
    "caching": dict(name="Caching", cost=35, req=["buffers"], pos=(1, 2), desc="Unlocks Buffer"),
    "parts1": dict(name="Battery & Case", cost=80, req=["phones"], pos=(2, 1.4),
                   desc="Unlocks battery, case, Plus"),
    "parts2": dict(name="Camera & Speaker", cost=140, req=["parts1"], pos=(2, 2.2),
                   desc="Unlocks camera, speaker, Pro"),
    "sources": dict(name="Better Sources", cost=45, req=["filtering"], pos=(2, 3),
                    desc="More audio, programs, video"),
    "phones": dict(name="Phone Factory", cost=150, req=["encrypt", "buffers"], pos=(2, 0.5),
                   desc="Unlocks 5 phone nodes"),
}


def money_fmt(v):
    if v >= 1e6:
        return "$%.2fM" % (v / 1e6)
    if v >= 1e4:
        return "$%.1fk" % (v / 1e3)
    return "$%d" % v


class Node:
    def __init__(self, nid, t, x, y, level=1):
        self.id, self.type, self.x, self.y, self.level = nid, t, x, y, level
        self.queue, self.busy, self.done = [], None, False
        self.timer, self.need, self.rr = 0.0, 1.0, 0
        self.mode, self.dropped = 0, 0
        self.stock = {k: 0 for k in PART_KINDS}

    @property
    def speed(self):
        return 1 + 0.5 * (self.level - 1)

    def rect(self):
        return pygame.Rect(self.x, self.y, NW, NH)

    def in_port(self):
        return (self.x, self.y + NH // 2)

    def out_port(self):
        return (self.x + NW, self.y + NH // 2)


class Sim:
    def __init__(self):
        self.nodes, self.links = {}, []
        self.money, self.total, self.uploaded, self.nid = 100.0, 0.0, 0, 1
        self.rp, self.research = 0, set()
        self.by_kind = {k: [0, 0.0] for k in list(KINDS) + ["phone"]}
        self.parts_spent = 0.0
        self.demand, self.critic, self.phones_sold = 1.0, 50.0, 0
        self.reviews, self.events = [], []
        self.add("download", 120, 260)
        self.add("upload", 640, 260)

    def unlocked(self, t):
        return t in ("download", "upload") or UNLOCK.get(t) in self.research

    def cost(self, t):
        return int(TYPES[t]["cost"] * (0.85 if "discount" in self.research else 1))

    def upgrade_cost(self, n):
        return int(self.cost(n.type) * 1.8 ** n.level)

    def upgrade(self, n):
        c = self.upgrade_cost(n)
        if self.money >= c:
            self.money -= c
            n.level += 1
            return True
        return False

    @property
    def wire_speed(self):
        return 1.2 if "wires" in self.research else 0.8

    @property
    def qcap(self):
        return 8 if "buffers" in self.research else 4

    def research_state(self, k):
        r = RESEARCH[k]
        if k in self.research:
            return "owned"
        if r.get("soon"):
            return "soon"
        if not all(q in self.research for q in r["req"]):
            return "locked"
        return "ready" if self.rp >= r["cost"] else "poor"

    def buy_research(self, k):
        if self.research_state(k) == "ready":
            self.rp -= RESEARCH[k]["cost"]
            self.research.add(k)
            return True
        return False

    def sell_phone(self, it):
        quality = it.get("q", 50) + (30 if it.get("tested") else 0)
        self.critic += (quality - self.critic) * 0.08
        price = it["value"] * (0.7 + self.critic / 100 * 0.6) * self.demand
        self.demand = max(0.3, self.demand - 0.04)
        self.phones_sold += 1
        if self.phones_sold % 10 == 0:
            self.review()
        return price

    def review(self):
        score = max(1, min(10, round(self.critic / 10)))
        name = CRITICS[(self.phones_sold // 10 - 1) % len(CRITICS)]
        if score >= 9:
            blurb = "A must-buy"
        elif score >= 7:
            blurb = "Great and well tested"
        elif score >= 5:
            blurb = "Decent but rough"
        else:
            blurb = "Untested and it shows"
        self.reviews = (self.reviews + [[name, score, blurb]])[-6:]
        self.demand = min(1.5, self.demand + (score - 5) * 0.03)
        self.events.append("%s gives your phone %d/10" % (name, score))

    def cycle(self, n):
        if n.type == "assembler":
            for _ in range(len(RECIPES)):
                n.mode = (n.mode + 1) % len(RECIPES)
                need = RECIPES[n.mode]["need_research"]
                if need is None or need in self.research:
                    break
        else:
            cycle_mode(n)

    def can_accept(self, n, it):
        k = it.get("kind")
        cap = 20 if n.type == "buffer" else self.qcap
        if n.type == "assembler":
            return k in RECIPES[n.mode]["needs"] and n.stock[k] < 4
        if n.type == "tester":
            return k == "phone" and not it.get("tested") and len(n.queue) < cap
        if n.type == "shop":
            return k == "phone" and len(n.queue) < cap
        if n.type in ("compress", "encrypt", "upload"):
            return k in KINDS and len(n.queue) < cap
        return len(n.queue) < cap

    def new_file(self):
        w = WEIGHTS_BETTER if "sources" in self.research else WEIGHTS
        k = random.choices(list(w), weights=list(w.values()))[0]
        return {"kind": k, "size": KINDS[k]["size"], "value": KINDS[k]["value"]}

    def add(self, t, x, y):
        n = Node(self.nid, t, x, y)
        self.nodes[n.id] = n
        self.nid += 1
        return n

    def outs(self, n):
        return [l for l in self.links if l["a"] == n.id]

    def connect(self, a, b):
        na, nb = self.nodes[a], self.nodes[b]
        if a == b or not TYPES[na.type]["out"] or not TYPES[nb.type]["inp"]:
            return False
        if any(l["a"] == a and l["b"] == b for l in self.links):
            return False
        if nb.type == "split" and any(l["b"] == b for l in self.links):
            return False
        if na.type == "merge" and any(l["a"] == a for l in self.links):
            return False
        if na.type == "filter" and len(self.outs(na)) >= 2:
            return False
        if nb.type in ("compress", "encrypt", "upload") and na.type in PART_NODES + PHONE_NODES:
            return False
        if nb.type == "assembler" and na.type in FILE_NODES + PHONE_NODES:
            return False
        if nb.type in ("tester", "shop") and na.type in FILE_NODES + PART_NODES:
            return False
        if nb.type == "tester" and na.type == "tester":
            return False
        self.links.append({"a": a, "b": b, "items": []})
        return True

    def delete_node(self, nid):
        n = self.nodes.pop(nid)
        self.money += TYPES[n.type]["cost"] * 0.5
        self.links = [l for l in self.links if nid not in (l["a"], l["b"])]

    def emit(self, n, item):
        outs = self.outs(n)
        if not outs:
            return False
        if n.type == "filter":
            hit = matches(n.mode, item)
            if not hit and len(outs) < 2:
                n.dropped += 1
                return True
            l = outs[0 if hit else 1]
            if len(l["items"]) < 6:
                l["items"].append({"p": 0.0, "it": item})
                return True
            return False
        overflow = n.type == "split" and n.mode == 1
        start = 0 if overflow else n.rr
        for k in range(len(outs)):
            l = outs[(start + k) % len(outs)]
            if len(l["items"]) < 6:
                l["items"].append({"p": 0.0, "it": item})
                if not overflow:
                    n.rr = (start + k + 1) % len(outs)
                return True
        return False

    def update(self, dt):
        self.demand += (1.0 - self.demand) * min(1.0, 0.05 * dt)
        for n in self.nodes.values():
            sp = n.speed
            if n.type in SOURCES:
                if n.type == "download":
                    n.need = 2.0 / sp
                else:
                    n.need = PART_DEF[n.type]["time"] / sp
                n.timer = min(n.timer + dt, n.need)
                if n.timer >= n.need:
                    if n.type == "download":
                        item, price = self.new_file(), 0
                    else:
                        pd = PART_DEF[n.type]
                        item, price = {"kind": pd["kind"], "size": pd["size"], "value": 0}, pd["cost"]
                    if self.money >= price and self.emit(n, item):
                        self.money -= price
                        self.parts_spent += price
                        n.timer = 0.0
                continue
            if n.type == "assembler" and n.busy is None:
                rec = RECIPES[n.mode]
                if all(n.stock[k] for k in rec["needs"]):
                    for k in rec["needs"]:
                        n.stock[k] -= 1
                    n.busy = {"kind": "phone", "size": 3, "value": rec["value"], "q": rec["q"],
                              "tier": rec["name"]}
                    n.timer, n.done, n.need = 0.0, False, (6.0 + len(rec["needs"]) - 2) / sp
            if n.busy is None and n.queue:
                n.busy, n.timer, n.done = n.queue.pop(0), 0.0, False
                it = n.busy
                n.need = {"compress": 1.5, "encrypt": 2.0, "split": 0.2, "merge": 0.2, "filter": 0.3,
                          "buffer": 0.3, "tester": 3.0, "shop": 1.0}.get(n.type, it["size"] / 1.5) / sp
            if n.busy is not None:
                it = n.busy
                if not n.done:
                    n.timer += dt
                    if n.timer >= n.need:
                        n.done = True
                        if n.type == "compress":
                            it["size"] = max(0.5, it["size"] * 0.5)
                        elif n.type == "encrypt":
                            it["value"] *= 2
                        elif n.type == "tester":
                            it["value"] *= 1.5
                            it["tested"] = True
                if n.done:
                    if n.type in ("upload", "shop"):
                        pay = self.sell_phone(it) if n.type == "shop" else it["value"]
                        self.money += pay
                        self.total += pay
                        if n.type == "upload":
                            self.uploaded += 1
                        self.rp += 5 if n.type == "shop" else max(1, round(it["value"] / 6))
                        bk = self.by_kind.setdefault(it.get("kind", "text"), [0, 0.0])
                        bk[0] += 1
                        bk[1] += pay
                        n.busy = None
                    elif self.emit(n, it):
                        n.busy = None
        for l in self.links:
            tgt = self.nodes[l["b"]]
            for e in l["items"]:
                e["p"] = min(1.0, e["p"] + dt * self.wire_speed)
            keep = []
            for e in l["items"]:
                if e["p"] >= 1.0 and self.can_accept(tgt, e["it"]):
                    if tgt.type == "assembler":
                        tgt.stock[e["it"]["kind"]] += 1
                    else:
                        tgt.queue.append(e["it"])
                else:
                    keep.append(e)
            l["items"] = keep

    def to_json(self):
        return {"money": self.money, "total": self.total, "uploaded": self.uploaded, "nid": self.nid,
                "rp": self.rp, "research": sorted(self.research), "by_kind": self.by_kind, "parts_spent": self.parts_spent,
                "demand": self.demand, "critic": self.critic, "phones_sold": self.phones_sold,
                "reviews": self.reviews, "saved_at": time.time(),
                "nodes": [dict(id=n.id, type=n.type, x=n.x, y=n.y, level=n.level, mode=n.mode)
                          for n in self.nodes.values()],
                "links": [[l["a"], l["b"]] for l in self.links]}

    @classmethod
    def from_json(cls, d):
        s = cls()
        s.nodes, s.links = {}, []
        s.money, s.total = d["money"], d["total"]
        s.uploaded, s.nid = d.get("uploaded", 0), d["nid"]
        s.rp, s.research = d.get("rp", 0), set(d.get("research", []))
        for k, v in d.get("by_kind", {}).items():
            s.by_kind[k] = [int(v[0]), float(v[1])]
        s.parts_spent = d.get("parts_spent", 0.0)
        s.demand, s.critic = d.get("demand", 1.0), d.get("critic", 50.0)
        s.phones_sold, s.reviews = d.get("phones_sold", 0), d.get("reviews", [])
        for nd in d["nodes"]:
            s.nodes[nd["id"]] = Node(nd["id"], nd["type"], nd["x"], nd["y"], nd["level"])
            s.nodes[nd["id"]].mode = nd.get("mode", 0)
        for n in s.nodes.values():
            if n.type in UNLOCK:
                s.research.add(UNLOCK[n.type])
        for a, b in d["links"]:
            if a in s.nodes and b in s.nodes:
                s.connect(a, b)
        sa = d.get("saved_at")
        if sa:
            away = min(max(0.0, time.time() - sa), OFFLINE_CAP)
            if away > 60:
                before = s.money
                for _ in range(int(away / 0.25)):
                    s.update(0.25)
                s.events = []
                gain = s.money - before
                if gain > 0:
                    mins = int(away // 60)
                    span = "%dh %dm" % (mins // 60, mins % 60) if mins >= 60 else "%dm" % mins
                    s.events.append("Welcome back! +%s while you were away (%s)" % (money_fmt(gain), span))
        return s


def bez(p0, p3, t):
    dx = max(60, abs(p3[0] - p0[0]) * 0.5)
    p1, p2 = (p0[0] + dx, p0[1]), (p3[0] - dx, p3[1])
    u = 1 - t
    return (u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
            u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1])


def save(sim):
    os.makedirs(os.path.dirname(SAVE), exist_ok=True)
    with open(SAVE, "w") as f:
        json.dump(sim.to_json(), f)


def load():
    try:
        with open(SAVE) as f:
            return Sim.from_json(json.load(f))
    except Exception:
        return Sim()


def main():
    pygame.display.init()
    pygame.font.init()
    W, H = START_W, START_H
    screen = pygame.display.set_mode((W, H), pygame.RESIZABLE)
    pygame.display.set_caption("NodeLab v0.7")
    clock = pygame.time.Clock()
    font, big, small = pygame.font.Font(None, 26), pygame.font.Font(None, 40), pygame.font.Font(None, 20)
    mid = pygame.font.Font(None, 22)
    sim = load()
    cam = [0, 0]
    tool = sel = drag = linking = None
    panning = show_res = show_stats = show_menu = confirm = fs = False
    grab = (0, 0)
    toasts = []
    show_lab = lab_drag = lab_explode = listening = dev = False
    lab_yaw, lab_pitch, lab_recipe = 0.6, 0.2, 0
    lbuf, ltime = "", 0.0
    dev_state = {"speed": 1}
    autosave = 0.0
    tab = "data"
    tab_rects = {"data": pygame.Rect(10, 62, 56, 26), "parts": pygame.Rect(70, 62, 56, 26),
                 "phone": pygame.Rect(130, 62, 60, 26)}
    btn = {t: pygame.Rect(10, 94 + i * 40, SIDE - 20, 36)
           for lst in (ORDER, ORDER_PARTS, ORDER_PHONE) for i, t in enumerate(lst)}
    up_btn = pygame.Rect(10, 420, SIDE - 20, 34)
    mode_btn = pygame.Rect(10, 458, SIDE - 20, 34)
    res_btn = pygame.Rect(10, 496, SIDE - 20, 34)
    stats_btn = pygame.Rect(10, 534, SIDE - 20, 30)
    menu_btn = pygame.Rect(10, 568, SIDE - 20, 24)
    lab_btn = pygame.Rect(10, 338, SIDE - 20, 30)
    panel = pygame.Rect(SIDE + 30, 30, W - SIDE - 60, H - 60)
    res_rects = {k: pygame.Rect(panel.x + 30 + r["pos"][0] * 270, panel.y + 90 + r["pos"][1] * 105, 220, 72)
                 for k, r in RESEARCH.items()}

    def to_world(p):
        return (p[0] - SIDE - cam[0], p[1] - cam[1])

    def node_at(w):
        for n in reversed(list(sim.nodes.values())):
            if n.rect().collidepoint(w):
                return n

    def port_hit(w, which):
        for n in sim.nodes.values():
            ok = TYPES[n.type]["out" if which == "out" else "inp"]
            p = n.out_port() if which == "out" else n.in_port()
            if ok and math.dist(p, w) <= 13:
                return n

    def link_at(w):
        for l in sim.links:
            a, b = sim.nodes[l["a"]].out_port(), sim.nodes[l["b"]].in_port()
            if any(math.dist(bez(a, b, i / 24), w) < 8 for i in range(25)):
                return l

    def make_display(full):
        if full:
            return pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        return pygame.display.set_mode((START_W, START_H), pygame.RESIZABLE)

    def best_recipe():
        if sel in sim.nodes and sim.nodes[sel].type == "assembler":
            return sim.nodes[sel].mode
        return max(i for i, r in enumerate(RECIPES) if r["need_research"] is None or r["need_research"] in sim.research)

    def dev_do(key):
        if key == "m1k":
            sim.money += 1000
        elif key == "m100k":
            sim.money += 100000
        elif key == "m10m":
            sim.money += 10000000
        elif key == "mm1k":
            sim.money = max(0, sim.money - 1000)
        elif key == "m0":
            sim.money = 0
        elif key == "rp100":
            sim.rp += 100
        elif key == "rpm100":
            sim.rp = max(0, sim.rp - 100)
        elif key == "unlock":
            sim.research.update(RESEARCH)
        elif key == "maxnode":
            if sel in sim.nodes:
                sim.nodes[sel].level = 10
        elif key == "speed":
            dev_state["speed"] = {1: 5, 5: 20, 20: 1}[dev_state["speed"]]
        elif key == "market":
            sim.demand, sim.critic = 1.0, 50.0
        elif key == "sim1h":
            before = sim.money
            for _ in range(14400):
                sim.update(0.25)
            sim.events[:] = ["Simulated 1h: %s" % money_fmt(sim.money - before)]
        elif key == "clear":
            for l in sim.links:
                l["items"] = []
            for nd in sim.nodes.values():
                nd.queue, nd.busy, nd.done = [], None, False
                nd.stock = {k: 0 for k in PART_KINDS}

    running = True
    while running:
        dt = min(clock.tick(60) / 1000, 0.1)
        mouse = pygame.mouse.get_pos()
        screen = pygame.display.get_surface()
        W, H = screen.get_size()
        panel = pygame.Rect(SIDE + 30, 30, W - SIDE - 60, H - 60)
        res_rects = {k: pygame.Rect(panel.x + 30 + r["pos"][0] * 270, panel.y + 90 + r["pos"][1] * 105, 220, 72)
                     for k, r in RESEARCH.items()}
        m_panel = pygame.Rect(0, 0, 380, 290)
        m_panel.center = (SIDE + (W - SIDE) // 2, H // 2)
        m_resume = pygame.Rect(m_panel.x + 30, m_panel.y + 70, 320, 44)
        m_full = pygame.Rect(m_panel.x + 30, m_panel.y + 124, 320, 44)
        m_new = pygame.Rect(m_panel.x + 30, m_panel.y + 178, 320, 44)
        lab_view = pygame.Rect(panel.x + 20, panel.y + 80, int(panel.w * 0.58), panel.h - 130)
        dev_panel = pygame.Rect(W - 236, 10, 226, 490)
        dev_rows = [(pygame.Rect(dev_panel.x + 8, dev_panel.y + 44 + i * 28, dev_panel.w - 16, 24), key, label)
                    for i, (label, key) in enumerate(DEV_ROWS)]
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            elif ev.type == pygame.KEYDOWN:
                tnow = pygame.time.get_ticks() / 1000
                if ev.key == pygame.K_LCTRL:
                    listening, lbuf, ltime = not listening, "", tnow
                    continue
                if listening:
                    if ev.key == pygame.K_ESCAPE:
                        listening = False
                    elif ev.unicode and ev.unicode.isalnum():
                        lbuf = (lbuf + ev.unicode.upper())[-24:]
                        ltime = tnow
                        if lbuf.endswith("215DEVMODE"):
                            dev = not dev
                            listening, lbuf = False, ""
                            toasts.append(["Dev mode ON" if dev else "Dev mode OFF", tnow + 4])
                    continue
                if show_lab and ev.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    lab_recipe = ev.key - pygame.K_1
                elif show_lab and ev.key == pygame.K_e:
                    lab_explode = not lab_explode
                elif ev.key == pygame.K_ESCAPE:
                    if show_menu:
                        show_menu = confirm = False
                    elif show_lab:
                        show_lab = False
                    elif show_res or show_stats:
                        show_res = show_stats = False
                    else:
                        tool = None
                elif ev.key == pygame.K_m:
                    show_menu, confirm = not show_menu, False
                elif ev.key == pygame.K_l:
                    show_lab = not show_lab
                    if show_lab:
                        lab_recipe = best_recipe()
                        show_res = show_stats = show_menu = False
                        tool = None
                elif ev.key == pygame.K_F11:
                    fs = not fs
                    screen = make_display(fs)
                elif ev.key == pygame.K_r:
                    show_res, show_stats, tool = not show_res, False, None
                elif ev.key == pygame.K_i:
                    show_stats, show_res, tool = not show_stats, False, None
                elif ev.key == pygame.K_u and sel in sim.nodes:
                    sim.upgrade(sim.nodes[sel])
                elif ev.key == pygame.K_t and sel in sim.nodes:
                    sim.cycle(sim.nodes[sel])
            elif ev.type == pygame.VIDEORESIZE:
                if not fs and (ev.w < MIN_W or ev.h < MIN_H):
                    screen = pygame.display.set_mode((max(ev.w, MIN_W), max(ev.h, MIN_H)), pygame.RESIZABLE)
            elif ev.type == pygame.MOUSEBUTTONDOWN:
                if show_menu:
                    if ev.button == 1:
                        if m_resume.collidepoint(mouse):
                            show_menu = confirm = False
                        elif m_full.collidepoint(mouse):
                            fs = not fs
                            screen = make_display(fs)
                        elif m_new.collidepoint(mouse):
                            if confirm:
                                sim = Sim()
                                cam = [0, 0]
                                sel = tool = None
                                save(sim)
                                show_menu = confirm = False
                                toasts.append(["New game started", pygame.time.get_ticks() / 1000 + 4])
                            else:
                                confirm = True
                        elif not m_panel.collidepoint(mouse):
                            show_menu = confirm = False
                    continue
                if show_lab:
                    if ev.button == 1:
                        if lab_view.collidepoint(mouse):
                            lab_drag = True
                        elif not panel.collidepoint(mouse):
                            show_lab = False
                    continue
                if show_stats:
                    show_stats = False
                    continue
                if show_res:
                    if ev.button == 1:
                        hit = False
                        for k, rr in res_rects.items():
                            if rr.collidepoint(mouse):
                                sim.buy_research(k)
                                hit = True
                        if not hit and not panel.collidepoint(mouse):
                            show_res = False
                    continue
                if dev and dev_panel.collidepoint(mouse):
                    if ev.button == 1:
                        for rr, key, _lbl in dev_rows:
                            if rr.collidepoint(mouse):
                                dev_do(key)
                    continue
                if mouse[0] < SIDE:
                    if ev.button != 1:
                        continue
                    for tn, tr in tab_rects.items():
                        if tr.collidepoint(mouse):
                            tab = tn
                    for t in TAB_LISTS[tab]:
                        if btn[t].collidepoint(mouse) and sim.unlocked(t):
                            tool = t
                    if up_btn.collidepoint(mouse) and sel in sim.nodes:
                        sim.upgrade(sim.nodes[sel])
                    if mode_btn.collidepoint(mouse) and sel in sim.nodes:
                        sim.cycle(sim.nodes[sel])
                    if res_btn.collidepoint(mouse):
                        show_res, tool = True, None
                    if stats_btn.collidepoint(mouse):
                        show_stats, tool = True, None
                    if menu_btn.collidepoint(mouse):
                        show_menu, tool = True, None
                    if tab == "phone" and lab_btn.collidepoint(mouse):
                        show_lab, tool = True, None
                        lab_recipe = best_recipe()
                    continue
                w = to_world(mouse)
                if ev.button == 3:
                    n = node_at(w)
                    if n:
                        sim.delete_node(n.id)
                        sel = None if sel == n.id else sel
                    elif link_at(w):
                        sim.links.remove(link_at(w))
                    else:
                        tool = None
                elif ev.button == 1:
                    if tool:
                        c = sim.cost(tool)
                        if sim.money >= c:
                            sim.money -= c
                            n = sim.add(tool, w[0] - NW // 2, w[1] - NH // 2)
                            sel = n.id
                        continue
                    src = port_hit(w, "out")
                    n = node_at(w)
                    if src:
                        linking = src.id
                    elif n:
                        sel, drag = n.id, n.id
                        grab = (w[0] - n.x, w[1] - n.y)
                    else:
                        sel, panning = None, True
            elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
                if linking is not None:
                    dst = port_hit(to_world(mouse), "in") or node_at(to_world(mouse))
                    if dst and TYPES[dst.type]["inp"]:
                        sim.connect(linking, dst.id)
                linking = drag = None
                panning = lab_drag = False
            elif ev.type == pygame.MOUSEMOTION:
                if lab_drag:
                    lab_yaw += ev.rel[0] * 0.01
                    lab_pitch = max(-1.2, min(1.2, lab_pitch + ev.rel[1] * 0.01))
                elif drag in sim.nodes:
                    w = to_world(mouse)
                    sim.nodes[drag].x, sim.nodes[drag].y = w[0] - grab[0], w[1] - grab[1]
                elif panning:
                    cam[0] += ev.rel[0]
                    cam[1] += ev.rel[1]
        keys = pygame.key.get_pressed()
        if not listening:
            cam[0] += (keys[pygame.K_a] - keys[pygame.K_d]) * 400 * dt
            cam[1] += (keys[pygame.K_w] - keys[pygame.K_s]) * 400 * dt
        if listening and pygame.time.get_ticks() / 1000 - ltime > 12:
            listening = False
        if show_lab and not lab_drag:
            lab_yaw += dt * 0.7

        for _ in range(dev_state["speed"] if dev else 1):
            sim.update(dt)
        now = pygame.time.get_ticks() / 1000
        while sim.events:
            toasts.append([sim.events.pop(0), now + 5.0])
        toasts = [t for t in toasts if t[1] > now][-4:]
        autosave += dt
        if autosave > 15:
            autosave = 0
            save(sim)

        # ---- draw ----
        screen.fill((22, 24, 32))
        ox, oy = SIDE + cam[0], cam[1]
        gx, gy = int(ox % 40), int(oy % 40)
        for x in range(SIDE + gx, W, 40):
            pygame.draw.line(screen, (30, 33, 44), (x, 0), (x, H))
        for y in range(gy, H, 40):
            pygame.draw.line(screen, (30, 33, 44), (SIDE, y), (W, y))
        off = lambda p: (p[0] + ox, p[1] + oy)
        cnt = {}
        for l in sim.links:
            na = sim.nodes[l["a"]]
            a, b = na.out_port(), sim.nodes[l["b"]].in_port()
            pygame.draw.lines(screen, (90, 100, 130), False,
                              [off(bez(a, b, i / 24)) for i in range(25)], 3)
            if na.type in ("filter", "split"):
                idx = cnt.get(na.id, 0)
                cnt[na.id] = idx + 1
                if na.type == "filter":
                    txt, tc = (("match", (120, 230, 140)), ("other", (240, 130, 130)))[min(idx, 1)]
                else:
                    txt, tc = str(idx + 1), (240, 190, 200)
                screen.blit(small.render(txt, True, tc), off(bez(a, b, 0.2)))
            for e in l["items"]:
                pygame.draw.circle(screen, ITEM_COLORS.get(e["it"].get("kind"), (255, 255, 255)),
                                   off(bez(a, b, e["p"])), int(3 + min(e["it"]["size"], 5) * 0.8))
        if linking in sim.nodes:
            pygame.draw.line(screen, (200, 200, 255), off(sim.nodes[linking].out_port()), mouse, 2)
        for n in sim.nodes.values():
            info = TYPES[n.type]
            r = n.rect().move(ox, oy)
            pygame.draw.rect(screen, (40, 44, 58), r, border_radius=8)
            pygame.draw.rect(screen, info["color"], r, 3 if n.id != sel else 5, border_radius=8)
            title = font.render(info["name"], True, (235, 235, 245))
            if title.get_width() > NW - 14:
                title = mid.render(info["name"], True, (235, 235, 245))
            screen.blit(title, (r.x + 8, r.y + 6))
            screen.blit(small.render("Lv %d  x%.1f" % (n.level, n.speed), True, (170, 175, 195)),
                        (r.x + 8, r.y + 28))
            if n.type in PART_DEF:
                screen.blit(small.render("$%d / part" % PART_DEF[n.type]["cost"], True, (170, 175, 195)),
                            (r.x + 8, r.y + 44))
            elif n.type == "assembler":
                rec = RECIPES[n.mode]
                have = sum(1 for k in rec["needs"] if n.stock[k])
                screen.blit(small.render("%s  %d/%d parts" % (rec["name"], have, len(rec["needs"])), True,
                                         (170, 175, 195)), (r.x + 8, r.y + 44))
            elif n.type != "download":
                q = len(n.queue) + (n.busy is not None)
                tag = MODE_TAG[n.type][n.mode] + "  " if n.type in MODE_TAG else ""
                extra = " -%d" % n.dropped if n.dropped else ""
                screen.blit(small.render("%sq%d%s" % (tag, q, extra), True, (170, 175, 195)),
                            (r.x + 8, r.y + 44))
            frac = n.timer / n.need if n.need else 0
            if n.type in SOURCES or n.busy is not None:
                pygame.draw.rect(screen, info["color"], (r.x + 6, r.bottom - 8, (NW - 12) * min(1, frac), 4))
            if info["inp"]:
                pygame.draw.circle(screen, (200, 205, 225), off(n.in_port()), 8)
            if info["out"]:
                pygame.draw.circle(screen, info["color"], off(n.out_port()), 8)
        if tool:
            ghost = pygame.Rect(0, 0, NW, NH)
            ghost.center = mouse
            pygame.draw.rect(screen, TYPES[tool]["color"], ghost, 2, border_radius=8)

        # sidebar
        pygame.draw.rect(screen, (30, 33, 45), (0, 0, SIDE, H))
        screen.blit(big.render(money_fmt(sim.money), True, (120, 255, 150)), (12, 14))
        screen.blit(small.render("%d uploads" % sim.uploaded, True, (170, 175, 195)), (12, 48))
        screen.blit(small.render("%d RP" % sim.rp, True, (130, 200, 255)), (120, 48))
        for tn, tr in tab_rects.items():
            pygame.draw.rect(screen, (70, 80, 110) if tn == tab else (45, 50, 68), tr, border_radius=6)
            screen.blit(mid.render({"data": "Data", "parts": "Parts", "phone": "Phones"}[tn], True,
                                   (235, 235, 245)), (tr.x + 8, tr.y + 6))
        for t in TAB_LISTS[tab]:
            r = btn[t]
            info = TYPES[t]
            open_ = sim.unlocked(t)
            ok = open_ and sim.money >= sim.cost(t)
            pygame.draw.rect(screen, (55, 60, 80) if t != tool else (80, 90, 120), r, border_radius=6)
            pygame.draw.rect(screen, info["color"] if ok else (90, 90, 100), r, 2, border_radius=6)
            title = "%s  $%d" % (info["name"], sim.cost(t)) if open_ else "%s  (locked)" % info["name"]
            screen.blit(mid.render(title, True, (235, 235, 245) if ok else (130, 130, 140)), (r.x + 8, r.y + 3))
            screen.blit(small.render(info["desc"] if open_ else "Research to unlock", True, (160, 165, 185)),
                        (r.x + 8, r.y + 20))
        if sel in sim.nodes:
            n = sim.nodes[sel]
            ok = sim.money >= sim.upgrade_cost(n)
            pygame.draw.rect(screen, (60, 100, 70) if ok else (60, 60, 66), up_btn, border_radius=6)
            screen.blit(mid.render("Upgrade (U) $%d" % sim.upgrade_cost(n), True, (235, 235, 245)),
                        (up_btn.x + 8, up_btn.y + 11))
            if n.type in MODES:
                pygame.draw.rect(screen, (70, 60, 100), mode_btn, border_radius=6)
                screen.blit(mid.render("T: " + MODES[n.type][n.mode], True, (235, 235, 245)),
                            (mode_btn.x + 8, mode_btn.y + 11))
        ready = any(sim.research_state(k) == "ready" for k in RESEARCH)
        pygame.draw.rect(screen, (50, 70, 110), res_btn, border_radius=6)
        pygame.draw.rect(screen, (255, 200, 80) if ready else (90, 110, 150), res_btn, 2, border_radius=6)
        screen.blit(font.render("Research (R)", True, (235, 235, 245)), (res_btn.x + 8, res_btn.y + 10))
        pygame.draw.rect(screen, (50, 58, 82), stats_btn, border_radius=6)
        screen.blit(mid.render("File stats (I)", True, (235, 235, 245)), (stats_btn.x + 8, stats_btn.y + 8))
        pygame.draw.rect(screen, (50, 58, 82), menu_btn, border_radius=6)
        screen.blit(small.render("Menu (M)", True, (235, 235, 245)), (menu_btn.x + 8, menu_btn.y + 5))
        if tab == "phone":
            bx = pygame.Rect(10, 222, SIDE - 20, 108)
            pygame.draw.rect(screen, (36, 40, 54), bx, border_radius=6)
            screen.blit(mid.render("Phone market", True, (235, 235, 245)), (bx.x + 8, bx.y + 6))
            screen.blit(small.render("Demand %d%%" % round(sim.demand * 100), True, (170, 175, 195)),
                        (bx.x + 8, bx.y + 26))
            pygame.draw.rect(screen, (50, 54, 70), (bx.x + 8, bx.y + 42, bx.w - 16, 8), border_radius=4)
            dcol = (120, 230, 140) if sim.demand >= 0.85 else ((240, 190, 90) if sim.demand >= 0.55 else (240, 110, 110))
            pygame.draw.rect(screen, dcol, (bx.x + 8, bx.y + 42, (bx.w - 16) * min(1.0, sim.demand / 1.5), 8),
                             border_radius=4)
            screen.blit(small.render("Critics %d/100" % round(sim.critic), True, (170, 175, 195)),
                        (bx.x + 8, bx.y + 56))
            pygame.draw.rect(screen, (50, 54, 70), (bx.x + 8, bx.y + 72, bx.w - 16, 8), border_radius=4)
            pygame.draw.rect(screen, (130, 200, 255), (bx.x + 8, bx.y + 72, (bx.w - 16) * sim.critic / 100, 8),
                             border_radius=4)
            last = sim.reviews[-1] if sim.reviews else None
            screen.blit(small.render("%s %d/10" % (last[0], last[1]) if last else "No reviews yet", True,
                                     (150, 155, 175)), (bx.x + 8, bx.y + 88))
            pygame.draw.rect(screen, (60, 70, 110), lab_btn, border_radius=6)
            screen.blit(mid.render("Phone Lab 3D (L)", True, (235, 235, 245)), (lab_btn.x + 8, lab_btn.y + 8))
        for i, line in enumerate(["Drag port->port to link", "Right-click: delete",
                                  "Drag empty / WASD: pan", "Esc: cancel placing",
                                  "T: change node mode"]):
            if max(H - 103, 600) + i * 18 + 14 <= H:
                screen.blit(small.render(line, True, (130, 135, 155)), (12, max(H - 103, 600) + i * 18))

        if dev:
            pygame.draw.rect(screen, (46, 30, 36), dev_panel, border_radius=8)
            pygame.draw.rect(screen, (230, 90, 90), dev_panel, 2, border_radius=8)
            screen.blit(mid.render("DEV MODE", True, (255, 170, 170)), (dev_panel.x + 8, dev_panel.y + 6))
            screen.blit(small.render("type 215DEVMODE again to exit", True, (200, 150, 150)),
                        (dev_panel.x + 8, dev_panel.y + 24))
            for rr, key, label in dev_rows:
                pygame.draw.rect(screen, (80, 44, 52), rr, border_radius=5)
                txt = "Speed: x%d" % dev_state["speed"] if key == "speed" else label
                screen.blit(small.render(txt, True, (240, 225, 225)), (rr.x + 8, rr.y + 5))
            dy = dev_rows[-1][0].bottom + 8
            for i, line in enumerate(["FPS %d" % clock.get_fps(),
                                      "Nodes %d   Wires %d" % (len(sim.nodes), len(sim.links)),
                                      "Items on wires %d" % sum(len(l["items"]) for l in sim.links),
                                      "Demand %.2f   Critics %.0f" % (sim.demand, sim.critic)]):
                screen.blit(small.render(line, True, (210, 190, 190)), (dev_panel.x + 8, dy + i * 16))

        if show_res:
            ov = pygame.Surface((W - SIDE, H), pygame.SRCALPHA)
            ov.fill((0, 0, 0, 150))
            screen.blit(ov, (SIDE, 0))
            pygame.draw.rect(screen, (30, 33, 45), panel, border_radius=10)
            pygame.draw.rect(screen, (90, 100, 130), panel, 2, border_radius=10)
            screen.blit(big.render("Research", True, (235, 235, 245)), (panel.x + 20, panel.y + 14))
            screen.blit(font.render("%d RP  -  uploads earn RP  -  R / Esc to close" % sim.rp, True,
                                    (130, 200, 255)), (panel.x + 20, panel.y + 52))
            for k, rr in res_rects.items():
                for q in RESEARCH[k]["req"]:
                    qr = res_rects[q]
                    if qr.x == rr.x:
                        pygame.draw.line(screen, (90, 100, 130), qr.midbottom, rr.midtop, 3)
                    else:
                        pygame.draw.line(screen, (90, 100, 130), qr.midright, rr.midleft, 3)
            for k, rr in res_rects.items():
                st = sim.research_state(k)
                col = {"owned": (90, 200, 140), "ready": (255, 200, 80), "poor": (110, 120, 150),
                       "locked": (60, 64, 80), "soon": (60, 64, 80)}[st]
                dim = (235, 235, 245) if st in ("owned", "ready", "poor") else (120, 120, 135)
                pygame.draw.rect(screen, (44, 48, 64), rr, border_radius=8)
                pygame.draw.rect(screen, col, rr, 3, border_radius=8)
                screen.blit(font.render(RESEARCH[k]["name"], True, dim), (rr.x + 10, rr.y + 8))
                screen.blit(small.render(RESEARCH[k]["desc"], True, (170, 175, 195)), (rr.x + 10, rr.y + 32))
                label = {"owned": "Researched", "soon": "Coming soon",
                         "locked": "Needs earlier research"}.get(st, "%d RP" % RESEARCH[k]["cost"])
                screen.blit(small.render(label, True, col), (rr.x + 10, rr.y + 50))
        if show_stats:
            ov = pygame.Surface((W - SIDE, H), pygame.SRCALPHA)
            ov.fill((0, 0, 0, 150))
            screen.blit(ov, (SIDE, 0))
            pygame.draw.rect(screen, (30, 33, 45), panel, border_radius=10)
            pygame.draw.rect(screen, (90, 100, 130), panel, 2, border_radius=10)
            screen.blit(big.render("File stats", True, (235, 235, 245)), (panel.x + 20, panel.y + 14))
            screen.blit(font.render("Bigger files upload slower but pay more  -  I / Esc / click to close",
                                    True, (130, 200, 255)), (panel.x + 20, panel.y + 52))
            for i, (k, kd) in enumerate(STAT_ROWS):
                y = panel.y + 104 + i * 52
                cnt, earned = sim.by_kind.get(k, [0, 0])
                pygame.draw.circle(screen, kd["color"], (panel.x + 40, y + 14), 10)
                screen.blit(font.render(kd["name"], True, (235, 235, 245)), (panel.x + 64, y + 2))
                screen.blit(small.render(kd["detail"], True, (170, 175, 195)), (panel.x + 64, y + 26))
                screen.blit(font.render("%d %s" % (cnt, "sold" if k == "phone" else "uploaded"), True, (235, 235, 245)), (panel.x + 300, y + 8))
                screen.blit(font.render("%s earned" % money_fmt(earned), True, (120, 255, 150)),
                            (panel.x + 520, y + 8))
            mix = WEIGHTS_BETTER if "sources" in sim.research else WEIGHTS
            tot = sum(mix.values())
            screen.blit(small.render("Download mix: " + "  ".join("%s %d%%" % (KINDS[k]["name"], round(100 * v / tot))
                                                                for k, v in mix.items()),
                                     True, (160, 165, 185)), (panel.x + 20, panel.y + 436))
            screen.blit(small.render("Tip: Compressors halve size, so big files upload twice as fast.",
                                     True, (160, 165, 185)), (panel.x + 20, panel.y + 456))
            screen.blit(small.render("Parts spent so far: %s" % money_fmt(sim.parts_spent), True, (240, 190, 140)),
                        (panel.x + 20, panel.y + 478))
            screen.blit(small.render("Phone market: demand %d%%, critics %d/100, %d phones sold" %
                                     (round(sim.demand * 100), round(sim.critic), sim.phones_sold),
                                     True, (200, 200, 230)), (panel.x + 20, panel.y + 500))
            for j, (cn, cs, cb) in enumerate(reversed(sim.reviews[-2:])):
                screen.blit(small.render("%s %d/10 - %s" % (cn, cs, cb), True, (170, 175, 195)),
                            (panel.x + 20, panel.y + 522 + j * 20))
        if show_lab:
            ov = pygame.Surface((W - SIDE, H), pygame.SRCALPHA)
            ov.fill((0, 0, 0, 150))
            screen.blit(ov, (SIDE, 0))
            pygame.draw.rect(screen, (30, 33, 45), panel, border_radius=10)
            pygame.draw.rect(screen, (90, 100, 130), panel, 2, border_radius=10)
            screen.blit(big.render("Phone Lab", True, (235, 235, 245)), (panel.x + 20, panel.y + 14))
            screen.blit(font.render("Drag to spin  -  E: exploded view  -  1 / 2 / 3: recipe  -  L / Esc: close",
                                    True, (130, 200, 255)), (panel.x + 20, panel.y + 52))
            rec = RECIPES[lab_recipe]
            pygame.draw.rect(screen, (22, 26, 38), lab_view, border_radius=10)
            pygame.draw.rect(screen, (70, 78, 105), lab_view, 2, border_radius=10)
            screen.set_clip(lab_view)
            render_boxes(screen, lab_view, phone_boxes(lab_recipe, lab_explode), lab_yaw, lab_pitch)
            screen.set_clip(None)
            ix, iy = lab_view.right + 30, panel.y + 90
            screen.blit(big.render("%s phone" % rec["name"], True, (235, 235, 245)), (ix, iy))
            for i, k in enumerate(rec["needs"]):
                pygame.draw.circle(screen, ITEM_COLORS[k], (ix + 8, iy + 52 + i * 26), 8)
                screen.blit(font.render("%s   $%d" % (k.capitalize(), PART_COST[k]), True, (225, 225, 235)),
                            (ix + 26, iy + 44 + i * 26))
            yy = iy + 52 + len(rec["needs"]) * 26 + 14
            cost = sum(PART_COST[k] for k in rec["needs"])
            for line, col in (("Parts cost: $%d" % cost, (240, 190, 140)),
                              ("Base value: $%d   (tested $%d)" % (rec["value"], rec["value"] * 1.5),
                               (120, 255, 150)),
                              ("Critic quality: %d   (tested %d)" % (rec["q"], rec["q"] + 30), (150, 200, 255)),
                              ("Build time: %gs" % (6.0 + len(rec["needs"]) - 2), (200, 200, 215))):
                screen.blit(small.render(line, True, col), (ix, yy))
                yy += 22
            need = rec["need_research"]
            if need and need not in sim.research:
                screen.blit(small.render("Needs research: %s" % RESEARCH[need]["name"], True, (255, 170, 90)),
                            (ix, yy + 6))

        if show_menu:
            ov = pygame.Surface((W, H), pygame.SRCALPHA)
            ov.fill((0, 0, 0, 160))
            screen.blit(ov, (0, 0))
            pygame.draw.rect(screen, (30, 33, 45), m_panel, border_radius=10)
            pygame.draw.rect(screen, (90, 100, 130), m_panel, 2, border_radius=10)
            screen.blit(big.render("Menu", True, (235, 235, 245)), (m_panel.x + 30, m_panel.y + 18))
            for rr, label, col in ((m_resume, "Resume", (70, 110, 80)),
                                   (m_full, "Fullscreen on/off (F11)", (60, 70, 105)),
                                   (m_new, "Click again to wipe your save" if confirm else "Start a new game",
                                    (150, 60, 60) if confirm else (80, 60, 60))):
                pygame.draw.rect(screen, col, rr, border_radius=8)
                screen.blit(font.render(label, True, (240, 240, 245)), (rr.x + 14, rr.y + 12))
            screen.blit(small.render("NodeLab v0.7  -  resize or maximize the window",
                                     True, (150, 155, 175)), (m_panel.x + 30, m_panel.y + 248))
        if listening:
            msg = "Listening for keys...  " + (lbuf if lbuf else "(type the code, Esc to cancel)")
            lsurf = font.render(msg, True, (255, 235, 180))
            lr = pygame.Rect(0, 0, lsurf.get_width() + 28, 36)
            lr.midbottom = (SIDE + (W - SIDE) // 2, H - 16)
            pulse = 150 + int(90 * math.sin(pygame.time.get_ticks() / 180))
            pygame.draw.rect(screen, (50, 40, 20), lr, border_radius=8)
            pygame.draw.rect(screen, (255, pulse, 60), lr, 2, border_radius=8)
            screen.blit(lsurf, (lr.x + 14, lr.y + 9))
        for i, (txt, _) in enumerate(toasts):
            tsurf = mid.render(txt, True, (235, 235, 245))
            tr = pygame.Rect(0, 0, tsurf.get_width() + 24, 30)
            tr.midtop = (SIDE + (W - SIDE) // 2, 14 + i * 36)
            pygame.draw.rect(screen, (40, 52, 80), tr, border_radius=8)
            pygame.draw.rect(screen, (110, 140, 200), tr, 2, border_radius=8)
            screen.blit(tsurf, (tr.x + 12, tr.y + 8))
        pygame.display.flip()

    save(sim)
    pygame.quit()


if __name__ == "__main__":
    main()
