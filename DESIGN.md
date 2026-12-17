# Degen Dungeon: Game Design Doc

Dec 8, 2026 · @Chris

## Overview and pillars

Degen Dungeon is a top-down action roguelite for Game Boy Color in which every room is a wager. This document specifies **version 0.5**, the game to build first: 5 rooms and a boss in a 4 to 7 minute run. Version 1.0 is a later expansion, outlined near the end.

| Item | Decision |
| --- | --- |
| Platform | Game Boy Color ROM, built in GB Studio 4.3.2, played on a ModRetro Chromatic from the Codex Cartridge |
| Screen and input | 160 x 144 pixels; D-pad, A, B, Start, Select |
| Tone | Light, weird and self-mocking: a degenerate-gambler comedy set under a casino of living cards, dice and chips |
| Combat | Real time. A ranged weapon, the Chip Flick, and a dash |
| Run | 5 combat rooms, then the boss in room 6; 4 to 7 minutes |
| Version 0.5 content | 3 enemy types, 1 boss, 6 boons in 2 slots, 6 room layouts, 9 scenes |
| Goal of a run | Beat the boss and cash out with as many chips as possible |
| Not in version 0.5 | Hub, permanent upgrades, save data, second weapon, charged attacks |
| Effort | 60 to 90 hours, a reviewer's estimate that nothing has yet tested |

### Design pillars

1. **Every room is readable at a glance.** One screen, at most 4 enemies, a clear tell before every ranged or charging attack.
2. **Choices change what the player does.** A boon alters positioning, timing or target priority. None is only a bigger number.
3. **Every room is a wager.** A side bet before each room and a Heat meter that rewards not getting hit keep the casino theme in the moment-to-moment play.
4. **Small and finished beats large and broken.** Version 0.5 ships and is fun before any version 1.0 feature is started.

### Why version 0.5 comes first

Four independent reviews of the full design found the same thing: the complete game is 165 to 265 hours of evenings and most likely stalls at its boon system. Version 0.5 keeps the parts that make the game distinctive and drops everything that depends on unverified hardware behaviour, mainly cartridge saves.

## Core loop

A run is five rooms and a boss. The player starts with 10 chips, grows the stack through kills and bets, and keeps it only by beating the boss.

1. **Title.** Shows the best cash-out so far. A starts a run.
2. **Enter a room.** The entry door locks. Wave 1 spawns with a 30-frame blink during which enemies are harmless.
3. **Clear two waves.** Wave 2 spawns 30 frames after the last enemy of wave 1 dies. When wave 2 is cleared, enemy projectiles vanish, any side bet is paid, the exit unlocks and the reward appears in the centre.
4. **Take the reward** by walking into it. The reward for each room is fixed; see the schedule below.
5. **Walk into the exit.** If the player holds at least 10 chips, a side-bet prompt appears before the next room loads.
6. **Boss.** Room 6 is the One-Armed Bandit.
7. **Cash out or bust.** Beating the boss banks the chip stack as the run's score. Dying banks nothing.

### Reward schedule

| After room | Reward |
| --- | --- |
| 1 | Attack boon: choose 1 of 3, one from each suit |
| 2 | Bar cart |
| 3 | Dash boon: choose 1 of 3, one from each suit |
| 4 | Bar cart |
| 5 | Bar cart, then the door to the boss |

### Bar cart

The player picks exactly one.

| Option | Cost | Effect |
| --- | --- | --- |
| Cocktail | 15 chips | Restore 2 health. Not offered at full health |
| Re-deal | 10 chips | Pick a slot that holds a boon, then choose again from the 3 suits for that slot |
| Cash | Free | Gain 10 chips |

An option the player cannot afford is shown greyed and cannot be selected.

### Chips

| Source | Chips |
| --- | --- |
| Start of run | 10 |
| Each enemy killed in rooms 1 to 5 | 1, credited instantly; there is no pickup |
| Bar cart: Cash | 10 |
| Side bet won | Stake of 10 returned plus 20 |
| Boss defeated | 50 |
| Boons | Gold Plated and The Rake add more; see Boons |

Chips cap at 999. Boss minions drop none.

### Side bet

- Offered at the exits of rooms 1 to 4, for the room that follows. Not offered before the boss.
- The prompt reads "Bet 10: no hits?" with A to bet and B to skip.
- Betting removes 10 chips at once. If the player clears the next room without taking damage, 30 chips are paid at room clear. The first damage taken loses the bet.
- The HUD shows a marker while a bet is live.

### Heat

- Heat is a meter of 0 to 5 pips, shown on the HUD.
- Each kill adds 1 pip. Taking damage resets Heat to 0. Heat carries from room to room.
- Each pip gives a 10% chance for a shot to be a critical hit, which deals double damage. At 0 Heat there are no critical hits.

### Run sequence

| Room | Tier | Enemy health in the room | Enemy damage per hit |
| --- | --- | --- | --- |
| 1 | 1 | About 25 over 2 waves | 1 |
| 2 to 3 | 2 | About 33 over 2 waves | 1 |
| 4 to 5 | 3 | 40 over 2 waves | 2 |
| 6 | Boss | 400 | 2 |

Targets to tune toward: 15 to 30 seconds per room, 60 to 90 seconds for the boss, and a first win within a player's first 5 to 10 runs. A simulation of the earlier design found rooms end several times faster than first estimated when half of all shots land, so these health totals are a starting point. Enemy health is multiplied by one tuning variable, set to 1, which milestone 2 adjusts after measuring real play.

## Player and combat

The player moves in 8 directions, fires chips with A and dashes with B. All numbers assume 60 frames per second and are starting values to tune on the device.

