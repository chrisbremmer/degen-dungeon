# Degen Dungeon variables

Combat state lives in the project engine plugin, in `combat.c`. The boot counter was a Milestone 0 cartridge test. This build leaves the old save alone.

| State | Lifetime and purpose |
| --- | --- |
| `room_order[6]`, `tier`, `enemy_set` | Shuffled indices 0–5, difficulty index 0–2 and set A or B (0 or 1). |
| `aim_direction` | Cardinal direction when A is pressed. Scene entry resets it to down. |
| `fire_timer` | Frames to the next held shot. A fresh press fires immediately and resets the 16-frame interval. |
| `shots_alive()` | Counts group 3 in the native pool when firing. At most two live chips. |
| `dash_invulnerable` | True on each of the eight active Adventure dash frames. The engine owns the 40-frame recovery. |
| `hp`, `heat`, `chips` | Player half-hearts (6), Heat pips (0), and starting chips (10). |
| `dd_prev_hp`, `dd_prev_heat`, `dd_prev_chips`, `dd_prev_stress` | Last displayed values, invalidated when the HUD is initialized. |
| `spawn_timer` | 31 requests initial setup, 30 to 1 are harmless blink frames, 0 enables combat. |
| `foes[1..7]` | Actor indices 1–3 are critters, 4–5 dice and 6–7 sharps. Each stores `hp` (zero when inactive), `phase`, phase `timer`, locked `angle` and elapsed attack `wait` (initially 0–60). |
| `enemies_alive` | Number of live pool entries, incremented on spawn and decremented once per kill. |
| `drill` | Button held during room setup. Up selects set A instead of B. B isolates the Die, Down isolates a Sharp, Right synchronizes two Sharps with three live test cards. |
| `wave`, `wave_delay`, `kills` | Wave 0 initializes the encounter, then waves 1 and 2 use the same pool. The delay counts the remaining ticks after hit pause. Kills count once per defeated enemy. |
| `card_count()` | Counts group 2 in the live projectile pool before each throw. A fourth card must wait. |
| `HEALTH_SCALE` | Enemy health multiplier, currently 1 pending room timing on hardware. |
| `last_damage` | Most recent accepted enemy hit, reset on room entry. |
| `dd_hit_pause` | Three frozen frames following a hit. |
| `hurt_timer` | 60 frames after an accepted player hit. Nonzero shields further hits and controls flicker. |
| `finished` | Freezes the room while the scorecard is visible. A and Start restart the scene. |
| `gate_open` | Set once on clear after the final damage check. Clears projectiles and lets the player leave through the north door. Reset on scene entry. |
| `dd_excuse` | Next excuse, 0–7. Advances on a bust and resets at power-on. |
| `attempts`, `sampled[5]`, `hits` | First 20 chips actually launched in this room. The projectile slot records eligibility until impact or reuse. |
| `room_start`, `elapsed` | First display tick of the current second and completed 60-tick seconds, capped at 999. From the first spawn to a bust or the door opening. |

## Development flags

[dd_debug.h](game/plugins/combat/engine/include/dd_debug.h) contains build settings. Recompile after editing.

| Flag | Default | Effect |
| --- | --- | --- |
| `DD_FIXED_SEED` | 17 | Seed at scene entry. Zero samples the divider. |
| `DD_CRITS_ON` | 0 | Enable the Heat roll on impact with 1. |
| `DD_START_HEAT` | 0 | Initial Heat, 0–5. |
| `DD_SHOW_DAMAGE` | 0 | Set to 1 to replace chips with the most recent damage. |
| `DD_FORCE_REEL` | 0 | Reserved for Milestone 5. Zero means random, then 1–3 for cherries, sevens or bars. There is no boss in this ROM. |

## Pressure Table

| State | Purpose |
| --- | --- |
| `dd_stress` | Cleared by scene initialization. Set by the Pressure Table startup script only. |
| `stress_phase` | Eight-bit patrol phase for the four moving actors. |
| `manual_chips` | First A press releases the two automatic chips and gives the player both slots. Start or re-entering the room restores automatic fire. |
| `sample_start`, `updates`, `cadence` | Low byte of the starting display tick, simulation update count, and previous window's reading. In this room the lightning bolt marks the update counter. |
