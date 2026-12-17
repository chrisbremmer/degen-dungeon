# Milestone 1 variables

Combat state lives in the project engine plugin, in `combat.c`. The boot counter was a Milestone 0 cartridge test. This build leaves the old save alone.

| State | Lifetime and purpose |
| --- | --- |
| `aim_direction` | Cardinal direction when A is pressed. Scene entry resets it to down. |
| `fire_timer` | Frames to the next held shot. A fresh press fires immediately and resets the 16-frame interval. |
| `shots_alive()` | Counts group 3 in the native pool when firing. At most two live chips. |
| `dash_invulnerable` | True on each of the eight active Adventure dash frames. The engine owns the 40-frame recovery. |
| `hp`, `heat`, `chips` | Player half-hearts (6), Heat pips (0), and starting chips (10). |
| `dd_prev_hp`, `dd_prev_heat`, `dd_prev_chips`, `dd_prev_stress` | Last displayed values, invalidated when the HUD is initialized. |
| `spawn_timer` | Counts down 30 harmless blinking frames before the practice critter chases. |
| `enemy_hp` | Practice critter health, 4 to 0. Zero stops further hits and pursuit. |
| `last_damage` | Most recent accepted enemy hit, reset on room entry. |
| `dd_hit_pause` | Three frozen frames following a hit. |
| `hurt_timer` | 60 frames after an accepted player hit. Nonzero shields further hits and controls flicker. Zero HP freezes practice until Start restarts. |

## Development flags

[dd_debug.h](game/plugins/combat/engine/include/dd_debug.h) contains build settings. Recompile after editing.

| Flag | Default | Effect |
| --- | --- | --- |
| `DD_FIXED_SEED` | 17 | Seed at scene entry. Zero samples the divider. |
| `DD_CRITS_ON` | 0 | Enable the Heat roll on impact with 1. |
| `DD_START_HEAT` | 0 | Initial Heat, 0–5. |
| `DD_SHOW_DAMAGE` | 0 | Set to 1 to replace chips with the most recent damage. |
| `DD_FORCE_REEL` | 0 | Reserved for Milestone 5. Zero means random, then 1–3 for cherries, sevens or bars. There is no boss in this ROM. |

## Practice

`practice_delay` keeps the one defeated critter off-screen for 60 frames before its next spawn blink. Repeats are for the five-minute hardware check. They do not advance waves or rooms.

## Pressure Table

| State | Purpose |
| --- | --- |
| `dd_stress` | Cleared by scene initialization. Set by the Pressure Table startup script only. |
| `stress_phase` | Eight-bit patrol phase for the four moving actors. |
| `manual_chips` | First A press releases the two automatic chips and gives the player both slots. Start or re-entering the room restores automatic fire. |
| `sample_start`, `updates`, `cadence` | Low byte of the starting display tick, simulation update count, and previous window's reading. In this room the lightning bolt marks the update counter. |
