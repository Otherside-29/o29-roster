# o29-roster

Roster updates for O29 SEB Edition.

- `version.json`: what the CHECK FOR UPDATED ROSTER button reads first
- `roster.json`: trades, new teams and jersey numbers. `official` trades are the default, `reported` trades are only used if the player turns them on. `number: null` keeps the old number, or gives a free one if it is taken. `items` are picks and cash: only shown on the page. `portrait` is the picture shown there. `forms` are shooting forms (form / release) of players who have a form of their own
- `players.json`: the players of the base roster (index, uid, team), to look them up
- `tools/`: how to add a trade, and a check before it is published; `PUBLISHING.md`: who publishes what, `publish.py`: the only way `version.json` is written
- `portraits/`: headshots as PNG, 256 x 256, transparent background, named by portrait number (`1612.png`) or by name (`lj_cryer.png`)

Draft: no released build uses these files yet.
