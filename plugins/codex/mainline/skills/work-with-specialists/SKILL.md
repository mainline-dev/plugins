---
name: work-with-specialists
description: Work one Mainline story through its specialists in Claude Code, one scenario at a time, where a tester, a builder, a reviewer and a refactorer each run in a container on a job Mainline makes. Use instead of work-a-story when Mainline's get_job tool is available and the team has set up this repo for coding agents, or when the person asks for the specialists. Do not use in Codex, or when get_job is not available.
---

# Work a story with specialists

You coordinate. The specialists write the tests and the code, and a script, `mainline-cycle`, holds the rules: it sees each test fail before the builder starts, runs the linter and the suite, counts the builder's tries and makes each commit. While a story is being worked, you can't edit the checkout. If the script stops, do what it says. Never work round it.

The script is `"${CLAUDE_PLUGIN_ROOT}/scripts/mainline-cycle"`. Write that path in full wherever this page says `mainline-cycle`. If it still begins with a dollar sign where you read this, you are not in Claude Code: use work-a-story.

Each specialist run is paid for with the developer's own API key. Follow what they have said about cost, and tell them what each run cost.

## 1. Begin

1. Find the story and check its scenarios as `work-a-story` describes in its first two parts. It must be active, and yours: `start_story` starts it if the person has asked you to.
2. Read the repo's own instructions for three things: the command that runs the whole suite, the command that lints it, and where migrations are kept. If the linter has a way to correct what it safely can, use that. Ask the person for any you can't find. Never guess the suite command.
3. Call `get_job` for the tester on the first scenario, with the output of `git remote get-url origin`. If Mainline refuses, pass on what it says and stop.
4. Save the job unchanged to a file outside the checkout, in a folder Docker can see.
5. Run `mainline-cycle start JOB --suite "COMMAND" --lint "COMMAND" --migrations PATH`. If the suite can write JUnit reports, add `--reports "PATHS"`, such as `"tmp/junit/*.xml"`: what failed is then read from them. Without them it is read from minitest's summary, or failing that from the end of the output. The person is asked to confirm these. Leave out `--lint` or `--migrations` only if the repo has none.

A suite can outlast a foreground command, so run these steps in the background and wait for them to end.

## 2. Each scenario, in order

1. **Red.** Run `mainline-cycle red TESTER_JOB`. Read the failure. It must fail because the behaviour is missing. For a typo or broken setup, run `red` again: that test is thrown away and the tester starts afresh. If the tester says the scenario can't be tested, stop and tell the person why.
2. **Green.** Call `get_job` for the builder on the same scenario, save it, and run `mainline-cycle green BUILDER_JOB`. The builder is given the failure. If it still fails, run it again.
3. **A migration** is never run until the person agrees. Show it to them. If they agree, run `mainline-cycle agree`. If not, run `green` again with their reason after `--say`.
4. **After the third try** the script stops. Show the person the failure and ask what they want: three more tries, the scenario started afresh, or to take over by hand.
5. **Commit.** Run `mainline-cycle commit --message "MESSAGE"`. Follow the repo's style for messages. The script adds the story's ID.

Just before every specialist run, call `record_run_start` with the specialist and the scenario it runs on, or the refactoring it makes. After the run, call `record_run` with the figures on the last line of its output. The story's history then shows each run as it starts and ends.

Whenever you stop to ask the person something, such as a migration to agree, the third try failing, a scenario that can't be tested or which refactorings to make, first call `wait_for_person` with what you need to know and why you stopped. The story's history shows the agent is waiting, and the person can answer there or here.

Use `--say` only for what the person has told you. Don't send the builder your own design.

## 3. The whole story

When the last scenario is committed:

1. Call `get_job` for the reviewer, then for the refactorer, each with every commit of the story in order. Run `mainline-cycle review JOB` and `mainline-cycle suggest JOB`.
2. Show the person what both found, together, and ask which refactorings to make. They can pick several or none.
3. For each one picked, call `get_job` for the refactorer with the step `do`, run `mainline-cycle tidy JOB NUMBER`, then commit it on its own.
4. Once the commits are pushed, record the heads-ups with `record_heads_ups` and the refactorings not picked with `record_refactorings_for_later`. Push only if the person has told you to.

## 4. Finish

Run `mainline-cycle stop`, which the person is asked to confirm. Then use `prepare-walkthrough`. Never mark a scenario done or a story released: people do that in Mainline.
