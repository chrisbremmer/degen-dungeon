# Degen Dungeon pixel sheet

Run `python art/room.py` with Pillow for the 160×144 review image and 5× enlargement. Run `python art/export.py` to export the room and walking sheet into the GB Studio project. The combat figures and shots appear only in the review image.

| Subject | Shape | Palette in room.py |
| --- | --- | --- |
| The Regular | Cowlick, crossed lapels, blue robe, cream slippers | HERO |
| Chip Critter | Ring, notches and two feet | FOE |
| Loaded Die | Five pips on a broad ivory face, thin red side | FOE |
| Card Sharp | High hat and splayed cards | FOE |
| Player shot | Round gold chip with ivory glint | CHIP |
| Enemy shot | Slanted card with red pip | FOE |

Use a single dark pixel of outline. Fit each 14×14 body inside a 16×16 frame with the feet on row 14 (zero based). A dot means transparent. The digits 0, 1, 2 map to highlight, body and ink. Draw down, up and right, and mirror right for left. Background tiles use four indices per 8×8 tile. Keep the playable carpet to two yarn colors with deeper trim at the boundary.
