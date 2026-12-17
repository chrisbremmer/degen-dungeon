# Milestone 0 · Chromatic cartridge check

**Flashing erases the game on the selected cartridge. Saves may be lost. The plugin makes no backup.**

## Install the game

1. With the Chromatic off, insert the Codex Cartridge. Connect the handheld to your Mac with a USB data cable and turn it on. If this Mac needs Developer Mode activation, use the [ModRetro Updater](https://support.modretro.com/en_us/articles/chromatic-firmware-updater-ryhoYnzCx). Enter the activation code only in the updater.
2. To install the **exact ROM used for the emulator check**, ask Codex in this project to inspect `game/build/degen-dungeon.gbc`, find your Chromatic and show the device, ROM size and SHA-256 before flashing. Check the device and build, then explicitly approve erasing the cartridge and writing that ROM.
3. Keep the handheld connected until the plugin reports success. If the result is unclear, ask Codex to check the original operation before trying another write.

The browser preview also offers **Install on Chromatic → choose device → Install → Confirm Install**. This installs the preview’s game build, which can differ from the native ROM above.

## Check persistence

1. After a successful write, switch off, disconnect USB and start the handheld on battery power with the cartridge inserted. Wait for the room to appear and write down the boot count.
2. Check that three hearts are visible. Walk in all eight directions and push against each wall. The Regular should stay inside the room and the count should stay fixed.
3. Power off completely, leave the same cartridge in place, then power on once. Read the count again. **The second value should equal the first plus one**, for example 7 → 8.

Record the build, both readings and any movement or display issues. If the counter resets or stays the same, report the readings before reflashing. Version 0.5 can proceed without persistent saves.