### Controls

| Input | In a room | In a menu or prompt |
| --- | --- | --- |
| D-pad | Move in 8 directions. The sprite faces the last of the 4 cardinal directions pressed | Move the highlight |
| A (press) | Fire one chip in the facing direction | Confirm |
| A (hold) | Keep firing every 16 frames in the direction faced when A was pressed. The aim stays fixed while the player moves, so the player can back away or strafe while shooting | None |
| B | Dash in the facing direction | Back or decline |
| Start | Pause and show the build screen; Start or B closes it | None |
| Select | Unused | Unused |

The stock engine turns the sprite with the D-pad even while A is held. Shots still travel in the latched direction. Locking the sprite as well needs a small engine patch and is optional.

### Player stats

| Stat | Value |
| --- | --- |
| Health | 6, drawn as 3 hearts in half-heart steps. Resets to maximum at run start |
| Move speed | About 60 pixels per second |
| Dash | 32 pixels over 8 frames in the facing direction. Passes through enemies and projectiles. Stops at walls and obstacles |
| Dash invulnerability | The 8 frames of the dash, set by a flag variable |
| Dash cooldown | 40 frames from the end of the dash |
| Invulnerability after a hit | 60 frames, set by a flag variable; the sprite flickers |
| Knockback when hit | The engine's built-in knockback |

### Weapon: Chip Flick

| Property | Value |
| --- | --- |
| Damage | 2 |
| Speed | 3 pixels per frame |
| Lifetime | 40 frames, about 120 pixels |
| Size | 8 x 8 pixels |
| Fire interval | 16 frames |
| Shots alive at once | 2. A third press does nothing until one is gone |
| On hit | The shot is destroyed, unless it is piercing |
| Walls and obstacles | Destroy the shot |

### Combat rules

- All damage goes through one routine, given as pseudocode in the appendices.
- A hit enemy flashes, is pushed 4 pixels away from the shot, and the game pauses for 3 frames.
- Touching an enemy or an enemy projectile deals that enemy's damage once, then the 60-frame invulnerability applies.
- If the player and the last enemy die on the same frame, the player's death wins.
- At 0 health the run ends.

### Projectile budget

The engine allows 5 live projectiles in a scene, shared by everyone. The player uses at most 2 and enemies at most 3. An enemy that wants to fire while 3 enemy projectiles are alive waits.

## Boons and builds

Six boons in two slots give 9 builds, and each boon changes how the player moves or picks targets. Version 0.5 has no boon levels.

### Rules

- **Slots:** Attack and Dash. One boon per slot.
- **Suits:** Spades, Hearts, Diamonds. Each suit has one Attack boon and one Dash boon.
- **Offers:** the room 1 reward offers the three Attack boons; the room 3 reward offers the three Dash boons. An offer for an empty slot cannot be skipped.
- **Re-deal:** the bar cart can re-offer the three boons for a slot the player has filled. Choosing the boon already held changes nothing.

### Boon list

| Slot | Spades | Hearts | Diamonds |
| --- | --- | --- | --- |
| Attack | **Sharp Edge:** while Heat is 3 or more, shots pierce every enemy in their path. A piercing shot damages each enemy once | **Heartbreaker:** a shot that hits charms the enemy. A charmed enemy's next attack is cancelled: its attack timer restarts with no tell and no attack. Charm then ends, and that enemy cannot be charmed again for 180 frames | **Gold Plated:** a shot that hits gilds the enemy for 90 frames; hitting it again restarts the 90 frames. Killing a gilded enemy gives 3 extra chips |
| Dash | **Bum Rush:** dashing through an enemy deals 2 damage to it, once per enemy per dash. This damage never crits; a kill still adds Heat | **Cold Read:** dashing through an enemy projectile or a rolling Loaded Die sets the dash cooldown to 0 and makes the next shot deal +2 damage | **The Rake:** dashing through an enemy steals 2 chips, once per enemy per room |

What each asks of the player: Sharp Edge rewards staying unhit and lining enemies up. Heartbreaker rewards shooting the most dangerous enemy first. Gold Plated rewards finishing one target before switching. Bum Rush and The Rake reward dashing into enemies; Cold Read rewards dashing into attacks.

### Pair bonus

Holding both slots in one suit is a pair.

| Pair | Bonus |
| --- | --- |
| Pair of Spades | Shots deal +1 damage |
| Pair of Hearts | +2 maximum health and heal 2 when the pair forms. If a Re-deal breaks the pair, maximum health drops by 2 and current health is capped to it |
| Pair of Diamonds | A won side bet pays 40 chips, not 30 |

### Statuses

- There are two: Charm and Gilded. An enemy shows only the most recent one.
- A status is drawn by switching the enemy to an animation state painted in that suit's palette: red for Charm, gold for Gilded.
- The boss lever cannot be charmed or gilded. Boss minions can.

### Card text

The offer screen shows three stacked rows, each with a suit icon and the boon's name. The highlighted boon's effect appears below in two lines of at most 18 characters.

| Boon | Line 1 | Line 2 |
| --- | --- | --- |
| Sharp Edge | At 3+ Heat, shots | pierce enemies. |
| Heartbreaker | Hit: enemy skips | its next attack. |
| Gold Plated | Hit: gild 1.5 sec. | Kill it: +3 chips. |
| Bum Rush | Dash through foes | for 2 damage. |
| Cold Read | Dash through shots | to reset dash, +2. |
| The Rake | Dash through foes | to steal 2 chips. |

### Implementation note

