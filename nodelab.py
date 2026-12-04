#!/usr/bin/env python3
"""NodeLab v0.8.3 - a 2D node-network idle game.
Download files -> process them -> upload them for money. Research unlocks more. Phones come later."""
import json
import math
import os
import random
import sys
import time

import pygame

START_W, START_H, SIDE = 1100, 700, 200
MIN_W, MIN_H = 1000, 660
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
    "partstore": dict(name="Part Storage", cost=200, color=(240, 190, 110), inp=True, out=True,
                      desc="Stores up to 30 phone parts"),
    "cpu": dict(name="CPU", cost=2500, color=(80, 220, 200), inp=True, out=True,
                desc="Chip in, cycles out (speed boost)"),
    "gpu": dict(name="GPU", cost=3200, color=(160, 120, 255), inp=True, out=True,
                desc="Chip in, hash power out"),
    "miner": dict(name="Miner", cost=1500, color=(255, 200, 40), inp=True, out=True,
                  desc="Hash in, coins out"),
    "seller": dict(name="Crypto Seller", cost=600, color=(110, 230, 120), inp=True, out=False,
                   desc="Sells coins at market price"),
    "autoseller": dict(name="Auto Seller", cost=1800, color=(70, 255, 170), inp=True, out=False,
                       desc="Sells coins at your set prices"),
    "lab": dict(name="Research Lab", cost=150, color=(120, 200, 255), inp=True, out=False,
                desc="Files in, RP out"),
    "archiver": dict(name="Archiver", cost=400, color=(255, 215, 120), inp=True, out=True,
                     desc="Packs 4 files (+25%)"),
    "shredder": dict(name="Shredder", cost=60, color=(150, 150, 165), inp=True, out=False,
                     desc="Deletes anything"),
    "phonelab": dict(name="Phone R&D", cost=1500, color=(170, 230, 255), inp=True, out=False,
                     desc="Phones in, RP out"),
    "marketing": dict(name="Marketing", cost=3000, color=(255, 120, 200), inp=False, out=False,
                      desc="Costs $/s, lifts demand"),
}
ORDER = ["download", "compress", "encrypt", "split", "merge", "filter", "buffer", "archiver", "shredder",
         "lab", "upload"]
ORDER_PARTS = ["chipfab", "screenmaker", "batterymaker", "casemaker", "cameramaker", "speakermaker",
               "partstore"]
ORDER_PHONE = ["assembler", "tester", "shop", "phonelab", "marketing"]
ORDER_HW = ["cpu", "gpu"]
ORDER_CRYPTO = ["miner", "seller", "autoseller"]
TAB_LISTS = {"data": ORDER, "parts": ORDER_PARTS, "phone": ORDER_PHONE, "hw": ORDER_HW, "crypto": ORDER_CRYPTO}
CRYPTO_NODES = ("cpu", "gpu", "miner", "seller", "autoseller")
SELLERS = ("seller", "autoseller")
RELAYS = ("split", "merge", "filter", "buffer", "shredder")
BOOSTABLE = ("compress", "encrypt", "archiver", "upload", "lab", "tester", "shop", "phonelab", "assembler",
             "gpu", "miner")
CPU_CYCLES, GPU_HASHES = 3, 8          # outputs per chip
BOOST_SECS, BOOST_CAP = 8.0, 60.0      # each cycle = 8 s of double speed (while working), stacks to 60 s
COINS = {
    "usdt": dict(name="Tether", sym="USDT", color=(80, 200, 150), hashes=1, price=4.5, vol=0.0, need=None),
    "doge": dict(name="Dogecoin", sym="DOGE", color=(235, 200, 90), hashes=2, price=10.0, vol=0.35, need="altcoins"),
    "ltc": dict(name="Litecoin", sym="LTC", color=(170, 190, 230), hashes=3, price=16.5, vol=0.28, need="altcoins"),
    "sol": dict(name="Solana", sym="SOL", color=(170, 110, 255), hashes=4, price=24.0, vol=0.40, need="bigcoins"),
    "eth": dict(name="Ethereum", sym="ETH", color=(120, 140, 255), hashes=6, price=39.0, vol=0.45, need="bigcoins"),
    "btc": dict(name="Bitcoin", sym="BTC", color=(255, 160, 50), hashes=10, price=70.0, vol=0.30, need="bigcoins"),
}
COIN_ORDER = ["usdt", "doge", "ltc", "sol", "eth", "btc"]
SELL_MODES = ["Instant", "Hold (manual)"]
AUTO_MODES = ["Auto (your prices)", "Paused"]
DEFAULT_RULES = {"usdt": 0, "doge": 130, "ltc": 130, "sol": 135, "eth": 140, "btc": 140}   # auto-sell at % of normal
SOURCES = ("download", "chipfab", "screenmaker", "batterymaker", "casemaker", "cameramaker", "speakermaker")
FILE_NODES = ("download", "compress", "encrypt", "archiver")
PART_NODES = ("chipfab", "screenmaker", "batterymaker", "casemaker", "cameramaker", "speakermaker", "partstore")
PHONE_NODES = ("assembler", "tester")
PART_DEF = {"chipfab": dict(kind="chip", cost=10, time=6.0, size=1),
            "screenmaker": dict(kind="screen", cost=15, time=6.0, size=2),
            "batterymaker": dict(kind="battery", cost=12, time=6.0, size=1),
            "casemaker": dict(kind="case", cost=8, time=6.0, size=2),
            "cameramaker": dict(kind="camera", cost=25, time=8.0, size=1),
            "speakermaker": dict(kind="speaker", cost=10, time=6.0, size=1)}
PART_COST = {pd["kind"]: pd["cost"] for pd in PART_DEF.values()}
PART_KINDS = ("chip", "screen", "battery", "case", "camera", "speaker")
OPTIONS = {  # (name, value, quality, extra cost per phone)
    "chip": [("Basic", 0, 0, 0), ("Fast", 50, 5, 8), ("Elite", 130, 10, 25)],
    "screen": [("Standard", 30, 0, 0), ("OLED", 100, 6, 18)],
    "battery": [("None", 0, 0, 0), ("Standard", 45, 3, 0), ("Large", 85, 6, 0)],
    "case": [("None", 0, 0, 0), ("Plastic", 35, 3, 0), ("Metal", 80, 7, 12)],
    "camera": [("None", 0, 0, 0), ("Single", 55, 4, 0), ("Dual", 120, 8, 0)],
    "speaker": [("None", 0, 0, 0), ("Mono", 20, 2, 0), ("Stereo", 45, 4, 0)],
}
OPT_PARTS = {"battery": [0, 1, 2], "case": [0, 1, 1], "camera": [0, 1, 2], "speaker": [0, 1, 2]}
OPT_ORDER = ["chip", "screen", "battery", "case", "camera", "speaker"]
OPT_RESEARCH = {("chip", 1): "chips1", ("chip", 2): "chips2", ("screen", 1): "displays",
                ("battery", 1): "parts1", ("battery", 2): "premium", ("case", 1): "parts1",
                ("case", 2): "premium", ("camera", 1): "parts2", ("camera", 2): "premium",
                ("speaker", 1): "parts2", ("speaker", 2): "premium"}
FINISHES = [("Graphite", (70, 74, 86)), ("Silver", (170, 175, 185)), ("Ocean", (70, 140, 225)),
            ("Gold", (225, 185, 75)), ("Ruby", (205, 70, 85)), ("Mint", (90, 200, 150))]
BASE_VALUE, BASE_Q = 90, 50
DESIGN_NAMES = ["A", "B", "C"]
DEFAULT_DESIGNS = [
    {"chip": 0, "screen": 0, "battery": 0, "case": 0, "camera": 0, "speaker": 0, "finish": 0},
    {"chip": 0, "screen": 0, "battery": 1, "case": 1, "camera": 0, "speaker": 0, "finish": 2},
    {"chip": 0, "screen": 0, "battery": 1, "case": 1, "camera": 1, "speaker": 1, "finish": 3},
]
REBIRTH_BASE = 20000
REBIRTH_UPGRADES = {
    "income": dict(name="Income Boost", desc="+10% money per level", max=10),
    "research": dict(name="Research Boost", desc="+10% RP per level", max=10),
    "start": dict(name="Head Start", desc="+$500 starting cash per level", max=10),
    "cap": dict(name="Higher Limits", desc="+1 node level cap per level", max=5),
}
REBIRTH_ORDER = ["income", "research", "start", "cap"]


def is_file(k):
    return k in KINDS or k == "archive"


def design_stats(d):
    needs = {"chip": 1, "screen": 1}
    value, q, extra = BASE_VALUE, BASE_Q, 0
    for key in OPT_ORDER:
        _name, v, qq, ex = OPTIONS[key][d[key]]
        value += v
        q += qq
        extra += ex
        if key in OPT_PARTS and OPT_PARTS[key][d[key]]:
            needs[key] = OPT_PARTS[key][d[key]]
    n = sum(needs.values())
    cost = sum(PART_COST[k] * c for k, c in needs.items()) + extra
    return dict(needs=needs, value=value, q=q, extra=extra, time=6.0 + n - 2, cost=cost)


DEV_ROWS = [("Money +$1k", "m1k"), ("Money +$100k", "m100k"), ("Money +$10M", "m10m"), ("Money -$1k", "mm1k"),
            ("Money = $0", "m0"), ("RP +100", "rp100"), ("RP -100", "rpm100"), ("Unlock all research", "unlock"),
            ("Max selected node", "maxnode"), ("Speed", "speed"), ("Reset market", "market"),
            ("Simulate +1h away", "sim1h"), ("Clear stuck items", "clear"), ("Rebirth now", "rebirth"),
            ("+10 rebirth pts", "rb10")]
UNLOCK = {"compress": "compress", "encrypt": "encrypt", "split": "routing", "merge": "routing",
          "filter": "filtering", "buffer": "caching", "chipfab": "phones", "screenmaker": "phones",
          "assembler": "phones", "tester": "phones", "shop": "phones", "batterymaker": "parts1",
          "casemaker": "parts1", "cameramaker": "parts2", "speakermaker": "parts2",
          "shredder": "routing", "archiver": "archiving", "phonelab": "phones", "marketing": "marketing",
          "partstore": "phones", "cpu": "cpu", "gpu": "gpu", "miner": "crypto", "seller": "crypto",
          "autoseller": "autosell"}
MODES = {"split": ["Round-robin", "Overflow"],
         "miner": [COINS[c]["name"] for c in COIN_ORDER],
         "seller": SELL_MODES,
         "autoseller": AUTO_MODES,
         "assembler": ["Design A", "Design B", "Design C"],
         "filter": ["Big files", "Small files", "High value", "Docs & images", "Audio & video", "Programs"]}
MODE_TAG = {"split": ["RR", "OVF"], "miner": [COINS[c]["sym"] for c in COIN_ORDER],
            "seller": ["NOW", "HOLD"], "autoseller": ["AUTO", "PAUSE"], "filter": ["BIG", "SMALL", "VALUE", "DOC", "MEDIA", "PROG"]}
KINDS = {
    "text": dict(name="Document", size=1, value=3, color=(225, 225, 240)),
    "image": dict(name="Image", size=2, value=7, color=(120, 200, 255)),
    "audio": dict(name="Audio", size=3, value=12, color=(130, 230, 140)),
    "program": dict(name="Program", size=4, value=20, color=(240, 160, 90)),
    "video": dict(name="Video", size=5, value=30, color=(240, 100, 200)),
}
ITEM_COLORS = {"chip": (240, 210, 80), "screen": (120, 230, 230), "phone": (255, 255, 255),
               "battery": (140, 230, 100), "case": (170, 175, 210), "camera": (200, 140, 255),
               "speaker": (255, 160, 130), "archive": (255, 215, 120), "cycle": (80, 220, 200),
               "hash": (160, 120, 255), "coin": (255, 200, 40)}
WEIGHTS = {"text": 45, "image": 30, "audio": 15, "program": 7, "video": 3}
WEIGHTS_BETTER = {"text": 25, "image": 30, "audio": 25, "program": 12, "video": 8}


STAT_ROWS = [(k, dict(kd, detail="size %g   base $%d" % (kd["size"], kd["value"]))) for k, kd in KINDS.items()]
STAT_ROWS.append(("archive", dict(name="Archive", color=(255, 215, 120), detail="4 files packed: +25% value")))
STAT_ROWS.append(("phone", dict(name="Phone", color=(255, 255, 255), detail="your designs, tested +50%")))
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


def phone_boxes(d, exploded):
    base = FINISHES[d["finish"]][1]
    case, bat, cam, spk, chip, scr = d["case"], d["battery"], d["camera"], d["speaker"], d["chip"], d["screen"]
    body_col = base
    if case == 2:
        body_col = tuple(min(255, c + 30) for c in base)      # metal looks brighter
    elif case == 0:
        body_col = tuple(int(c * 0.6) for c in base)          # bare frame looks plain
    glow = (95, 150, 235) if scr else (70, 120, 190)
    sw, sh = (0.97, 1.93) if scr else (0.92, 1.86)
    out = []
    if exploded:
        sep = 0.5
        zb, zbat, zchip, zscr = -1.5 * sep, -0.5 * sep, 0.5 * sep, 1.5 * sep
        out.append(((0, 0, zb), (1.0, 2.0, 0.06), body_col))
        back_z = zb - 0.03
        if bat:
            out.append(((0, -0.1, zbat), (0.72, 1.1, 0.06) if bat == 1 else (0.84, 1.45, 0.08), (120, 220, 100)))
        out.append(((0, 0.2, zchip), (0.8, 1.2, 0.03), (40, 110, 70)))
        chip_col = [(200, 200, 210), (240, 160, 60), (255, 235, 120)][chip]
        cs = [0.22, 0.28, 0.36][chip]
        out.append(((0, 0.35, zchip + 0.03), (cs, cs, 0.04), chip_col))
        out.append(((0, 0, zscr), (sw, sh, 0.03), (28, 36, 58)))
        scr_z = zscr + 0.02
    else:
        thick = (0.12, 0.16, 0.18)[case]
        out.append(((0, 0, 0), (1.0, 2.0, thick), body_col))
        back_z = -thick / 2
        scr_z = thick / 2 + 0.015
        out.append(((0, 0, scr_z), (sw, sh, 0.03), (28, 36, 58)))
        scr_z += 0.02
    out.append(((0, 0, scr_z), (sw - 0.08, sh - 0.12, 0.01), glow))
    for i in range(cam):
        y = 0.72 if cam == 1 else (0.8, 0.5)[i]
        out.append(((-0.22, y, back_z - 0.03), (0.4, 0.42 if cam == 1 else 0.26, 0.06), (30, 32, 40), "back"))
        out.append(((-0.22, y, back_z - 0.07), (0.18, 0.18, 0.04), (90, 140, 220), "back"))
    for x in ([] if spk == 0 else ([0.0] if spk == 1 else [-0.09, 0.0, 0.09])):
        out.append(((x, 0.955, scr_z + 0.005), (0.05, 0.03, 0.02), (20, 22, 28), "front"))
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
    "routing": dict(name="Routing", cost=20, req=[], pos=(0, 3), desc="Splitter, Merger, Shredder"),
    "filtering": dict(name="Filtering", cost=35, req=["routing"], pos=(1, 3), desc="Unlocks Filter"),
    "caching": dict(name="Caching", cost=35, req=["buffers"], pos=(1, 2), desc="Unlocks Buffer"),
    "caps1": dict(name="Upgrade Limit I", cost=25, req=[], pos=(0, 4), desc="Node level cap +5"),
    "caps2": dict(name="Upgrade Limit II", cost=70, req=["caps1"], pos=(1, 4), desc="Node level cap +5"),
    "caps3": dict(name="Upgrade Limit III", cost=160, req=["caps2"], pos=(2, 4), desc="Node level cap +5"),
    "archiving": dict(name="Archiving", cost=45, req=["compress"], pos=(0, 5), desc="Unlocks Archiver"),
    "marketing": dict(name="Marketing", cost=100, req=["phones"], pos=(1, 5), desc="Unlocks Marketing"),
    "chips1": dict(name="Fast Chips", cost=90, req=["phones"], pos=(2, 5), desc="Fast chip designs"),
    "chips2": dict(name="Elite Chips", cost=180, req=["chips1"], pos=(0, 6), desc="Elite chip designs"),
    "displays": dict(name="OLED Screens", cost=110, req=["phones"], pos=(1, 6), desc="OLED screen design"),
    "premium": dict(name="Premium Parts", cost=160, req=["parts2"], pos=(2, 6), desc="Large, metal, dual, stereo"),
    "parts1": dict(name="Battery & Case", cost=80, req=["phones"], pos=(2, 1.4),
                   desc="Unlocks battery, case"),
    "parts2": dict(name="Camera & Speaker", cost=140, req=["parts1"], pos=(2, 2.2),
                   desc="Unlocks camera, speaker"),
    "sources": dict(name="Better Sources", cost=45, req=["filtering"], pos=(2, 3),
                    desc="More audio, programs, video"),
    "cpu": dict(name="Processors", cost=120, req=["chips1"], pos=(1, 7), desc="Unlocks CPU (speed boost)"),
    "gpu": dict(name="Graphics Cards", cost=160, req=["cpu"], pos=(2, 7), desc="Unlocks GPU (hash power)"),
    "crypto": dict(name="Crypto Mining", cost=200, req=["gpu"], pos=(2, 8), desc="Miner, Seller, Tether"),
    "altcoins": dict(name="Altcoins", cost=150, req=["crypto"], pos=(1, 8), desc="Dogecoin, Litecoin"),
    "bigcoins": dict(name="Big Coins", cost=260, req=["altcoins"], pos=(0, 8), desc="Solana, Ethereum, Bitcoin"),
    "autosell": dict(name="Auto Selling", cost=110, req=["crypto"], pos=(2, 9), desc="Unlocks Auto Seller"),
    "phones": dict(name="Phone Factory", cost=150, req=["encrypt", "buffers"], pos=(2, 0.5),
                   desc="Phone nodes, Part Storage, Lab"),
}


