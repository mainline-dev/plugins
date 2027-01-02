# Mainline for Antigravity

Work from your team's Mainline stories: tests from the acceptance scenarios first, small steps, then a walkthrough.

## Install

From a shell with the Antigravity CLI (`agy`):

```sh
agy plugin install https://github.com/mainline-dev/plugins/tree/master/plugins/antigravity/mainline
```

Or from a local clone of this repository:

```sh
agy plugin install ./plugins/antigravity/mainline
```

## Connect to Mainline

The plugin brings the Mainline MCP server (`https://mainline.dev/mcp`) with it. Sign in once with OAuth:

- **Antigravity CLI:** run `/mcp`, choose the Mainline server and authenticate.
- **Antigravity App:** open **Plugins** > **Installed** > **MCP Servers** and click **Authenticate** next to Mainline.
- **Antigravity IDE / extensions:** click **...** > **MCP Servers** and authenticate Mainline.

Your browser opens Mainline. Sign in, tick the teams your agent may read and approve.

There is no token to copy and nothing you have to set in your environment. You can end the sign-in at any time in Mainline, under Profile, then Coding agents.

Two cases need a server you add yourself, because the plugin's own server always signs in at mainline.dev:

- **An agent that can't open a browser,** such as one on a build runner. Make a personal token in Mainline under Profile, then Coding agents.
- **A team that hosts Mainline itself.** Add your own remote Streamable HTTP MCP server pointing at `https://your-mainline-address/mcp`, then sign in to that server.

## Show which computer an agent is on

With agents on more than one computer, Mainline can show you which one each is on, beside the agent and in its questions. This is off until you turn it on, on each computer:

```sh
export MAINLINE_MACHINE_NAME=on
```

Put that line in your shell's profile, such as `~/.zshrc` or `~/.bashrc`, and start Antigravity from a new terminal. To send a name you choose instead, give that in place of `on`:

```sh
export MAINLINE_MACHINE_NAME="desk"
```

A name can be up to 63 letters, numbers, spaces, dots, dashes, underscores and apostrophes. The plugin sends nothing for a name with anything else in it, and takes out any name your agent adds itself. To stop sending it, take the line out, or set it to `off`.

## What it connects to and runs

The plugin contains six skills, two hooks, three scripts and the address of one server. It holds no token or password.

- **Connects to** one service: the Mainline MCP server at `https://mainline.dev/mcp`. You sign in through your browser, and Antigravity keeps that sign-in. Apart from the specialists below, it sends nothing to any other service.
- **Reads** your team's maps, stories and acceptance scenarios, a story's scenarios as a feature file, the story import format and Mainline's own docs, through the server's tools.
- **Claims** a story with next: the one someone on your team handed to a coding agent longest ago, for the repo of your clone.
- **Runs in your project**, through Antigravity: your test suite, and `git` to read the history and the origin remote and to commit each step with the story ID.
- **Runs a hook** (`hooks.json`) before Antigravity uses a tool. It reads the request on your machine and sends it nowhere, but for one thing: before a story starts, it asks Mainline whether you agreed to the repo's suite command. It lets each step of Mainline's cycle run without asking you, when the step is run alone, and refuses one joined to another command. Every other command is left to Antigravity, and Mainline is told how many were, never what they were, once the cycle ends. In each call to Mainline's own tools it adds this conversation's ID so Mainline shows each session as its own agent, and your computer's name only if you turn that on. While a story is worked on a play with a tester, it blocks edits until the tester's test has failed, and edits to acceptance tests. It asks you before steps that are yours to decide. It needs Python 3.
- **Waits for your answer** when Antigravity's turn ends with a question open on its story, for up to an hour, then has Antigravity carry on. To answer in Antigravity meanwhile, stop the wait first. When a question is open, it asks Mainline every five seconds whether you have settled it, with a key that can tell it nothing else, and sends nothing of yours. It ends quietly if you answer in the app, close it, or don't answer in time: your answer then comes with the story's next job. It does nothing when no question is open. The key, the story's ID and the session's are kept in `~/.local/state/mainline/waits`, for only you to read.
- **Runs specialists** with work-with-specialists and **checks your machine** with check-machine, using the scripts bundled in the plugin's `scripts/` directory.

## Try

- work-a-story: "Work on ABC12345"
- work-with-specialists: "Work on ABC12345 with the specialists"
- check-machine: "Check this machine for Mainline"
- check-coordinator: "Run the coordinator check"
- prepare-walkthrough: "Prepare the walkthrough for ABC12345"
- propose-stories: "Propose stories from spec.md"
- next: "Claim the next story"

Story IDs are the 8-character short IDs on each story card.

The plugin never marks a scenario done or a story released, pushes only as your team's play in Mainline says, and never deploys unless you say so. Docs: https://mainline.dev/docs. MIT licence.
