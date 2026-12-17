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
