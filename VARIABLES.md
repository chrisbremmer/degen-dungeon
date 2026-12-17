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