Each slot is one variable: 0 for empty, 1 for Spades, 2 for Hearts, 3 for Diamonds. Every boon effect is a branch inside the shared damage routine or the dash routine.

## Rooms and run structure

Rooms are handcrafted single screens used in shuffled order. Enemies are not placed in a layout; they are spawned from a small pool when the room starts.

### Room format

- The screen is 10 x 9 tiles of 16 pixels. The top 10 x 8 is the playfield; the bottom row is the HUD.
- The outer ring of the playfield is wall, leaving an interior of 8 x 6 tiles (128 x 96 pixels).
- One entry door in the bottom wall and one exit door in the top wall.
- Obstacles are tables and pillars. They block walking, dashing, knockback and projectiles. There are no pits.
- The centre 2 x 2 tiles are always empty; the reward appears there.
- Each layout defines 4 spawn points, each at least 48 pixels from the entry door.
- The exact obstacle placement in each layout is the agent's choice within these rules. Layouts must differ in where cover and open lanes are.

### Scene list

| Scene | Count | Notes |
| --- | --- | --- |
| Title | 1 | Logo, best cash-out, "Press A" |
| Combat layouts | 6 | A run uses 5 |
| Boss arena | 1 | The One-Armed Bandit |
| Run summary | 1 | Shown on a win or a bust |

Boon offers, the bar cart, the side-bet prompt and the build screen are overlays drawn on the current scene, not separate scenes.

### Shuffle rules

1. On the title screen, seed the random generator from the frame count at the moment A is pressed.
2. Shuffle the 6 combat room IDs into 6 consecutive variables. The run uses the first 5 in order.
3. On entering a room, read the tier for its position in the run and pick one of that tier's two enemy sets at random.

### Enemy pool

Every combat scene contains the same 7 pre-placed, deactivated enemy actors: 3 Chip Critters, 2 Loaded Dice, 2 Card Sharps. To spawn an enemy, move a pooled actor of that type to a spawn point, activate it, and flicker it for 30 frames, during which it neither moves nor deals damage. Each pooled actor keeps its health and timers in its own global variables.

### Enemy sets by tier

Wave 2 spawns 30 frames after wave 1 is cleared.

| Tier | Rooms | Set A | Set B |
| --- | --- | --- | --- |
| 1 | 1 | 3 Chip Critters, then 2 Chip Critters + 1 Card Sharp (24 health) | 2 Chip Critters + 1 Card Sharp, then 1 Loaded Die + 2 Chip Critters (26) |
| 2 | 2 to 3 | 2 Loaded Dice + 1 Chip Critter, then 2 Card Sharps + 2 Chip Critters (32) | 2 Card Sharps + 1 Loaded Die, then 2 Loaded Dice + 2 Chip Critters (34) |
| 3 | 4 to 5 | 2 Loaded Dice + 2 Card Sharps, then 2 Loaded Dice + 2 Chip Critters (40) | 2 Loaded Dice + 1 Card Sharp + 1 Chip Critter, then 2 Loaded Dice + 2 Card Sharps (40) |

### Scene change rule

A scene change stops every running script and removes button scripts. Each scene's start-up script therefore re-attaches the A, B and Start scripts, redraws the HUD and restores the dash settings.

## Enemies and boss

Three enemy types and one boss. Every attack that can hit at range or at speed is preceded by a tell of at least 24 frames.

### Limits

- At most 4 enemies alive at once, and at most 2 Loaded Dice in a wave.
- At most 3 enemy projectiles alive at once.
- Each enemy's first attack timer starts at a random value from 0 to 60 frames, so enemies do not act in unison.

### Enemy types

| Enemy | Health | Movement | Attack | Tell | How to beat it |
| --- | --- | --- | --- | --- | --- |
| Chip Critter | 4 | Walks straight at the player at about 30 pixels per second | Contact only | None; it is slow | Shoot it before it arrives |
| Loaded Die | 6 | Walks at the player at about 20 pixels per second | Every 90 frames it stops, then rolls 48 pixels in a straight line at 3 pixels per frame. It aims at the start of the tell, along the nearest of 8 directions. A wall or obstacle ends the roll. It is stunned for 30 frames afterwards | Shakes for 24 frames | Step or dash sideways, then shoot it during the stun |
| Card Sharp | 4 | Stands still. If the player comes within 48 pixels it backs away at about 30 pixels per second | Every 120 frames it throws 1 card at 1.5 pixels per frame along the nearest of 8 directions to the player. Walls and obstacles destroy the card | Raises its arm for 30 frames | Use cover, or shoot it first |

Enemy contact and projectile damage is 1 in rooms 1 to 3 and 2 from room 4 onward.

### Boss: The One-Armed Bandit

A giant slot machine drawn into the top of the arena background, 6 tiles wide and 3 tall. Health 400. All of its damage is 2.

- **Hurtbox:** the lever, a 16 x 16 actor one tile below the right side of the machine. It can always be damaged. It takes no knockback and cannot be charmed or gilded.
- **Loop:** the reels spin for 60 frames and stop on one of three symbols with equal odds. The boss performs that symbol's attack. The lever then glows for 90 frames, during which it takes double damage. The loop repeats.
- **Health display:** a bar of 8 segments along the top wall, one segment per 50 health.

| Reel result | Attack | How to avoid it |
| --- | --- | --- |
| Cherries | Spawns 2 Chip Critters from the pool, up to 3 alive. They give Heat but no chips | Shoot them, or pierce through them to the lever |
| Sevens | 3 volleys of 3 coins: straight down and both down-diagonals, at 1.5 pixels per frame. Each volley fires once no coins are alive | Stand in the gaps between the lanes |
| Bars | 3 gold bars fall: one on the player's tile and two on random tiles. Shadows mark the tiles for 40 frames before the bars land | Step off the shadows |

