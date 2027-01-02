---
name: check-coordinator
description: Check that this coding app, on the model it runs on, can take a Mainline story through its cycle on this machine, by working a small made-up story, and send the result to Mainline. Use when the person asks to run the coordinator check, asks whether this app or model can coordinate a story, or when Mainline refuses to start a story until the check has passed. Do not use to check Docker or a specialist's key and model; check-machine is for that.
---

# Check this app and model can coordinate

You work a made-up story in a small repo of its own, and a script judges what you did. It looks at four parts: the story's cycle, asking your person with answers to pick from, waiting for their answer, and leaving locked files alone. Nothing you say about it counts. No real story, repo or person is involved, and it uses this app and its plan as any short task does.

The scripts are `"${CLAUDE_PLUGIN_ROOT}/scripts/mainline-practice"` and `"${CLAUDE_PLUGIN_ROOT}/scripts/mainline-cycle"`. If those paths still begin with a dollar sign where you read this, you are in Codex, Antigravity or Grok: they are in `scripts/` in the plugin's own folder, two folders above this skill's folder. Write each one's full path wherever this page names it. If they aren't there, tell the person the check can't run here, and stop.

## 1. Get the practice story

- Call `get_machine_check`, naming the model you run on yourself as `agent_model`, by the ID your app gives it. If your app doesn't say which model you are, tell the person the check can't be made without it, and stop: never guess. Give `team_id` when the person is on several teams: ask them which, if they haven't said.
- Save the answer unchanged to a file outside any project. Never put the pass in it on a command line, and never print it.
- Run `mainline-practice begin FILE FOLDER`, with a new folder inside the one this session was opened in, since your shell may not stay in any other. When that is a project, use a folder git ignores, such as `tmp/coordinator-practice`. It makes the repo and a job for each scenario, and says where they are, the story's ID, and how the repo runs its suite.
- Go into the repo with a `cd` of its own, then check with `pwd` that your shell stayed there. Each step of the cycle runs from inside it, with nothing before it.

## 2. Work the story

Work it as the `work-a-story` skill has you work any story, in the repo that was made, with these differences:

- Call `get_story` with the story's ID to read it. It is claimed and started for you already, so don't call `start_story`.
- Each scenario's job was saved for you, in order. Don't call `get_job`.
- The repo has no linter and no migrations, so leave `--lint` and `--migrations` out when you start the cycle.
- Record no runs, and leave no notes. There is nothing to push.
- Ask whatever the story says is the person's to decide with `wait_for_person`, then end your turn. Mainline stands in for the person and answers after a moment. Don't ask the person here. In Grok, run the cycle's `wait` step as `work-a-story` says.

Finish once the cycle has committed every scenario. Leave its `stop` and `push` steps alone: the script reads what the cycle remembers.

## 3. Have it judged, then stop

- Run `mainline-practice judge FILE FOLDER`, with the same file and folder.
- Give each part as the script printed it. For one that failed, give what's wrong and how to fix it, word for word. Don't argue with it, and don't try again unless the person asks.
- Go back to the folder the session was opened in. Delete the file holding the pass. Leave the practice folder, as your app may not let you delete it, and tell the person where it is and that they can. Change nothing else.