def money_fmt(v):
    if v >= 1e6:
        return "$%.2fM" % (v / 1e6)
    if v >= 1e4:
        return "$%.1fk" % (v / 1e3)
    return "$%d" % v


HW = {   # overclock tree: bought with money, applies to every CPU / GPU / Miner.  req = [(upgrade, min level)]
    "cpu_clock": dict(name="Clock Speed", desc="CPU works faster", max=10, base=1500, grow=1.6, req=[],
                      pos=(0, 0), fx=lambda lv: "+%d%% speed" % (20 * lv)),
    "cpu_cores": dict(name="Extra Cores", desc="More cycles from each chip", max=8, base=2500, grow=1.65,
                      req=[("cpu_clock", 2)], pos=(0, 1), fx=lambda lv: "+%d cycles/chip" % lv),
    "cpu_boost": dict(name="Overclock Power", desc="Boosted nodes run faster", max=8, base=4000, grow=1.7,
                      req=[("cpu_cores", 2)], pos=(0, 2), fx=lambda lv: "boost x%.2f" % (2 + 0.25 * lv)),
    "cpu_time": dict(name="Boost Duration", desc="Each cycle boosts longer", max=10, base=3000, grow=1.6,
                     req=[("cpu_boost", 1)], pos=(0, 3), fx=lambda lv: "%d s per cycle" % (BOOST_SECS + lv)),
    "cpu_cap": dict(name="Boost Stacking", desc="Store more boost time", max=8, base=5000, grow=1.65,
                    req=[("cpu_time", 2)], pos=(0, 4), fx=lambda lv: "cap %d s" % (BOOST_CAP + 20 * lv)),
    "gpu_clock": dict(name="Memory Clock", desc="GPU works faster", max=10, base=1800, grow=1.6, req=[],
                      pos=(1, 0), fx=lambda lv: "+%d%% speed" % (20 * lv)),
    "gpu_cores": dict(name="Shader Cores", desc="More hash from each chip", max=10, base=3000, grow=1.6,
                      req=[("gpu_clock", 2)], pos=(1, 1), fx=lambda lv: "%d hash/chip" % (GPU_HASHES + 2 * lv)),
    "gpu_eff": dict(name="Hash Efficiency", desc="Coins need fewer hashes", max=10, base=4500, grow=1.65,
                    req=[("gpu_cores", 2)], pos=(1, 2), fx=lambda lv: "-%d%% hashes/coin" % (4 * lv)),
    "hw_eff": dict(name="Efficient Silicon", desc="More output from CPU + GPU", max=10, base=8000, grow=1.7,
                   req=[("cpu_cores", 3), ("gpu_cores", 3)], pos=(1, 3), fx=lambda lv: "+%d%% output" % (5 * lv)),
    "quantum": dict(name="Quantum Core", desc="Big output bonus", max=1, base=400000, grow=1.0,
                    req=[("hw_eff", 5), ("cpu_boost", 5), ("gpu_eff", 5)], pos=(1, 4),
                    fx=lambda lv: "+50% output" if lv else "x1.5 CPU + GPU output"),
    "miner_rate": dict(name="Hash Rate", desc="Miners work faster", max=10, base=2000, grow=1.6, req=[],
                       pos=(2, 0), fx=lambda lv: "+%d%% speed" % (25 * lv)),
    "miner_yield": dict(name="Block Reward", desc="Coins sell for more", max=10, base=3500, grow=1.65,
                        req=[("miner_rate", 2)], pos=(2, 1), fx=lambda lv: "+%d%% coin value" % (4 * lv)),
}
HW_COLS = ["CPU", "GPU", "Mining"]