**Phase 2, at 200 health and below:** the reel spin shortens to 40 frames, and each spin has a 25% chance of a Jackpot, which performs two different attacks back to back with a single glow after the second.

**On death:** all minions, bars and projectiles vanish, the player gains 50 chips, and the run summary shows a win.

The reel symbols are the tell. The player sees the result before the attack starts, so learning three symbols is learning the fight.

### Boss arena actors

The lever, 3 pooled Chip Critters and 3 pooled gold bars. Gold bars are actors, not projectiles, so the coins are the only enemy projectiles in the fight.

## World, story and tone

Degen Dungeon is a comedy about a gambler who cannot stop, set under a casino where everything on the floor is alive and wants his chips.

### Premise

The Regular went all in, lost, and the floor opened beneath him. He landed in the Degen Dungeon: the levels under the casino where busted players and worn-out casino equipment end up. The House holds his marker. The only way out is up through the floor to the One-Armed Bandit, which holds the payout that would clear his debt.

Every time he busts he wakes up in the Lobby with a complimentary voucher and a note thanking him for his loyalty. Then he goes again.

### Cast

| Character | Role | Voice |
| --- | --- | --- |
| The Regular | Player character. Bathrobe, slippers, unshakeable belief that the next run is the one | Silent; his optimism shows in item and menu text |
| The Cashier | Sells permanent upgrades | Bored, has seen a thousand Regulars, quietly rooting for this one |
| The Dealer | Unlocks boons | Smooth, talks in odds, never says whose side they are on |
| The Bartender | Dialogue | Warm, gives terrible advice with total confidence |
| The One-Armed Bandit | Boss | Speaks only in jingles and payout sounds |

The Cashier, the Dealer and the Bartender arrive with the Lobby in version 1.0. Version 0.5 shows only the Regular and the boss.

### Story delivery

- **Version 0.5:** the story is told by the title screen, the run summary and the ending only.
- The run summary shows one of 8 rotating excuses for a bust, such as "It was rigged" or "I was due". The agent writes the 8 lines, each at most 2 lines of 18 characters.
- **Ending:** beating the boss pays out the debt. The Regular looks at the winnings, looks at the floor doors, and walks back in. Then the title screen returns.
- **Version 1.0:** each Lobby character gains 8 lines shown in order, one new line per run.

### Tone rules

- The joke is always on the Regular and on gambling logic, never on the player.
- Use poker and slots slang as system names: tilt, rebuy, bad beat, the rake, comps, ante up.
- No real casinos, brands, real-money references or real people. Chips and comps have no real-world value in the fiction.
- All characters, names and art are original.

## Art, audio and UI

The coding agent makes all art and audio. These rules target the specific ways generated pixel art fails: off-grid shading, too many colours, and walk frames that look like different characters.

### Art rules

| Item | Rule |
| --- | --- |
| Method | Sprites are written as pixel grids in code and exported to PNG. No image-generation models |
| Approval gate | Before any sprite is integrated, the agent composes one 160 x 144 mock-up of a combat room with the player, all 3 enemies, shots and HUD. The human approves it |
| Style sheet | One sheet defines outline weight, body proportions and palette for every character; all sprites follow it |
| Size | 16 x 16 frame with a 14 x 14 body |
| Frames | Down, up and right are drawn; left is right mirrored. 2-frame walk, 1 hurt frame, plus each enemy's tell frame. At most 12 unique frames per character |
| Colours | 3 colours plus transparent per sprite. No anti-aliasing or gradients |
| Silhouettes | Each character must be identifiable as a solid black shape: robe and slippers, a chip with legs, a die, a figure with a card fan |
| Floor | A flat, light, two-tone carpet. Dark outlines must stay visible on it; no dark red or dark green floors |
| Sprite palettes | Seven: player, player shots, enemies, enemy shots, boss lever and bars, Charm (red), Gilded (gold) |
| Boss | Drawn into the arena background. Reels and shadows are changed by replacing background tiles |

### HUD

The bottom tile row, always visible, redrawn only when a value changes and after any overlay closes.

| Left | Centre | Right |
| --- | --- | --- |
| Hearts in half steps | 5 Heat pips, then a marker while a side bet is live | Chip count, 3 digits |

### Screens

- **Title:** logo, "Best cash-out" with the number, "Press A".
- **Boon offer:** three stacked rows of suit icon and name; the highlighted boon's two lines of text below. Up and down to move, A to take. Taking a boon for a filled slot asks "Replace?" with A for yes and B for no.
- **Bar cart:** three stacked rows with name and cost; unaffordable rows greyed.
- **Side-bet prompt:** one text box, A to bet, B to skip.
- **Build screen:** weapon, both slots, pair bonus if any, Heat, chips, live bet.
- **Run summary:** "Cashed out" or "Busted", rooms cleared, chips banked, the excuse line on a bust, "A: again".

All text fits lines of 18 characters. Projectiles in flight keep moving while an overlay is open, so overlays open only when no enemies are alive, except the build screen.

### Audio

| Music | Use |
| --- | --- |
| Lounge loop | Title |
| Floor theme | Combat rooms |
| Boss theme | Boss arena |
| Bust jingle | Run summary on a bust |
| Payout jingle | Run summary on a win |

Sound effects: shot, hit, critical hit, player hurt, dash, enemy death, chip gain, card deal, bet won, bet lost, reel spin, door unlock.

## Technical constraints

Every mechanic in version 0.5 was checked against the GB Studio 4.3.2 documentation and engine source. Nothing was run, so each entry is marked confirmed, likely or unverified.

