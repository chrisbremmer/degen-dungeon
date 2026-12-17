# Degen Dungeon

**Milestone 2 · Enemies and waves** · Game Boy Color only · GB Studio 4.3.2

Survive two waves in the Ante Room. Watch for a raised card and step out of its path. When the die shakes, move sideways. It commits to the direction it chose at the start of the shake. Use the pause after its roll to shoot back. Clear the room and walk up through the gold arrow.

![Native ROM replay of set A, including the dash to the last Card Sharp](docs/milestone-2.gif)

| Chromatic | Keyboard | Action |
| --- | --- | --- |
| D-pad | Arrows | Walk in eight directions and turn to aim |
| A | Z | Shoot, hold to lock aim while moving, or retry on the scorecard |
| B | X | Dash through enemies and cards |
| Start | Enter | Restart the room |
| Select | Shift | Switch between the Ante Room and the Pressure Table |

### Playtest on the Chromatic

Use `game/build/degen-dungeon-m2.gbc`. Flashing erases the installed game and may erase saves. Start with the D-pad and B released for the default encounter. Play normally. On **CLEAR** or **BUSTED**, record the **HIT** line. For example, `08/20 008S` means eight of the first twenty chips hit an enemy and the fight lasted eight whole seconds. The timer stops when the door opens or the player dies. If fewer than twenty chips launch, the smaller denominator shows the sample size.

Report whether the Die's shake and Sharp's raised arm give enough warning to dodge, along with the HIT line for a cleared room. The target is 15–30 seconds. In the emulator, standing still and holding A cleared set B in eight seconds while losing three half-hearts. The scripted set A clear took nine seconds. Enemy health remains at the design default until the device check.

| Hold through room entry or restart | Encounter |
| --- | --- |
| None | Set B. Two critters and a Sharp, then two critters and a Die |
| Up | Set A. Three critters, then two critters and a Sharp |
| B | Single Die drill |
| Down | Single Sharp drill |
| Right | Two synchronized Sharps and three test cards |

The drills end after one wave. The Pressure Table still supports manual shooting with A and automatic load testing after Start. This milestone covers one room. The five-room run, rewards, boss, audio and final tuning are still ahead.

## Build and verification

Select [game/project.gbsproj](game/project.gbsproj) with the ModRetro Chromatic plugin. Run `rom_build` with output path `build/degen-dungeon-m2.gbc` and `web_build` with `build/m2-web`. Paths are relative to the game project. Use PyBoy 2.7.0 and Pillow from the repository root.

```sh
python tools/check_room.py
python tools/check_room.py --rom game/build/m2-web/rom/degen-dungeon.gbc
python tools/capture_m2.py
```

Both builds compiled without errors and passed all five required tests with seed 17 and critical hits off.

| Test | Observed result |
| --- | --- |
| Loaded Die | 24 shake frames, 48 pixels in 16 frames, then 30 frames stunned |
| Card Sharp | 30 frames with arm raised, one card at 1.5 pixels per frame |
| Two Sharps | Both wait at three live cards and fire when slots open |
| Wave transition | 30 frames from killing hit to wave two, then 30 harmless blinking frames |
| Death | BUSTED, zero health and no live sprites. A retries and the next excuse changes |

Additional checks covered both routes to CLEAR, the six-kill payout, manual stress-room shooting and a return to combat. The native and web cartridges each measured projectile movement on all 600 sampled stress ticks. Device checks remain pending.

| Build from 4ea2bdf | SHA-256 |
| --- | --- |
| Native | `7d8f0721825ced2d9521a82cd2cd7f5c82a64cad52addbd93bb14ff19e17a45f` |
| Web cartridge | `b9970ac48129b8d9343af2884d22a6b85ab70cebbe6bbd1222dcc7990ca22736` |

[Milestone 1 hardware feedback and combat tests](docs/milestone-1.md)

## Verification

### Milestone 0 · The Ante Room

The [original device procedure](docs/milestone-0-device.md) and `tools/check_boot.py` apply to the older boot-counter build.

![First and second cold boots on the native ROM](docs/boot-check.png)

The native ROM and the separately compiled web cartridge each showed **00001 → 00002** under PyBoy. The native build also passed manual emulator checks for movement in eight directions, the four walls, and HUD visibility. Both 128 KiB builds report Color Only, MBC5 and 32 KiB of RAM. The browser export displayed three hearts and the counter. The compiler emitted a Node DEP0190 deprecation warning and no errors.

| Build from 094f433 | SHA-256 |
| --- | --- |
| Native | `137a4e7e95897da8e95adcb5967f0b66a4d0fa5743f9996e7febe4f9f1418ecb` |
| Web cartridge | `6ef4c0006fedd874a6c519325ae1728cdfd2a2a8b1f97d809cddcf4e500accfc` |

**Milestone 0 passed on the Chromatic.** On December 16, 2026, Chris confirmed that the web cartridge build above ran immediately after flashing. Movement worked and the HUD showed three hearts with BOOTS 00001. After one reboot, the three hearts were still visible and BOOTS read 00002. The counter persisted on this Codex Cartridge.

[Game design](DESIGN.md) · [Variable map](VARIABLES.md) · [Pixel art](art/STYLE.md)
