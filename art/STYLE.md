# Degen Dungeon pixel sheet

The [original reference](room.py) defines the 160×144 composition and the Regular's silhouette. The older room exporter targets the pipeline prototype. See [native screenshots](../docs/v05.png) for version 0.5.

[Combat](combat.py) contains the moving enemies and their tells. [World](world.py) and [scene staging](world_scenes.py) define the six rooms, title, scorecard and arena. [Bandit](bandit.py) draws the lever, gold bars, shadows and reels. [Menu tiles](../tools/make_menus.py) reuse the Regular's walking grids for the ending. The two status inks are Charm red and Gilded gold, applied to the current sprite pose in the OAM buffer.

| Subject | Shape | Palette in room.py |
| --- | --- | --- |
| The Regular | Cowlick, crossed lapels, blue robe, cream slippers | HERO |
| Chip Critter | Ring, notches and two feet | FOE |
| Loaded Die | Five pips on a broad ivory face, thin red side | FOE |
| Card Sharp | High hat and splayed cards | FOE |
| Player shot | Round gold chip with ivory glint | CHIP |
| Enemy shot | Slanted card with red pip | FOE |

Use a single dark pixel of outline. Fit each 14×14 body inside a 16×16 frame with the feet on row 14 (zero based). A dot means transparent. The digits 0, 1, 2 map to highlight, body and ink. Draw down, up and right, and mirror right for left. Background tiles use four indices per 8×8 tile. Keep the playable carpet to two yarn colors with deeper trim at the boundary.