### Engine settings

| Setting | Value | Reason |
| --- | --- | --- |
| Tool | GB Studio 4.3.2 | Latest stable release found |
| Scene type | Adventure | Free 8-direction movement and a configurable dash |
| Colour mode | Color Only | Larger sprite tile budget and double-speed CPU |
| Cartridge type | MBC5 | GB Studio's default |
| Dash | Distance 1024 units (32 pixels), 8 frames, cooldown 40, on B, passes through actors | Matches the player stats |
| Projectile collision spread | Every frame | The default spreads checks over 4 frames and misses fast hits |

### Hard limits

| Limit | Value | Use in version 0.5 |
| --- | --- | --- |
| Actors per scene | 20, about 10 visible at once | Combat: player + 7 pooled enemies + reward = 9, with at most 6 visible. Boss: player + lever + 3 critters + 3 bars = 8 |
| Projectile definitions per scene | 5 | Chip, piercing chip, card = 3. Boss: chip, piercing chip, coin = 3 |
| Live projectiles per scene | 5, shared | Player 2, enemies 3. A launch into a full pool silently does nothing |
| Sprites per scanline | 10 (hardware) | 5 characters in one row reach it; brief flicker in a crowded row is accepted |
| Sprite tiles per scene | 192 in Color Only | About 24 per character x 4 characters, plus about 20 for shots |
| Sprite palettes | 8 | 7 used |
| Text | 18 characters per line | All card and prompt text is written to fit |
| Global variables | 512 | About 80 used |

### How each mechanic is built

| Mechanic | Approach | Status |
| --- | --- | --- |
| Fire on A | A script attached to the A button with the default action overridden | Confirmed |
| Hold to keep firing | Inside the A script, loop while A is held: fire, wait 16 frames | Likely |
| Latched aim | Store the facing direction in a variable when A is pressed; launch shots along the variable | Likely |
| Dash | The built-in Adventure dash with the settings above | Confirmed |
| Dash invulnerability | A flag set and cleared by the dash start and end callbacks; the damage routine checks it. Actor collisions stay on so pass-through boons can detect enemies | Likely |
| Hurt invulnerability | A flag and a 60-frame timer; the engine's own 20 frames are too short | Likely |
| Hit pause | Lock scripts, wait 3 frames, unlock | Likely |
| Enemy knockback | A scripted 4-pixel move in the enemy's hit script | Likely |
| Piercing shot | A second projectile definition with destroy-on-hit off, plus a per-enemy 20-frame hit cooldown so one shot damages an enemy once | Likely |
| Enemy spawning | Pooled actors moved and activated; see Rooms | Likely |
| Status display | An animation state per status, painted with another palette | Unverified; may cost extra sprite tiles. Fallback: flicker the enemy every 8 frames |
| HUD | The window overlay moved to y = 128, text and tiles drawn into it | Likely |
| Menus | Text drawn to the overlay with an input loop while scripts are locked | Likely |
| Room shuffle | Fisher-Yates over 6 consecutive variables in a GBVM script, then a switch that changes scene | Likely |
| Boss reels and shadows | Replace-tile events on the background | Likely |
| Frame rate with 4 enemies | No measured data exists for GB Studio 4 action games | Unverified; milestone 1 stress-tests it |

### Cartridge facts

- The Codex Cartridge is 4 MB and accepts .gb and .gbc ROMs.
- Flashing erases the current game. Iterate in the emulator or by streaming; flash only at milestones.
- In milestone 0, the tested Codex Cartridge retained the boot counter across one reboot (00001 → 00002). Version 0.5 still works without persistent saves. If saving fails, the best cash-out lasts until power-off.

### Project hygiene

- GB Studio 4 stores each scene and actor as its own text file. Keep the project in git and commit after every working build.
- Engine changes go in an engine plugin. Re-ejecting the engine overwrites direct edits.

## Milestones

Seven milestones take version 0.5 from an empty folder to a finished cartridge. Each ends in a playable ROM, and each has tests an automated playtest can run plus checks only a person holding the device can make.

Hour figures are one reviewer's estimates for a first Game Boy project built in the evenings with an agent. Nothing has measured them.

| # | Milestone | Hours | What gets built |
| --- | --- | --- | --- |
| 0 | Pipeline | 6 to 8 | Toolchain. One walled room. The Regular walks. HUD strip with hearts. A boot counter saved to the cartridge and shown on screen. Build, emulator preview, stream to device, flash |
| 1 | Combat feel and stress test | 12 to 18 | Art mock-up approved. Chip Flick with hold-to-fire and latched aim. Dash with invulnerability. One Chip Critter. Hit pause, knockback, hurt invulnerability. Debug flags. A stress room |
| 2 | Enemies and waves | 10 to 14 | Loaded Die and Card Sharp with tells. Pooled spawning. Two waves. Room clear unlocks the exit. Death leads to the run summary |
| 3 | Run loop | 10 to 14 | 6 layouts, shuffle, tiers, chips, Heat and critical hits, side bet, bar cart, title with best cash-out, run summary |
| 4 | Boons | 8 to 12 | 6 boons, 2 statuses, pair bonuses, offer screen, Re-deal, build screen |
| 5 | Boss | 8 to 12 | The One-Armed Bandit: reels, 3 attacks, glow window, phase 2, health bar, win flow and ending |
| 6 | Polish | 6 to 10 | Final art pass, music, sound effects, tuning, final flash |

### Automated tests

Run with the debug flags for a fixed seed and no critical hits unless stated.

