---
name: work-with-specialists
description: Work one Mainline story through its specialists in Claude Code or Codex, one scenario at a time, where a tester, a builder, a reviewer and a refactorer each run in a container on a job Mainline makes. Use instead of work-a-story when Mainline's get_job tool is available and the team has set up this repo for coding agents, or when the person asks for the specialists. Do not use when get_job is not available.
---

# Work a story with specialists

You coordinate, and by default you build. The tester writes each acceptance test first, without seeing the code. Once that test has been seen to fail, you write the code and its unit tests yourself. A team can set up a builder of its own to build instead. A script, `mainline-cycle`, holds the rules: it sees each test fail before anything is built, runs the linter and the suite, and makes each commit. While a story is being worked you can't edit the checkout until the tester's test fails, and you can never edit the acceptance tests. If the script stops, do what it says. Never work round it.

The script is `"${CLAUDE_PLUGIN_ROOT}/scripts/mainline-cycle"`. If that path still begins with a dollar sign where you read this, you are in Codex: the script is `scripts/mainline-cycle` in the plugin's own folder, two folders above this skill's folder. Write its full path, without quotes, wherever this page says `mainline-cycle`, and run each step as a plain command, with nothing before or after it, so Codex's rules can tell which step it is. If you find no script there, use work-a-story.

Each specialist run is paid for with the developer's own API key. Follow what they have said about cost, and tell them what each run cost.

## 1. Begin

1. Find the story and check its scenarios as `work-a-story` describes in its first two parts. It must be active, and yours: `start_story` starts it if the person has asked you to. A story handed to a coding agent is claimed and started as `work-a-story` describes.
2. Read the repo's own instructions for two things: the command that lints it, and where migrations are kept. The command that runs the whole suite comes from Mainline, in step 3, when the team has given it. If the linter has a way to correct what it safely can, use that. Ask the person for any you can't find. Never guess the suite command.
3. Call `get_job` for the tester on the first scenario, with the output of `git remote get-url origin`. If Mainline refuses, pass on what it says and stop. The job's `suite` says how the repo runs its suite: `command`, and `report`, where the run leaves its JUnit report. Use both exactly as they are. If the job has no `suite`, find them in the repo's own instructions, or ask the person.
4. Save the job unchanged to a file outside the checkout, in a folder Docker can see.
5. Run `mainline-cycle start JOB --suite "COMMAND" --lint "COMMAND" --migrations PATH`. Add `--reports "PATHS"`, the JUnit reports the suite writes, such as `"tmp/junit/*.xml"`, or the folder they go in. You need them to build a scenario yourself: `green` passes only when the report shows that the tester's test ran and passed. What failed is read from them too. Without them it is read from minitest's summary, or failing that from the end of the output, and only a builder of the team's own can turn a scenario green. The person is asked to confirm these. Leave out `--lint` or `--migrations` only if the repo has none.

A suite can outlast a foreground command, so run these steps in the background and wait for them to end.

## 2. Each scenario, in order

