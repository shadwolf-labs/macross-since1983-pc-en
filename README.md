# Macross: Since 1983 (PC) — English Translation and Modern PC Quality of Life Improvements

An English fan translation of *Macross SINCE1983* (マクロス SINCE1983, Upstar, 1998) for Windows, by **shadwolf-labs**, with fixes for modern PCs. Story
scenes and turn-based battles: pilot Ryoma Sugawa and his squad, from the launch of the Macross onward.

**Also known as:** Macross Since 1983.

**Current version: 1.0.** Download the translation from [Releases](../../releases/latest).

## Screenshots

| | |
|---|---|
| ![The title screen](screenshots/title.png) | ![A story scene](screenshots/story.png) |
| ![Choosing a weapon in battle](screenshots/battle.png) | ![The town map](screenshots/town.png) |

## Translated

- The whole story, all 20 stages
- Machines, weapons, items, skills, squads and pilots
- All menus and messages, including the ones drawn as pictures

Names follow the original Macross, not Robotech. No Japanese Windows settings are needed. The staff names in the ending are part of the video and stay as they are.

## Quality of life improvements for modern PCs

- **A freeze fixed.** On modern Windows the original stops for good on a black screen after a story scene.
- **The movies play inside the game** with the optional movie file. Without it they are skipped, and no longer stop the game.
- **The Windows key and Alt+Tab** are safe. The original could get stuck minimised.
- **The space bar** moves messages on, as well as a click.
- **The save screen** now tells you what to click.
- **A plain guide** to moving, attacking and saving is in the readme that comes with the game.

## How to install

**Why all these steps?** The game's own installer is too old to run on a modern PC. So you unpack the game yourself instead. You only have to do it once.

**★ You need your own copy of the game. ★**

| Download the translation from [Releases](../../releases/latest) | |
|---|---|
| `Macross.Since.1983.English.1.0.hdiff` | the translation |
| `MacrossMovies.dll` | optional, but necessary for the game to play the in-game movies |

You also need these free programs. They are not ours.

