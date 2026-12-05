# GENERATED from the Python version (nodelab.py v0.8.4) by gen_data.py - do not edit by hand.
# All game data tables: node types, research, coins, hardware tree, phone parts and so on.
class_name Data
extends RefCounted

const NW := 120
const NH := 64
const OFFLINE_CAP := 7200.0

const CRITICS := ["PocketTech", "Gadget Gazette", "ByteBeat", "The Screen Report"]

const TYPES := {
	"download": {"name": "Downloader", "cost": 50, "color": [70, 150, 255], "inp": false, "out": true, "desc": "Pulls files in"},
	"compress": {"name": "Compressor", "cost": 120, "color": [90, 200, 140], "inp": true, "out": true, "desc": "Halves file size"},
	"encrypt": {"name": "Encryptor", "cost": 300, "color": [190, 110, 240], "inp": true, "out": true, "desc": "Doubles file value"},
	"upload": {"name": "Uploader", "cost": 80, "color": [255, 170, 60], "inp": true, "out": false, "desc": "Uploads for cash"},
	"split": {"name": "Splitter", "cost": 60, "color": [240, 100, 120], "inp": true, "out": true, "desc": "One in, many out"},
	"merge": {"name": "Merger", "cost": 60, "color": [120, 220, 220], "inp": true, "out": true, "desc": "Many in, one out"},
	"filter": {"name": "Filter", "cost": 150, "color": [240, 220, 90], "inp": true, "out": true, "desc": "Routes by file type"},
	"buffer": {"name": "Buffer", "cost": 200, "color": [160, 160, 210], "inp": true, "out": true, "desc": "Stores bursts of files"},
	"chipfab": {"name": "Chip Fab", "cost": 1500, "color": [240, 210, 80], "inp": false, "out": true, "desc": "Makes chips ($10 each)"},
	"screenmaker": {"name": "Screen Maker", "cost": 1500, "color": [120, 230, 230], "inp": false, "out": true, "desc": "Makes screens ($15 each)"},
	"assembler": {"name": "Assembler", "cost": 2500, "color": [200, 200, 255], "inp": true, "out": true, "desc": "Chip + screen = phone"},
	"tester": {"name": "Tester", "cost": 1200, "color": [140, 255, 170], "inp": true, "out": true, "desc": "Tests phones: +50% value"},
	"shop": {"name": "Phone Shop", "cost": 800, "color": [255, 120, 90], "inp": true, "out": false, "desc": "Sells phones for cash"},
	"batterymaker": {"name": "Battery Maker", "cost": 1200, "color": [140, 230, 100], "inp": false, "out": true, "desc": "Makes batteries ($12)"},
	"casemaker": {"name": "Case Maker", "cost": 1000, "color": [170, 175, 210], "inp": false, "out": true, "desc": "Makes cases ($8)"},
	"cameramaker": {"name": "Camera Maker", "cost": 2000, "color": [200, 140, 255], "inp": false, "out": true, "desc": "Makes cameras ($25)"},
	"speakermaker": {"name": "Speaker Maker", "cost": 1200, "color": [255, 160, 130], "inp": false, "out": true, "desc": "Makes speakers ($10)"},
	"partstore": {"name": "Part Storage", "cost": 200, "color": [240, 190, 110], "inp": true, "out": true, "desc": "Stores up to 30 phone parts"},
	"cpu": {"name": "CPU", "cost": 2500, "color": [80, 220, 200], "inp": true, "out": true, "desc": "Chip in, cycles out (speed boost)"},
	"gpu": {"name": "GPU", "cost": 3200, "color": [160, 120, 255], "inp": true, "out": true, "desc": "Chip in, hash power out"},
	"miner": {"name": "Miner", "cost": 1500, "color": [255, 200, 40], "inp": true, "out": true, "desc": "Hash in, coins out"},
	"seller": {"name": "Crypto Seller", "cost": 600, "color": [110, 230, 120], "inp": true, "out": false, "desc": "Sells coins at market price"},
	"autoseller": {"name": "Auto Seller", "cost": 1800, "color": [70, 255, 170], "inp": true, "out": false, "desc": "Sells coins at your set prices"},
	"lab": {"name": "Research Lab", "cost": 150, "color": [120, 200, 255], "inp": true, "out": false, "desc": "Files in, RP out"},
	"archiver": {"name": "Archiver", "cost": 400, "color": [255, 215, 120], "inp": true, "out": true, "desc": "Packs 4 files (+25%)"},
	"shredder": {"name": "Shredder", "cost": 60, "color": [150, 150, 165], "inp": true, "out": false, "desc": "Deletes anything"},
	"phonelab": {"name": "Phone R&D", "cost": 1500, "color": [170, 230, 255], "inp": true, "out": false, "desc": "Phones in, RP out"},
	"marketing": {"name": "Marketing", "cost": 3000, "color": [255, 120, 200], "inp": false, "out": false, "desc": "Costs $/s, lifts demand"},
}

