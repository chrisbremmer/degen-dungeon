# Version 0.5 verification

The release is a 128 KiB Game Boy Color ROM. It contains nine Adventure scenes, six layouts, five combat rooms per run, six boons, three pairs, the Bandit arena, a win and bust flow, a best cash-out record and original audio. The stress room and boot counter live in the earlier test builds. The Lobby and all other 1.0 expansion work remain out of scope.

## What passed

| Check | Observation |
| --- | --- |
| Run loop | Seeds 1 and 2 open on different floors. All 256 seed values produced valid orders. Every layout has reachable spawn points, pickup and exit. |
| Chip and Heat economy | A kill credited one chip and one Heat. Contact cancelled a bet and reset Heat. Clean bets paid 30 or 40. The cart rejected a 14-chip Cocktail and healed two half-hearts at 15. |
| Attacks | Sharp Edge pierced two targets at three Heat. Heartbreaker cancelled one throw. Gold Plated paid four before expiry and one afterward. |
| Dashes | Bum Rush took two passes to kill a critter. Cold Read reset a second dash and dealt four on the next chip. The Rake paid only once. |
| Pairs and Re-deal | Spades dealt three. Hearts added a visible fourth heart. Breaking the pair capped health at six. Diamonds paid 40 and returning to a mixed build restored 30. B cancelled a replacement at no cost. |
| Boss | Cherries called two critters. Sevens fired three volleys. Bars gave 40 frames of warning. Lever damage read 2, 4, 2. The host test also covered phase two and a Jackpot with distinct results. |
| Cash-out | Two shortened fights verified cleanup with enemies or coins alive, the 50-chip bonus, scorecard, ending and a 060 record after reopening emulator cartridge RAM. |
| Release | Timing seed enabled, normal and critical hits observed, audio signal on both channels in all five cues, debug readout off, no tile-offset corruption after both endings. |

### Two endurance tests

**Controller only** ran ten times in one emulator session on the distributed ROM. Six wins and four busts reached the title, with 51 as the best cash-out. The driver reads positions, timers and menus and presses buttons. It does not modify RAM, force rolls or restore snapshots. It chooses Hearts, skips bets and taps rapidly. Its win rate does not predict a human player's odds.

**All nine builds** used ten fixed seeds with critical hits disabled. The fixture arranged each normal wave in a clear lane once at spawn. All movement, attacks and choices used controller inputs. It cleared 50 ordinary floors, 360 enemies and ten full 400-HP boss fights. Best cash-out was 296. The boss used its own rolls.

The regression tests caught a stack collision while integrating the boss. The plugin now allocates the player and seven scene actors, matching the largest pool. The release check reserves at least 512 bytes below the top of the stack. Expanding a scene beyond seven actors requires revisiting this budget.

## Reproduce

Build with debug artifacts as described in the [README](../README.md). Use a C99 compiler and the plugin's Python environment with PyBoy 2.7, Pillow and NumPy. Run from the repository root. The symbol-based tests require the matching `.gbc.debug/symbols.noi` from that build. Never mix a different build's symbol file with a ROM.

```sh
rom=game/build/degen-dungeon-v05.gbc
cc -std=c99 -Wall -Werror tools/check_rules.c -o game/build/check_rules
game/build/check_rules
python tools/check_layouts.py
python tools/check_bandit.py
for name in screens run boons redeal boss release marathon
do
  python "tools/check_${name}.py" --rom "$rom" || exit 1
done
python tools/check_controller.py --rom "$rom" --runs 10
python tools/capture_v05.py
python tools/check_screens.py --rom game/build/v05-web/rom/degen-dungeon.gbc
```

`check_screens.py` can also run directly on the distributed ROM without symbols. Targeted tests arrange encounters, balances, reels or health through RAM when indicated. The screenshot sheet uses the release ROM and staged encounters. Historical checks for milestones 0–2 target their own ROMs.

## Remaining checks on the Chromatic

1. Flash the version 0.5 cartridge build only when ready to overwrite the installed game and potentially its save. Confirm three hearts, ten chips and clear music after starting a run.
2. Judge the Die and Sharp tells, record hits out of 20 shots and time room one. Check the controls during a four-enemy wave with both player shots and three enemy cards.
3. Check whether the bet is tempting and compare how each boon changes movement and targeting. Aim for 15–30 seconds per room and 2–4 minutes on the floor route. The release keeps the specified health scale of one.
4. Time the boss against the 60–90 second target and try a no-damage win. Check the lever, shadows, jackpot, music and hit cues on the actual display and speaker.
5. Cash out, wait for the title, power cycle and compare the record. The milestone 0 boot counter survived on the tested cartridge. This release's best score has only been power-cycle tested in emulation.
6. Play ten complete runs on hardware and watch for slowdown, lockups or crashes. Measure the 4–7 minute run target in real play before changing combat balance.

## Build identities


| Artifact | SHA-256 |
| --- | --- |
| [Cartridge](../dist/degen-dungeon-v0.5.gbc) | `72868bc252035cebf6bb878a68f20cf37a7dcfd908d5650a89ba2aa535f7d14e` |
| ROM in the separate web export | `38e10a3e610f89cf022add4e65efc1ca1d9cf52243cc5ec6b7f4ab66838eaff3` |

Both compiles finished without errors. The build tool emitted a Node DEP0190 deprecation warning. The web ROM passed the title, controls, build overlay, bust and retry smoke tests. The full regression and endurance results above are for the native ROM.
