# NodeLab (Godot port) - stage 1: rules engine

This is the Godot 4.7 rebuild of NodeLab. **Stage 1 has no game canvas yet** - it is the whole game
simulation (nodes, wires, research, phones, crypto, hardware tree, rebirth, saves) ported from the Python
version v0.8.4 and checked against it. The canvas, menus, 3D phone lab and builds come in the next stages.

## Open it
1. Install Godot **4.7.2** (standard build, not .NET).
2. Godot Project Manager -> **Import** -> pick this folder's `project.godot` -> Import & Edit.
3. Press **F5**. You should see a small text screen with a "Quick check" line (money and files uploaded).
   If you see that, the rules engine runs on your machine.

## Check the port yourself (optional)
From a terminal in this folder:

    godot --headless --path . --import
    godot --headless --path . --script tests/run_tests.gd

It prints how many checks passed. It compares the Godot rules against numbers produced by the Python
version (`tests/parity.json`) and loads a real Python save (`tests/python_save.json`).

## What is where
- `scripts/data_tables.gd` - all game data (node types, research, coins, hardware tree...). Generated from the Python file.
- `scripts/sim.gd` - the game rules (class `Sim`). No drawing in it.
- `scripts/node_model.gd` - one node's data. `scripts/rules.gd` - small shared helper functions.
- `scripts/save_io.gd` - saving/loading. Reads the Python version's save too if there is no Godot save yet.
- `scenes/main.tscn` + `scripts/main.gd` - the temporary stage 1 screen.
- `tests/` - the checks above.

## Upload to GitHub
Put this whole folder in your repo as `godot/`. The `.gitignore` keeps Godot's `.godot/` cache folder out.
