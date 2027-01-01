# Slopbouncer for Claude Code

Set up [Slopbouncer](https://slopbouncer.com) in a repository: a commit hook that stops a commit when an existing test checks less (an assertion removed, a test skipped or deleted) until the commit message says why. It reads Ruby and Python tests without running them.

## Install

```sh
claude plugin marketplace add mainline-dev/plugins
claude plugin install slopbouncer@mainline-dev
```

In a session: `/plugin marketplace add mainline-dev/plugins`, then `/plugin install slopbouncer@mainline-dev`.

Installing the plugin sets nothing up by itself. In the repository you want checked, run `/slopbouncer:setup`.

## What it needs

git, and Ruby 3.2 or later. A Python project needs Ruby too, and no Python.

## What it runs and changes

The plugin contains one skill. It has no hook, script or server of its own, and it needs no Mainline account. Through Claude Code, the skill:

- **Installs** the `slopbouncer` gem from RubyGems, if it is missing and you agree.
- **Adds** git's `commit-msg` hook to your clone, and rules that deny `--no-verify` to `.claude/settings.json`, or to `.claude/settings.local.json` if you want them kept to yourself.
- **Adds** a turn-end hook to the same settings file, only if you say yes. It checks Claude Code's work each time it is about to finish.

It doesn't commit what it adds. The commit hook lives in your clone, so each teammate runs the setup in their own.

Docs: https://github.com/mainline-dev/slopbouncer. MIT licence.
