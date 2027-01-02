# How to add a trade, a signing or a waived player

1. Find every player in `players.json` (the teams as in the base roster `NBA2K27.ROS`, then the free agents). Use last name + team + number: some first names there are not the real ones. Take `index`, `uid`, `portrait` from there.
2. Add an entry to `trades` in `roster.json`: `id` (date + teams), `status` (`official` = announced by the NBA or a team, else `reported`), `date`, `moves`, `items` (picks, cash; only shown). Several signings of one day can be one entry. At most 64 entries, 240 moves.
3. `from` is the team he is in before this trade, `to` the nickname of the new team as written in `players.json`.
   Traded again: a new entry with a later date; the last one counts. Old entries stay.
   Signed: `"from": "Free agents"`. Waived: `"to": "Free agents"`. Somebody who is not in `players.json` can not be added.
4. `number`: the new jersey number when it is confirmed, else `null`.
   Only a new number for somebody who stays (he gave his number to the new player): `from` and `to` are both his team, with `number`, without line-up.
5. Line-up, only when needed, in the move of the player:
   - `"starter": true`: he starts. `"replaces": <index>`: he starts in the place of this one, who goes to the bench (use it when two good players have the same position).
   - `"starter": false`: he comes from the bench although he was a starter before.
   - `"minutes": 0 to 48`.
   Nothing said: who was a starter starts if a starter left his new team, else he comes from the bench with 20 minutes at most. A signed free agent does not play until `minutes` or `starter` is said. The updater makes the total 240 by itself.
6. A reported trade that became official: change `status`. A trade that fell through: remove it.
7. `updated` in `roster.json`. Do not touch `version.json`.
8. `python3 tools/check.py` must say OK. Then `python3 tools/publish.py roster -m "what changed"` (see `PUBLISHING.md`).

Free agents, a second trade and the line-up need `libo29roster.so` F170 or newer; older ones leave such a player where he is or ignore the line-up.
