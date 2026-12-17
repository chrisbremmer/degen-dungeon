# Degen Dungeon variables

Game logic lives in the combat engine plugin. No editor-global variables are required. GB Studio restores input scripts and dash settings on each scene load.

## Run and scenes

| State | Lifetime and purpose |
| --- | --- |
| `room_number`, `room_order[6]`, `layout` | The title begins at room 0. Shuffle 0–5 at the start of a run. Use five layouts before the boss (6), title (7) and result (8). |
| `tier`, `enemy_set` | Difficulty index 0–2 and set A or B. |
| `dd_next`, `dd_destination`, `entering` | Pending transition, banked target and first frame after scene scripts. |
| `hp`, `max_hp`, `heat`, `chips` | Half-hearts, capacity, Heat and chip stack. Start with 6/6, 0 and 10. |
| `bet_live`, `attack_slot`, `dash_slot` | Side bet and two suits. 0 empty, 1 Spades, 2 Hearts, 3 Diamonds. |
| `kills`, `rooms_cleared`, `won` | Run totals preserved through the summary. |
| `best_cashout`, `record` | Session high score backed by cartridge RAM bank 0 at BFF8 with signature and complement. |
| `menu`, `choice`, `replacing`, `offer_mask` | Current screen and row, slot to replace and available suit bits. |
| `ending_frame`, `open_menu`, `hidden`, `under`, `pickup`, `excuse`, `glyphs`, `colors` | Closing walk frame, overlay cache, sprite visibility, saved map and attributes, reward tiles, bust line index, text row buffers. |

## Combat

| State | Lifetime and purpose |
| --- | --- |
| `aim_direction`, `fire_timer` | Held aim, 16-frame repeat interval. |
| `dash_invulnerable`, `hurt_timer` | Eight active dash frames, 60-frame recovery after damage. |
| `cold_bonus`, `adv_dash_cooldown_timer` | Cold Read clears the Adventure cooldown, then adds two damage on the next successful shot. |
| `wave`, `wave_delay`, `spawn_timer` | Current wave, delay after hit pause, then 30 blinking frames. |
| `foes[1..7]`, `enemies_alive` | Three critters, two dice and two sharps. Each stores hp, attack phase, timer, angle and elapsed wait. |
| `last_damage`, `dd_hit_pause`, `gate_open` | Last accepted hit, three frozen frames, one-time completion flag. |
| `dd_prev_hp`, `dd_prev_heat`, `dd_prev_chips`, `dd_prev_bet`, `dd_prev_max` | Cached HUD values, invalidated on room entry. |
| `foes[].blink, charmed, immune, gilded, raked, pierce, dashed, status` | Individual spawn protection, skipped attack, 180-frame immunity, 90-frame gold, theft, 20-frame piercing lockout, dash contact, current palette. |
| `dd_tint[8]`, `piercing[5]` | Sprite palette override by actor and piercing decision at chip launch. |
| `fixed_seed`, `crit_enabled`, `show_damage` | ROM defaults overridable in emulator RAM before each test. |

[Development flags](game/plugins/combat/engine/include/dd_debug.h) set seed, critical hits, Heat, last damage display and forced reel.

`reward_pending` keeps the exit gated until the centre reward is claimed. `offer_mask` excludes the held suit during a Re-deal. The fee is charged only on confirmation.

## One-Armed Bandit

| State | Purpose |
| --- | --- |
| `boss_hp`, `hp_segments`, `boss_phase` | 400 HP, eight 50-point segments, phase two at 200 or lower. |
| `reel_result`, `forced_reel`, `reel_step` | Result and test override (1 cherries, 2 sevens, 3 bars), half-symbol scroll offset. |
| `boss_state`, `boss_timer`, `boss_jackpot`, `volleys_left` | Spin, tell, volley, mark, landing or glow, frame counter, second attack and coin waves. |
| `glow_timer`, `lever_flash`, `carpet[3][2][4]` | Double damage window, hit pose, original tiles and attributes below bar shadows. |


## Sound

`audio_ready` initializes the CGB sound hardware once. `tune`, `bar_index`, `beat` and `ticks_left` follow the score, while `bass_gate` sets the length of a bass note. `effect`, `effect_step` and `fx_wait` schedule short sound effects on the first pulse and noise channels.