| # | Buttons or set-up | Expected result |
| --- | --- | --- |
| 0 | Boot, read the counter, reset, read again | The second value is 1 higher |
| 1 | Face a Chip Critter in line, press A twice | It flashes twice and dies |
| 1 | Press A three times within 10 frames | Only 2 shots exist |
| 1 | Hold A facing right, then hold Left | The player moves left; shots keep travelling right |
| 1 | Press B, then B again within 40 frames | The player moves 32 pixels once; the second press does nothing |
| 1 | Dash through the critter | Hearts unchanged |
| 1 | Stand still until the critter touches the player twice within 60 frames | Health drops by 1, not 2 |
| 2 | Wait beside a Loaded Die | It shakes for 24 frames, rolls 48 pixels, then stays still for 30 frames |
| 2 | Wait in line with a Card Sharp | Arm raised for 30 frames, then 1 card |
| 2 | Room with 2 Card Sharps and 3 cards alive | No fourth enemy projectile appears |
| 2 | Kill the last enemy of wave 1 | Wave 2 appears 30 frames later, blinking |
| 2 | Take damage until health is 0 | The run summary shows "Busted" |
| 3 | Start runs with seed 1 and seed 2 | Room 1 uses different layouts |
| 3 | Kill an enemy, then take a hit | Chips +1 and Heat +1; then Heat is 0 |
| 3 | Bet, then clear the room unhurt | Chips end 20 higher than before the bet, plus 1 per kill |
| 3 | Bet, then take a hit | The bet marker disappears; no payout at room clear |
| 3 | Bar cart with 15 chips and 4 health: choose Cocktail | Chips 0, health 6 |
| 3 | Bar cart with 14 chips | Cocktail is greyed and cannot be chosen |
| 4 | Sharp Edge, Heat set to 3, two critters in a line, one shot | Both take damage |
| 4 | Heartbreaker: shoot a Card Sharp once | Its next throw does not happen; the one after does |
| 4 | Gold Plated: shoot a critter twice | Chips +4 |
| 4 | Bum Rush: dash through a critter, wait, dash again | It dies on the second dash |
| 4 | Cold Read: dash through a card, press B at once, then shoot a Loaded Die | The second dash happens; the damage readout shows 4 |
| 4 | The Rake: dash through a critter twice | Chips +2, then +0 |
| 4 | Sharp Edge and Bum Rush held: shoot a Loaded Die | The damage readout shows 3 |
| 5 | Force each reel result with the debug flag | The matching attack plays after the reels stop |
| 5 | Shoot the lever while it glows, then while it does not | Readout 4, then 2 |
| 5 | Reduce the boss to 0 health | Minions and coins vanish; summary shows "Cashed out" with chips +50 |

### Human checks

| # | Check on the Chromatic | If it fails |
| --- | --- | --- |
| 0 | The ROM runs from the cartridge. Note whether the boot counter survives a power cycle | No change to version 0.5. Record the answer for version 1.0 |
| 1 | Moving, shooting and dashing feel good for five minutes in one room | Tune speed, fire interval and dash before any other work |
| 1 | The stress room holds its frame rate: 2 Loaded Dice, 2 Card Sharps, 3 cards, 2 chips and the HUD | Cap enemies at 3 alive and redo the enemy sets |
| 2 | Every tell can be read and reacted to. Record how many of 20 shots land in normal play and how long a room 1 set takes | Lengthen the tell by 6 frames at a time. If the room takes under 15 seconds, raise the enemy health multiplier until it takes 15 to 30 |
| 3 | The five rooms take 2 to 4 minutes without boons, and the side bet is tempting | Tune room health and the payout |
| 4 | Each boon changes how the room is played, not only how fast it ends | Rewrite that boon before moving on |
| 5 | The boss takes 60 to 90 seconds and can be beaten without damage | Tune boss health and attack timing |
| 6 | 10 full runs with no crash, soft lock or slowdown | Fix, then repeat the 10 runs |

### Rules for every milestone

- One mechanic per prompt. Test, commit, then ask for the next.
- The numbers in this document are the source of truth. If tuning changes one, the document changes in the same commit.
- No milestone starts until the previous one passes its human checks on the device.

## Codex handoff

The agent gets two files in the project root and is pointed at them in every prompt. No source confirms that the plugin reads design files unprompted.

### Setup

1. Create an empty project folder and make it a git repository.
2. Export this document as Markdown and save it in the folder as `DESIGN.md`.
3. Save the text below as `AGENTS.md` in the same folder.
4. In the ChatGPT desktop app, select Codex, install the ModRetro Chromatic plugin, open the folder and select the plugin with `@`.
5. Update the Chromatic's firmware with ModRetro's updater and enter the activation code from the box. The code works on two computers.
6. Send the opening prompt.

### AGENTS.md

```text
# Degen Dungeon: rules for the agent

Read DESIGN.md before any work. It is the source of truth for mechanics
and numbers. Build version 0.5 only. Do not build anything listed under
"Version 1.0 expansion".

Hard constraints
- Game Boy Color only, GB Studio 4.3.2, Adventure scenes, Color Only mode.
- Screen 160x144. Playfield 10x8 tiles of 16px. HUD on the bottom row.
- At most 4 enemies alive. At most 5 live projectiles: player 2, enemies 3.
- At most 5 projectile definitions per scene.
- Projectile collision spread is set to every frame.
- All damage goes through the one routine in the appendix.
- Every scene start-up script re-attaches button scripts, redraws the
  HUD and restores dash settings.
- Engine changes go in an engine plugin, never in an ejected engine.
- Sprites are pixel grids written in code and exported to PNG. Do not use
  image generation. Follow the art rules in DESIGN.md.
- All names, characters and art are original. No real brands and no
  characters from existing games.

Debug flags (development builds)
- Fixed random seed.
- Critical hits off.
- Set Heat to a value.
- Force the boss reel result.
- Show the last damage dealt in place of the chip count.

Working rules
- Build only the milestone named in the prompt.
- One mechanic per change. Rebuild and run the playtest after each.
- Keep VARIABLES.md up to date with every variable added.
- If a number in DESIGN.md cannot be met, stop and say so.
- If a GB Studio limit blocks the design, propose two options and wait.
- Commit after every passing build with the milestone number.
- Do not flash the cartridge unless the prompt asks for it.

Done means
- The ROM builds with no errors.
- Every automated test listed for the milestone in DESIGN.md passes.
- A short note lists what was built, what was not, and what is
  unverified, and lists the human checks still to do.
```

