# Mainline for Codex

Work from your team's Mainline stories: tests from the acceptance scenarios first, small steps, then a walkthrough.

## Install

```sh
codex plugin marketplace add mainline-dev/plugins
codex plugin add mainline@mainline-dev
```

In a session: run `/plugins` and install Mainline from the Mainline marketplace. Start a new session before using it.

## Connect to Mainline

The plugin brings the Mainline server with it. Sign in once:

```sh
codex mcp login mainline
```

Your browser opens Mainline. Sign in, tick the teams your agent may read and approve. Then start a new Codex session.

There is no token to copy and nothing you have to set in your environment. You can end the sign-in at any time in Mainline, under Profile, then Coding agents.

Two cases need a server you add yourself, because the plugin's own server always signs in at mainline.dev:

- **An agent that can't open a browser,** such as one on a build runner. Make a personal token in Mainline under Profile, then Coding agents. The page gives the command to run.
- **A team that hosts Mainline itself.** Run `codex mcp add mainline --url https://your-mainline-address/mcp` and sign in when your browser opens.

## Show which computer an agent is on

With agents on more than one computer, Mainline can show you which one each is on, beside the agent and in its questions. This is off until you turn it on, on each computer:

```sh
export MAINLINE_MACHINE_NAME=on
```

Put that line in your shell's profile, such as `~/.zshrc` or `~/.bashrc`. Start Codex again from a new terminal. From then on the plugin sends Mainline the computer's own short name with each call to Mainline's tools. To send a name you choose instead, give that in place of `on`:

```sh
export MAINLINE_MACHINE_NAME="desk"
```

A name can be up to 63 letters, numbers, spaces, dots, dashes, underscores and apostrophes. The plugin sends nothing for a name with anything else in it, so check that if no computer shows. It also takes out any name your agent adds itself.

Only you see the name in Mainline. Your teammates don't, and it isn't in the team's export. Mainline keeps it with a record of what the agent does. To stop sending it, take the line out, or set it to `off`.

## What it connects to and runs

The plugin contains six skills, two hooks, three scripts and the address of one server. It holds no token or password.

- **Connects to** one service: the Mainline MCP server at `https://mainline.dev/mcp`. You sign in through your browser, and Codex keeps that sign-in. Apart from the specialists below, it sends nothing to any other service.
- **Reads** your team's maps, stories and acceptance scenarios, a story's scenarios as a feature file, the story import format and Mainline's own docs, through the server's tools. None of them can change anything your team edits. Reading a story is recorded: Mainline notes in its history that a coding agent read it, for whom and with which tool.
- **Claims** a story with next: the one someone on your team handed to a coding agent longest ago, for the repo of your clone. It sends the clone's origin remote, and Mainline records the repo in the story's history. Claiming needs write access, which a team allows in its settings in Mainline and you tick when you sign in. Nothing else in Mainline changes.
- **Runs in your project**, through Codex: your test suite, and `git` to read the history and the origin remote and to commit each step with the story ID. It doesn't push or deploy unless you ask.
- **Runs a hook** before Codex uses any tool. It reads the request on your machine and sends it nowhere, but for one thing: before a story starts, it asks Mainline whether you agreed to the repo's suite command. It refuses a step of Mainline's cycle joined to another command. Codex's own rules, below, let the steps run without asking you. Mainline is told how many other commands were left to Codex, never what they were, once the cycle ends. In each call to Mainline's own tools it adds this session's ID, so Mainline shows each session as its own agent. It adds your computer's name only if you turn that on, as below. It does nothing more unless you are working a story. On a play with a tester it then blocks Codex's changes to that checkout until the tester's test for a scenario has been seen to fail. After that Codex may change the code, and never the acceptance tests. Until the story is ready for its walkthrough, it also writes down each tool call in `.git/mainline-cycle`: the tool, the file or command, and the time. That shows you how much the main agent did itself. You can delete it whenever you like. It needs Python 3. Codex runs it only once you have approved it: run `/hooks` in Codex and approve the Mainline hook, and again after each update of the plugin.
- **Waits for your answer** when Codex's turn ends with a question open on its story, for up to an hour, then has Codex carry on. To answer in Codex meanwhile, type and press Esc. When a question is open, it asks Mainline every five seconds whether you have settled it, with a key that can tell it nothing else, and sends nothing of yours. It ends quietly if you answer in the app, close it, or don't answer in time: your answer then comes with the story's next job. It does nothing when no question is open. The key, the story's ID and the session's are kept in `~/.local/state/mainline/waits`, for only you to read. This is a second hook, so approve it in `/hooks` too.
- **Gives Codex rules** the first time a story is worked. The script writes `mainline.rules` in Codex's rules folder, `~/.codex/rules`. They have Codex ask you before each step that is yours to decide, such as running a migration your team has wait, and run the other steps without asking. Codex reads its rules only as it starts, so the script stops and asks you to restart Codex. It writes them again when the plugin is updated. You can read them, and delete them whenever you like.
- **Runs specialists** with work-with-specialists, on a team that allows coding agents to write and has set up the repo. Each one runs in a Docker container that is given only the paths its job names, and none of the files git doesn't track. The script reads the API key for the provider your team chose from your keychain, or on a computer without one from a file only you can read, and gives it to that container alone, and the specialist sends what it reads to that provider. You pay for these runs. After each run the script tells Mainline what it cost, the model that served it, and the path and git fingerprint of each file it left. It sends this to the Mainline that made the job, and only when that is mainline.dev or dev.mainline.dev. A job that names any other address has nothing sent. The files' contents stay on your machine.
- **Checks your machine** with check-machine, for setup's "Your machine" step, and sends Mainline what it found.
- **Writes** only in your project: the tests and code for a story, and the import file that propose-stories produces. Outside it, only the rules above.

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