const ORDER := ["download", "compress", "encrypt", "split", "merge", "filter", "buffer", "archiver", "shredder", "lab", "upload"]

const ORDER_PARTS := ["chipfab", "screenmaker", "batterymaker", "casemaker", "cameramaker", "speakermaker", "partstore"]

const ORDER_PHONE := ["assembler", "tester", "shop", "phonelab", "marketing"]

const ORDER_HW := ["cpu", "gpu"]

const ORDER_CRYPTO := ["miner", "seller", "autoseller"]

const TAB_LISTS := {
	"data": ["download", "compress", "encrypt", "split", "merge", "filter", "buffer", "archiver", "shredder", "lab", "upload"],
	"parts": ["chipfab", "screenmaker", "batterymaker", "casemaker", "cameramaker", "speakermaker", "partstore"],
	"phone": ["assembler", "tester", "shop", "phonelab", "marketing"],
	"hw": ["cpu", "gpu"],
	"crypto": ["miner", "seller", "autoseller"],
}

const CRYPTO_NODES := ["cpu", "gpu", "miner", "seller", "autoseller"]

const SELLERS := ["seller", "autoseller"]

const RELAYS := ["split", "merge", "filter", "buffer", "shredder"]

const BOOSTABLE := ["compress", "encrypt", "archiver", "upload", "lab", "tester", "shop", "phonelab", "assembler", "gpu", "miner"]

const COINS := {
	"usdt": {"name": "Tether", "sym": "USDT", "color": [80, 200, 150], "hashes": 1, "price": 4.5, "vol": 0.0, "need": null},
	"doge": {"name": "Dogecoin", "sym": "DOGE", "color": [235, 200, 90], "hashes": 2, "price": 10.0, "vol": 0.35, "need": "altcoins"},
	"ltc": {"name": "Litecoin", "sym": "LTC", "color": [170, 190, 230], "hashes": 3, "price": 16.5, "vol": 0.28, "need": "altcoins"},
	"sol": {"name": "Solana", "sym": "SOL", "color": [170, 110, 255], "hashes": 4, "price": 24.0, "vol": 0.4, "need": "bigcoins"},
	"eth": {"name": "Ethereum", "sym": "ETH", "color": [120, 140, 255], "hashes": 6, "price": 39.0, "vol": 0.45, "need": "bigcoins"},
	"btc": {"name": "Bitcoin", "sym": "BTC", "color": [255, 160, 50], "hashes": 10, "price": 70.0, "vol": 0.3, "need": "bigcoins"},
}

const COIN_ORDER := ["usdt", "doge", "ltc", "sol", "eth", "btc"]

const SELL_MODES := ["Instant", "Hold (manual)"]

const AUTO_MODES := ["Auto (your prices)", "Paused"]

const DEFAULT_RULES := {
	"usdt": 0,
	"doge": 130,
	"ltc": 130,
	"sol": 135,
	"eth": 140,
	"btc": 140,
}

const SOURCES := ["download", "chipfab", "screenmaker", "batterymaker", "casemaker", "cameramaker", "speakermaker"]