1. **Red.** Run `mainline-cycle red TESTER_JOB`. Read the failure. It must fail because the behaviour is missing. If the test is broken instead, such as by a typo or broken setup, send it back: call `get_job` again for the same scenario, since a job records one run only, save it, and run `mainline-cycle red TESTER_JOB --broken`. The tester is given the failure and corrects its test. If the script says the test never ran, do the same without `--broken`. If it is still broken after two corrections, stop and show the person the failure. `red` without `--broken` throws the test away and has another written. If the tester says the scenario can't be tested, stop and tell the person why.
2. **Green.** Build it yourself. Write a unit test before each piece of code, see it fail, then write the code. Run the tests yourself as you go. Then run `mainline-cycle green`, with no job: it runs the linter and the suite on what you changed, and reads the suite's report for the tester's test. If any of them refuses, change the code and run it again. Never change what the suite runs to get past it. Only when the person asks for the team's own builder, call `get_job` for the builder on the same scenario, save it, and run `mainline-cycle green BUILDER_JOB`: the builder is given the failure, and if it still fails you run it again.
3. **A migration** is never run until the person agrees. Show it to them. If they agree, run `mainline-cycle agree`. If not, change it and run `green` again, or with a builder run `green` again with their reason after `--say`.
4. **An older acceptance test breaks.** If the change makes an older acceptance test fail, the script stops and shows it beside the scenario. Only the person can say which is wrong: the older test is out of date, the scenario is wrong, or the build is. Show them both, ask, and change nothing until they answer. If they say both are right, run `mainline-cycle wrong build`, then build again: a builder is given the failure, and it counts as one of its three tries. If they say the older test is right and the scenario isn't, run `mainline-cycle wrong scenario`: it tells Mainline, naming the test, and drops the scenario's work once Mainline has it. Agents then skip that scenario until someone changes it in Mainline, so go on to the next one. If they say the older test is out of date, run `mainline-cycle wrong test`: it tells Mainline and keeps the work. For each test it names, call `get_job` for the tester on the same scenario with that test as `old_test`, save the job, and run `mainline-cycle update JOB`. The tester changes that one test, and anything more is taken back. After the last one it runs the linter and the suite, and you commit as usual. Never edit the older test yourself.
5. **A builder's third try** is its last: the script stops. Show the person the failure and ask what they want: three more tries, the scenario started afresh, or to take over by hand.
6. **Commit.** Run `mainline-cycle commit --message "MESSAGE"`. Follow the repo's style for messages. The script adds the story's ID.
7. **Push** the way the team's play says. Mainline sends the team's play with the story, under `plays` in what `get_story` and `start_story` return. Follow its `instructions` for when to push and what to do when trunk goes red. Call `get_story` again just before each push and follow the play as it is then: a team can change a setting while you work. If the person tells you otherwise, do as they say. If the answer carries no play, do not push unless the person has told you to. When trunk has moved since your last commit, run `mainline-cycle rebase` before pushing, never `git rebase` or `git pull` yourself: the cycle stops at a commit it didn't make. It rebases the story's commits onto trunk, runs the linter and the whole suite on the result, and carries on from the rebased commits. If it stops at a conflict or a failure, the checkout is as it was: show the person what it says and ask what to do.

Just before every specialist run, call `record_run_start` with the specialist and the scenario it runs on, or the refactoring it makes. After the run, call `record_run` with its outcome alone. The launcher has already told Mainline what the run cost, its model and the files it left, so leave those out. For a run that updates an older test, also give both calls that test as `old_test`, named as it was for `get_job`. Its outcome is `brought_in_line` if that test passes when the suite runs, or `still_failing` if it doesn't. If the launcher says the run was not recorded, tell the person, and send the figures on the last line of its output yourself. Never send files: only the launcher says which files a run left. The story's history then shows each run as it starts and ends.

When you build a scenario yourself, record that as the builder's job with `done_by` set to `agent`: `record_run_start` just before you begin, and `record_run` with `green` once `mainline-cycle green` passes.

When something goes wrong, call `leave_note` with what kind of thing it was and why, then carry on. That means a tester's test that failed for the wrong reason, a suite or pipeline your change broke, a specialist's run that was stopped, or a question the person had to answer. Use the same words for the same kind of thing. Leave a note each time it happens, even if it has happened before, so the team can see what keeps happening. Write about the work, and name no person. If the tool is not available, carry on without it.

Whenever you stop to ask the person something, such as a migration to agree, an older acceptance test the change broke, the third try failing, a scenario that can't be tested or which refactorings to make, first call `wait_for_person` with what you need to know and why you stopped. The story's history shows the agent is waiting, and the person can answer there or here. If they answer here, call `resume_work` before you carry on, so that Mainline stops showing the question. If they say they answered in Mainline, call `get_story`: their answer is under `answer_to_you`, and the question is already cleared. If `resume_work` is not available, carry on without it.

With a builder, use `--say` only for what the person has told you. Don't send the builder your own design.

## 3. The whole story

By default a team has no reviewer and no refactorer, and Mainline refuses a job for a specialist the team hasn't set up. Then skip the step that needs it. When the last scenario is committed:

1. Call `get_job` for the reviewer, then for the refactorer, each with every commit of the story in order. Run `mainline-cycle review JOB` and `mainline-cycle suggest JOB`.
2. Show the person what both found, together, and ask which refactorings to make. They can pick several or none.
3. For each one picked, call `get_job` for the refactorer with the step `do`, run `mainline-cycle tidy JOB NUMBER`, then commit it on its own.
4. Once the commits are pushed, record the heads-ups with `record_heads_ups` and the refactorings not picked with `record_refactorings_for_later`. Push them as the team's play says, as in part 2.

## 4. Finish

Run `mainline-cycle stop`, which the person is asked to confirm. Then use `prepare-walkthrough`. Never mark a scenario done or a story released: people do that in Mainline.