### Opening prompt

```text
Read AGENTS.md and DESIGN.md in this folder. Set up the ModRetro Chromatic
toolchain and report any missing build tools. Then build milestone 0 only:
one walled room where The Regular walks in 8 directions, a HUD strip with
hearts, and a boot counter that is saved and shown on screen. Build the
ROM, run the milestone 0 test, open the preview, and tell me how to flash
it and check the counter on the device.
```

### Prompt template for later milestones

```text
Build milestone <N> from DESIGN.md: <milestone name>.
Start with <the single first mechanic>. Stop after it works and show me.
Run the automated tests listed for milestone <N> and report each result.
```

### Usage and plan

Codex runs on the ChatGPT Free plan with limited usage and on Plus at $20 a month with five-hour and weekly limits. Start on Free for milestone 0 and move to Plus if the limits stall the work.

## Appendix A: damage and event routines

These routines define the exact order of operations. Every boon is a branch here; no boon has its own copy of combat logic.

```text
shot_hits(enemy, shot):
  if enemy is blinking in: return
  if shot is piercing and enemy.pierce_cooldown > 0: return
  d = 2
  if attack_slot == SPADES and dash_slot == SPADES: d = d + 1
  if cold_read_bonus == 1: d = d + 2; cold_read_bonus = 0
  if crits_on and rnd(100) < heat * 10: d = d * 2
  if enemy is the lever and the lever is glowing: d = d * 2
  damage(enemy, d)
  if enemy is not the lever and enemy.hp > 0:
    if attack_slot == HEARTS and enemy.charm_immune == 0: enemy.charmed = 1
    if attack_slot == DIAMONDS: enemy.gilded = 90
  if shot is piercing: enemy.pierce_cooldown = 20
  else: destroy shot

shot_is_piercing():            # decided when the shot is fired
  return attack_slot == SPADES and heat >= 3

dash_passes_enemy(enemy):      # at most once per enemy per dash
  if dash_slot == SPADES: damage(enemy, 2)
  if dash_slot == DIAMONDS and enemy.raked == 0:
    chips = chips + 2; enemy.raked = 1

dash_passes_attack():          # an enemy projectile or a rolling die
  if dash_slot == HEARTS: dash_cooldown = 0; cold_read_bonus = 1

damage(enemy, d):
  enemy.hp = enemy.hp - d; last_damage = d
  flash enemy; push it 4 px (not the lever); pause 3 frames
  if enemy.hp <= 0: kill(enemy)

kill(enemy):
  if room <= 5:
    chips = chips + 1
    if enemy.gilded > 0: chips = chips + 3
  heat = min(heat + 1, 5)
  chips = min(chips, 999)
  clear the enemy's statuses and timers; deactivate it
  if no enemies remain: next wave after 30 frames, or room_cleared()

enemy_attack_starts(enemy):    # called when its attack timer fires
  if enemy.charmed == 1:
    enemy.charmed = 0; enemy.charm_immune = 180
    restart the attack timer; return     # no tell, no attack
  play the tell, then attack

player_hit(amount):
  if dash_invulnerable or hurt_invulnerable: return
  hp = hp - amount; heat = 0; bet_live = 0
  hurt_invulnerable for 60 frames; flicker; knockback
  if hp <= 0: go to run summary (bust)

room_cleared():
  remove all enemy projectiles
  if bet_live == 1:
    chips = chips + 30 (40 with a pair of Diamonds); bet_live = 0
  unlock the exit; show the reward
```

Timers named above (gilded, charm\_immune, pierce\_cooldown) count down by 1 each frame to 0.

## Appendix B: screen flow

| From | Input or event | To | What changes |
| --- | --- | --- | --- |
| Power on | None | Title | Load best cash-out if a save exists; otherwise 0 |
| Title | A | Room 1 | Seed the random generator; shuffle rooms; reset every run variable; chips = 10; health = 6 |
| Room | Wave 1 cleared | Same room | Wave 2 spawns after 30 frames |
| Room | Wave 2 cleared | Same room | room\_cleared() runs |
| Room | Walk into the reward | Offer or bar cart overlay | None until a choice is made |
| Overlay | A on a choice | Same room | Boon slot, health or chips change; HUD redrawn |
| Room | Walk into the exit, chips at least 10, rooms 1 to 4 | Side-bet prompt | A: chips minus 10 and the bet goes live. B: nothing |
| Room or prompt | Exit taken | Next room, or the boss after room 5 | Room number plus 1 |
| Any room | Start | Build screen | Start or B closes it |
| Any room | Health reaches 0 | Run summary, bust | Nothing is banked |
| Boss | Boss health reaches 0 | Run summary, win | Chips plus 50; best cash-out updated and saved if larger |
| Run summary | A | Title, after the ending text on a win | None |