const FILE_NODES := ["download", "compress", "encrypt", "archiver"]

const PART_NODES := ["chipfab", "screenmaker", "batterymaker", "casemaker", "cameramaker", "speakermaker", "partstore"]

const PHONE_NODES := ["assembler", "tester"]

const PART_DEF := {
	"chipfab": {"kind": "chip", "cost": 10, "time": 6.0, "size": 1},
	"screenmaker": {"kind": "screen", "cost": 15, "time": 6.0, "size": 2},
	"batterymaker": {"kind": "battery", "cost": 12, "time": 6.0, "size": 1},
	"casemaker": {"kind": "case", "cost": 8, "time": 6.0, "size": 2},
	"cameramaker": {"kind": "camera", "cost": 25, "time": 8.0, "size": 1},
	"speakermaker": {"kind": "speaker", "cost": 10, "time": 6.0, "size": 1},
}

const PART_COST := {
	"chip": 10,
	"screen": 15,
	"battery": 12,
	"case": 8,
	"camera": 25,
	"speaker": 10,
}

const PART_KINDS := ["chip", "screen", "battery", "case", "camera", "speaker"]

const OPTIONS := {
	"chip": [["Basic", 0, 0, 0], ["Fast", 50, 5, 8], ["Elite", 130, 10, 25]],
	"screen": [["Standard", 30, 0, 0], ["OLED", 100, 6, 18]],
	"battery": [["None", 0, 0, 0], ["Standard", 45, 3, 0], ["Large", 85, 6, 0]],
	"case": [["None", 0, 0, 0], ["Plastic", 35, 3, 0], ["Metal", 80, 7, 12]],
	"camera": [["None", 0, 0, 0], ["Single", 55, 4, 0], ["Dual", 120, 8, 0]],
	"speaker": [["None", 0, 0, 0], ["Mono", 20, 2, 0], ["Stereo", 45, 4, 0]],
}

const OPT_PARTS := {
	"battery": [0, 1, 2],
	"case": [0, 1, 1],
	"camera": [0, 1, 2],
	"speaker": [0, 1, 2],
}

const OPT_ORDER := ["chip", "screen", "battery", "case", "camera", "speaker"]

const OPT_RESEARCH := {
	"chip:1": "chips1",
	"chip:2": "chips2",
	"screen:1": "displays",
	"battery:1": "parts1",
	"battery:2": "premium",
	"case:1": "parts1",
	"case:2": "premium",
	"camera:1": "parts2",
	"camera:2": "premium",
	"speaker:1": "parts2",
	"speaker:2": "premium",
}

const FINISHES := [
	["Graphite", [70, 74, 86]],
	["Silver", [170, 175, 185]],
	["Ocean", [70, 140, 225]],
	["Gold", [225, 185, 75]],
	["Ruby", [205, 70, 85]],
	["Mint", [90, 200, 150]],
]

const DESIGN_NAMES := ["A", "B", "C"]

const DEFAULT_DESIGNS := [
	{"chip": 0, "screen": 0, "battery": 0, "case": 0, "camera": 0, "speaker": 0, "finish": 0},
	{"chip": 0, "screen": 0, "battery": 1, "case": 1, "camera": 0, "speaker": 0, "finish": 2},
	{"chip": 0, "screen": 0, "battery": 1, "case": 1, "camera": 1, "speaker": 1, "finish": 3},
]

const REBIRTH_UPGRADES := {
	"income": {"name": "Income Boost", "desc": "+10% money per level", "max": 10},
	"research": {"name": "Research Boost", "desc": "+10% RP per level", "max": 10},
	"start": {"name": "Head Start", "desc": "+$500 starting cash per level", "max": 10},
	"cap": {"name": "Higher Limits", "desc": "+1 node level cap per level", "max": 5},
}

const REBIRTH_ORDER := ["income", "research", "start", "cap"]

