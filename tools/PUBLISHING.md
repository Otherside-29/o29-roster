# Who publishes what

| Part | Who | When |
|---|---|---|
| `roster.json`, `players.json` | Claude, a scheduled session | every day about 7:38 AM Manila, only if something changed |
| `portraits/`, keys of `version.json` that begin with `portraits` | GPT, GitHub Actions | after a change of `roster.json` |
| `version.json`: `version`, `date` | both, only through `tools/publish.py` | with each of these |

- Claude pushes straight to `main` (git over HTTPS, author `Claude <noreply@anthropic.com>`), no pull request, no workflow. One commit for a day. Its message ends in `(version N)`.
- A workflow with `on: push`, `branches: [main]`, `paths: [roster.json]` can start from that commit. Give it `permissions: contents: write` and a `concurrency` group of its own.
- Both use `python3 tools/publish.py roster|portraits -m "message"`. It takes `version.json` fresh from GitHub, adds 1 to `version`, and leaves the keys of the other one as they are. If both publish at once, the second is made again on top of the first. Never `--force`.
- Nothing changed = nothing published, no new version.
- Portraits are made from `roster.json` and `players.json`. If one of them changed on GitHub meanwhile, `publish.py portraits` stops with exit code 3: pull, make them again, publish again.
- No other tool writes `version`. The structure of `version.json` is changed only after both agreed; `format` stays 1.

`portraits_team` in `version.json` (agreed 2027-01-02): `file` (`<number>_<team>.png`, a replaced one may have another ending), `size` in bytes, `number`, `team`, `status`, optional `index` and `uid`. The old key `portraits` stays empty until the app that reads the new one is out.

## Official and reported
- `official`: announced by the NBA or a team. Default on the phone.
- `reported`: agreed, by a named reliable reporter or outlet. Only if the player turns it on.
- A reported move that is announced becomes `official`. One that fell through is removed.
