MacrossMovies.dll - optional movie enabler for the Macross PC games

WHAT IT DOES
The movies in these games were made for the video parts of Windows 95 and 98.
On a modern PC they stall, open in a separate window or do not play at all.
With this file in the game folder, the original movie files play inside the
game's own screen.

You do not need it. Without it the English versions skip their movies and
everything else works the same. The movie files can stay where they are.

HOW TO USE IT
Copy MacrossMovies.dll into the game folder, beside the game program.
To turn the movies off again, delete it or move it out of the folder.

WORKS WITH THE ENGLISH VERSIONS OF
  MACROSS: Another Story    (MacrossAS.exe)
  MACROSS: Since 1983       (MACROSS.EXE)
  Super Dimension Fortress Macross VO, version 1.14 (mcr.exe)
The same file works for all three. It does nothing for the unpatched Japanese
versions.

WHAT IT DOES NOT DO
It installs nothing, changes no Windows settings, writes no files and does
not use the network. No movies are included. The full source code is in the
source folder.

LICENCE
The Indeo 3 and Indeo 5 decoders (indeo3.c, indeo3data.h and the indeo5
folder) come from FFmpeg and are under the GNU Lesser General Public
License, version 2.1 or later. The licence is in
source\COPYING.LGPL-2.1.txt. The build command is at the top of
source\MacrossMovies.c, so you can change the decoders and build it again.