const DEV_ROWS := [
	["Money +$1k", "m1k"],
	["Money +$100k", "m100k"],
	["Money +$10M", "m10m"],
	["Money -$1k", "mm1k"],
	["Money = $0", "m0"],
	["RP +100", "rp100"],
	["RP -100", "rpm100"],
	["Unlock all research", "unlock"],
	["Max selected node", "maxnode"],
	["Speed", "speed"],
	["Reset market", "market"],
	["Simulate +1h away", "sim1h"],
	["Clear stuck items", "clear"],
	["Rebirth now", "rebirth"],
	["+10 rebirth pts", "rb10"],
]

const UNLOCK := {
	"compress": "compress",
	"encrypt": "encrypt",
	"split": "routing",
	"merge": "routing",
	"filter": "filtering",
	"buffer": "caching",
	"chipfab": "phones",
	"screenmaker": "phones",
	"assembler": "phones",
	"tester": "phones",
	"shop": "phones",
	"batterymaker": "parts1",
	"casemaker": "parts1",
	"cameramaker": "parts2",
	"speakermaker": "parts2",
	"shredder": "routing",
	"archiver": "archiving",
	"phonelab": "phones",
	"marketing": "marketing",
	"partstore": "phones",
	"cpu": "cpu",
	"gpu": "gpu",
	"miner": "crypto",
	"seller": "crypto",
	"autoseller": "autosell",
}

const MODES := {
	"split": ["Round-robin", "Overflow"],
	"miner": ["Tether", "Dogecoin", "Litecoin", "Solana", "Ethereum", "Bitcoin"],
	"seller": ["Instant", "Hold (manual)"],
	"autoseller": ["Auto (your prices)", "Paused"],
	"assembler": ["Design A", "Design B", "Design C"],
	"filter": ["Big files", "Small files", "High value", "Docs & images", "Audio & video", "Programs"],
}

const MODE_TAG := {
	"split": ["RR", "OVF"],
	"miner": ["USDT", "DOGE", "LTC", "SOL", "ETH", "BTC"],
	"seller": ["NOW", "HOLD"],
	"autoseller": ["AUTO", "PAUSE"],
	"filter": ["BIG", "SMALL", "VALUE", "DOC", "MEDIA", "PROG"],
}

const KINDS := {
	"text": {"name": "Document", "size": 1, "value": 3, "color": [225, 225, 240]},
	"image": {"name": "Image", "size": 2, "value": 7, "color": [120, 200, 255]},
	"audio": {"name": "Audio", "size": 3, "value": 12, "color": [130, 230, 140]},
	"program": {"name": "Program", "size": 4, "value": 20, "color": [240, 160, 90]},
	"video": {"name": "Video", "size": 5, "value": 30, "color": [240, 100, 200]},
}

const ITEM_COLORS := {
	"chip": [240, 210, 80],
	"screen": [120, 230, 230],
	"phone": [255, 255, 255],
	"battery": [140, 230, 100],
	"case": [170, 175, 210],
	"camera": [200, 140, 255],
	"speaker": [255, 160, 130],
	"archive": [255, 215, 120],
	"cycle": [80, 220, 200],
	"hash": [160, 120, 255],
	"coin": [255, 200, 40],
	"text": [225, 225, 240],
	"image": [120, 200, 255],
	"audio": [130, 230, 140],
	"program": [240, 160, 90],
	"video": [240, 100, 200],
}

const WEIGHTS := {
	"text": 45,
	"image": 30,
	"audio": 15,
	"program": 7,
	"video": 3,
}

const WEIGHTS_BETTER := {
	"text": 25,
	"image": 30,
	"audio": 25,
	"program": 12,
	"video": 8,
}

