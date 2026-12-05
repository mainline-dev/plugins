---
name: next
description: Claim the next Mainline story someone on the team handed to a coding agent, for the repo of this clone. Use when the person runs /mainline:next or asks to claim or take the next story handed to an agent. Do not use to work on a story the person names by ID; work-a-story is for that.
---

# Claim the next story

Someone on the team hands a story to a coding agent from its card in Mainline. This skill claims the one handed over longest ago, for the repo you are working in. Mainline records the repo in the story's history. The story stays planned, and nothing else in Mainline changes.

## 1. Find the repo

- Run `git remote get-url origin` in the project.
- If the project is not a git repository, or has no origin remote, stop and say so. Mainline finds the team's repo from the origin remote. Never type or guess a repo name instead.

## 2. Claim

- Call `claim_next_story` with the remote exactly as git printed it.
- If the tool is not available, or Mainline says the sign-in needs write access, stop. Tell the person that claiming needs write access: someone on the team allows coding agents to write in the team's settings in Mainline, then the person signs in to the Mainline server again and ticks write access.

## 3. Report, then stop

- If a story was claimed, give its short ID, its title and the repo Mainline recorded.
- If Mainline says no story is waiting, say there is nothing to claim.
- If Mainline can't find the repo, pass on what it says, including where to give the team's GitHub app access to it.
- Then stop. Do not start work on the story, and do not claim another.
