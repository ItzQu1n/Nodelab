# Nodelab

Nodelab is a game I am creating. It is vibecoded BUT I will never release something half baked. I will test it until it's worthy of a release, then release a build.

![Nodelab icon](nodelab.png)

## What is it?

Nodelab is a 2D node-network idle game. You wire nodes together on a canvas, and the files (and later phones and coins) flow through your network and turn into money. Spend the money on more nodes and upgrades, spend research points on new tech, and when you've gone as far as you can, rebirth and do it again stronger.

It's inspired by **Upload Labs** and **Build a Phone Empire**.

## What's in it

- **File network**: Downloaders pull in files, Compressors and Encryptors make them worth more, Archivers pack them, and Splitters, Mergers, Filters and Buffers route them. Uploaders turn them into cash.
- **Research**: a big tech tree, powered by Research Lab nodes that eat files for research points.
- **Phone factory**: make chips, screens, batteries, cases, cameras and speakers, design your own phones in the Phone Lab, assemble and test them, and sell them to a market with critics, demand and trends.
- **CPU and GPU**: burn chips to make cycles (speed boosts for your other nodes) or hash power (for mining), with a full Overclock Tree of upgrades.
- **Crypto**: mine Tether, Dogecoin, Litecoin, Solana, Ethereum and Bitcoin, watch the live prices, and sell by hand or with Auto Sellers that sell at the prices you set.
- **Rebirth**: reset your run for permanent bonuses.
- **Quality of life**: zoom with the mouse wheel, flip nodes, copy and paste, an all-nodes upgrade tree in Stats, offline earnings, several background themes, and autosave.

## Download

Grab the latest build from the [Releases](../../releases) page:

| Platform | File |
| --- | --- |
| Linux | `.AppImage` |
| Windows | installer or portable `.exe` |
| macOS (Apple Silicon) | `.dmg` |

On Linux, make the AppImage executable and run it (or use something like Gear Lever).

## Run it from source

You need Python 3 and pygame:

```
pip install pygame
python nodelab.py
```

## Controls

| Key | What it does |
| --- | --- |
| Drag from a port to a port | link nodes |
| Mouse wheel | zoom |
| Drag empty space or WASD | pan |
| Right-click | menu (cut, copy, paste, flip, delete) |
| Alt or Shift + drag | select several nodes |
| U | upgrade the selected node |
| T | change the node's mode |
| F | flip the node's direction |
| R | research |
| H | Overclock Tree |
| C | Crypto Market |
| I / N | stats / all-nodes upgrade tree |
| O | settings |
| M | menu |
| F11 | fullscreen |
| Esc | cancel or close |

Your save is stored in your user data folder (`~/.local/share/nodelab` on Linux, `%APPDATA%\nodelab` on Windows, `~/Library/Application Support/nodelab` on macOS).

## The Godot port

I'm rebuilding Nodelab in Godot 4 so it can do more (3D phone lab, mod support, Android later). It lives in the [`Godot/`](Godot) folder and is still a work in progress. The Python version above is the one to play for now.

## Feedback

Found a bug or have an idea? Open an [issue](../../issues).