| Program | What for | Where |
|---|---|---|
| Universal Extractor | unpacks the game | [Main page](https://github.com/Bioruebe/UniExtract2), under *Download* |
| HDiffPatch | injects the English subtitles | [Main page](https://github.com/sisong/HDiffPatch/), under *Releases/Binaries*: the file ending in `bin_windows64.zip` |

**Now click the one you have:**

<details open>
<summary><b>I have a disc image</b> (an .iso file)</summary>

1. **Make your game folder.** Make a new folder called `Macross Since 1983` where you want the game to reside (anywhere except *Program Files*).
2. **Open the disc image.** Double-click the `.iso` file. It opens like a disc.
3. **Copy the game.** Open the `Macross` folder and copy everything in it into your game folder.
4. **Copy one more file.** Go back, and copy `_SETUP.1` into your game folder too.
5. **Unpack it.** Open the `_SETUP.1` in your game folder with Universal Extractor and click OK. You get a folder called `_SETUP`. Leave it where it is.
6. **Inject the English subtitles.** Copy `hpatchz.exe` (from HDiffPatch) and `Macross.Since.1983.English.1.0.hdiff` into your game folder. Click the bar at the
   top of that folder, type `cmd` and press Enter. Paste this line and press Enter:
   ```
   .\hpatchz.exe -f -C-all . "Macross.Since.1983.English.1.0.hdiff" .
   ```
   It must say **patch ok!**

   Verify afterwards that `MACROSS.EXE` is English 1.0: right-click it, choose *Properties*, and *Size* must say **570,368 bytes**.
   (MD5: `4431bf81755af2db12772836e48397a9`)
7. **Add the movie file.** Copy `MacrossMovies.dll` into your game folder. This is optional, but necessary for the game to play the in-game movies.
8. **Play.** Start `MACROSS.EXE` and choose NEW GAME.

</details>

<details>
<summary><b>I have the real CD</b></summary>

1. **Make your game folder.** Make a new folder called `Macross Since 1983` where you want the game to reside (anywhere except *Program Files*).
2. **Open the CD.** Put it in. In *This PC*, right-click the CD drive and choose *Open*.
3. **Copy the game.** Open the `Macross` folder and copy everything in it into your game folder.
4. **Copy one more file.** Go back, and copy `_SETUP.1` into your game folder too.
5. **Unpack it.** Open the `_SETUP.1` in your game folder with Universal Extractor and click OK. You get a folder called `_SETUP`. Leave it where it is.
6. **Inject the English subtitles.** Copy `hpatchz.exe` (from HDiffPatch) and `Macross.Since.1983.English.1.0.hdiff` into your game folder. Click the bar at the
   top of that folder, type `cmd` and press Enter. Paste this line and press Enter:
   ```
   .\hpatchz.exe -f -C-all . "Macross.Since.1983.English.1.0.hdiff" .
   ```
   It must say **patch ok!**

   Verify afterwards that `MACROSS.EXE` is English 1.0: right-click it, choose *Properties*, and *Size* must say **570,368 bytes**.
   (MD5: `4431bf81755af2db12772836e48397a9`)
7. **Add the movie file.** Copy `MacrossMovies.dll` into your game folder. This is optional, but necessary for the game to play the in-game movies.
8. **Play.** Start `MACROSS.EXE` and choose NEW GAME.

</details>

<details>
<summary><b>I have an installer</b> (a folder with SETUP.EXE and _SETUP.1 in it)</summary>

1. **Make your game folder.** Make a new folder called `Macross Since 1983` where you want the game to reside (anywhere except *Program Files*).
2. **Open the folder** that has `SETUP.EXE` in it. Do not run `SETUP.EXE`.
3. **Copy the game.** Open the `Macross` folder and copy everything in it into your game folder.
4. **Copy one more file.** Go back, and copy `_SETUP.1` into your game folder too.
5. **Unpack it.** Open the `_SETUP.1` in your game folder with Universal Extractor and click OK. You get a folder called `_SETUP`. Leave it where it is.
6. **Inject the English subtitles.** Copy `hpatchz.exe` (from HDiffPatch) and `Macross.Since.1983.English.1.0.hdiff` into your game folder. Click the bar at the
   top of that folder, type `cmd` and press Enter. Paste this line and press Enter:
   ```
   .\hpatchz.exe -f -C-all . "Macross.Since.1983.English.1.0.hdiff" .
   ```
   It must say **patch ok!**

   Verify afterwards that `MACROSS.EXE` is English 1.0: right-click it, choose *Properties*, and *Size* must say **570,368 bytes**.
   (MD5: `4431bf81755af2db12772836e48397a9`)
7. **Add the movie file.** Copy `MacrossMovies.dll` into your game folder. This is optional, but necessary for the game to play the in-game movies.
8. **Play.** Start `MACROSS.EXE` and choose NEW GAME.

</details>

**It said ERROR?** Nothing was changed. Delete your game folder and start again from step 1.

| `MACROSS.EXE` | Size | MD5 |
|---|---|---|
| From the disc | 568,832 | ba23a420b551ceda7bcad5ba184cfa91 |
| English 1.0 | 570,368 | 4431bf81755af2db12772836e48397a9 |

## Playing: the confusing parts

The interface takes some getting used to. These are the things that are easy to get stuck on.

- **Choosing a fighter:** click the **square under it**, where its shadow is, not the fighter itself.
- **Green means move, red means attack.** When you move, click a green square, then YES, then an arrow for the direction to face. When you attack, the red
  squares are in range: click the red square under the enemy. If it is not red, the enemy is out of range.
- **Can't see your fighters?** Move the mouse to the edge of the screen to scroll.
- **Ending your turn:** click an **empty** square and choose End Turn.
- **Saving:** click an empty square, choose System, click SAVE, and **then click one of the five AREA boxes**. Nothing happens until you do. Loading works
  the same way: LOAD, an AREA, then YES.
- **The screen that shows all your pilots:** press **Esc** to go on to the battle.
- **The map with 8 x 8 squares:** click the PUSH button at the bottom to start the clock, and again to pause it.
- **A black screen with text** is not a crash. It is someone's thoughts. Some lines of dots grow by one dot at each click.

Reports are welcome in [Issues](../../issues).

## Credits

Translation, fixes and tools by shadwolf-labs. `MacrossMovies.dll` uses decoders from FFmpeg (LGPL 2.1 or later).

*Macross* © Studio Nue / Big West, game by Upstar 1998. This is an unofficial fan translation; it contains no game files.
