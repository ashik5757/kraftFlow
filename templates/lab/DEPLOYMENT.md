# Deployment — how each lab is built, started, stopped and removed

**Every command names the lab's own project with `-p`, and its environment file with
`--env-file`.** Without `-p`, the project name falls to the directory holding the compose file,
and two labs of one name share containers and volumes; without `--env-file`, Compose reads a
`.env` from inside the worktree.

**Stopping is free. `down` in any form, and removing a worktree holding changes, take a typed
consent naming the lab** — a plain `down` strands an anonymous volume's data, and a worktree may
hold the only copy of a fix.

## `<lab>`

| | |
|---|---|
| **Project name** | `<repo>-lab-<lab>` — lowercased, every character outside `a-z`, `0-9`, `-` and `_` a dash |
| **Ports** | <`<host>:<container>`, …> — checked free on `<YYYY-MM-DD>` |
| **Environment file** | `<lab root>/<lab>/.env` — a template of keys; the values are the person's |
| **Files the person placed** | <an `env_file:` the project's compose file reads inside its own tree, … — or none> |
| **Compose files** | <`<lab root>/<lab>/src/<the project's file>` · `<lab root>/<lab>/compose.lab.yml`, written because the project lacks one> |

### Build

```
<git worktree add --detach <lab root>/<lab>/src <sha>          — a replica>
<git worktree add -b lab/<lab> <lab root>/<lab>/src [<commit>]  — a dev lab>
docker compose -p <repo>-lab-<lab> --env-file <lab root>/<lab>/.env -f <compose file> build
```

### Start and stop — free

```
docker compose -p <repo>-lab-<lab> --env-file <lab root>/<lab>/.env -f <compose file> up -d
docker compose -p <repo>-lab-<lab> --env-file <lab root>/<lab>/.env -f <compose file> stop
docker compose -p <repo>-lab-<lab> --env-file <lab root>/<lab>/.env -f <compose file> start
```

### Remove — a typed consent naming the lab

```
docker compose -p <repo>-lab-<lab> --env-file <lab root>/<lab>/.env -f <compose file> down [-v]
git worktree remove <lab root>/<lab>/src
```

<!-- A clean worktree is removed without --force; git refuses one holding changes, and --force
     is the consent's. The lab branch, if any, stays until the person removes it. -->
