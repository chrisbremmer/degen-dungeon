# Degen Dungeon

**Milestone 0 · The Ante Room** · Game Boy Color only · GB Studio 4.3.2

Use the D-pad or arrow keys to walk in eight directions. The Regular faces the latest cardinal input. The room is enclosed, the three hearts are full, and BOOTS counts starts of the cartridge. Combat, dash, enemies and room transitions are outside this milestone.

![First and second cold boots on the native ROM](docs/boot-check.png)

## Build and play

1. Select [game/project.gbsproj](game/project.gbsproj) in the ModRetro Chromatic plugin. Prepare the build and emulator components if missing.
2. Run `rom_build` with output path `build/degen-dungeon.gbc` relative to the game project. Run `web_preview` to play the official web export in the built-in browser.
3. From the repository root, run `python tools/check_boot.py` with PyBoy 2.7.0 and Pillow. Each cold boot runs 180 frames and checks the window position and the displayed digits. The second emulator receives only the first cartridge's battery RAM. The check uses temporary in-memory saves, leaving any existing play session untouched.

## Verification

The native ROM and the separately compiled web cartridge each showed **00001 → 00002** under PyBoy. The native build also passed manual emulator checks for movement in eight directions, the four walls, and HUD visibility. Both 128 KiB builds report Color Only, MBC5 and 32 KiB of RAM. The browser export displayed three hearts and the counter. The compiler emitted a Node DEP0190 deprecation warning and no errors.

| Build from 094f433 | SHA-256 |
| --- | --- |
| Native | `137a4e7e95897da8e95adcb5967f0b66a4d0fa5743f9996e7febe4f9f1418ecb` |
| Web cartridge | `6ef4c0006fedd874a6c519325ae1728cdfd2a2a8b1f97d809cddcf4e500accfc` |

**Cartridge written, hardware check pending.** The ModRetro tool reported a successful write of the web cartridge listed above on December 16, 2026. Follow the [power-cycle check](docs/milestone-0-device.md#check-persistence) and record the two readings on the Chromatic before Milestone 1.

[Game design](DESIGN.md) · [Variable map](VARIABLES.md) · [Pixel art](art/STYLE.md)