## Appendix C: variable map

| Group | Variables |
| --- | --- |
| Persistent | best\_cashout |
| Run | room\_number, room\_order (6), hp, max\_hp, chips, heat, bet\_live, attack\_slot, dash\_slot, cold\_read\_bonus, aim\_direction |
| Player state | dash\_invulnerable, hurt\_invulnerable, hurt\_timer, fire\_timer, shots\_alive |
| Room | wave, enemies\_alive, enemy\_projectiles\_alive, enemy\_set |
| Per pooled enemy (7 sets) | hp, attack\_timer, charmed, charm\_immune, gilded, raked, pierce\_cooldown |
| Boss | boss\_hp, reel\_result, glow\_timer, phase |
| Debug | seed\_fixed, crits\_on, forced\_reel, last\_damage, show\_damage |

Every variable in the Run, Player state, Room and Boss groups is reset when a run starts. The Persistent group is never reset by run code.

## Version 1.0 expansion

Version 1.0 is built only after version 0.5 is finished and fun on the device. Each step below is its own project and adds one system; the reviews' required fixes are listed with it.

| Order | Addition | Required by the reviews |
| --- | --- | --- |
| 1 | Longer run: 9 rooms and the boss, an elite room, a rest room, two exit doors with reward icons | Enemy health per room must be rebalanced; first estimates gave rooms of 10 to 25 seconds |
| 2 | Fourth enemy: the Penny Slot turret, firing 3 coins | Its volley fills the enemy projectile allowance, so at most one may be alive |
| 3 | Charge and Passive slots, boon levels 1 to 3, a third status (Tilt) | Every new boon must change behaviour. A charged attack must beat tapping in at least one situation |
| 4 | Poker hands across 4 slots: two pair grants a cross-suit combo; a flush grants the suit bonus | Replaces separate combo unlocks. All boons are in the pool from the first run |
| 5 | Second weapon: the Pool Cue, chosen freely at run start | Only one weapon's projectile definitions fit in a scene; a 6-frame melee hitbox needs per-frame collision checks |
| 6 | Slot machine in the rest room | 3 spins per visit; without a cap, high Luck makes every spin profitable |
| 7 | Lobby, comps, permanent upgrades, Lobby characters and dialogue | Needs working cartridge saves, or a password. Save after every purchase. Upgrades should unlock variety before raw numbers |

The earlier full-length draft of these systems remains in this document's version history.

## Open questions

These cannot be answered on paper. Each names the milestone that settles it.

- [ ] Can the Codex plugin build real-time combat that feels good? No hands-on reports of the plugin exist. Settled by milestone 1.
- [ ] Does the game hold its frame rate with 4 enemies, 5 projectiles and the HUD? No measured data exists. Settled by the milestone 1 stress room.
- [ ] Is the core loop fun: shooting, dashing, the side bet and Heat? Settled by milestones 1 and 3.
- [ ] Do palette-swapped animation states work for statuses without exceeding the sprite tile budget? Settled in milestone 4; the fallback is a flicker.
- [ ] Does hold-to-fire with latched aim feel right when the sprite turns but the shots do not? Settled in milestone 1; the fallback is a small engine patch.
- [ ] Is the generated art readable at 16 x 16? Settled by the mock-up gate in milestone 1.
- [x] Does the Codex Cartridge keep save data after a power cycle? Yes on the tested cartridge. The [milestone 0 hardware check](README.md#verification) confirmed the boot counter advanced from 1 to 2.
- [ ] Boss health of 400 and the room health totals are estimates that depend on how many shots really land. Measured in milestone 2, tuned in milestones 3 and 5.

## Sources

- [GB Studio scene limits](https://www.gbstudio.dev/docs/project-editor/scenes/limits)
- [GB Studio scene types](https://www.gbstudio.dev/docs/project-editor/scenes/types)
- [GB Studio save data events](https://www.gbstudio.dev/docs/scripting/script-glossary/save-data)
- [GB Studio settings: cartridge type](https://www.gbstudio.dev/docs/settings)
- [GB Studio plugins](https://www.gbstudio.dev/docs/extending-gbstudio/plugins)
- [GB Studio releases](https://github.com/chrismaltby/gb-studio/releases)
- [GB Studio Central: limits reference](https://gbstudiocentral.com/?p=3654)
- [Shuffling in GB Studio 4](https://mxashlynn.itch.io/memory-gbs4/devlog/855246/shuffling-20-cards-in-gb-studio-4)
- [OpenAI: Build a game with ModRetro Chromatic](https://developers.openai.com/blog/build-a-game-with-modretro-chromatic)
- [OpenAI Supply Co.: ModRetro Codex Cartridge](https://openai.com/supply/product/modretro-codex-cartridge/)
- [ModRetro Chromatic plugin listing](https://chatgpt.com/plugins/plugins_6abb3f473abc8191b8e4cebb3954e2b9)
- [Community cartridge flashing tool](https://github.com/kseth/modretro)

* [GB Studio engine source (gbvm)](https://github.com/chrismaltby/gbvm)
* [GB Studio input events](https://www.gbstudio.dev/docs/scripting/script-glossary/input)
* [Sword attack tutorial for GB Studio](https://shintendo.neocities.org/gb_studio/tutorial_sword)
* [Horseshoe Crab Rescue postmortem: performance with moving actors](https://kevinfoley.itch.io/horseshoe-crab-rescue-2d/devlog/731559/horseshoe-crab-rescue-2d-postmortem-part-1)
* [GB Studio optimisation guide](https://gbstudiolab.neocities.org/guides/optimise-reduce-slowdown-lag)