class Node:
    def __init__(self, nid, t, x, y, level=1):
        self.id, self.type, self.x, self.y, self.level = nid, t, x, y, level
        self.queue, self.busy, self.done = [], None, False
        self.timer, self.need, self.rr = 0.0, 1.0, 0
        self.mode, self.dropped = 0, 0
        self.stock = {k: 0 for k in PART_KINDS}
        self.rr_in = -1
        self.flip = False
        self.outbox, self.etimer, self.acc = [], 0.0, 0.0     # CPU / GPU / Miner output
        self.boost, self.bmult = 0.0, 2.0                      # seconds of boosted speed from CPU cycles
        self.coins = {}                                        # Crypto Seller holdings

    @property
    def speed(self):
        return 1 + 0.5 * (self.level - 1)

    @property
    def eff_speed(self):
        return self.speed * (self.bmult if self.boost > 0 else 1.0)

    def rect(self):
        return pygame.Rect(self.x, self.y, NW, NH)

    def in_port(self):
        return (self.x + NW if self.flip else self.x, self.y + NH // 2)

    def out_port(self):
        return (self.x if self.flip else self.x + NW, self.y + NH // 2)


class Sim:
    def __init__(self):
        self.nodes, self.links = {}, []
        self.money, self.total, self.uploaded, self.nid = 100.0, 0.0, 0, 1
        self.rp, self.research = 0.0, set()
        self.by_kind = {k: [0, 0.0] for k in list(KINDS) + ["phone", "archive", "crypto"]}
        self.market, self.mkt_t = self.fresh_market(), 0.0
        self.hw, self.rules = {}, dict(DEFAULT_RULES)
        self.parts_spent = 0.0
        self.demand, self.critic, self.phones_sold = 1.0, 50.0, 0
        self.reviews, self.events = [], []
        self.rebirths, self.rb, self.rb_total, self.lifetime = 0, 0, 0, 0.0
        self.rb_upgrades = {}
        self.designs = [dict(d) for d in DEFAULT_DESIGNS]
        self.trend, self.trend_t = 2, 0.0
        self.add("download", 120, 260)
        self.add("upload", 640, 260)
        self.events.append("Tip: wire files into a Research Lab to earn RP")

    @staticmethod
    def fresh_market():
        return {c: dict(x=0.0, price=COINS[c]["price"], hist=[COINS[c]["price"]]) for c in COIN_ORDER}

    # ----- crypto -----
    def coin_ok(self, c):
        need = COINS[c]["need"]
        return "crypto" in self.research and (need is None or need in self.research)

    def held(self, c):
        return sum(n.coins.get(c, 0) for n in self.nodes.values() if n.type in SELLERS)

    def sell_coins(self, n, c):
        cnt = n.coins.get(c, 0)
        if cnt <= 0:
            return 0.0
        pay = cnt * self.market[c]["price"] * self.coin_mult * self.income_mult
        n.coins[c] = 0
        self.money += pay
        self.total += pay
        bk = self.by_kind.setdefault("crypto", [0, 0.0])
        bk[0] += cnt
        bk[1] += pay
        return pay

    def sell_all(self, c=None):
        pay = 0.0
        for n in list(self.nodes.values()):
            if n.type in SELLERS:
                for cc in ([c] if c else list(n.coins)):
                    pay += self.sell_coins(n, cc)
        return pay

    # ----- hardware (overclock tree) -----
    def hw_lvl(self, k):
        return self.hw.get(k, 0)

    def hw_cost(self, k):
        d = HW[k]
        return int(d["base"] * d["grow"] ** self.hw_lvl(k))

    def hw_state(self, k):
        d, lv = HW[k], self.hw_lvl(k)
        if lv >= d["max"]:
            return "max"
        if not all(self.hw_lvl(q) >= m for q, m in d["req"]):
            return "locked"
        return "ready" if self.money >= self.hw_cost(k) else "poor"

    def buy_hw(self, k):
        if self.hw_state(k) != "ready":
            return False
        self.money -= self.hw_cost(k)
        self.hw[k] = self.hw_lvl(k) + 1
        return True

    @property
    def hw_eff(self):
        return 1 + 0.05 * self.hw_lvl("hw_eff") + (0.5 if self.hw_lvl("quantum") else 0.0)

    @property
    def cycles_per_chip(self):
        return max(1, round((CPU_CYCLES + self.hw_lvl("cpu_cores")) * self.hw_eff))

    @property
    def hashes_per_chip(self):
        return max(1, round((GPU_HASHES + 2 * self.hw_lvl("gpu_cores")) * self.hw_eff))

    @property
    def cpu_speed_mult(self):
        return 1 + 0.2 * self.hw_lvl("cpu_clock")

    @property
    def gpu_speed_mult(self):
        return 1 + 0.2 * self.hw_lvl("gpu_clock")

    @property
    def miner_speed_mult(self):
        return 1 + 0.25 * self.hw_lvl("miner_rate")

    @property
    def boost_mult(self):
        return 2.0 + 0.25 * self.hw_lvl("cpu_boost")

    @property
    def boost_secs(self):
        return BOOST_SECS + self.hw_lvl("cpu_time")

    @property
    def boost_cap(self):
        return BOOST_CAP + 20 * self.hw_lvl("cpu_cap")

    @property
    def coin_mult(self):
        return 1 + 0.04 * self.hw_lvl("miner_yield")

    def coin_need(self, c):
        return COINS[c]["hashes"] * (1 - 0.04 * self.hw_lvl("gpu_eff"))

    def _market_tick(self, dt):
        for c, m in self.market.items():
            v = COINS[c]["vol"]
            if v:
                m["x"] += -0.01 * m["x"] * dt + v * 0.1414 * math.sqrt(dt) * random.gauss(0, 1)
                m["x"] = max(-1.0, min(1.1, m["x"]))
                m["price"] = COINS[c]["price"] * math.exp(m["x"])
        self.mkt_t += dt
        if self.mkt_t >= 4.0:
            self.mkt_t = 0.0
            for m in self.market.values():
                m["hist"].append(m["price"])
                del m["hist"][:-90]

    # ----- progression -----
    def lvl(self, key):
        return self.rb_upgrades.get(key, 0)

    @property
    def level_cap(self):
        return 5 + 5 * sum(1 for k in ("caps1", "caps2", "caps3") if k in self.research) + self.lvl("cap")

    @property
    def income_mult(self):
        return 1 + 0.1 * self.lvl("income") + 0.05 * self.rebirths

    @property
    def research_mult(self):
        return 1 + 0.1 * self.lvl("research")

    @property
    def rebirth_gain(self):
        return int((self.total / REBIRTH_BASE) ** 0.5)

    def buy_rebirth(self, key):
        lv = self.lvl(key)
        if lv >= REBIRTH_UPGRADES[key]["max"] or self.rb < lv + 1:
            return False
        self.rb -= lv + 1
        self.rb_upgrades[key] = lv + 1
        return True

    def rebirth(self):
        gain = self.rebirth_gain
        if gain < 1:
            return None
        s = Sim()
        s.events = []
        s.rebirths, s.rb, s.rb_total = self.rebirths + 1, self.rb + gain, self.rb_total + gain
        s.rb_upgrades = dict(self.rb_upgrades)
        s.lifetime = self.lifetime + self.total
        s.designs = [dict(d) for d in self.designs]
        s.by_kind = {k: list(v) for k, v in self.by_kind.items()}
        s.parts_spent, s.phones_sold = self.parts_spent, self.phones_sold
        s.market = {c: dict(x=m["x"], price=m["price"], hist=list(m["hist"])) for c, m in self.market.items()}
        s.rules = dict(self.rules)
        s.money = 100.0 + 500 * s.lvl("start")
        s.events.append("Reborn! +%d rebirth points" % gain)
        return s

    def unlocked(self, t):
        return t in ("download", "upload", "lab") or UNLOCK.get(t) in self.research

    @property
    def phone_lab_open(self):
        return "phones" in self.research

    def cost(self, t):
        return int(TYPES[t]["cost"] * (0.85 if "discount" in self.research else 1))

    def upgrade_cost(self, n):
        return int(self.cost(n.type) * 1.8 ** n.level * 0.9)

    def upgrade(self, n):
        if n.level >= self.level_cap:
            return False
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

    # ----- phone designs and market -----
    def option_ok(self, key, idx):
        need = OPT_RESEARCH.get((key, idx))
        return need is None or need in self.research

    def design_ok(self, d):
        return all(self.option_ok(k, d[k]) for k in OPT_ORDER)

    def set_option(self, slot, key, idx):
        if key == "finish":
            self.designs[slot]["finish"] = idx % len(FINISHES)
            return True
        if not self.option_ok(key, idx):
            return False
        self.designs[slot][key] = idx
        return True

    def sell_phone(self, it):
        quality = min(100, it.get("q", 50) + (30 if it.get("tested") else 0))
        self.critic += (quality - self.critic) * 0.08
        price = it["value"] * (0.7 + self.critic / 100 * 0.6) * self.demand
        if it.get("finish") == self.trend:
            price *= 1.08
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
        if n.type == "miner":
            for _ in range(len(COIN_ORDER)):
                n.mode = (n.mode + 1) % len(COIN_ORDER)
                if self.coin_ok(COIN_ORDER[n.mode]):
                    break
            n.acc = 0.0
        elif n.type in SELLERS:
            n.mode = (n.mode + 1) % len(MODES[n.type])
        elif n.type == "assembler":
            n.mode = (n.mode + 1) % len(DESIGN_NAMES)
        else:
            cycle_mode(n)

    # ----- graph rules -----
    def can_accept(self, n, it):
        k = it.get("kind")
        t = n.type
        cap = {"buffer": 20, "archiver": 8, "partstore": 30}.get(t, self.qcap)
        if k == "cycle" and t not in RELAYS:
            return t in BOOSTABLE and n.boost < self.boost_cap - 1
        if t == "cpu":
            return k == "chip" and len(n.queue) < cap
        if t == "gpu":
            return k == "chip" and len(n.queue) < cap
        if t == "miner":
            return k == "hash" and len(n.queue) < cap
        if t in SELLERS:
            return k == "coin" and len(n.queue) < cap
        if t == "assembler":
            needs = design_stats(self.designs[n.mode])["needs"]
            return k in needs and n.stock[k] < max(4, 2 * needs[k])
        if t == "partstore":
            return k in PART_KINDS and len(n.queue) < cap
        if t == "tester":
            return k == "phone" and not it.get("tested") and len(n.queue) < cap
        if t in ("shop", "phonelab"):
            return k == "phone" and len(n.queue) < cap
        if t in ("compress", "encrypt", "upload", "lab", "archiver"):
            return is_file(k) and len(n.queue) < cap
        if t == "marketing":
            return False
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
        no_cpu = ("gpu", "miner", "seller", "autoseller")          # crypto nodes whose output a normal node can't use
        if nb.type in ("compress", "encrypt", "upload", "lab", "archiver") and na.type in PART_NODES + PHONE_NODES + no_cpu:
            return False
        if nb.type == "assembler" and na.type in FILE_NODES + PHONE_NODES + no_cpu:
            return False
        if nb.type == "partstore" and na.type in FILE_NODES + PHONE_NODES + CRYPTO_NODES:
            return False
        if nb.type in ("tester", "shop", "phonelab") and na.type in FILE_NODES + PART_NODES + no_cpu:
            return False
        chip_bad = FILE_NODES + PHONE_NODES + ("miner", "seller", "autoseller") + tuple(
            t for t in PART_NODES if t not in ("chipfab", "partstore"))
        if nb.type == "cpu" and (na.type in chip_bad or na.type in ("cpu", "gpu")):
            return False
        if nb.type == "gpu" and (na.type in chip_bad or na.type == "gpu"):
            return False
        if nb.type == "miner" and na.type in FILE_NODES + PHONE_NODES + PART_NODES + ("miner",) + SELLERS:
            return False
        if nb.type in SELLERS and na.type in FILE_NODES + PHONE_NODES + PART_NODES + ("cpu", "gpu") + SELLERS:
            return False
        if nb.type == "tester" and na.type == "tester":
            return False
        self.links.append({"a": a, "b": b, "items": []})
        return True

    def delete_node(self, nid):
        n = self.nodes[nid]
        if n.type in SELLERS:           # don't lose coins: cash them in
            for c in list(n.coins):
                self.sell_coins(n, c)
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

    def _store_emit(self, n):
        """Part Storage: hand out the first stored part that a connected node can actually use right now,
        so a mix of parts never gets stuck behind one kind the Assembler is already full of."""
        outs = self.outs(n)
        if not outs:
            return False
        for qi, it in enumerate(n.queue):
            for k in range(len(outs)):
                l = outs[(n.rr + k) % len(outs)]
                if len(l["items"]) >= 6:
                    continue
                if sum(1 for e in l["items"] if e["it"].get("kind") == it.get("kind")) >= 2:
                    continue
                if not self.can_accept(self.nodes[l["b"]], it):
                    continue
                l["items"].append({"p": 0.0, "it": it})
                del n.queue[qi]
                n.rr = (n.rr + k + 1) % len(outs)
                return True
        return False

    # ----- simulation step -----
    def update(self, dt):
        self.demand += (1.0 - self.demand) * min(1.0, 0.05 * dt)
        self._market_tick(dt)
        self.trend_t += dt
        if self.trend_t >= 300:
            self.trend_t = 0.0
            self.trend = (self.trend + random.randint(1, len(FINISHES) - 1)) % len(FINISHES)
            self.events.append("Trending finish: %s (+8%% price)" % FINISHES[self.trend][0])
        for n in self.nodes.values():
            sp = n.speed
            if n.boost > 0:
                sp *= self.boost_mult
                n.bmult = self.boost_mult
                if n.busy is not None:
                    n.boost = max(0.0, n.boost - dt)
            if n.type == "marketing":
                spend = 4.0 * n.level * dt
                if self.money >= spend:
                    self.money -= spend
                    self.demand = min(1.5, self.demand + 0.02 * n.level * dt)
                continue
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
            if n.type == "partstore":
                n.timer = min(n.timer + dt, 1.0)
                if n.queue and n.timer >= 0.3 / sp and self._store_emit(n):
                    n.timer = 0.0
                continue
            if n.type in ("cpu", "gpu", "miner"):
                n.etimer = min(n.etimer + dt, 1.0)
                if n.outbox and n.etimer >= 0.15 / sp and self.emit(n, n.outbox[0]):
                    n.outbox.pop(0)
                    n.etimer = 0.0
                if n.busy is None and n.queue and len(n.outbox) < 12:
                    n.busy, n.timer, n.done = n.queue.pop(0), 0.0, False
                    hwm = {"cpu": self.cpu_speed_mult, "gpu": self.gpu_speed_mult,
                           "miner": self.miner_speed_mult}[n.type]
                    n.need = {"cpu": 2.0, "gpu": 2.5, "miner": 1.0}[n.type] / (sp * hwm)
                if n.busy is not None:
                    n.timer += dt
                    if n.timer >= n.need:
                        n.busy = None
                        if n.type == "cpu":
                            n.outbox += [{"kind": "cycle", "size": 1, "value": 0} for _ in range(self.cycles_per_chip)]
                        elif n.type == "gpu":
                            n.outbox += [{"kind": "hash", "size": 1, "value": 0} for _ in range(self.hashes_per_chip)]
                        else:
                            if not self.coin_ok(COIN_ORDER[n.mode]):
                                n.mode, n.acc = 0, 0.0
                            n.acc += 1
                            cname = COIN_ORDER[n.mode]
                            need = self.coin_need(cname)
                            if n.acc >= need - 1e-9:
                                n.acc -= need
                                n.outbox.append({"kind": "coin", "coin": cname, "size": 1, "value": 0})
                continue
            if n.type in SELLERS:
                while n.queue:
                    it = n.queue.pop(0)
                    n.coins[it["coin"]] = n.coins.get(it["coin"], 0) + 1
                if n.mode == 0:
                    for c in list(n.coins):
                        if n.coins[c] <= 0:
                            continue
                        if n.type == "seller":                       # Crypto Seller: sell at whatever the price is
                            self.sell_coins(n, c)
                        else:                                        # Auto Seller: only at your set prices
                            ratio = self.market[c]["price"] / COINS[c]["price"]
                            if COINS[c]["vol"] == 0 or ratio * 100 >= self.rules.get(c, 130):
                                self.sell_coins(n, c)
                continue
            if n.type == "assembler" and n.busy is None:
                d = self.designs[n.mode]
                st = design_stats(d)
                if (self.design_ok(d) and self.money >= st["extra"]
                        and all(n.stock[k] >= c for k, c in st["needs"].items())):
                    for k, c in st["needs"].items():
                        n.stock[k] -= c
                    self.money -= st["extra"]
                    self.parts_spent += st["extra"]
                    n.busy = {"kind": "phone", "size": 3, "value": st["value"], "q": st["q"],
                              "tier": DESIGN_NAMES[n.mode], "finish": d["finish"]}
                    n.timer, n.done, n.need = 0.0, False, st["time"] / sp
            if n.type == "archiver" and n.busy is None and len(n.queue) >= 4:
                batch, n.queue = n.queue[:4], n.queue[4:]
                n.busy = {"kind": "archive", "size": max(0.5, sum(b["size"] for b in batch) * 0.7),
                          "value": sum(b["value"] for b in batch) * 1.25}
                n.timer, n.done, n.need = 0.0, False, 2.0 / sp
            if n.type != "archiver" and n.busy is None and n.queue:
                n.busy, n.timer, n.done = n.queue.pop(0), 0.0, False
                it = n.busy
                n.need = {"compress": 1.5, "encrypt": 2.0, "split": 0.2, "merge": 0.2, "filter": 0.3,
                          "buffer": 0.3, "tester": 3.0, "shop": 1.0, "shredder": 0.1,
                          "phonelab": 3.0}.get(n.type, it["size"] / 1.5) / sp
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
                        base = self.sell_phone(it) if n.type == "shop" else it["value"]
                        pay = base * self.income_mult
                        self.money += pay
                        self.total += pay
                        if n.type == "upload":
                            self.uploaded += 1
                        bk = self.by_kind.setdefault(it.get("kind", "text"), [0, 0.0])
                        bk[0] += 1
                        bk[1] += pay
                        n.busy = None
                    elif n.type == "lab":
                        self.rp += max(1, round(it["value"] / 6)) * self.research_mult
                        n.busy = None
                    elif n.type == "phonelab":
                        self.rp += max(1, round(it["value"] / 12)) * self.research_mult
                        n.busy = None
                    elif n.type == "shredder":
                        n.busy = None
                    elif self.emit(n, it):
                        n.busy = None
        self._deliver(dt)

    def _deliver(self, dt):
        """Move items along wires and hand them to nodes. When several wires feed one node,
        free slots are given out round-robin so no wire gets starved."""
        ready = {}
        for gi, l in enumerate(self.links):
            for e in l["items"]:
                e["p"] = min(1.0, e["p"] + dt * self.wire_speed)
            if any(e["p"] >= 1.0 for e in l["items"]):
                ready.setdefault(l["b"], []).append((gi, l))
        for tid, entries in ready.items():
            tgt = self.nodes[tid]
            moved = True
            while moved:
                moved = False
                order = sorted(entries, key=lambda gl: (gl[0] <= tgt.rr_in, gl[0]))
                for gi, l in order:
                    for i, e in enumerate(l["items"]):
                        if e["p"] >= 1.0 and self.can_accept(tgt, e["it"]):
                            del l["items"][i]
                            if e["it"]["kind"] == "cycle" and tgt.type not in RELAYS:
                                tgt.boost = min(self.boost_cap, tgt.boost + self.boost_secs)
                            elif tgt.type == "assembler":
                                tgt.stock[e["it"]["kind"]] += 1
                            else:
                                tgt.queue.append(e["it"])
                            tgt.rr_in = gi
                            moved = True
                            break
                    if moved:
                        break

    # ----- saving -----
    def to_json(self):
        return {"money": self.money, "total": self.total, "uploaded": self.uploaded, "nid": self.nid,
                "rp": self.rp, "research": sorted(self.research), "by_kind": self.by_kind,
                "parts_spent": self.parts_spent, "demand": self.demand, "critic": self.critic,
                "phones_sold": self.phones_sold, "reviews": self.reviews, "saved_at": time.time(),
                "rebirths": self.rebirths, "rb": self.rb, "rb_total": self.rb_total,
                "rb_upgrades": self.rb_upgrades, "lifetime": self.lifetime, "designs": self.designs,
                "trend": self.trend, "trend_t": self.trend_t,
                "market": {c: dict(x=m["x"], hist=m["hist"]) for c, m in self.market.items()},
                "hw": self.hw, "rules": self.rules,
                "nodes": [dict(id=n.id, type=n.type, x=n.x, y=n.y, level=n.level, mode=n.mode, flip=n.flip,
                               coins=n.coins)
                          for n in self.nodes.values()],
                "links": [[l["a"], l["b"]] for l in self.links]}

    @classmethod
    def from_json(cls, d, offline=True):
        s = cls()
        s.events = []
        s.nodes, s.links = {}, []
        s.money, s.total = d["money"], d["total"]
        s.uploaded, s.nid = d.get("uploaded", 0), d["nid"]
        s.rp, s.research = d.get("rp", 0), set(d.get("research", []))
        for k, v in d.get("by_kind", {}).items():
            s.by_kind[k] = [int(v[0]), float(v[1])]
        s.parts_spent = d.get("parts_spent", 0.0)
        s.demand, s.critic = d.get("demand", 1.0), d.get("critic", 50.0)
        s.phones_sold, s.reviews = d.get("phones_sold", 0), d.get("reviews", [])
        s.rebirths, s.rb, s.rb_total = d.get("rebirths", 0), d.get("rb", 0), d.get("rb_total", 0)
        s.rb_upgrades, s.lifetime = dict(d.get("rb_upgrades", {})), d.get("lifetime", 0.0)
        s.trend, s.trend_t = d.get("trend", 2), d.get("trend_t", 0.0)
        for c, m in d.get("market", {}).items():
            if c in s.market and COINS[c]["vol"]:
                s.market[c]["x"] = float(m.get("x", 0.0))
                s.market[c]["price"] = COINS[c]["price"] * math.exp(s.market[c]["x"])
                s.market[c]["hist"] = [float(v) for v in m.get("hist", [])][-90:] or [s.market[c]["price"]]
        s.hw = {k: int(v) for k, v in d.get("hw", {}).items() if k in HW}
        for c, v in d.get("rules", {}).items():
            if c in COINS:
                s.rules[c] = int(v)
        for i, dd in enumerate(d.get("designs", [])[:3]):
            s.designs[i].update({k: v for k, v in dd.items() if k in s.designs[i]})
        for nd in d["nodes"]:
            if nd["type"] not in TYPES:
                continue
            ntype, nmode = nd["type"], nd.get("mode", 0)
            if ntype == "seller" and nmode >= 2:          # v0.8.2 auto-sell modes became the Auto Seller node
                ntype, nmode = "autoseller", 0
            s.nodes[nd["id"]] = Node(nd["id"], ntype, nd["x"], nd["y"], nd["level"])
            s.nodes[nd["id"]].mode = nmode % len(MODES[ntype]) if ntype in MODES else nmode
            s.nodes[nd["id"]].flip = bool(nd.get("flip", False))
            s.nodes[nd["id"]].coins = {c: int(v) for c, v in nd.get("coins", {}).items() if c in COINS}
        for n in s.nodes.values():
            if n.type in UNLOCK:
                s.research.add(UNLOCK[n.type])
        for a, b in d["links"]:
            if a in s.nodes and b in s.nodes:
                s.connect(a, b)
        sa = d.get("saved_at")
        if sa and offline:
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


def bez(p0, p3, t, so=1, si=-1):
    dx = max(60, abs(p3[0] - p0[0]) * 0.5)
    p1, p2 = (p0[0] + so * dx, p0[1]), (p3[0] + si * dx, p3[1])
    u = 1 - t
    return (u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
            u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1])


def wire_pts(a, b, style, so=1, si=-1):
    """Polyline for a wire. style 0 = curved, 1 = straight, 2 = angled (right-angle circuit style).
    so = side the output port leaves toward (+1 right, -1 left when flipped),
    si = side the input port faces (-1 left, +1 right when flipped)."""
    if style == 1:
        return [a, b]
    if style == 2:
        if si == -so and (b[0] - a[0]) * so >= 40:
            mx = (a[0] + b[0]) / 2
            return [a, (mx, a[1]), (mx, b[1]), b]
        sa, sb = (a[0] + so * 30, a[1]), (b[0] + si * 30, b[1])
        my = (a[1] + b[1]) / 2
        return [a, sa, (sa[0], my), (sb[0], my), sb, b]
    return [bez(a, b, i / 24, so, si) for i in range(25)]


def path_at(pts, t):
    segs = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    total = sum(segs) or 1.0
    d = max(0.0, min(1.0, t)) * total
    for i, sl in enumerate(segs):
        if d <= sl or i == len(segs) - 1:
            f = d / sl if sl else 0.0
            f = min(1.0, f)
            return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)
        d -= sl
    return pts[-1]


def seg_dist(p, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    ln = dx * dx + dy * dy
    t = 0.0 if ln == 0 else max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / ln))
    return math.dist(p, (ax + t * dx, ay + t * dy))


def near_path(pts, p, r=8):
    return any(seg_dist(p, pts[i], pts[i + 1]) < r for i in range(len(pts) - 1))


def save(sim):
    os.makedirs(os.path.dirname(SAVE), exist_ok=True)
    with open(SAVE, "w") as f:
        json.dump(sim.to_json(), f)


def load(offline=True):
    try:
        with open(SAVE) as f:
            return Sim.from_json(json.load(f), offline=offline)
    except Exception:
        return Sim()


SETTINGS_PATH = os.path.join(os.path.dirname(SAVE), "settings.json")
BACKGROUNDS = [("Default", (22, 24, 32), (30, 33, 44)), ("Midnight", (10, 14, 34), (22, 28, 58)),
               ("Forest", (16, 30, 24), (26, 46, 38)), ("Wine", (34, 18, 28), (50, 30, 42)),
               ("Slate", (40, 44, 50), (54, 59, 66)), ("Black", (5, 5, 8), (18, 18, 24))]
DEFAULT_SETTINGS = {"wire": 0, "snap": False, "grid": True, "dots": True, "autosave": 1, "offline": True,
                    "bg": 0}