const RESEARCH := {
	"compress": {"name": "Compression", "cost": 10, "req": [], "pos": [0, 0], "desc": "Unlocks Compressor"},
	"encrypt": {"name": "Encryption", "cost": 40, "req": ["compress"], "pos": [1, 0], "desc": "Unlocks Encryptor"},
	"wires": {"name": "Fast Wires", "cost": 15, "req": [], "pos": [0, 2], "desc": "Files travel 50% faster"},
	"buffers": {"name": "Bigger Buffers", "cost": 25, "req": ["wires"], "pos": [1, 2], "desc": "Node queues hold 8"},
	"discount": {"name": "Bulk Discount", "cost": 30, "req": [], "pos": [0, 3], "desc": "Nodes cost 15% less"},
	"routing": {"name": "Routing", "cost": 20, "req": [], "pos": [0, 4], "desc": "Splitter, Merger, Shredder"},
	"filtering": {"name": "Filtering", "cost": 35, "req": ["routing"], "pos": [1, 4], "desc": "Unlocks Filter"},
	"caching": {"name": "Caching", "cost": 35, "req": ["buffers"], "pos": [1, 3], "desc": "Unlocks Buffer"},
	"caps1": {"name": "Upgrade Limit I", "cost": 25, "req": [], "pos": [0, 5], "desc": "Node level cap +5"},
	"caps2": {"name": "Upgrade Limit II", "cost": 70, "req": ["caps1"], "pos": [1, 5], "desc": "Node level cap +5"},
	"caps3": {"name": "Upgrade Limit III", "cost": 160, "req": ["caps2"], "pos": [2, 5], "desc": "Node level cap +5"},
	"archiving": {"name": "Archiving", "cost": 45, "req": ["compress"], "pos": [0, 1], "desc": "Unlocks Archiver"},
	"marketing": {"name": "Marketing", "cost": 100, "req": ["phones"], "pos": [1, 1], "desc": "Unlocks Marketing"},
	"chips1": {"name": "Fast Chips", "cost": 90, "req": ["phones"], "pos": [0, 6], "desc": "Fast chip designs"},
	"chips2": {"name": "Elite Chips", "cost": 180, "req": ["chips1"], "pos": [1, 6], "desc": "Elite chip designs"},
	"displays": {"name": "OLED Screens", "cost": 110, "req": ["phones"], "pos": [0, 7], "desc": "OLED screen design"},
	"premium": {"name": "Premium Parts", "cost": 160, "req": ["parts2"], "pos": [2, 3], "desc": "Large, metal, dual, stereo"},
	"parts1": {"name": "Battery & Case", "cost": 80, "req": ["phones"], "pos": [2, 1.4], "desc": "Unlocks battery, case"},
	"parts2": {"name": "Camera & Speaker", "cost": 140, "req": ["parts1"], "pos": [2, 2.2], "desc": "Unlocks camera, speaker"},
	"sources": {"name": "Better Sources", "cost": 45, "req": ["filtering"], "pos": [2, 4], "desc": "More audio, programs, video"},
	"cpu": {"name": "Processors", "cost": 120, "req": ["chips1"], "pos": [1, 7], "desc": "Unlocks CPU (speed boost)"},
	"gpu": {"name": "Graphics Cards", "cost": 160, "req": ["cpu"], "pos": [2, 7], "desc": "Unlocks GPU (hash power)"},
	"crypto": {"name": "Crypto Mining", "cost": 200, "req": ["gpu"], "pos": [2, 8], "desc": "Miner, Seller, Tether"},
	"altcoins": {"name": "Altcoins", "cost": 150, "req": ["crypto"], "pos": [1, 8], "desc": "Dogecoin, Litecoin"},
	"bigcoins": {"name": "Big Coins", "cost": 260, "req": ["altcoins"], "pos": [0, 8], "desc": "Solana, Ethereum, Bitcoin"},
	"autosell": {"name": "Auto Selling", "cost": 110, "req": ["crypto"], "pos": [2, 9], "desc": "Unlocks Auto Seller"},
	"phones": {"name": "Phone Factory", "cost": 150, "req": ["encrypt", "buffers"], "pos": [2, 0.5], "desc": "Phone nodes, Part Storage, Lab"},
}

