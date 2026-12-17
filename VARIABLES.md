# Milestone 1 variables

Combat state lives in the project engine plugin, in `combat.c`. The boot counter was a Milestone 0 cartridge test. This build leaves the old save alone.

| State | Lifetime and purpose |
| --- | --- |
| `aim_direction` | Cardinal direction when A is pressed. Scene entry resets it to down. |
| `shots_alive()` | Counts group 3 in the native pool when firing. At most two live chips. |
