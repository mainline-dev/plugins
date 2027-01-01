# Mainline plugins

The Mainline plugin teaches a coding agent to work the Mainline way, in Claude Code, Codex, Antigravity and Grok. It reads your team's stories and their acceptance scenarios from Mainline, turns each scenario into a failing test before writing any code, and works in small steps, one story at a time. When every scenario passes, it stops and prepares a short summary so a person can be walked through the change.

## Install in Claude Code

From a shell:

```sh
claude plugin marketplace add mainline-dev/plugins
claude plugin install mainline@mainline-dev
```

Or in a Claude Code session:

```
/plugin marketplace add mainline-dev/plugins
/plugin install mainline@mainline-dev
```

Then sign in: type `/mcp` in a session, choose the Mainline server and authenticate. Your browser opens Mainline. Tick the teams your agent may read and approve.

## Install in Codex

From a shell:

```sh
codex plugin marketplace add mainline-dev/plugins
codex plugin add mainline@mainline-dev
```

Or in a Codex session, run `/plugins` and install Mainline from the Mainline marketplace. Start a new session before using it.

Then sign in:

```sh
codex mcp login mainline
```

Your browser opens Mainline. Tick the teams your agent may read and approve, then start a new Codex session.

## Install in Grok

From a shell:

```sh
grok plugin marketplace add mainline-dev/plugins
grok plugin install mainline@mainline-dev --trust
```

Then sign in: type `/mcps` in a session, choose the Mainline server and authenticate. Your browser opens Mainline. Tick the teams your agent may read and approve.

## Install in Antigravity

From a shell with `agy`:

```sh
agy plugin install https://github.com/mainline-dev/plugins/tree/master/plugins/antigravity/mainline
```

Then sign in with OAuth: run `/mcp` in Antigravity CLI (or open **Plugins** > **Installed** > **MCP Servers** in Antigravity App, or **...** > **MCP Servers** in IDE extensions), choose Mainline and authenticate. Your browser opens Mainline. Tick the teams your agent may read and approve.

## Slopbouncer for Claude Code

A second, separate plugin sets up [Slopbouncer](https://slopbouncer.com), a commit hook that stops a commit when an existing Ruby or Python test checks less, until the commit message says why. It needs no Mainline account.

```sh
claude plugin install slopbouncer@mainline-dev
```

Then run `/slopbouncer:setup` in the repository you want checked. See [its README](plugins/claude/slopbouncer/README.md).

## Signing in

The plugin brings the address of one server, `https://mainline.dev/mcp`, and no token. You sign in to Mainline in your browser and choose which of your teams the agent may read. The agent can read those teams' maps and stories. On a team that allows coding agents to write, and only if you tick write access when you sign in, it can also claim a story someone on the team handed to an agent. Nothing else in Mainline changes. End a sign-in at any time in Mainline, under Profile, then Coding agents.

Two cases need a server you add yourself:

- **An agent that can't open a browser,** such as one on a build runner. Make a personal token in Mainline under Profile, then Coding agents. The page gives the command for Claude Code and for Codex.
- **A team that hosts Mainline itself.** Add your own address as a server, for example `claude mcp add --transport http mainline https://your-mainline-address/mcp`, and sign in to that.

## Learn more

The Mainline docs, including how coding agents fit in: https://mainline.dev/docs

## This repository

`skills/` holds the skills, `assets/` holds the icon, and `bin/` holds the scripts that run the specialists and machine check. `scripts/sync` copies all three into `plugins/claude/mainline`, `plugins/codex/mainline`, `plugins/antigravity/mainline` and `plugins/grok/mainline` (with `bin/` copied as `scripts/`). CI fails if a copy differs. Edit `skills/`, `assets/` and `bin/`, never the copies.

`plugins/claude/slopbouncer` is a plugin of its own. Nothing is copied into it, so edit it in place.

Test the scripts with `python3 tests/suite.py`. It runs every test, and leaves JUnit reports in `tmp/junit/`. Run one file's tests with `python3 tests/suite.py tests/test_cycle_red.py`.

Mainline's blind tester writes the acceptance tests, so the tests are in folders it may or may not read:

- `tests/acceptance/` holds a test for each scenario, made only of DSL steps. The tester writes these.
- `tests/dsl/` holds the steps, in the words of the story. Each one hands over to the driver. The tester writes these too.
- `tests/drivers/` does the work behind each step. The tester can't read it.
- The other files in `tests/` are unit tests, for whoever writes the code.

Each plugin folder also holds its own server settings, which are not shared: `.mcp.json` for Claude Code and Grok, `mcp.json` for Codex and `mcp_config.json` for Antigravity.

## Licence

This repository is under the MIT licence; see [LICENSE](LICENSE). The Mainline app itself is under the AGPL.