const BACKGROUNDS := [
	["Default", [22, 24, 32], [30, 33, 44]],
	["Midnight", [10, 14, 34], [22, 28, 58]],
	["Forest", [16, 30, 24], [26, 46, 38]],
	["Wine", [34, 18, 28], [50, 30, 42]],
	["Slate", [40, 44, 50], [54, 59, 66]],
	["Black", [5, 5, 8], [18, 18, 24]],
]

const SETTING_ROWS := [
	["wire", "Wire style", ["Curved", "Straight", "Angled"]],
	["snap", "Snap nodes to grid", ["Off", "On"]],
	["grid", "Show grid", ["Off", "On"]],
	["dots", "Show moving files", ["Off", "On"]],
	["autosave", "Autosave every", ["5 s", "15 s", "60 s"]],
	["offline", "Offline earnings", ["Off", "On"]],
	["bg", "Background", ["Default", "Midnight", "Forest", "Wine", "Slate", "Black"]],
]

const DEFAULT_SETTINGS := {
	"wire": 0,
	"snap": false,
	"grid": true,
	"dots": true,
	"autosave": 1,
	"offline": true,
	"bg": 0,
}

const AUTOSAVE_CHOICES := [5, 15, 60]

const HW := {
	"cpu_clock": {"name": "Clock Speed", "desc": "CPU works faster", "max": 10, "base": 1500, "grow": 1.6, "req": [], "pos": [0, 0]},
	"cpu_cores": {"name": "Extra Cores", "desc": "More cycles from each chip", "max": 8, "base": 2500, "grow": 1.65, "req": [["cpu_clock", 2]], "pos": [0, 1]},
	"cpu_boost": {"name": "Overclock Power", "desc": "Boosted nodes run faster", "max": 8, "base": 4000, "grow": 1.7, "req": [["cpu_cores", 2]], "pos": [0, 2]},
	"cpu_time": {"name": "Boost Duration", "desc": "Each cycle boosts longer", "max": 10, "base": 3000, "grow": 1.6, "req": [["cpu_boost", 1]], "pos": [0, 3]},
	"cpu_cap": {"name": "Boost Stacking", "desc": "Store more boost time", "max": 8, "base": 5000, "grow": 1.65, "req": [["cpu_time", 2]], "pos": [0, 4]},
	"gpu_clock": {"name": "Memory Clock", "desc": "GPU works faster", "max": 10, "base": 1800, "grow": 1.6, "req": [], "pos": [1, 0]},
	"gpu_cores": {"name": "Shader Cores", "desc": "More hash from each chip", "max": 10, "base": 3000, "grow": 1.6, "req": [["gpu_clock", 2]], "pos": [1, 1]},
	"gpu_eff": {"name": "Hash Efficiency", "desc": "Coins need fewer hashes", "max": 10, "base": 4500, "grow": 1.65, "req": [["gpu_cores", 2]], "pos": [1, 2]},
	"hw_eff": {
		"name": "Efficient Silicon",
		"desc": "More output from CPU + GPU",
		"max": 10,
		"base": 8000,
		"grow": 1.7,
		"req": [["cpu_cores", 3], ["gpu_cores", 3]],
		"pos": [1, 3],
	},
	"quantum": {
		"name": "Quantum Core",
		"desc": "Big output bonus",
		"max": 1,
		"base": 400000,
		"grow": 1.0,
		"req": [["hw_eff", 5], ["cpu_boost", 5], ["gpu_eff", 5]],
		"pos": [1, 4],
	},
	"miner_rate": {"name": "Hash Rate", "desc": "Miners work faster", "max": 10, "base": 2000, "grow": 1.6, "req": [], "pos": [2, 0]},
	"miner_yield": {"name": "Block Reward", "desc": "Coins sell for more", "max": 10, "base": 3500, "grow": 1.65, "req": [["miner_rate", 2]], "pos": [2, 1]},
}

const HW_COLS := ["CPU", "GPU", "Mining"]

const CPU_CYCLES := 3

const GPU_HASHES := 8

const BOOST_SECS := 8.0

const BOOST_CAP := 60.0

const BASE_VALUE := 90

const BASE_Q := 50

const REBIRTH_BASE := 20000
