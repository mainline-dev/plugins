---
name: check-machine
description: Check this machine has what the team's coding agents need, Docker and each specialist's provider, model and key, and send the results to Mainline, so setup's "Your machine" step shows them. Use too when Mainline refuses a specialist's job until it has been checked on this machine. Use when the person asks to check their machine, run the machine check, or finish the "Your machine" step of Mainline's setup. Do not use to check a repo; that is the "Your repo" step.
---

# Check this machine

Mainline's setup has a "Your machine" step. It is done once every check has passed on the person's own machine, and only they see their results. The check runs as a script, so what it found reaches Mainline as it found it.

It checks Docker, and each of the team's specialists that Mainline names: with the person's API key, kept on this machine as the tester's launcher keeps it, it asks the provider one short question, which costs a fraction of a cent, and finds whether the key, the connection, the model and the model's use of tools work. Mainline is told only whether each passed. The key is never sent, and never printed.

The script is `"${CLAUDE_PLUGIN_ROOT}/scripts/mainline-machine-check"`. If that path still begins with a dollar sign where you read this, you are in Codex, Antigravity or Grok: the script is `scripts/mainline-machine-check` in the plugin's own folder, two folders above this skill's folder (`../../scripts/mainline-machine-check`). If you find no script there, tell the person the machine check can't run here, and stop.

## 1. Get the pass

- Call `get_machine_check`. Give `team_id` when the person is on several teams: ask them which, if they haven't said.
- If the tool is not available, or Mainline says the sign-in needs write access, stop. Tell the person the check needs write access: someone on the team allows coding agents to write in the team's settings in Mainline, then the person signs in to the Mainline server again and ticks write access.

## 2. Run the check

- Save the answer unchanged to a file outside the project, then run the script with that file. Never put the pass on a command line, and never print it.
- The pass lasts an hour. If the script says it has run out, get a new one and run the check again.

## 3. Report, then stop

- Give each check as the script printed it, Docker first, then each specialist's. For a failed one, give what's wrong and how to fix it, word for word.
- If every check passed, say setup's "Your machine" step is done. Otherwise say to fix what failed, then ask for the check again.
- Delete the file holding the pass. Change nothing else.
