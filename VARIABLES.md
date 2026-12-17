# Milestone 0 variables

| Global ID | GB Studio name | Symbol | Lifetime and purpose |
| --- | --- | --- | --- |
| 0 | Boot Count | `var_boot_count` | Signed 16-bit count in save slot 0 (Slot 1 in the editor). Read once at startup, default to zero on a missing or incompatible save, increment, save, and display on the HUD. |

The Ante Room is the only scene in this build. The counter belongs to the boot test and must move out of room entry before adding scene transitions. The three full hearts represent the starting six health points. Damage and mutable health come later.
