#!/usr/bin/env python3
"""NodeLab v0.4 - a 2D node-network idle game.
Download files -> process them -> upload them for money. Research unlocks more. Phones come later."""
import json
import math
import os
import random
import sys

import pygame

W, H, SIDE = 1100, 700, 200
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
}
ORDER = ["download", "compress", "encrypt", "split", "merge", "filter", "buffer", "upload"]
UNLOCK = {"compress": "compress", "encrypt": "encrypt", "split": "routing", "merge": "routing",
          "filter": "filtering", "buffer": "caching"}
MODES = {"split": ["Round-robin", "Overflow"],
         "filter": ["Big files", "Small files", "High value", "Docs & images", "Audio & video", "Programs"]}
MODE_TAG = {"split": ["RR", "OVF"], "filter": ["BIG", "SMALL", "VALUE", "DOC", "MEDIA", "PROG"]}
KINDS = {
    "text": dict(name="Document", size=1, value=3, color=(225, 225, 240)),
    "image": dict(name="Image", size=2, value=7, color=(120, 200, 255)),
    "audio": dict(name="Audio", size=3, value=12, color=(130, 230, 140)),
    "program": dict(name="Program", size=4, value=20, color=(240, 160, 90)),
    "video": dict(name="Video", size=5, value=30, color=(240, 100, 200)),
}
WEIGHTS = {"text": 45, "image": 30, "audio": 15, "program": 7, "video": 3}
WEIGHTS_BETTER = {"text": 25, "image": 30, "audio": 25, "program": 12, "video": 8}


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
    "sources": dict(name="Better Sources", cost=45, req=["filtering"], pos=(2, 3),
                    desc="More audio, programs, video"),
    "phones": dict(name="Phone Factory", cost=150, req=["encrypt", "buffers"], pos=(2, 0.5),
                   desc="Coming in a later update", soon=True),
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
        self.by_kind = {k: [0, 0.0] for k in KINDS}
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
        for n in self.nodes.values():
            sp = n.speed
            if n.type == "download":
                n.need = 2.0 / sp
                n.timer = min(n.timer + dt, n.need)
                if n.timer >= n.need:
                    if self.emit(n, self.new_file()):
                        n.timer = 0.0
                continue
            if n.busy is None and n.queue:
                n.busy, n.timer, n.done = n.queue.pop(0), 0.0, False
                it = n.busy
                n.need = {"compress": 1.5, "encrypt": 2.0, "split": 0.2, "merge": 0.2, "filter": 0.3,
                          "buffer": 0.3}.get(n.type, it["size"] / 1.5) / sp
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
                if n.done:
                    if n.type == "upload":
                        self.money += it["value"]
                        self.total += it["value"]
                        self.uploaded += 1
                        self.rp += max(1, round(it["value"] / 6))
                        bk = self.by_kind.setdefault(it.get("kind", "text"), [0, 0.0])
                        bk[0] += 1
                        bk[1] += it["value"]
                        n.busy = None
                    elif self.emit(n, it):
                        n.busy = None
        for l in self.links:
            tgt = self.nodes[l["b"]]
            for e in l["items"]:
                e["p"] = min(1.0, e["p"] + dt * self.wire_speed)
            keep = []
            for e in l["items"]:
                if e["p"] >= 1.0 and len(tgt.queue) < (20 if tgt.type == "buffer" else self.qcap):
                    tgt.queue.append(e["it"])
                else:
                    keep.append(e)
            l["items"] = keep

    def to_json(self):
        return {"money": self.money, "total": self.total, "uploaded": self.uploaded, "nid": self.nid,
                "rp": self.rp, "research": sorted(self.research), "by_kind": self.by_kind,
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
        for nd in d["nodes"]:
            s.nodes[nd["id"]] = Node(nd["id"], nd["type"], nd["x"], nd["y"], nd["level"])
            s.nodes[nd["id"]].mode = nd.get("mode", 0)
        for n in s.nodes.values():
            if n.type in UNLOCK:
                s.research.add(UNLOCK[n.type])
        for a, b in d["links"]:
            if a in s.nodes and b in s.nodes:
                s.connect(a, b)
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
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("NodeLab v0.4")
    clock = pygame.time.Clock()
    font, big, small = pygame.font.Font(None, 26), pygame.font.Font(None, 40), pygame.font.Font(None, 20)
    mid = pygame.font.Font(None, 22)
    sim = load()
    cam = [0, 0]
    tool = sel = drag = linking = None
    panning = show_res = show_stats = False
    grab = (0, 0)
    autosave = 0.0
    btn = {t: pygame.Rect(10, 66 + i * 44, SIDE - 20, 40) for i, t in enumerate(ORDER)}
    up_btn = pygame.Rect(10, 430, SIDE - 20, 36)
    mode_btn = pygame.Rect(10, 472, SIDE - 20, 36)
    res_btn = pygame.Rect(10, 514, SIDE - 20, 36)
    stats_btn = pygame.Rect(10, 556, SIDE - 20, 30)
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

    running = True
    while running:
        dt = min(clock.tick(60) / 1000, 0.1)
        mouse = pygame.mouse.get_pos()
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    if show_res or show_stats:
                        show_res = show_stats = False
                    else:
                        tool = None
                elif ev.key == pygame.K_r:
                    show_res, show_stats, tool = not show_res, False, None
                elif ev.key == pygame.K_i:
                    show_stats, show_res, tool = not show_stats, False, None
                elif ev.key == pygame.K_u and sel in sim.nodes:
                    sim.upgrade(sim.nodes[sel])
                elif ev.key == pygame.K_t and sel in sim.nodes:
                    cycle_mode(sim.nodes[sel])
            elif ev.type == pygame.MOUSEBUTTONDOWN:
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
                if mouse[0] < SIDE:
                    if ev.button != 1:
                        continue
                    for t, r in btn.items():
                        if r.collidepoint(mouse) and sim.unlocked(t):
                            tool = t
                    if up_btn.collidepoint(mouse) and sel in sim.nodes:
                        sim.upgrade(sim.nodes[sel])
                    if mode_btn.collidepoint(mouse) and sel in sim.nodes:
                        cycle_mode(sim.nodes[sel])
                    if res_btn.collidepoint(mouse):
                        show_res, tool = True, None
                    if stats_btn.collidepoint(mouse):
                        show_stats, tool = True, None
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
                panning = False
            elif ev.type == pygame.MOUSEMOTION:
                if drag in sim.nodes:
                    w = to_world(mouse)
                    sim.nodes[drag].x, sim.nodes[drag].y = w[0] - grab[0], w[1] - grab[1]
                elif panning:
                    cam[0] += ev.rel[0]
                    cam[1] += ev.rel[1]
        keys = pygame.key.get_pressed()
        cam[0] += (keys[pygame.K_a] - keys[pygame.K_d]) * 400 * dt
        cam[1] += (keys[pygame.K_w] - keys[pygame.K_s]) * 400 * dt

        sim.update(dt)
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
                kd = KINDS.get(e["it"].get("kind"), KINDS["text"])
                pygame.draw.circle(screen, kd["color"], off(bez(a, b, e["p"])),
                                   int(3 + min(e["it"]["size"], 5) * 0.8))
        if linking in sim.nodes:
            pygame.draw.line(screen, (200, 200, 255), off(sim.nodes[linking].out_port()), mouse, 2)
        for n in sim.nodes.values():
            info = TYPES[n.type]
            r = n.rect().move(ox, oy)
            pygame.draw.rect(screen, (40, 44, 58), r, border_radius=8)
            pygame.draw.rect(screen, info["color"], r, 3 if n.id != sel else 5, border_radius=8)
            screen.blit(font.render(info["name"], True, (235, 235, 245)), (r.x + 8, r.y + 6))
            screen.blit(small.render("Lv %d  x%.1f" % (n.level, n.speed), True, (170, 175, 195)),
                        (r.x + 8, r.y + 28))
            if n.type != "download":
                q = len(n.queue) + (n.busy is not None)
                tag = MODE_TAG[n.type][n.mode] + "  " if n.type in MODE_TAG else ""
                extra = " -%d" % n.dropped if n.dropped else ""
                screen.blit(small.render("%sq%d%s" % (tag, q, extra), True, (170, 175, 195)),
                            (r.x + 8, r.y + 44))
            frac = n.timer / n.need if n.need else 0
            if n.type == "download" or n.busy is not None:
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
        for t, r in btn.items():
            info = TYPES[t]
            open_ = sim.unlocked(t)
            ok = open_ and sim.money >= sim.cost(t)
            pygame.draw.rect(screen, (55, 60, 80) if t != tool else (80, 90, 120), r, border_radius=6)
            pygame.draw.rect(screen, info["color"] if ok else (90, 90, 100), r, 2, border_radius=6)
            title = "%s  $%d" % (info["name"], sim.cost(t)) if open_ else "%s  (locked)" % info["name"]
            screen.blit(mid.render(title, True, (235, 235, 245) if ok else (130, 130, 140)), (r.x + 8, r.y + 4))
            screen.blit(small.render(info["desc"] if open_ else "Research to unlock", True, (160, 165, 185)),
                        (r.x + 8, r.y + 22))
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
        for i, line in enumerate(["Drag port->port to link", "Right-click: delete",
                                  "Drag empty / WASD: pan", "Esc: cancel placing",
                                  "T: change node mode"]):
            screen.blit(small.render(line, True, (130, 135, 155)), (12, H - 103 + i * 18))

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
            for i, (k, kd) in enumerate(KINDS.items()):
                y = panel.y + 110 + i * 62
                cnt, earned = sim.by_kind.get(k, [0, 0])
                pygame.draw.circle(screen, kd["color"], (panel.x + 40, y + 14), 10)
                screen.blit(font.render(kd["name"], True, (235, 235, 245)), (panel.x + 64, y + 2))
                screen.blit(small.render("size %g   base $%d" % (kd["size"], kd["value"]), True, (170, 175, 195)),
                            (panel.x + 64, y + 26))
                screen.blit(font.render("%d uploaded" % cnt, True, (235, 235, 245)), (panel.x + 300, y + 8))
                screen.blit(font.render("%s earned" % money_fmt(earned), True, (120, 255, 150)),
                            (panel.x + 520, y + 8))
            mix = WEIGHTS_BETTER if "sources" in sim.research else WEIGHTS
            tot = sum(mix.values())
            screen.blit(small.render("Download mix: " + "  ".join("%s %d%%" % (KINDS[k]["name"], round(100 * v / tot))
                                                                for k, v in mix.items()),
                                     True, (160, 165, 185)), (panel.x + 20, panel.y + 440))
            screen.blit(small.render("Tip: Compressors halve size, so big files upload twice as fast.",
                                     True, (160, 165, 185)), (panel.x + 20, panel.y + 464))
        pygame.display.flip()

    save(sim)
    pygame.quit()


if __name__ == "__main__":
    main()
