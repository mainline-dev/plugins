---
name: setup
description: Set up Slopbouncer in this repository for Claude Code. Installs the gem if it is missing, adds the commit hook that stops a commit when an existing Ruby or Python test checks less, and adds rules that deny committing with --no-verify. Use when the person asks to install, add or set up Slopbouncer, or its turn-end hook. Do not use to explain or fix a commit Slopbouncer has stopped.
---

# Set up Slopbouncer

Slopbouncer is a commit hook. When a commit makes an existing test check less, because an assertion was removed or a test was skipped or deleted, it stops the commit until the message says why. It reads Ruby tests (Minitest, RSpec) and Python tests (pytest, unittest), and never runs them.

Work from the root of the person's repository. Change nothing but what the steps below add, and don't commit it.

## 1. Check what is here

- Run `git rev-parse --show-toplevel`. If this is not a git repository, say so and stop.
- Run `ruby -v`. Slopbouncer needs Ruby 3.2 or later, even in a Python project. If Ruby is missing or older, say so and stop. Don't install Ruby or change its version yourself.
- Run `slopbouncer --version`. If it prints 0.8.1 or later, go to step 3. If it prints an older version or anything else, such as a message asking for a range of commits, the gem is out of date: tell the person, and update it in step 2.

## 2. Install the gem

- Ask the person before installing, then run `gem install slopbouncer`. Don't use `sudo`. If the install fails, show what it printed and stop.
- Run `slopbouncer --version` again. If the command is not found, the gem's folder is not on the `PATH`. Say so and stop: the hook lets commits through unchecked when it can't find the command.

## 3. Set up the commit hook

- Ask whether the rules that deny `--no-verify` should be shared with the team, in `.claude/settings.json`, or kept to this person, in `.claude/settings.local.json`.
- Shared: run `slopbouncer install claude-code`. Kept to this person: run `slopbouncer install claude-code --local`.
- If it exits with 2, it did not finish. Show the person what it printed, word for word. When the repository has a `commit-msg` hook it can't add to, it prints the line for that hook to run. Don't edit that hook unless the person asks.

## 4. Offer the turn-end hook

- This one is optional. It checks your work each time you are about to finish, before anything is committed, and sends you back once if an existing test checks less. Ask whether the person wants it, and leave it out unless they say yes.
- If they do, run `slopbouncer install claude-code --turn-end`, with `--local` too if they chose that in step 3. This adds to the commit hook, and does not replace it.

## 5. Report, then stop

- Say what was added and to which files, as the commands printed it.
- Say that the commit hook lives in this clone, so each teammate runs the setup in their own.
- Say that the rules don't catch every way round a hook, so a pipeline should run `slopbouncer` too. The README says how: https://github.com/mainline-dev/slopbouncer
