# Degen Dungeon

**Milestone 1 · Combat and stress test** · Game Boy Color only · GB Studio 4.3.2

Face the Chip Critter and hit it twice. Hold fire as you back away, or dash through it and turn to shoot. Each kill earns a chip and one Heat pip. A hit costs half a heart and clears Heat. A fresh critter blinks in across the room after each kill.

![The Regular strafes, dashes through a Chip Critter and enters the Pressure Table](docs/milestone-1.gif)

| Chromatic | Web | Action |
| --- | --- | --- |
| D-pad | Arrows | Walk in eight directions. The most recent direction sets your facing. |
| A | Z | Tap to fire. Hold to lock aim and fire every 16 frames, up to two live chips. Release to aim again. |
| B | X | Dash up to 32 pixels in eight protected frames, then recover for 40 frames. |
| Start | Enter | Restart the room. At zero hearts, press this to retry. |
| Select | Shift | Switch between practice and the Pressure Table. |

## Milestone 1 hardware check

Chris tried the updated stress-room build on the Chromatic, reported that it felt good and approved moving on to Milestone 2. No numeric device reading was reported. The measurements below come from the emulator.

Use the native `game/build/degen-dungeon-m1.gbc` for this test. **Flashing replaces the cartridge game and may erase saves.** The boot counter belongs to Milestone 0. Look for hearts, Heat and a chip count starting at 010 in this build.

1. Play practice for five minutes. Try holding A while walking backwards, then dash through a critter. Report any trouble aiming, dodging or reading hits.
2. Press Select. Move and dash while two Loaded Dice and two Card Sharps patrol and three cards and two chips cross the room. The lightning bolt replaces the chip icon. After the first second, look for roughly 059–060 updates per 60 display refreshes. Report persistent dips or visible slowdown. Press Select to return.

**Press A in the Pressure Table to shoot.** Your first shot replaces the two automatic chips. You control both slots until you press Start or re-enter the room. The three cards keep flying. Press Start for the automatic five-projectile test. Damage stays off so all four enemies remain on screen. The full enemy attacks, waves, exits and run summary belong to Milestone 2. They await both checks. Music and sound effects come in the polish pass.

## Build and test

1. Select [game/project.gbsproj](game/project.gbsproj) in the ModRetro Chromatic plugin. Prepare the build and emulator components if missing.
2. Use `rom_build` with output path `build/degen-dungeon-m1.gbc` and `web_build` with `build/m1-web`. Both paths are relative to the game project. To play the export, serve `game/build/m1-web` from a local HTTP server.
3. From the repository root, use Python with PyBoy 2.7.0 and Pillow. Run the first three checks with `--rom game/build/m1-web/rom/degen-dungeon.gbc` to test the web cartridge too.

```sh
python tools/check_combat.py
python tools/check_hits.py
python tools/check_stress.py
python tools/check_stress.py --soak
python tools/capture_m1.py
```

The last command records a continuous playthrough to `game/build/milestone-1.gif`. The [development flags](VARIABLES.md#development-flags) default to seed 17 and critical hits off. Alternate flag combinations remain unverified. The reel override is reserved for the boss.

## Milestone 1 results

Both builds compiled without errors and passed all six combat tests. Two hits produced two flashes and a kill. Three quick taps produced only two chips. Aim stayed right while walking left. Dash distance and recovery matched the design. Dashing through the critter preserved health. Repeated contact cost only one half-heart within 60 frames.

Both builds passed the 600-frame stress check and returned to practice. Over five emulated minutes on the native ROM, four enemies stayed active, all five projectiles were live on 17,213 of 17,918 frames (96.1%), and projectile positions changed on every display tick. This measures emulator behavior. Hardware performance still needs the check above.

The original cartridge build (8670e5b) reserved both chip slots for automatic fire. The updated native and web builds passed a regression test covering the first A press at full load, firing while backing away, release, a vertical shot across the card lanes and Start restoring both automatic chips. Retest on the Chromatic after flashing the update.

| Build from 3312c46 | SHA-256 |
| --- | --- |
| Native | `545fce95d3e728fdc09e4cca8c831b6ae136d717bf91d1b7a8e56f2a39441237` |
| Web cartridge | `39354b6ebe37fbf7f01e4b82f39e84e213a69513bd982b835c6ba5a9687e3021` |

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
