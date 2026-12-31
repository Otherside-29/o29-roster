# How to add a trade

1. Find every traded player in `players.json` (the teams as in the base roster `NBA2K27.ROS`). Use last name + team + number: some first names there are not the real ones. Take `index`, `uid`, `portrait` from there.
2. Add the trade to `trades` in `roster.json`: `id` (date + teams), `status` (`official` = announced by the NBA or a team, else `reported`), `date`, `moves`, `items` (picks, cash; only shown).
3. `from` is always his team in `players.json`, `to` the nickname of the new team as written there.
   Traded again: change `to` and `number` of his latest line; each player counts only once.
4. `number`: the new jersey number when it is confirmed, else `null`.
5. A reported trade that became official: change `status`. A trade that fell through: remove it.
6. `updated` in `roster.json`, `version` + 1 and `date` in `version.json`.
7. `python3 tools/check.py` must say OK. Then publish.

The updater can not do yet: free agents who sign, players who are waived.
A player joins the starting five only if a starter left his new team.
