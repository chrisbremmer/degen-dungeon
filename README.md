# Degen Dungeon

**Version 0.5 · Game Boy Color · GB Studio 4.3.2**

The House has your marker. Clear five casino floors, break the One-Armed Bandit and take your winnings upstairs. The Regular has a bathrobe, a stack of ten chips and a very good feeling about this one.

[Download the 128 KiB ROM](dist/degen-dungeon-v0.5.gbc) · [GB Studio project](game/project.gbsproj) · [Device checklist and tests](docs/verification-v05.md)

![Title, combat, attack choice, side bet, bar cart and Bandit in the native ROM](docs/v05.png)

| Chromatic | Browser | Action |
| --- | --- | --- |
| D-pad | Arrows | Move in eight directions. Tap a cardinal direction to aim. Use up and down in menus. |
| A | Z | Start, confirm or flick a chip. Hold to keep firing in the same direction while moving. |
| B | X | Dash through an attack. Back out of a menu or decline a wager. |
| Start | Enter | Inspect the current build. Start or B resumes play. |

## Your first run

- Watch the Die shake, then sidestep. The Card Sharp raises its arm before throwing. Tables stop shots and dashes.
- Clear both waves. Walk over the reward in the middle before walking up through the north door. Take an attack boon after room one and a dash boon after room three. The other rooms have a bar cart.
- A bolt beside the Heat meter means a bet is live. Pay 10 on the way in and get 30 back for a clean room. A hit costs the wager and empties Heat. Each lit flame adds a 10% chance of double damage.
- Pair Spades for stronger shots, Hearts for a fourth heart or Diamonds for a 40-chip winning bet. A Re-deal costs 10 when you confirm a replacement.
- Shoot the Bandit's lever on the right. It's vulnerable throughout the fight and takes double damage when glowing. Cherries summon critters, sevens send coins down three lanes and bars mark where gold will fall. At half health or less, watch for a second attack before the glow.
- Cashing out adds 50 chips. The title remembers the best winning total. A bust banks nothing. There are no permanent upgrades in 0.5.

## Build and play

Open the project in GB Studio 4.3.2 or select it in the ModRetro Chromatic plugin. Build the cartridge with `rom_build`, output path `build/degen-dungeon-v05.gbc`, and `captureDebugArtifacts: true` for tests. Use `web_build` with `build/v05-web` for the browser version. Both paths are relative to `game/`. The engine changes live in [the combat plugin](game/plugins/combat/engine/). The title seeds the run from the time you press A.

Flashing overwrites the cartridge and can erase its saves. Use the native ROM linked above for the device check. An older preview may still be serving a previous milestone.

## Verification

[Version 0.5 test record and remaining device checks](docs/verification-v05.md) · [Milestone 2 drills](docs/milestone-2.md) · [Milestone 1 hardware feedback](docs/milestone-1.md)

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
