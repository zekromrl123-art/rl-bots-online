# Third-party notices - RL Career Online

RL Career Online is a free, non-commercial fan project. It is not affiliated with Psyonix or Epic Games, and
no author named below endorses it.

Portions of the materials used are trademarks and/or copyrighted works of Epic Games, Inc. All rights reserved
by Epic. This material is not official and is not endorsed by Epic.

## Rocket League's pictures

The Rocket League logo, the arena pictures, the rank emblems, the season reward pictures, the playlist
pictures, those of the Play screen, the tournament cards' pictures, the challenges' reward badges and the level
borders (`rlco_app/ui/assets`, the last three in `assets/tourney`, `assets/xp` and `assets/borders`, added on 26 Nov
2026) are Psyonix's. They are shown as a fan's nod to the game, by the
project owner's choice, with no licence from Psyonix or Epic Games: remove them on their request.

The titles' wording ("S24 GRAND CHAMPION", "S24 GOLD TOURNAMENT WINNER", the level titles "VETERAN"...
"ROCKET DEMIGOD") and their colours follow the game's own, as Epic's help pages and the game's news describe them; the "New item" window and the
tournament and challenges screens are redrawn after the game's, with no file of the game in them but the
pictures above.
The bot teams' names in a bracket are ours.

## Ripple

Ripple for RLBot is (c) 2026 Rolv, released under
[Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International](https://creativecommons.org/licenses/by-nc-sa/4.0/)
(CC BY-NC-SA 4.0). Source: <https://github.com/Rolv-Arild/Ripple-RLBot>, commit
`7ca4273a891ab1d04d001b48cb86f1bc8914aa85`, the one RLBot's bot pack took.

- **This app holds no copy of Ripple.** At full strength, Ripple is the one RLBot's bot pack installs. For a
  level below its best, the host's PC fetches Ripple's code and models itself from the repository above
  (`rlco_app/ripple_files.py`), checks each file against a SHA-256 list, and keeps them, with Ripple's own
  LICENSE and NOTICE beside them, in `%LOCALAPPDATA%\RL Career Online\ripple`.
- The Rocket League collision meshes in that repository are excluded from Ripple's licence by its own NOTICE.
  They are fetched with the rest; this app holds no copy of them either.
- **Changes.** Nothing in Ripple's files. `rlco_app/ripple_run.py` runs Ripple's own class and changes four
  things from outside its network: how much of its learned policy it plays against its imitation model
  (blend), a temperature, how late it is shown the ball and the other cars (delay), and how often its car
  keeps the controls it had (hesitation).
- **Our file's licence.** `rlco_app/ripple_run.py` is adapted from RL Career Hub's
  `rlbot/ripple/ripple_strength.py` by STA & Elekid, which their notice offers under CC BY-NC-SA 4.0. It is
  offered under CC BY-NC-SA 4.0 too. What was changed from their file is listed at its top.
- **NonCommercial.** Because of this, RL Career Online may not be sold nor distributed for commercial advantage.

## RL Career Hub, by STA & Elekid

Reused with their permission, given to this project's author on 20 November 2026:

- which bot each real player plays and at what rating, and each bot's measured ladder of settings
  (`rlco_app/hub_bots_data.py`, from the Hub's data files);
- the relay that makes a bot react late (`rlco_app/bot_relay.py`, from the Hub's `rlbot/calibrate/relay.py`;
  the relay was Matiyo's idea, in his RLCareerBotMixer), without its tactics button;
- the list of Ripple's files with their SHA-256 (`rlco_app/ripple_files.py`, from the Hub's setup data);
- Ripple's strength (`rlco_app/ripple_run.py`, see above).

## The other bots

Galactus, Megabyte, Fury, Rain, Nexto and Seer are their authors'. None is in this app: they run from RLBot's
bot pack on the host's PC, each under its own licence (Nexto, like Ripple, under CC BY-NC-SA 4.0).

## The font

Montserrat, by the Montserrat Project Authors, under the SIL Open Font License 1.1
(`rlco_app/ui/assets/fonts/OFL.txt`).

## Libraries carried by the .exe

RLBot's Python package and its flatbuffers, ONNX Runtime (Microsoft), NumPy, RocketSim (ZealanL, Python
bindings by mtheall), rlgym-compat, pywebview, pythonnet, psutil and Python itself, each under its own licence.