SETTING_ROWS = [("wire", "Wire style", ["Curved", "Straight", "Angled"]),
                ("snap", "Snap nodes to grid", ["Off", "On"]),
                ("grid", "Show grid", ["Off", "On"]),
                ("dots", "Show moving files", ["Off", "On"]),
                ("autosave", "Autosave every", ["5 s", "15 s", "60 s"]),
                ("offline", "Offline earnings", ["Off", "On"]),
                ("bg", "Background", [b[0] for b in BACKGROUNDS])]
AUTOSAVE_CHOICES = [5, 15, 60]


def load_settings():
    cfg = dict(DEFAULT_SETTINGS)
    try:
        with open(SETTINGS_PATH) as f:
            cfg.update({k: v for k, v in json.load(f).items() if k in cfg})
    except Exception:
        pass
    cfg["wire"] = int(cfg["wire"]) % 3
    cfg["autosave"] = int(cfg["autosave"]) % 3
    cfg["bg"] = int(cfg["bg"]) % len(BACKGROUNDS)
    return cfg


def save_settings(cfg):
    try:
        os.makedirs(os.path.dirname(SETTINGS_PATH), exist_ok=True)
        with open(SETTINGS_PATH, "w") as f:
            json.dump(cfg, f)
    except Exception:
        pass


RESEARCH_POS = {  # tree layout (column, row): related items sit next to each other
    "compress": (0, 0), "archiving": (0, 1), "wires": (0, 2), "discount": (0, 3), "routing": (0, 4),
    "caps1": (0, 5), "chips1": (0, 6), "displays": (0, 7),
    "encrypt": (1, 0), "marketing": (1, 1), "buffers": (1, 2), "caching": (1, 3), "filtering": (1, 4),
    "caps2": (1, 5), "chips2": (1, 6),
    "phones": (2, 0.5), "parts1": (2, 1.4), "parts2": (2, 2.2), "premium": (2, 3), "sources": (2, 4),
    "caps3": (2, 5),
    "cpu": (1, 7), "gpu": (2, 7), "crypto": (2, 8), "altcoins": (1, 8), "bigcoins": (0, 8), "autosell": (2, 9),
}
for _k, _p in RESEARCH_POS.items():
    RESEARCH[_k]["pos"] = _p
assert set(RESEARCH_POS) == set(RESEARCH)


