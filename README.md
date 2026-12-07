# NodeLab (Godot port) - stage 5: builds

This is the Godot 4.7 rebuild of NodeLab, now **feature-complete**: game rules, play area, every screen and the 3D Phone Lab
are ported. **Stage 5 adds the builds**: export settings for Linux, Windows and macOS, a Linux AppImage recipe, and a
GitHub Actions workflow (`godot-build.yml`, kept in your repo's `.github/workflows/` folder) that makes the Linux AppImage,
Windows installer + portable exe and the macOS dmg. Next is the bug clean-up pass.

## Open it
1. Install Godot **4.7.2** (standard build, not .NET).
2. Godot Project Manager -> **Import** -> pick this folder's `project.godot` -> Import & Edit.
3. Press **F5**. If you have a save from the Python version it is imported automatically.

## Playing (what works now)
| Do this | What happens |
| --- | --- |
| Click a node in the sidebar, then click the canvas | place it (Esc or right-click cancels) |
| Drag from a node's round port to another node | link them |
| Drag a node | move it. Drag empty space or use WASD to pan |
| Mouse wheel / `0` | zoom / reset zoom |
| `U` / `T` / `F` | upgrade / change mode / flip the selected node |
| Alt or Shift + drag | select several nodes |
| Ctrl+C / Ctrl+X / Ctrl+V / Ctrl+A / Delete | copy, cut, paste, select all, delete |
| Right-click | menu (cut, copy, paste, flip, delete, delete wire, select all) |
| F11 | fullscreen |

**Dev mode** (so you can reach everything without the Research screen): tap **Left Ctrl**, then type `215DEVMODE`.
A red panel appears: "Unlock all research", money, speed x5/x20, "Simulate +1h away", and so on.

## The screens
| Key / button | Screen |
| --- | --- |
| `R` | Research tree (wheel, arrow keys and PageUp/Down scroll) |
| `I` / `N` | Stats: file earnings, and the all-nodes tree (click a price to upgrade, click `#id` to jump to a node) |
| `L` | Phone Lab: design A/B/C (`1` `2` `3`), parts, finish, and the 3D phone (drag, wheel, `E` = exploded view) |
| `C` | Crypto Market: prices, charts, Sell all, and the auto-sell % for Auto Sellers |
| `H` | Overclock Tree (CPU / GPU / Mining upgrades) |
| `B` | Rebirth |
| `O` / `M` | Settings (wire style, snap, grid, background...) / Menu |

## Known bug list (we clean these up after the port)
- When zoomed far out, node text disappears instead of shrinking.

## Builds
`export_presets.cfg` holds the three export presets (Linux, Windows Desktop, macOS) and `packaging/NodeLab.ico` is the
Windows installer icon. To export by hand: Project -> Export in Godot (needs the 4.7.2 export templates), or from a terminal:

    godot --headless --path . --export-release "Linux" build/NodeLab.x86_64
    godot --headless --path . --export-release "Windows Desktop" build/NodeLab.exe
    godot --headless --path . --export-release "macOS" build/NodeLab-mac.zip

On GitHub: Actions tab -> "Build NodeLab (Godot)" -> Run workflow (or push a tag like `godot-v0.9.0` for a pre-release).

## Check the port yourself (optional)
From a terminal in this folder:

    godot --headless --path . --import
    godot --headless --path . --script tests/run_tests.gd          # rules vs the Python version
    xvfb-run -a godot --rendering-driver opengl3 --path . --script tests/play_test.gd      # plays the canvas with fake mouse/keys (Linux)
    xvfb-run -a godot --rendering-driver opengl3 --path . --script tests/overlay_test.gd   # opens and clicks every screen
    xvfb-run -a godot --rendering-driver opengl3 --path . --script tests/lab3d_test.gd     # turns the 3D phone around, explodes it

## What is where
- `scripts/data_tables.gd` - all game data (generated from the Python file).
- `scripts/sim.gd`, `node_model.gd`, `rules.gd` - the game rules (stage 1). No drawing in them.
- `scripts/game.gd` - the running game: selection, copy/paste, keys, game loop, saving, dev tools.
- `scripts/canvas.gd` - the play area. `scripts/sidebar.gd` - the left panel. `scripts/overlays.gd` - all the big screens. `scripts/hud.gd` - toasts, tooltips, dev panel.
- `scripts/phone_model.gd` - the phone as a set of boxes. `scripts/phone_view.gd` - the 3D viewer. `scripts/clip_view.gd` - scrolling windows.
- `scripts/save_io.gd`, `settings.gd` - saves and settings. `scripts/wires.gd`, `ui.gd` - wire shapes and drawing helpers.
- `tests/` - the checks above.

Godot keeps its save in its own user folder (on Linux: `~/.local/share/godot/app_userdata/NodeLab/`).