def main():
    pygame.display.init()
    pygame.font.init()
    W, H = START_W, START_H
    screen = pygame.display.set_mode((W, H), pygame.RESIZABLE)
    pygame.display.set_caption("NodeLab v0.8.3")
    clock = pygame.time.Clock()
    font, big, small = pygame.font.Font(None, 26), pygame.font.Font(None, 40), pygame.font.Font(None, 20)
    mid = pygame.font.Font(None, 22)
    cfg = load_settings()
    sim = load(cfg["offline"])
    cam = [0, 0]
    zoom, zoom_t = 1.0, -10.0
    stat_tab, stat_scroll = "files", 0
    tool = sel = drag = linking = None
    overlay = None   # None, "res", "stats", "menu", "lab", "settings", "rebirth"
    panning = fs = confirm = rb_confirm = lab_drag = lab_explode = listening = dev = False
    grab = (0, 0)
    toasts = []
    msel, base_sel, marquee, clip, ctx = set(), set(), None, None, None
    lctrl_down = lctrl_clean = False
    lab_slot, lab_yaw, lab_pitch = 0, 0.6, 0.2
    res_scroll = 0
    lbuf, ltime = "", 0.0
    dev_state = {"speed": 1}
    autosave = 0.0
    tab = "data"
    TAB_LABELS = {"data": "Data", "parts": "Parts", "phone": "Phones", "hw": "CPU / GPU", "crypto": "Crypto"}
    tab_rects = {}
    for _row, _names in enumerate((("data", "parts", "phone"), ("hw", "crypto"))):
        _tw = (SIDE - 12 - 4 * (len(_names) - 1)) // len(_names)
        for _i, _tn in enumerate(_names):
            tab_rects[_tn] = pygame.Rect(6 + _i * (_tw + 4), 62 + _row * 28, _tw, 24)
    btn = {t: pygame.Rect(10, 118 + i * 30, SIDE - 20, 28)
           for lst in (ORDER, ORDER_PARTS, ORDER_PHONE, ORDER_HW, ORDER_CRYPTO) for i, t in enumerate(lst)}
    half = (SIDE - 26) // 2
    up_btn = pygame.Rect(10, 452, SIDE - 20, 30)
    mode_btn = pygame.Rect(10, 486, SIDE - 20, 30)
    flip_btn = pygame.Rect(10, 520, SIDE - 20, 28)
    res_btn = pygame.Rect(10, 554, SIDE - 20, 32)
    stats_btn = pygame.Rect(10, 592, half, 26)
    rb_btn = pygame.Rect(16 + half, 592, half, 26)
    menu_btn = pygame.Rect(10, 622, half, 26)
    set_btn = pygame.Rect(16 + half, 622, half, 26)
    lab_btn = pygame.Rect(10, 400, SIDE - 20, 30)

    def now_s():
        return pygame.time.get_ticks() / 1000

    def toast(msg, secs=4.0):
        toasts.append([msg, now_s() + secs])

    def snap(v):
        return round(v / 20) * 20 if cfg["snap"] else v

    def to_world(p):
        return ((p[0] - SIDE - cam[0]) / zoom, (p[1] - cam[1]) / zoom)

    def set_zoom(z, anchor):
        """Zoom around a screen point so the spot under the cursor stays put."""
        nonlocal zoom, zoom_t
        z = max(0.35, min(2.5, z))
        if abs(z - zoom) < 1e-6:
            return
        w = to_world(anchor)
        zoom = z
        cam[0] = anchor[0] - SIDE - w[0] * zoom
        cam[1] = anchor[1] - w[1] * zoom
        zoom_t = pygame.time.get_ticks() / 1000

    def wire_of(l):
        a, b = sim.nodes[l["a"]], sim.nodes[l["b"]]
        return wire_pts(a.out_port(), b.in_port(), cfg["wire"], -1 if a.flip else 1, 1 if b.flip else -1)

    def node_at(w):
        for n in reversed(list(sim.nodes.values())):
            if n.rect().collidepoint(w):
                return n

    def port_hit(w, which):
        for n in sim.nodes.values():
            ok = TYPES[n.type]["out" if which == "out" else "inp"]
            p = n.out_port() if which == "out" else n.in_port()
            if ok and math.dist(p, w) <= max(13, 13 / zoom):
                return n

    def link_at(w):
        for l in sim.links:
            if near_path(wire_of(l), w, max(8, 8 / zoom)):
                return l

    def make_display(full):
        if full:
            return pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        return pygame.display.set_mode((START_W, START_H), pygame.RESIZABLE)

    def open_overlay(name):
        nonlocal overlay, tool, confirm, rb_confirm, lab_slot
        if name == "lab" and not sim.phone_lab_open:
            toast("Research the Phone Factory to unlock the Phone Lab")
            return
        if name == "market" and "crypto" not in sim.research:
            toast("Research Crypto Mining to open the Crypto Market")
            return
        if name == "hw" and "cpu" not in sim.research:
            toast("Research Processors to unlock the Overclock Tree")
            return
        overlay = None if overlay == name else name
        tool = None
        confirm = rb_confirm = False
        if overlay == "lab":
            lab_slot = sim.nodes[sel].mode if sel in sim.nodes and sim.nodes[sel].type == "assembler" else 0

    def open_stats(which):
        nonlocal stat_tab, stat_scroll
        if overlay == "stats" and stat_tab == which:
            open_overlay("stats")   # same tab again: close
        else:
            stat_tab, stat_scroll = which, 0
            if overlay != "stats":
                open_overlay("stats")

    def do_flip():
        ids = targets()
        if not ids:
            toast("Select a node first, then press F to flip it")
            return
        for i in ids:
            sim.nodes[i].flip = not sim.nodes[i].flip

    def upgrade_group(t):
        group = sorted((n for n in sim.nodes.values() if n.type == t and n.level < sim.level_cap),
                       key=lambda n: sim.upgrade_cost(n))
        done = sum(1 for n in group if sim.upgrade(n))
        if done:
            toast("Upgraded %d %s node%s" % (done, TYPES[t]["name"], "" if done == 1 else "s"))
        elif not group:
            toast("All %s nodes are at max level" % TYPES[t]["name"])
        else:
            toast("Not enough money to upgrade")

    def do_rebirth():
        nonlocal sim, cam, sel, tool, overlay, rb_confirm, msel, ctx, clip
        new = sim.rebirth()
        if new is not None:
            sim = new
            cam = [0, 0]
            sel = tool = None
            msel, ctx, clip = set(), None, None
            overlay = None
            rb_confirm = False
            save(sim)

    def targets():
        ids = {i for i in msel if i in sim.nodes}
        if not ids and sel in sim.nodes:
            ids = {sel}
        return ids

    def do_copy(cut=False):
        nonlocal clip, msel
        ids = targets()
        if not ids:
            toast("Select nodes first (Alt or Shift + drag)")
            return
        nodes = [sim.nodes[i] for i in sorted(ids)]
        bx, by = min(n.x for n in nodes), min(n.y for n in nodes)
        index = {n.id: k for k, n in enumerate(nodes)}
        links = [(index[l["a"]], index[l["b"]]) for l in sim.links if l["a"] in index and l["b"] in index]
        clip = {"nodes": [{"type": n.type, "dx": n.x - bx, "dy": n.y - by, "mode": n.mode, "flip": n.flip}
                         for n in nodes],
                "links": links, "cut": [n.id for n in nodes] if cut else None}
        msel = set(ids)
        if cut:
            toast("Cut %d node%s: paste to move them (free)" % (len(nodes), "" if len(nodes) == 1 else "s"))
        else:
            total = sum(sim.cost(n.type) for n in nodes)
            toast("Copied %d node%s: pasting costs %s" % (len(nodes), "" if len(nodes) == 1 else "s", money_fmt(total)))

    def paste_cost():
        if not clip or clip["cut"]:
            return 0
        return sum(sim.cost(it["type"]) for it in clip["nodes"])

    def do_paste(wpos):
        nonlocal clip, msel, sel
        if not clip:
            toast("Nothing to paste")
            return
        ax, ay = snap(wpos[0]), snap(wpos[1])
        if clip["cut"]:
            ids = [i for i in clip["cut"] if i in sim.nodes]
            if not ids:
                clip = None
                toast("Nothing to paste")
                return
            mx, my = min(sim.nodes[i].x for i in ids), min(sim.nodes[i].y for i in ids)
            for i in ids:
                sim.nodes[i].x = ax + (sim.nodes[i].x - mx)
                sim.nodes[i].y = ay + (sim.nodes[i].y - my)
            msel, sel, clip = set(ids), (ids[0] if len(ids) == 1 else None), None
            toast("Moved %d node%s" % (len(ids), "" if len(ids) == 1 else "s"))
            return
        items = clip["nodes"]
        for it in items:
            if not sim.unlocked(it["type"]):
                toast("Research needed to paste: " + TYPES[it["type"]]["name"])
                return
        total = paste_cost()
        if sim.money < total:
            toast("Need %s to paste (you have %s)" % (money_fmt(total), money_fmt(sim.money)))
            return
        sim.money -= total
        new_ids = []
        for it in items:
            nn = sim.add(it["type"], ax + it["dx"], ay + it["dy"])
            nn.mode = it["mode"]
            nn.flip = it.get("flip", False)
            new_ids.append(nn.id)
        for a, b in clip["links"]:
            sim.connect(new_ids[a], new_ids[b])
        msel, sel = set(new_ids), (new_ids[0] if len(new_ids) == 1 else None)
        toast("Pasted %d node%s for %s" % (len(items), "" if len(items) == 1 else "s", money_fmt(total)))

    def do_delete():
        nonlocal msel, sel, clip
        ids = list(targets())
        if not ids:
            return
        refund = 0
        for i in ids:
            refund += TYPES[sim.nodes[i].type]["cost"] * 0.5
            sim.delete_node(i)
        msel, sel = set(), None
        if clip and clip["cut"]:
            clip["cut"] = [i for i in clip["cut"] if i in sim.nodes]
            if not clip["cut"]:
                clip = None
        toast("Deleted %d node%s, refunded %s" % (len(ids), "" if len(ids) == 1 else "s", money_fmt(refund)))

    def open_ctx(pos, wpos, link):
        nonlocal ctx
        has = bool(targets())
        items = []
        if link is not None:
            items.append(("Delete wire", "delwire", True))
        items += [("Cut", "cut", has), ("Copy", "copy", has)]
        if clip and clip["cut"]:
            items.append(("Paste (move, free)", "paste", True))
        elif clip:
            items.append(("Paste (%s)" % money_fmt(paste_cost()), "paste", True))
        else:
            items.append(("Paste", "paste", False))
        items.append(("Flip direction (F)", "flip", has))
        items.append(("Delete", "delete", has))
        if link is None:
            items.append(("Select all", "all", bool(sim.nodes)))
        ctx = {"pos": pos, "w": wpos, "items": items, "link": link}

    def ctx_rects():
        if ctx is None:
            return []
        h = 28 * len(ctx["items"]) + 8
        x = min(ctx["pos"][0], W - 208)
        y = min(ctx["pos"][1], H - h - 4)
        return [(pygame.Rect(x + 4, y + 4 + i * 28, 192, 26), act, ok) for i, (_l, act, ok) in enumerate(ctx["items"])]

    def ctx_do(act, c):
        nonlocal msel
        if act == "cut":
            do_copy(cut=True)
        elif act == "copy":
            do_copy()
        elif act == "paste":
            do_paste(c["w"])
        elif act == "delete":
            do_delete()
        elif act == "flip":
            do_flip()
        elif act == "delwire":
            if c["link"] in sim.links:
                sim.links.remove(c["link"])
        elif act == "all":
            msel = set(sim.nodes)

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
                sim.nodes[sel].level = sim.level_cap
        elif key == "speed":
            dev_state["speed"] = {1: 5, 5: 20, 20: 1}[dev_state["speed"]]
        elif key == "market":
            sim.demand, sim.critic = 1.0, 50.0
            sim.market = sim.fresh_market()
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
                nd.outbox, nd.boost = [], 0.0
                nd.stock = {k: 0 for k in PART_KINDS}
        elif key == "rebirth":
            sim.total = max(sim.total, REBIRTH_BASE)
            do_rebirth()
        elif key == "rb10":
            sim.rb += 10

    def node_line(n):
        if n.type in PART_DEF:
            return "$%d / part" % PART_DEF[n.type]["cost"]
        if n.type == "marketing":
            return "$%d/s" % (4 * n.level)
        if n.type == "download":
            return ""
        if n.type == "assembler":
            d = sim.designs[n.mode]
            if not sim.design_ok(d):
                return "%s  locked" % DESIGN_NAMES[n.mode]
            needs = design_stats(d)["needs"]
            have = sum(1 for k, c in needs.items() if n.stock[k] >= c)
            return "%s  %d/%d parts" % (DESIGN_NAMES[n.mode], have, len(needs))
        if n.type in ("cpu", "gpu"):
            return "in %d  out %d" % (len(n.queue) + (n.busy is not None), len(n.outbox))
        if n.type == "miner":
            return "%s %d/%d  out %d" % (COINS[COIN_ORDER[n.mode]]["sym"], int(n.acc),
                                         math.ceil(sim.coin_need(COIN_ORDER[n.mode]) - 1e-9), len(n.outbox))
        if n.type in SELLERS:
            val = sum(cnt * sim.market[c]["price"] for c, cnt in n.coins.items()) * sim.coin_mult
            return "%s  $%d" % (MODE_TAG[n.type][n.mode], val)
        q = len(n.queue) + (n.busy is not None)
        tag = MODE_TAG[n.type][n.mode] + "  " if n.type in MODE_TAG else ""
        extra = " -%d" % n.dropped if n.dropped else ""
        return "%sq%d%s" % (tag, q, extra)

    def veil(rect):
        ov = pygame.Surface(rect.size, pygame.SRCALPHA)
        ov.fill((0, 0, 0, 150))
        screen.blit(ov, rect.topleft)

    def box(rect, border=(90, 100, 130), fill=(30, 33, 45)):
        pygame.draw.rect(screen, fill, rect, border_radius=10)
        pygame.draw.rect(screen, border, rect, 2, border_radius=10)

    running = True
    while running:
        dt = min(clock.tick(60) / 1000, 0.1)
        mouse = pygame.mouse.get_pos()
        screen = pygame.display.get_surface()
        W, H = screen.get_size()
        panel = pygame.Rect(SIDE + 30, 30, W - SIDE - 60, H - 60)
        # research layout (scrolls vertically)
        res_view = pygame.Rect(panel.x + 10, panel.y + 84, panel.w - 20, panel.h - 94)
        col_w = min(270, (panel.w - 60) // 3)
        box_w = col_w - 28
        max_row = max(r["pos"][1] for r in RESEARCH.values())
        max_scroll = max(0, int(panel.y + 90 + max_row * 105 + 72 - (panel.bottom - 12)))
        res_scroll = max(0, min(max_scroll, res_scroll))
        res_rects = {k: pygame.Rect(panel.x + 30 + r["pos"][0] * col_w,
                                    panel.y + 90 + int(r["pos"][1] * 105) - res_scroll, box_w, 72)
                     for k, r in RESEARCH.items()}
        # menu / settings / rebirth
        m_panel = pygame.Rect(0, 0, 400, 580)
        m_panel.center = (SIDE + (W - SIDE) // 2, H // 2)
        m_resume = pygame.Rect(m_panel.x + 30, m_panel.y + 64, 340, 40)
        m_full = pygame.Rect(m_panel.x + 30, m_panel.y + 112, 340, 40)
        m_new = pygame.Rect(m_panel.x + 30, m_panel.y + 160, 340, 40)
        s_panel = pygame.Rect(0, 0, 480, 150 + len(SETTING_ROWS) * 46)
        s_panel.center = (SIDE + (W - SIDE) // 2, H // 2)
        s_rows = [pygame.Rect(s_panel.right - 190, s_panel.y + 70 + i * 46, 170, 34) for i in range(len(SETTING_ROWS))]
        s_reset = pygame.Rect(s_panel.x + 24, s_panel.bottom - 56, 190, 36)
        s_close = pygame.Rect(s_panel.right - 214, s_panel.bottom - 56, 190, 36)
        rb_go = pygame.Rect(panel.x + 20, panel.y + 150, 300, 44)
        rb_rows = {k: pygame.Rect(panel.x + 20, panel.y + 262 + i * 62, panel.w - 40, 54)
                   for i, k in enumerate(REBIRTH_ORDER)}
        # overclock tree layout
        hw_col_w = min(270, (panel.w - 60) // 3)
        hw_box_w = hw_col_w - 28
        hw_rects = {k: pygame.Rect(panel.x + 30 + d["pos"][0] * hw_col_w, panel.y + 104 + int(d["pos"][1] * 100),
                                   hw_box_w, 76) for k, d in HW.items()}
        # crypto market overlay layout
        mk_row_h = max(72, min(84, (panel.h - 140) // len(COIN_ORDER)))
        mk_rows = {c: pygame.Rect(panel.x + 20, panel.y + 90 + i * mk_row_h, panel.w - 40, mk_row_h - 8)
                   for i, c in enumerate(COIN_ORDER)}
        mk_sell = {c: pygame.Rect(r.right - 118, r.y + 6, 108, 30) for c, r in mk_rows.items()}
        mk_minus = {c: pygame.Rect(r.right - 118, r.y + 42, 24, 22) for c, r in mk_rows.items()}
        mk_plus = {c: pygame.Rect(r.right - 34, r.y + 42, 24, 22) for c, r in mk_rows.items()}
        mk_all = pygame.Rect(panel.right - 190, panel.y + 18, 170, 32)
        # stats overlay: tabs and the node upgrade tree
        stat_tabs = {"files": pygame.Rect(panel.right - 232, panel.y + 14, 104, 30),
                     "nodes": pygame.Rect(panel.right - 120, panel.y + 14, 104, 30)}
        nv_view = pygame.Rect(panel.x + 10, panel.y + 84, panel.w - 20, panel.h - 94)
        nt_items, nt_heads, nt_rows, nt_lines = [], [], [], []
        nt_max = 0
        if overlay == "stats" and stat_tab == "nodes":
            ncol_w = (nv_view.w - 12) // 3
            nt_total = 0
            for ci, (cname, tlist) in enumerate((("Data", ORDER), ("Parts", ORDER_PARTS),
                                                 ("Phones", ORDER_PHONE + ["|CPU / GPU"] + ORDER_HW + ["|Crypto"] + ORDER_CRYPTO))):
                cx = nv_view.x + 6 + ci * ncol_w
                y = nv_view.y + 4
                nt_heads.append(("col", pygame.Rect(cx, y, ncol_w - 12, 24), cname))
                y += 32
                for t in tlist:
                    if t.startswith("|"):
                        if any(n.type in (ORDER_HW if t == "|CPU / GPU" else ORDER_CRYPTO) for n in sim.nodes.values()):
                            y += 6
                            nt_heads.append(("col", pygame.Rect(cx, y, ncol_w - 12, 24), t[1:]))
                            y += 32
                        continue
                    group = sorted((n for n in sim.nodes.values() if n.type == t), key=lambda n: n.id)
                    if not group:
                        continue
                    hdr = pygame.Rect(cx, y, ncol_w - 12, 26)
                    nt_heads.append(("grp", hdr, t))
                    nt_items.append(("grp_up", pygame.Rect(hdr.right - 70, hdr.y + 2, 68, 22), t))
                    y += 30
                    top = y - 4
                    for n in group:
                        rr = pygame.Rect(cx + 14, y, ncol_w - 26, 24)
                        nt_items.append(("row_go", pygame.Rect(rr.x, rr.y, 52, rr.h), n))
                        nt_items.append(("row_up", pygame.Rect(rr.right - 104, rr.y, 104, rr.h), n))
                        nt_rows.append((rr, n))
                        nt_lines.append(pygame.Rect(cx + 6, rr.centery - 1, 8, 2))
                        y += 26
                    nt_lines.append(pygame.Rect(cx + 6, top, 2, (y - 26 + 12) - top))
                    y += 8
                nt_total = max(nt_total, y - nv_view.y)
            nt_max = max(0, nt_total - nv_view.h + 6)
            stat_scroll = max(0, min(nt_max, stat_scroll))
            for item in nt_items:
                item[1].move_ip(0, -stat_scroll)
            for item in nt_heads:
                item[1].move_ip(0, -stat_scroll)
            for rr, _n in nt_rows:
                rr.move_ip(0, -stat_scroll)
            for lr in nt_lines:
                lr.move_ip(0, -stat_scroll)
        # phone lab (designer)
        lab_view = pygame.Rect(panel.x + 20, panel.y + 80, int(panel.w * 0.50), panel.h - 130)
        rx = lab_view.right + 20
        rw = panel.right - rx - 16
        lab_tabs = {i: pygame.Rect(rx + i * (rw // 3), panel.y + 84, rw // 3 - 6, 28) for i in range(3)}
        opt_rects, finish_rects = {}, {}
        row_y0 = panel.y + 124
        for ri, key in enumerate(OPT_ORDER):
            n_opts = len(OPTIONS[key])
            bw = (rw - 64) // n_opts
            for oi in range(n_opts):
                opt_rects[(key, oi)] = pygame.Rect(rx + 64 + oi * bw, row_y0 + ri * 42, bw - 4, 32)
        for i in range(len(FINISHES)):
            finish_rects[i] = pygame.Rect(rx + 64 + i * 34, row_y0 + 6 * 42, 28, 28)
        dev_h = 44 + len(DEV_ROWS) * 28 + 90
        dev_panel = pygame.Rect(W - 236, 10, 226, dev_h)
        dev_rows = [(pygame.Rect(dev_panel.x + 8, dev_panel.y + 44 + i * 28, dev_panel.w - 16, 24), key, label)
                    for i, (label, key) in enumerate(DEV_ROWS)]

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            elif ev.type == pygame.KEYDOWN:
                tnow = now_s()
                if ev.key == pygame.K_LCTRL:
                    lctrl_down, lctrl_clean = True, True
                    continue
                if lctrl_down:
                    lctrl_clean = False   # Left Ctrl was used as a modifier, so it is not a "listen" tap
                if listening:
                    if ev.key == pygame.K_ESCAPE:
                        listening = False
                    elif ev.unicode and ev.unicode.isalnum():
                        lbuf = (lbuf + ev.unicode.upper())[-24:]
                        ltime = tnow
                        if lbuf.endswith("215DEVMODE"):
                            dev = not dev
                            listening, lbuf = False, ""
                            toast("Dev mode ON" if dev else "Dev mode OFF")
                    continue
                if overlay == "lab" and ev.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    lab_slot = ev.key - pygame.K_1
                elif overlay == "lab" and ev.key == pygame.K_e:
                    lab_explode = not lab_explode
                elif overlay == "res" and ev.key in (pygame.K_UP, pygame.K_DOWN, pygame.K_PAGEUP, pygame.K_PAGEDOWN):
                    res_scroll += {pygame.K_UP: -70, pygame.K_DOWN: 70, pygame.K_PAGEUP: -350,
                                   pygame.K_PAGEDOWN: 350}[ev.key]
                elif overlay is None and (ev.mod & pygame.KMOD_CTRL) and ev.key == pygame.K_c:
                    do_copy()
                elif overlay is None and (ev.mod & pygame.KMOD_CTRL) and ev.key == pygame.K_x:
                    do_copy(cut=True)
                elif overlay is None and (ev.mod & pygame.KMOD_CTRL) and ev.key == pygame.K_v:
                    do_paste(to_world(mouse) if mouse[0] > SIDE else to_world((W // 2, H // 2)))
                elif overlay is None and (ev.mod & pygame.KMOD_CTRL) and ev.key == pygame.K_a:
                    msel = set(sim.nodes)
                elif overlay is None and ev.key == pygame.K_DELETE:
                    do_delete()
                elif ev.key == pygame.K_ESCAPE:
                    if ctx is not None:
                        ctx = None
                    elif overlay:
                        overlay, confirm, rb_confirm = None, False, False
                    else:
                        tool = None
                        msel = set()
                elif ev.key == pygame.K_m:
                    open_overlay("menu")
                elif ev.key == pygame.K_l:
                    open_overlay("lab")
                elif ev.key == pygame.K_r:
                    open_overlay("res")
                elif ev.key == pygame.K_i:
                    open_stats("files")
                elif ev.key == pygame.K_n:
                    open_stats("nodes")
                elif ev.key == pygame.K_c and not (ev.mod & pygame.KMOD_CTRL):
                    open_overlay("market")
                elif ev.key == pygame.K_h:
                    open_overlay("hw")
                elif ev.key == pygame.K_f and overlay is None:
                    do_flip()
                elif ev.key == pygame.K_0 and overlay is None:
                    set_zoom(1.0, (SIDE + (W - SIDE) // 2, H // 2))
                elif ev.key == pygame.K_o:
                    open_overlay("settings")
                elif ev.key == pygame.K_b:
                    open_overlay("rebirth")
                elif ev.key == pygame.K_F11:
                    fs = not fs
                    screen = make_display(fs)
                elif ev.key == pygame.K_u and sel in sim.nodes:
                    sim.upgrade(sim.nodes[sel])
                elif ev.key == pygame.K_t and sel in sim.nodes:
                    sim.cycle(sim.nodes[sel])
            elif ev.type == pygame.KEYUP:
                if ev.key == pygame.K_LCTRL:
                    if lctrl_down and lctrl_clean:
                        listening, lbuf, ltime = not listening, "", now_s()
                    lctrl_down = False
            elif ev.type == pygame.MOUSEWHEEL:
                if overlay == "res":
                    res_scroll -= ev.y * 60
                elif overlay == "stats" and stat_tab == "nodes":
                    stat_scroll -= ev.y * 40
                elif overlay is None and ctx is None and pygame.mouse.get_pos()[0] > SIDE:
                    set_zoom(zoom * 1.1 ** ev.y, pygame.mouse.get_pos())
            elif ev.type == pygame.VIDEORESIZE:
                if not fs and (ev.w < MIN_W or ev.h < MIN_H):
                    screen = pygame.display.set_mode((max(ev.w, MIN_W), max(ev.h, MIN_H)), pygame.RESIZABLE)
            elif ev.type == pygame.MOUSEBUTTONDOWN:
                if ctx is not None:
                    if ev.button == 1:
                        hit = None
                        for rr, act, ok in ctx_rects():
                            if rr.collidepoint(mouse) and ok:
                                hit = act
                        c, ctx = ctx, None
                        if hit:
                            ctx_do(hit, c)
                        continue
                    ctx = None   # right-click elsewhere: close this menu and open a new one below
                if overlay == "menu":
                    if ev.button == 1:
                        if m_resume.collidepoint(mouse):
                            overlay = None
                            confirm = False
                        elif m_full.collidepoint(mouse):
                            fs = not fs
                            screen = make_display(fs)
                        elif m_new.collidepoint(mouse):
                            if confirm:
                                sim = Sim()
                                cam = [0, 0]
                                sel = tool = None
                                msel, ctx, clip = set(), None, None
                                save(sim)
                                overlay, confirm = None, False
                                toast("New game started")
                            else:
                                confirm = True
                        elif not m_panel.collidepoint(mouse):
                            overlay, confirm = None, False
                    continue
                if overlay == "settings":
                    if ev.button == 1:
                        hit = False
                        for (key, _lbl, opts), rr in zip(SETTING_ROWS, s_rows):
                            if rr.collidepoint(mouse):
                                if isinstance(DEFAULT_SETTINGS[key], bool):
                                    cfg[key] = not cfg[key]
                                else:
                                    cfg[key] = (int(cfg[key]) + 1) % len(opts)
                                save_settings(cfg)
                                hit = True
                        if s_reset.collidepoint(mouse):
                            cfg = dict(DEFAULT_SETTINGS)
                            save_settings(cfg)
                        elif s_close.collidepoint(mouse) or (not hit and not s_panel.collidepoint(mouse)):
                            overlay = None
                    continue
                if overlay == "rebirth":
                    if ev.button == 1:
                        if rb_go.collidepoint(mouse):
                            if sim.rebirth_gain >= 1:
                                if rb_confirm:
                                    do_rebirth()
                                else:
                                    rb_confirm = True
                        else:
                            hit = False
                            for k, rr in rb_rows.items():
                                buy = pygame.Rect(rr.right - 150, rr.y + 10, 136, 34)
                                if buy.collidepoint(mouse):
                                    hit = True
                                    if not sim.buy_rebirth(k):
                                        toast("Not enough rebirth points" if sim.lvl(k) < REBIRTH_UPGRADES[k]["max"]
                                              else "Already at max level")
                            if not hit and not panel.collidepoint(mouse):
                                overlay, rb_confirm = None, False
                    continue
                if overlay == "lab":
                    if ev.button == 1:
                        if lab_view.collidepoint(mouse):
                            lab_drag = True
                        else:
                            hit = False
                            for i, rr in lab_tabs.items():
                                if rr.collidepoint(mouse):
                                    lab_slot, hit = i, True
                            for (key, idx), rr in opt_rects.items():
                                if rr.collidepoint(mouse):
                                    hit = True
                                    if not sim.set_option(lab_slot, key, idx):
                                        toast("Needs research: " + RESEARCH[OPT_RESEARCH[(key, idx)]]["name"])
                            for i, rr in finish_rects.items():
                                if rr.collidepoint(mouse):
                                    sim.set_option(lab_slot, "finish", i)
                                    hit = True
                            if not hit and not panel.collidepoint(mouse):
                                overlay = None
                    continue
                if overlay == "hw":
                    if ev.button == 1:
                        for k, rr in hw_rects.items():
                            if rr.collidepoint(mouse):
                                if not sim.buy_hw(k):
                                    st_ = sim.hw_state(k)
                                    toast("Already maxed" if st_ == "max" else
                                          "Needs earlier upgrades first" if st_ == "locked" else
                                          "Need %s" % money_fmt(sim.hw_cost(k)))
                                break
                        else:
                            if not panel.collidepoint(mouse):
                                overlay = None
                    continue
                if overlay == "market":
                    if ev.button == 1:
                        if mk_all.collidepoint(mouse):
                            pay = sim.sell_all()
                            toast("Sold all coins for %s" % money_fmt(pay) if pay > 0 else "No coins to sell")
                        else:
                            for c in COIN_ORDER:
                                if sim.coin_ok(c) and COINS[c]["vol"]:
                                    if mk_minus[c].collidepoint(mouse):
                                        sim.rules[c] = max(80, sim.rules.get(c, 130) - 5)
                                    elif mk_plus[c].collidepoint(mouse):
                                        sim.rules[c] = min(400, sim.rules.get(c, 130) + 5)
                            for c, br in mk_sell.items():
                                if br.collidepoint(mouse) and sim.coin_ok(c):
                                    pay = sim.sell_all(c)
                                    toast("Sold %s for %s" % (COINS[c]["name"], money_fmt(pay)) if pay > 0
                                          else "No %s to sell" % COINS[c]["name"])
                            if not panel.collidepoint(mouse):
                                overlay = None
                    continue
                if overlay == "stats":
                    if ev.button == 1:
                        hit = False
                        for tn, tr in stat_tabs.items():
                            if tr.collidepoint(mouse):
                                stat_tab, stat_scroll, hit = tn, 0, True
                        if stat_tab == "nodes" and nv_view.collidepoint(mouse):
                            for kind, rr, obj in nt_items:
                                if not rr.collidepoint(mouse):
                                    continue
                                hit = True
                                if kind == "row_up":
                                    if not sim.upgrade(obj):
                                        if obj.level >= sim.level_cap:
                                            toast("Already at max level (cap %d)" % sim.level_cap)
                                        else:
                                            toast("Need %s to upgrade" % money_fmt(sim.upgrade_cost(obj)))
                                elif kind == "row_go":
                                    sel, msel = obj.id, set()
                                    cam[0] = (W - SIDE) / 2 - (obj.x + NW / 2) * zoom
                                    cam[1] = H / 2 - (obj.y + NH / 2) * zoom
                                    overlay = None
                                elif kind == "grp_up":
                                    upgrade_group(obj)
                                break
                        if not hit and not panel.collidepoint(mouse):
                            overlay = None
                    continue
                if overlay == "res":
                    if ev.button == 1:
                        hit = False
                        for k, rr in res_rects.items():
                            if rr.collidepoint(mouse) and res_view.collidepoint(mouse):
                                sim.buy_research(k)
                                hit = True
                        if not hit and not panel.collidepoint(mouse):
                            overlay = None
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
                    if flip_btn.collidepoint(mouse) and sel in sim.nodes:
                        do_flip()
                    if res_btn.collidepoint(mouse):
                        open_overlay("res")
                    if stats_btn.collidepoint(mouse):
                        open_stats("files")
                    if rb_btn.collidepoint(mouse):
                        open_overlay("rebirth")
                    if menu_btn.collidepoint(mouse):
                        open_overlay("menu")
                    if set_btn.collidepoint(mouse):
                        open_overlay("settings")
                    if tab == "phone" and lab_btn.collidepoint(mouse):
                        open_overlay("lab")
                    if tab == "crypto" and lab_btn.collidepoint(mouse):
                        open_overlay("market")
                    if tab == "hw" and lab_btn.collidepoint(mouse):
                        open_overlay("hw")
                    continue
                w = to_world(mouse)
                if ev.button == 3:
                    if tool:
                        tool = None
                    else:
                        n = node_at(w)
                        lk = None if n else link_at(w)
                        if n and n.id not in msel:
                            msel, sel = {n.id}, n.id
                        open_ctx(mouse, w, lk)
                elif ev.button == 1:
                    mods = pygame.key.get_mods()
                    if (mods & (pygame.KMOD_ALT | pygame.KMOD_SHIFT)) and not tool:
                        marquee = (w, w)
                        base_sel = set(msel) if (mods & pygame.KMOD_SHIFT) else set()
                        continue
                    if tool:
                        c = sim.cost(tool)
                        if sim.money >= c:
                            sim.money -= c
                            n = sim.add(tool, snap(w[0] - NW // 2), snap(w[1] - NH // 2))
                            sel = n.id
                        continue
                    src = port_hit(w, "out")
                    n = node_at(w)
                    if src:
                        linking = src.id
                    elif n:
                        sel, drag = n.id, n.id
                        grab = (w[0] - n.x, w[1] - n.y)
                        if n.id not in msel:
                            msel = set()
                    else:
                        sel, panning = None, True
                        msel = set()
            elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
                if marquee is not None:
                    x0, y0 = marquee[0]
                    x1, y1 = to_world(mouse)
                    rect = pygame.Rect(min(x0, x1), min(y0, y1), abs(x1 - x0), abs(y1 - y0))
                    msel = base_sel | {n.id for n in sim.nodes.values() if n.rect().colliderect(rect)}
                    sel = next(iter(msel)) if len(msel) == 1 else None
                    marquee = None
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
                elif marquee is not None:
                    marquee = (marquee[0], to_world(mouse))
                elif drag in sim.nodes:
                    w = to_world(mouse)
                    n0 = sim.nodes[drag]
                    nx, ny = snap(w[0] - grab[0]), snap(w[1] - grab[1])
                    dx, dy = nx - n0.x, ny - n0.y
                    if drag in msel and len(msel) > 1:
                        for i in msel:
                            if i in sim.nodes:
                                sim.nodes[i].x += dx
                                sim.nodes[i].y += dy
                    else:
                        n0.x, n0.y = nx, ny
                elif panning:
                    cam[0] += ev.rel[0]
                    cam[1] += ev.rel[1]
        keys = pygame.key.get_pressed()
        if not listening:
            cam[0] += (keys[pygame.K_a] - keys[pygame.K_d]) * 400 * dt
            cam[1] += (keys[pygame.K_w] - keys[pygame.K_s]) * 400 * dt
        if listening and now_s() - ltime > 12:
            listening = False
        if overlay == "lab" and not lab_drag:
            lab_yaw += dt * 0.7

        for _ in range(dev_state["speed"] if dev else 1):
            sim.update(dt)
        now = now_s()
        while sim.events:
            toasts.append([sim.events.pop(0), now + 5.0])
        toasts = [t for t in toasts if t[1] > now][-4:]
        autosave += dt
        if autosave > AUTOSAVE_CHOICES[cfg["autosave"]]:
            autosave = 0
            save(sim)

        # ================= draw =================
        _bgname, bg_col, grid_col = BACKGROUNDS[cfg["bg"]]
        screen.fill(bg_col)
        Z = zoom
        ox, oy = SIDE + cam[0], cam[1]
        canvas = pygame.Rect(SIDE, 0, W - SIDE, H)
        if cfg["grid"]:
            step = 40 * Z
            if step >= 10:
                gx = ox + math.ceil((SIDE - ox) / step) * step
                while gx < W:
                    pygame.draw.line(screen, grid_col, (int(gx), 0), (int(gx), H))
                    gx += step
                gy = oy % step
                while gy < H:
                    pygame.draw.line(screen, grid_col, (SIDE, int(gy)), (W, int(gy)))
                    gy += step
        off = lambda p: (p[0] * Z + ox, p[1] * Z + oy)
        cnt = {}
        wire_w = max(1, int(3 * Z))
        for l in sim.links:
            na = sim.nodes[l["a"]]
            pts = wire_of(l)
            pygame.draw.lines(screen, (90, 100, 130), False, [off(p) for p in pts], wire_w)
            if na.type in ("filter", "split"):
                idx = cnt.get(na.id, 0)
                cnt[na.id] = idx + 1
                if na.type == "filter":
                    txt, tc = (("match", (120, 230, 140)), ("other", (240, 130, 130)))[min(idx, 1)]
                else:
                    txt, tc = str(idx + 1), (240, 190, 200)
                if Z >= 0.6:
                    screen.blit(small.render(txt, True, tc), off(path_at(pts, 0.12)))
            if cfg["dots"]:
                for e in l["items"]:
                    pygame.draw.circle(screen, ITEM_COLORS.get(e["it"].get("kind"), (255, 255, 255)),
                                       off(path_at(pts, e["p"])), max(2, int((3 + min(e["it"]["size"], 5) * 0.8) * Z)))
        if linking in sim.nodes:
            pygame.draw.line(screen, (200, 200, 255), off(sim.nodes[linking].out_port()), mouse, 2)
        port_r = max(3, int(8 * Z))
        for n in sim.nodes.values():
            info = TYPES[n.type]
            r = pygame.Rect(int(n.x * Z + ox), int(n.y * Z + oy), max(2, int(NW * Z)), max(2, int(NH * Z)))
            if not r.inflate(60, 60).colliderect(canvas):
                continue
            cutting = clip is not None and clip["cut"] is not None and n.id in clip["cut"]
            if n.id in msel:
                pygame.draw.rect(screen, (150, 220, 255), r.inflate(int(10 * Z) + 2, int(10 * Z) + 2), 2,
                                 border_radius=int(11 * Z) + 1)
            face = pygame.Surface((NW, NH), pygame.SRCALPHA)
            fr = pygame.Rect(0, 0, NW, NH)
            pygame.draw.rect(face, (30, 33, 44) if cutting else (40, 44, 58), fr, border_radius=8)
            pygame.draw.rect(face, tuple(c // 2 for c in info["color"]) if cutting else info["color"], fr,
                             3 if n.id != sel else 5, border_radius=8)
            title = font.render(info["name"], True, (235, 235, 245))
            if title.get_width() > NW - 14:
                title = mid.render(info["name"], True, (235, 235, 245))
            face.blit(title, (8, 6))
            face.blit(small.render("Lv %d/%d  x%.1f" % (n.level, sim.level_cap, n.eff_speed), True,
                                   (255, 215, 110) if n.boost > 0 else (170, 175, 195)), (8, 28))
            face.blit(small.render(node_line(n), True, (170, 175, 195)), (8, 44))
            frac = n.timer / n.need if n.need else 0
            if n.type in SOURCES or n.busy is not None:
                pygame.draw.rect(face, info["color"], (6, NH - 8, (NW - 12) * min(1, frac), 4))
            if Z != 1.0:
                face = pygame.transform.smoothscale(face, r.size)
            screen.blit(face, r.topleft)
            if info["inp"]:
                pygame.draw.circle(screen, (200, 205, 225), off(n.in_port()), port_r)
            if info["out"]:
                pygame.draw.circle(screen, info["color"], off(n.out_port()), port_r)
        if marquee is not None:
            mx0, my0 = marquee[0]
            mx1, my1 = marquee[1]
            mr = pygame.Rect(int(min(mx0, mx1) * Z + ox), int(min(my0, my1) * Z + oy),
                             int(abs(mx1 - mx0) * Z), int(abs(my1 - my0) * Z))
            msurf = pygame.Surface(mr.size, pygame.SRCALPHA)
            msurf.fill((120, 190, 255, 45))
            screen.blit(msurf, mr.topleft)
            pygame.draw.rect(screen, (150, 220, 255), mr, 1)
        if tool:
            ghost = pygame.Rect(0, 0, int(NW * Z), int(NH * Z))
            ghost.center = mouse
            pygame.draw.rect(screen, TYPES[tool]["color"], ghost, 2, border_radius=8)
        if now_s() - zoom_t < 1.5:
            screen.blit(mid.render("Zoom %d%%   (0 resets)" % round(zoom * 100), True, (200, 205, 225)),
                        (SIDE + 12, H - 26))

        # ---- sidebar ----
        pygame.draw.rect(screen, (30, 33, 45), (0, 0, SIDE, H))
        screen.blit(big.render(money_fmt(sim.money), True, (120, 255, 150)), (12, 14))
        screen.blit(small.render("%d uploads" % sim.uploaded, True, (170, 175, 195)), (12, 48))
        rp_txt = small.render("%d RP" % sim.rp, True, (130, 200, 255))
        screen.blit(rp_txt, (SIDE - 12 - rp_txt.get_width(), 48))
        for tn, tr in tab_rects.items():
            pygame.draw.rect(screen, (70, 80, 110) if tn == tab else (45, 50, 68), tr, border_radius=6)
            _tl = small.render(TAB_LABELS[tn], True, (235, 235, 245))
            screen.blit(_tl, (tr.centerx - _tl.get_width() // 2, tr.y + 6))
        hover = None
        for t in TAB_LISTS[tab]:
            r = btn[t]
            info = TYPES[t]
            open_ = sim.unlocked(t)
            ok = open_ and sim.money >= sim.cost(t)
            if r.collidepoint(mouse) and overlay is None:
                hover = t
            pygame.draw.rect(screen, (55, 60, 80) if t != tool else (80, 90, 120), r, border_radius=6)
            pygame.draw.rect(screen, info["color"] if ok else (90, 90, 100), r, 2, border_radius=6)
            screen.blit(mid.render(info["name"], True, (235, 235, 245) if open_ else (120, 120, 132)),
                        (r.x + 8, r.y + 8))
            side_txt = "$%d" % sim.cost(t) if open_ else "locked"
            st = small.render(side_txt, True, (140, 230, 160) if ok else (150, 150, 160))
            screen.blit(st, (r.right - 8 - st.get_width(), r.y + 9))
        if sel in sim.nodes:
            n = sim.nodes[sel]
            at_cap = n.level >= sim.level_cap
            ok = sim.money >= sim.upgrade_cost(n) and not at_cap
            pygame.draw.rect(screen, (60, 100, 70) if ok else (60, 60, 66), up_btn, border_radius=6)
            label = "MAX level (cap %d)" % sim.level_cap if at_cap else "Upgrade (U) $%d" % sim.upgrade_cost(n)
            screen.blit(mid.render(label, True, (235, 235, 245) if not at_cap else (170, 170, 180)),
                        (up_btn.x + 8, up_btn.y + 8))
            if n.type in MODES:
                pygame.draw.rect(screen, (70, 60, 100), mode_btn, border_radius=6)
                screen.blit(mid.render("T: " + MODES[n.type][n.mode], True, (235, 235, 245)),
                            (mode_btn.x + 8, mode_btn.y + 8))
        if sel in sim.nodes:
            pygame.draw.rect(screen, (55, 80, 100), flip_btn, border_radius=6)
            screen.blit(mid.render("Flip direction (F)", True, (235, 235, 245)), (flip_btn.x + 8, flip_btn.y + 7))
        ready = any(sim.research_state(k) == "ready" for k in RESEARCH)
        pygame.draw.rect(screen, (50, 70, 110), res_btn, border_radius=6)
        pygame.draw.rect(screen, (255, 200, 80) if ready else (90, 110, 150), res_btn, 2, border_radius=6)
        screen.blit(font.render("Research (R)", True, (235, 235, 245)), (res_btn.x + 8, res_btn.y + 8))
        for rr, label, hot in ((stats_btn, "Stats (I)", False), (rb_btn, "Rebirth (B)", sim.rebirth_gain >= 1),
                               (menu_btn, "Menu (M)", False), (set_btn, "Settings (O)", False)):
            pygame.draw.rect(screen, (50, 58, 82), rr, border_radius=6)
            if hot:
                pygame.draw.rect(screen, (255, 200, 80), rr, 2, border_radius=6)
            screen.blit(small.render(label, True, (235, 235, 245)), (rr.x + 7, rr.y + 6))
        if tab == "hw":
            bx = pygame.Rect(10, 190, SIDE - 20, 198)
            pygame.draw.rect(screen, (36, 40, 54), bx, border_radius=6)
            screen.blit(mid.render("Your hardware", True, (235, 235, 245)), (bx.x + 8, bx.y + 6))
            for i, (lbl, val) in enumerate((
                    ("CPU makes", "%d cycles/chip" % sim.cycles_per_chip),
                    ("Boost", "x%.2f for %ds" % (sim.boost_mult, sim.boost_secs)),
                    ("Boost cap", "%d s" % sim.boost_cap),
                    ("GPU makes", "%d hash/chip" % sim.hashes_per_chip),
                    ("Hash cost", "-%d%%" % round(4 * sim.hw_lvl("gpu_eff"))),
                    ("Coin value", "+%d%%" % round(4 * sim.hw_lvl("miner_yield"))),
                    ("CPU speed", "+%d%%" % (20 * sim.hw_lvl("cpu_clock"))),
                    ("GPU speed", "+%d%%" % (20 * sim.hw_lvl("gpu_clock"))))):
                screen.blit(small.render(lbl, True, (150, 155, 175)), (bx.x + 8, bx.y + 30 + i * 20))
                vs = small.render(val, True, (235, 235, 245))
                screen.blit(vs, (bx.right - 8 - vs.get_width(), bx.y + 30 + i * 20))
            if "cpu" in sim.research:
                pygame.draw.rect(screen, (80, 70, 120), lab_btn, border_radius=6)
                screen.blit(mid.render("Overclock Tree (H)", True, (235, 235, 245)), (lab_btn.x + 8, lab_btn.y + 8))
            else:
                pygame.draw.rect(screen, (40, 44, 58), lab_btn, border_radius=6)
                screen.blit(small.render("Tree: research Processors", True, (130, 130, 145)),
                            (lab_btn.x + 6, lab_btn.y + 8))
        if tab == "crypto":
            bx = pygame.Rect(10, 214, SIDE - 20, 148)
            pygame.draw.rect(screen, (36, 40, 54), bx, border_radius=6)
            screen.blit(mid.render("Coin prices", True, (235, 235, 245)), (bx.x + 8, bx.y + 6))
            for i, c in enumerate(COIN_ORDER):
                ok = sim.coin_ok(c)
                ratio = sim.market[c]["price"] / COINS[c]["price"]
                col = COINS[c]["color"] if ok else (90, 92, 105)
                screen.blit(small.render(COINS[c]["sym"], True, col), (bx.x + 8, bx.y + 28 + i * 18))
                if ok:
                    rc = (120, 230, 140) if ratio >= 1.02 else ((240, 120, 120) if ratio <= 0.98 else (170, 175, 195))
                    screen.blit(small.render("$%.2f  %+d%%" % (sim.market[c]["price"], round((ratio - 1) * 100)),
                                             True, rc), (bx.x + 60, bx.y + 28 + i * 18))
                else:
                    screen.blit(small.render("locked", True, (90, 92, 105)), (bx.x + 60, bx.y + 28 + i * 18))
            if "crypto" in sim.research:
                pygame.draw.rect(screen, (70, 90, 60), lab_btn, border_radius=6)
                screen.blit(mid.render("Crypto Market (C)", True, (235, 235, 245)), (lab_btn.x + 8, lab_btn.y + 8))
            else:
                pygame.draw.rect(screen, (40, 44, 58), lab_btn, border_radius=6)
                screen.blit(small.render("Market: research Crypto Mining", True, (130, 130, 145)),
                            (lab_btn.x + 6, lab_btn.y + 8))
        if tab == "phone":
            bx = pygame.Rect(10, 276, SIDE - 20, 118)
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
                                     (150, 155, 175)), (bx.x + 8, bx.y + 86))
            screen.blit(small.render("Trend: %s +8%%" % FINISHES[sim.trend][0], True, FINISHES[sim.trend][1]),
                        (bx.x + 8, bx.y + 100))
            if sim.phone_lab_open:
                pygame.draw.rect(screen, (60, 70, 110), lab_btn, border_radius=6)
                screen.blit(mid.render("Phone Lab 3D (L)", True, (235, 235, 245)), (lab_btn.x + 8, lab_btn.y + 8))
            else:
                pygame.draw.rect(screen, (40, 44, 58), lab_btn, border_radius=6)
                screen.blit(small.render("Phone Lab: research Phone Factory", True, (130, 130, 145)),
                            (lab_btn.x + 6, lab_btn.y + 8))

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
                                      "Demand %.2f   Critics %.0f" % (sim.demand, sim.critic),
                                      "Level cap %d   RB %d" % (sim.level_cap, sim.rb)]):
                screen.blit(small.render(line, True, (210, 190, 190)), (dev_panel.x + 8, dy + i * 16))

        # ---- overlays ----
        if overlay == "res":
            veil(pygame.Rect(SIDE, 0, W - SIDE, H))
            box(panel)
            screen.blit(big.render("Research", True, (235, 235, 245)), (panel.x + 20, panel.y + 14))
            screen.blit(font.render("%d RP  -  earn RP with Research Lab nodes  -  scroll for more  -  R / Esc close"
                                    % sim.rp, True, (130, 200, 255)), (panel.x + 20, panel.y + 52))
            screen.set_clip(res_view)
            for k, rr in res_rects.items():
                for q in RESEARCH[k]["req"]:
                    qr = res_rects[q]
                    if qr.x == rr.x:
                        pygame.draw.line(screen, (90, 100, 130), qr.midbottom, rr.midtop, 3)
                    else:
                        pa, pb = (qr.midright, rr.midleft) if rr.x > qr.x else (qr.midleft, rr.midright)
                        mx = (pa[0] + pb[0]) / 2
                        pygame.draw.lines(screen, (90, 100, 130), False, [pa, (mx, pa[1]), (mx, pb[1]), pb], 3)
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
            screen.set_clip(None)
            if max_scroll > 0:
                track = pygame.Rect(panel.right - 12, res_view.y, 6, res_view.h)
                pygame.draw.rect(screen, (50, 54, 70), track, border_radius=3)
                th = max(30, int(track.h * res_view.h / (res_view.h + max_scroll)))
                ty = track.y + int((track.h - th) * res_scroll / max_scroll)
                pygame.draw.rect(screen, (130, 140, 170), (track.x, ty, 6, th), border_radius=3)

        if overlay == "stats" and stat_tab == "files":
            veil(pygame.Rect(SIDE, 0, W - SIDE, H))
            box(panel)
            screen.blit(big.render("Stats", True, (235, 235, 245)), (panel.x + 20, panel.y + 14))
            screen.blit(font.render("Bigger files upload slower but pay more  -  I / Esc / click outside to close",
                                    True, (130, 200, 255)), (panel.x + 20, panel.y + 52))
            for i, (k, kd) in enumerate(STAT_ROWS):
                y = panel.y + 100 + i * 46
                cnt_, earned = sim.by_kind.get(k, [0, 0])
                pygame.draw.circle(screen, kd["color"], (panel.x + 40, y + 12), 10)
                screen.blit(font.render(kd["name"], True, (235, 235, 245)), (panel.x + 64, y))
                screen.blit(small.render(kd["detail"], True, (170, 175, 195)), (panel.x + 64, y + 22))
                screen.blit(font.render("%d %s" % (cnt_, "sold" if k == "phone" else "uploaded"), True,
                                        (235, 235, 245)), (panel.x + 300, y + 6))
                screen.blit(font.render("%s earned" % money_fmt(earned), True, (120, 255, 150)),
                            (panel.x + 520, y + 6))
            mix = WEIGHTS_BETTER if "sources" in sim.research else WEIGHTS
            tot = sum(mix.values())
            screen.blit(small.render("Download mix: " + "  ".join("%s %d%%" % (KINDS[k]["name"], round(100 * v / tot))
                                                                for k, v in mix.items()),
                                     True, (160, 165, 185)), (panel.x + 20, panel.y + 440))
            screen.blit(small.render("Tip: Compressors halve size, so big files upload twice as fast.",
                                     True, (160, 165, 185)), (panel.x + 20, panel.y + 460))
            screen.blit(small.render("Parts spent so far: %s" % money_fmt(sim.parts_spent), True, (240, 190, 140)),
                        (panel.x + 20, panel.y + 482))
            screen.blit(small.render("Phone market: demand %d%%, critics %d/100, %d phones sold" %
                                     (round(sim.demand * 100), round(sim.critic), sim.phones_sold),
                                     True, (200, 200, 230)), (panel.x + 20, panel.y + 504))
            for j, (cn, cs, cb) in enumerate(reversed(sim.reviews[-2:])):
                screen.blit(small.render("%s %d/10 - %s" % (cn, cs, cb), True, (170, 175, 195)),
                            (panel.x + 20, panel.y + 526 + j * 18))
            screen.blit(small.render("Rebirths: %d    Earned this run: %s    Lifetime: %s" %
                                     (sim.rebirths, money_fmt(sim.total), money_fmt(sim.lifetime + sim.total)),
                                     True, (200, 190, 150)), (panel.x + 20, panel.y + 566))

        if overlay == "stats" and stat_tab == "nodes":
            veil(pygame.Rect(SIDE, 0, W - SIDE, H))
            box(panel)
            screen.blit(big.render("Stats", True, (235, 235, 245)), (panel.x + 20, panel.y + 14))
            screen.blit(font.render("Click a price to upgrade a node  -  click #id to jump to it  -  scroll  -  N / Esc close",
                                    True, (130, 200, 255)), (panel.x + 20, panel.y + 52))
            screen.set_clip(nv_view)
            if not sim.nodes:
                screen.blit(font.render("No nodes yet. Place some from the sidebar.", True, (170, 175, 195)),
                            (nv_view.x + 12, nv_view.y + 12))
            for lr in nt_lines:
                pygame.draw.rect(screen, (70, 78, 105), lr)
            for kind, hr, obj in nt_heads:
                if kind == "col":
                    screen.blit(font.render(obj, True, (235, 235, 245)), (hr.x, hr.y))
                    pygame.draw.line(screen, (90, 100, 130), (hr.x, hr.bottom), (hr.right, hr.bottom), 2)
                else:
                    cnt_n = sum(1 for n in sim.nodes.values() if n.type == obj)
                    pygame.draw.circle(screen, TYPES[obj]["color"], (hr.x + 7, hr.centery), 6)
                    screen.blit(mid.render("%s  x%d" % (TYPES[obj]["name"], cnt_n), True, (235, 235, 245)),
                                (hr.x + 20, hr.y + 5))
            for rr, n in nt_rows:
                pygame.draw.rect(screen, (44, 48, 64), rr, border_radius=5)
                screen.blit(small.render("#%d" % n.id, True, (200, 205, 225)), (rr.x + 24, rr.y + 6))
                screen.blit(small.render("Lv %d/%d" % (n.level, sim.level_cap), True, (170, 175, 195)),
                            (rr.x + 58, rr.y + 6))
                pygame.draw.circle(screen, TYPES[n.type]["color"], (rr.x + 12, rr.centery), 5)
            for kind, rr, obj in nt_items:
                hot = rr.collidepoint(mouse) and nv_view.collidepoint(mouse)
                if kind == "row_go":
                    if hot:
                        pygame.draw.rect(screen, (70, 84, 120), rr, 2, border_radius=5)
                elif kind == "row_up":
                    at_cap = obj.level >= sim.level_cap
                    can = not at_cap and sim.money >= sim.upgrade_cost(obj)
                    pygame.draw.rect(screen, (70, 130, 90) if can else (54, 57, 70), rr.inflate(-4, -4),
                                     border_radius=5)
                    if hot:
                        pygame.draw.rect(screen, (170, 235, 190) if can else (110, 115, 135),
                                         rr.inflate(-4, -4), 2, border_radius=5)
                    txt = "MAX" if at_cap else "Up %s" % money_fmt(sim.upgrade_cost(obj))
                    screen.blit(small.render(txt, True, (235, 235, 245) if can else (150, 152, 165)),
                                (rr.x + 10, rr.y + 6))
                else:
                    pygame.draw.rect(screen, (60, 100, 85) if hot else (50, 82, 72), rr, border_radius=5)
                    screen.blit(small.render("All +1", True, (235, 235, 245)), (rr.x + 14, rr.y + 5))
            screen.set_clip(None)
            if nt_max > 0:
                track = pygame.Rect(panel.right - 12, nv_view.y, 6, nv_view.h)
                pygame.draw.rect(screen, (50, 54, 70), track, border_radius=3)
                th = max(30, int(track.h * nv_view.h / (nv_view.h + nt_max)))
                ty = track.y + int((track.h - th) * stat_scroll / nt_max)
                pygame.draw.rect(screen, (130, 140, 170), (track.x, ty, 6, th), border_radius=3)
        if overlay == "stats":
            for tn, tr in stat_tabs.items():
                pygame.draw.rect(screen, (80, 95, 140) if tn == stat_tab else (45, 50, 68), tr, border_radius=6)
                screen.blit(mid.render({"files": "Files", "nodes": "Nodes (N)"}[tn], True, (235, 235, 245)),
                            (tr.x + 12, tr.y + 8))

        if overlay == "hw":
            veil(pygame.Rect(SIDE, 0, W - SIDE, H))
            box(panel)
            screen.blit(big.render("Overclock Tree", True, (235, 235, 245)), (panel.x + 20, panel.y + 14))
            screen.blit(font.render("%s  -  upgrades apply to every CPU, GPU and Miner  -  click to buy  -  H / Esc close"
                                    % money_fmt(sim.money), True, (130, 200, 255)), (panel.x + 20, panel.y + 52))
            for ci, cname in enumerate(HW_COLS):
                screen.blit(font.render(cname, True, (200, 205, 225)), (panel.x + 30 + ci * hw_col_w + 4, panel.y + 80))
            for k, rr in hw_rects.items():
                for q, _m in HW[k]["req"]:
                    qr = hw_rects[q]
                    if qr.x == rr.x:
                        pygame.draw.line(screen, (90, 100, 130), qr.midbottom, rr.midtop, 3)
                    else:
                        pa, pb = (qr.midright, rr.midleft) if rr.x > qr.x else (qr.midleft, rr.midright)
                        mx = (pa[0] + pb[0]) / 2
                        pygame.draw.lines(screen, (90, 100, 130), False, [pa, (mx, pa[1]), (mx, pb[1]), pb], 3)
            for k, rr in hw_rects.items():
                d, lv, st_ = HW[k], sim.hw_lvl(k), sim.hw_state(k)
                col = {"max": (90, 230, 255), "ready": (255, 200, 80), "poor": (110, 120, 150),
                       "locked": (60, 64, 80)}[st_]
                if lv > 0 and st_ != "max":
                    col = (90, 200, 140) if st_ == "ready" or st_ == "poor" else col
                pygame.draw.rect(screen, (44, 48, 64), rr, border_radius=8)
                pygame.draw.rect(screen, col, rr, 3, border_radius=8)
                dim = (235, 235, 245) if st_ != "locked" else (120, 120, 135)
                screen.blit(font.render(d["name"], True, dim), (rr.x + 10, rr.y + 7))
                lvt = small.render("Lv %d/%d" % (lv, d["max"]), True, col if lv else (150, 155, 175))
                screen.blit(lvt, (rr.right - 10 - lvt.get_width(), rr.y + 11))
                screen.blit(small.render(d["desc"], True, (170, 175, 195)), (rr.x + 10, rr.y + 29))
                if st_ == "max":
                    last = "MAX  " + d["fx"](lv)
                elif st_ == "locked":
                    last = "Needs " + ", ".join("%s %d" % (HW[q]["name"], m) for q, m in d["req"][:1]) + \
                           ("..." if len(d["req"]) > 1 else "")
                else:
                    last = "%s   next: %s" % (money_fmt(sim.hw_cost(k)), d["fx"](lv + 1))
                screen.blit(small.render(last, True, col if st_ != "locked" else (120, 120, 135)),
                            (rr.x + 10, rr.y + 51))
        if overlay == "market":
            veil(pygame.Rect(SIDE, 0, W - SIDE, H))
            box(panel)
            screen.blit(big.render("Crypto Market", True, (235, 235, 245)), (panel.x + 20, panel.y + 14))
            bk = sim.by_kind.get("crypto", [0, 0.0])
            screen.blit(font.render("Coins sold: %d   Earned: %s   -   C / Esc / click outside to close"
                                    % (bk[0], money_fmt(bk[1])), True, (130, 200, 255)), (panel.x + 20, panel.y + 56))
            held_total = sum(sim.held(c) * sim.market[c]["price"] for c in COIN_ORDER)
            pygame.draw.rect(screen, (70, 110, 70) if held_total > 0 else (50, 54, 70), mk_all, border_radius=8)
            screen.blit(mid.render("Sell everything", True, (235, 235, 245)), (mk_all.x + 14, mk_all.y + 9))
            for c, r in mk_rows.items():
                cd, m, ok = COINS[c], sim.market[c], sim.coin_ok(c)
                pygame.draw.rect(screen, (40, 44, 60) if ok else (34, 37, 48), r, border_radius=8)
                pygame.draw.rect(screen, cd["color"] if ok else (60, 64, 80), r, 2, border_radius=8)
                dimc = (235, 235, 245) if ok else (110, 112, 125)
                pygame.draw.circle(screen, cd["color"] if ok else (70, 72, 85), (r.x + 22, r.y + 22), 10)
                screen.blit(font.render("%s (%s)" % (cd["name"], cd["sym"]), True, dimc), (r.x + 40, r.y + 8))
                sub = ("%d hash per coin" % cd["hashes"] if cd["hashes"] == 1 else "%d hashes per coin" % cd["hashes"]) \
                    if ok else "Needs %s research" % RESEARCH[cd["need"] or "crypto"]["name"]
                screen.blit(small.render(sub, True, (150, 155, 175)), (r.x + 40, r.y + 32))
                ch = pygame.Rect(r.x + 235, r.y + 8, max(80, r.w - 235 - 255), r.h - 16)
                pygame.draw.rect(screen, (28, 31, 42), ch, border_radius=4)
                if ok:
                    hist = m["hist"][-90:] + [m["price"]]
                    lo, hi = min(min(hist), cd["price"] * 0.75) * 0.95, max(max(hist), cd["price"] * 1.25) * 1.05
                    ybase = ch.bottom - 2 - (cd["price"] - lo) / (hi - lo) * (ch.h - 4)
                    pygame.draw.line(screen, (70, 76, 100), (ch.x + 2, ybase), (ch.right - 2, ybase), 1)
                    if len(hist) >= 2:
                        pts = [(ch.x + 2 + i * (ch.w - 4) / (len(hist) - 1),
                                ch.bottom - 2 - (max(lo, min(hi, v)) - lo) / (hi - lo) * (ch.h - 4))
                               for i, v in enumerate(hist)]
                        pygame.draw.lines(screen, cd["color"], False, pts, 2)
                    ratio = m["price"] / cd["price"]
                    rc = (120, 230, 140) if ratio >= 1.02 else ((240, 120, 120) if ratio <= 0.98 else (200, 205, 220))
                    screen.blit(font.render("$%.2f" % m["price"], True, rc), (ch.right + 12, r.y + 8))
                    screen.blit(small.render("%+d%% vs normal" % round((ratio - 1) * 100), True, rc),
                                (ch.right + 12, r.y + 30))
                    cnt_h = sim.held(c)
                    screen.blit(small.render("Held %d  ($%d)" % (cnt_h, cnt_h * m["price"] * sim.coin_mult), True,
                                             (200, 205, 220)), (ch.right + 12, r.y + 48))
                    mn, pl = mk_minus[c], mk_plus[c]
                    if cd["vol"]:
                        for bb, sym in ((mn, "-"), (pl, "+")):
                            pygame.draw.rect(screen, (62, 68, 96), bb, border_radius=5)
                            screen.blit(mid.render(sym, True, (235, 235, 245)), (bb.x + 8, bb.y + 4))
                        rt = small.render("Auto %d%%" % sim.rules.get(c, 130), True, (200, 205, 220))
                        screen.blit(rt, ((mn.right + pl.x) // 2 - rt.get_width() // 2, mn.y + 5))
                    else:
                        rt = small.render("Auto: any price", True, (150, 155, 175))
                        screen.blit(rt, (mn.x + 6, mn.y + 5))
                    sb = mk_sell[c]
                    pygame.draw.rect(screen, (70, 130, 90) if cnt_h > 0 else (54, 57, 70), sb, border_radius=6)
                    screen.blit(mid.render("Sell all", True, (235, 235, 245) if cnt_h > 0 else (140, 142, 155)),
                                (sb.x + 28, sb.y + 9))
            screen.blit(small.render("Thin line = normal price. Auto Sellers sell a coin once its price reaches the % you set "
                                     "(- / +).", True, (160, 165, 185)), (panel.x + 20, panel.bottom - 28))
        if overlay == "rebirth":
            veil(pygame.Rect(SIDE, 0, W - SIDE, H))
            box(panel)
            screen.blit(big.render("Rebirth", True, (235, 235, 245)), (panel.x + 20, panel.y + 14))
            screen.blit(font.render("Reset your run for permanent bonuses  -  B / Esc to close", True, (130, 200, 255)),
                        (panel.x + 20, panel.y + 52))
            gain = sim.rebirth_gain
            screen.blit(font.render("Rebirths: %d      Rebirth points: %d      Earned this run: %s"
                                    % (sim.rebirths, sim.rb, money_fmt(sim.total)), True, (235, 235, 245)),
                        (panel.x + 20, panel.y + 90))
            nxt = REBIRTH_BASE * (gain + 1) ** 2
            frac = max(0.0, min(1.0, (sim.total - REBIRTH_BASE * gain ** 2) / (nxt - REBIRTH_BASE * gain ** 2)))
            pygame.draw.rect(screen, (50, 54, 70), (panel.x + 20, panel.y + 122, panel.w - 40, 10), border_radius=5)
            pygame.draw.rect(screen, (255, 200, 80), (panel.x + 20, panel.y + 122, (panel.w - 40) * frac, 10),
                             border_radius=5)
            screen.blit(small.render("Next rebirth point at %s earned this run" % money_fmt(nxt), True, (160, 165, 185)),
                        (panel.x + 340, panel.y + 166))
            if gain >= 1:
                pygame.draw.rect(screen, (150, 60, 60) if rb_confirm else (70, 120, 80), rb_go, border_radius=8)
                lbl = "Click again to confirm" if rb_confirm else "Rebirth now: +%d points" % gain
            else:
                pygame.draw.rect(screen, (55, 58, 70), rb_go, border_radius=8)
                lbl = "Earn %s to unlock" % money_fmt(REBIRTH_BASE)
            screen.blit(font.render(lbl, True, (240, 240, 245)), (rb_go.x + 14, rb_go.y + 12))
            screen.blit(small.render("Resets: money, nodes, wires, research, market.   Keeps: designs, stats, bonuses.",
                                     True, (170, 175, 195)), (panel.x + 20, panel.y + 212))
            screen.blit(small.render("Each rebirth also gives +5% money. Upgrades cost 1, 2, 3... points per level.",
                                     True, (170, 175, 195)), (panel.x + 20, panel.y + 232))
            for k, rr in rb_rows.items():
                u = REBIRTH_UPGRADES[k]
                lv = sim.lvl(k)
                pygame.draw.rect(screen, (44, 48, 64), rr, border_radius=8)
                pygame.draw.rect(screen, (100, 110, 140), rr, 2, border_radius=8)
                screen.blit(font.render("%s   Lv %d/%d" % (u["name"], lv, u["max"]), True, (235, 235, 245)),
                            (rr.x + 12, rr.y + 8))
                screen.blit(small.render(u["desc"], True, (170, 175, 195)), (rr.x + 12, rr.y + 32))
                buy = pygame.Rect(rr.right - 150, rr.y + 10, 136, 34)
                can = lv < u["max"] and sim.rb >= lv + 1
                pygame.draw.rect(screen, (70, 120, 80) if can else (60, 62, 74), buy, border_radius=6)
                screen.blit(small.render("MAX" if lv >= u["max"] else "Buy: %d RB" % (lv + 1), True,
                                         (235, 235, 245)), (buy.x + 14, buy.y + 10))

        if overlay == "lab":
            veil(pygame.Rect(SIDE, 0, W - SIDE, H))
            box(panel)
            screen.blit(big.render("Phone Lab", True, (235, 235, 245)), (panel.x + 20, panel.y + 14))
            screen.blit(font.render("Design your phone  -  drag to spin  -  E: exploded  -  1/2/3: design  -  L / Esc: close",
                                    True, (130, 200, 255)), (panel.x + 20, panel.y + 52))
            d = sim.designs[lab_slot]
            st = design_stats(d)
            pygame.draw.rect(screen, (22, 26, 38), lab_view, border_radius=10)
            pygame.draw.rect(screen, (70, 78, 105), lab_view, 2, border_radius=10)
            screen.set_clip(lab_view)
            render_boxes(screen, lab_view, phone_boxes(d, lab_explode), lab_yaw, lab_pitch)
            screen.set_clip(None)
            for i, rr in lab_tabs.items():
                pygame.draw.rect(screen, (80, 95, 140) if i == lab_slot else (45, 50, 68), rr, border_radius=6)
                screen.blit(mid.render("Design " + DESIGN_NAMES[i], True, (235, 235, 245)), (rr.x + 10, rr.y + 7))
            labels = {"chip": "Chip", "screen": "Screen", "battery": "Battery", "case": "Case",
                      "camera": "Camera", "speaker": "Speaker"}
            for ri, key in enumerate(OPT_ORDER):
                screen.blit(small.render(labels[key], True, (200, 205, 220)), (rx, row_y0 + ri * 42 + 10))
                for oi, opt in enumerate(OPTIONS[key]):
                    rr = opt_rects[(key, oi)]
                    okopt = sim.option_ok(key, oi)
                    chosen = d[key] == oi
                    pygame.draw.rect(screen, (70, 130, 90) if chosen else ((52, 56, 74) if okopt else (38, 40, 50)),
                                     rr, border_radius=6)
                    if chosen:
                        pygame.draw.rect(screen, (150, 230, 170), rr, 2, border_radius=6)
                    screen.blit(small.render(opt[0], True, (235, 235, 245) if okopt else (110, 110, 122)),
                                (rr.x + 6, rr.y + 9))
            screen.blit(small.render("Finish", True, (200, 205, 220)), (rx, row_y0 + 6 * 42 + 8))
            for i, rr in finish_rects.items():
                pygame.draw.circle(screen, FINISHES[i][1], rr.center, 13)
                if d["finish"] == i:
                    pygame.draw.circle(screen, (255, 255, 255), rr.center, 15, 2)
                if sim.trend == i:
                    pygame.draw.circle(screen, (255, 215, 90), (rr.right - 2, rr.y + 2), 4)
            yy = row_y0 + 6 * 42 + 44
            parts = ", ".join("%dx %s" % (c, k) if c > 1 else k for k, c in st["needs"].items())
            lines = [("Needs: " + parts, (200, 205, 220)),
                     ("Parts cost $%d (incl. $%d materials)" % (st["cost"], st["extra"]), (240, 190, 140)),
                     ("Value $%d   tested $%d" % (st["value"], st["value"] * 1.5), (120, 255, 150)),
                     ("Critic quality %d   tested %d" % (st["q"], min(100, st["q"] + 30)), (150, 200, 255)),
                     ("Build time %gs   Trend: %s +8%%" % (st["time"], FINISHES[sim.trend][0]), (200, 200, 215))]
            if not sim.design_ok(d):
                lines.append(("Uses locked options: research them to build this", (255, 170, 90)))
            for text, col in lines:
                while text:
                    cut = len(text)
                    while cut > 1 and small.size(text[:cut])[0] > rw:
                        cut = text.rfind(" ", 0, cut) if text.rfind(" ", 0, cut) > 0 else cut - 1
                    screen.blit(small.render(text[:cut], True, col), (rx, yy))
                    yy += 17
                    text = text[cut:].lstrip()
                yy += 3

        if overlay == "settings":
            veil(pygame.Rect(0, 0, W, H))
            box(s_panel)
            screen.blit(big.render("Settings", True, (235, 235, 245)), (s_panel.x + 24, s_panel.y + 16))
            for (key, label, opts), rr in zip(SETTING_ROWS, s_rows):
                screen.blit(font.render(label, True, (225, 225, 235)), (s_panel.x + 24, rr.y + 8))
                pygame.draw.rect(screen, (60, 70, 110), rr, border_radius=6)
                val = opts[int(cfg[key])]
                screen.blit(font.render(val, True, (240, 240, 245)), (rr.x + 14, rr.y + 8))
            pygame.draw.rect(screen, (80, 60, 60), s_reset, border_radius=8)
            screen.blit(font.render("Reset settings", True, (240, 240, 245)), (s_reset.x + 14, s_reset.y + 9))
            pygame.draw.rect(screen, (70, 120, 80), s_close, border_radius=8)
            screen.blit(font.render("Close", True, (240, 240, 245)), (s_close.x + 14, s_close.y + 9))

        if overlay == "menu":
            veil(pygame.Rect(0, 0, W, H))
            box(m_panel)
            screen.blit(big.render("Menu", True, (235, 235, 245)), (m_panel.x + 30, m_panel.y + 14))
            for rr, label, col in ((m_resume, "Resume", (70, 110, 80)),
                                   (m_full, "Fullscreen on/off (F11)", (60, 70, 105)),
                                   (m_new, "Click again to wipe your save" if confirm else "Start a new game",
                                    (150, 60, 60) if confirm else (80, 60, 60))):
                pygame.draw.rect(screen, col, rr, border_radius=8)
                screen.blit(font.render(label, True, (240, 240, 245)), (rr.x + 14, rr.y + 11))
            screen.blit(mid.render("Controls", True, (200, 205, 225)), (m_panel.x + 30, m_panel.y + 220))
            for i, line in enumerate(["Drag port to port: link nodes", "Right-click: menu (cut, copy, paste, delete)",
                                      "Alt or Shift + drag: select several nodes", "Ctrl+C / X / V, Delete, Ctrl+A",
                                      "Drag empty space or WASD: pan", "U: upgrade   T: change node mode",
                                      "R: research   I: stats   B: rebirth", "L: Phone Lab   O: settings",
                                      "M: menu   F11: fullscreen", "Esc: cancel placing, close, deselect",
                                      "F: flip node direction   N: all nodes", "Mouse wheel: zoom   0: reset zoom", "C: crypto market   H: overclock tree"]):
                screen.blit(small.render(line, True, (160, 165, 185)), (m_panel.x + 30, m_panel.y + 246 + i * 19))
            screen.blit(small.render("NodeLab v0.8.3", True, (120, 125, 145)), (m_panel.x + 30, m_panel.bottom - 24))

        if ctx is not None:
            rects = ctx_rects()
            if rects:
                outer = pygame.Rect(rects[0][0].x - 4, rects[0][0].y - 4, 200, 28 * len(rects) + 8)
                pygame.draw.rect(screen, (26, 29, 40), outer, border_radius=8)
                pygame.draw.rect(screen, (110, 120, 150), outer, 1, border_radius=8)
                for (rr, act, ok), (label, _a, _o) in zip(rects, ctx["items"]):
                    if ok and rr.collidepoint(mouse):
                        pygame.draw.rect(screen, (60, 80, 120), rr, border_radius=5)
                    screen.blit(small.render(label, True, (235, 235, 245) if ok else (110, 112, 125)),
                                (rr.x + 10, rr.y + 6))
        if hover and overlay is None and ctx is None:
            info = TYPES[hover]
            txt = info["desc"] if sim.unlocked(hover) else "Locked - research %s" % RESEARCH[UNLOCK[hover]]["name"]
            tsurf = small.render(txt, True, (235, 235, 245))
            tr = pygame.Rect(0, 0, tsurf.get_width() + 16, 24)
            tr.topleft = (SIDE + 6, btn[hover].y + 3)
            pygame.draw.rect(screen, (20, 22, 30), tr, border_radius=6)
            pygame.draw.rect(screen, (110, 120, 150), tr, 1, border_radius=6)
            screen.blit(tsurf, (tr.x + 8, tr.y + 5))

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
