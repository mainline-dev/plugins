---
name: recover
description: Get an existing codebase's tests fit for Mainline. Runs the suite several times to sort passing, failing and flaky tests, quarantines the flaky ones, repairs them one at a time, and works through the bar a repo must clear before coding agents may work it. Use when the person asks to recover a repo, fix flaky or failing tests, quarantine a test, or get a repo ready for Mainline. Do not use to build a story, or while a story is being worked in this checkout.
---

# Recover a codebase's tests

A repo clears Mainline's bar when one command runs its whole suite and the result can be trusted. This skill gets it there. It changes tests, test setup and the pipeline, and never what the application does. Building new behaviour comes after, with the repo's main play.

Five rules hold throughout:

- **Never change application code to make a test pass.** If the application is at fault, that is a finding for the person.
- **Never wait a fixed time in a test.** Wait for something definite, by a signal or by polling, with a time limit that fails the test.
- **Never weaken or delete a test to get a pass.** Only the person can say a test should go.
- **One repair, one commit.** Never mix a repair with other work.
- **Ask before you push, change the pipeline or change a setting on GitHub.** Say what will change.

## 1. Check it's safe to start

- If a story is being worked in this checkout, stop. Finish or stop that story first. Never use this skill to get round a cycle that has stopped.
- If there are changes not committed, ask what to do with them.
- Find the command that runs the whole suite, in the repo's instructions or its pipeline. Show it to the person and run it only once they confirm it. If there is none, ask how they run their tests.
- Check what the tests connect to. If it could be a live database or a real service, stop and ask.

## 2. Measure before changing anything

- Run the whole suite once and time it. Then run it four more times on the same commit. If five runs would take over half an hour, ask how many to do.
- Never run two suites at once if they share a database, a port or files.
- Use the JUnit reports if the suite writes them. If it doesn't, read the output, and make the report the first thing you fix in step 3.
- Sort every test by what it did:

| Kind | What it did on the same commit |
|---|---|
| Healthy | Passed every time |
| Failing | Failed every time |
| Flaky | Passed at least once and failed at least once |
| Not run | Skipped, or missing from the report |

- Five clean runs don't prove there is no flaky test. Ask the person which tests they have seen fail by chance, and look at the pipeline's history if you can. A test known to have failed and passed on the same commit is flaky, whatever these runs say.
- Show the person the counts, the suite's time, and the failing and flaky tests by name. Agree the order of work.

## 3. Make the result one a machine can read

Fix only what's missing:

1. One command runs the whole suite without stopping for input.
2. It exits non-zero when any test fails, and zero only when all pass.
3. It writes a JUnit report naming each test, on every run. Mainline's docs have a page on JUnit reports, by language.

## 4. Quarantine the flaky tests

A flaky test teaches people to ignore a red build, so take it out of the main suite at once. It isn't fixed, only set aside.

- If you can repair the test now, before anyone pushes other work, skip quarantine and go to step 5.
- Quarantine a test only once you have seen it both fail and pass on the same commit. A test that always fails is not flaky: see step 6.
- Mark it with the test framework's own tag or group. Leave the rest of the test as it is.
- Have the main suite leave out that tag. Give the quarantined tests a command of their own, and with the person's agreement a pipeline job that doesn't block a deploy.
- List each one in `QUARANTINE.md` at the root of the repo: the test, the date, how it failed, what it checks and the suspected cause. Name no person.
- **The limit is 8 tests or 7 days, whichever comes first.** At the limit, tell the person that the repo needs repairs before new work.
- While a test is in quarantine, nothing checks what it covered. Say so for each one.

## 5. Repair them one at a time

Start with the test that guards what matters most to the person. Work on a branch from the latest trunk, so nobody's unfinished work goes out with a repair.

1. **Find the cause.** Look for a test that reads before the work is done, data left by another test, a dependence on order, the clock, a real service, or something left open. A test that waits for something already on the page isn't waiting at all. Read the application code it exercises too, to be sure the application isn't at fault.
2. **Make it fail on demand.** Slow the step you suspect, fix the order or set the clock, in a throwaway copy. Run the old test there first: if it still passes, the fault is in the wrong place or your guess is wrong. Until you can make it fail, you have a guess, not a cause. If you can't after a fair try, say so and move on to the next test.
3. **Repair the test.** Change that test and its helpers only. Wait for something that only the finished work can produce. It must check as much as it did before.
4. **Prove the repair,** and show the person each result:
   - it passes with the cause from step 2 still in place
   - it passes 20 times in a row, and in the whole suite
   - it still fails when what it checks is broken, each way it could break: the work isn't done, and the page says it's done when it isn't. Break those in the throwaway copy, never in the checkout
5. **Bring it back.** Remove the tag and its line in `QUARANTINE.md`, run the main suite, and commit.

If the cause is in the application, such as a save that can really be lost, leave the test in quarantine. Tell the person what goes wrong and how you made it happen. That is a story for them to add, not a test to bend.

In a repo already set up for coding agents, Mainline's pipeline check refuses a changed acceptance test on a story an agent started. A repair belongs to no story, so leave story IDs out of its commit message.

## 6. Settle the failing tests

For each test that always fails, say which of these it looks like and why, then ask. Change nothing until they answer.

| It looks like | What happens |
|---|---|
| The test is out of date | Update it to what the application should do now, in the person's words |
| The application is wrong | A story for the person to add |
| The setup is missing something | Fix the setup |
| Nobody needs it | The person says it should go |

## 7. Suggest a test strategy

- Ask the person for the few things that must never break. For each, find the test that would fail if it did, and name it. Where there is none, say so.
- Say what kinds of test the repo has, roughly how many of each, and where the time goes.
- Suggest the cheapest kind of test that would prove each gap, and which of the team's plays fits. This is advice: write no new tests here.

## 8. Clear the bar, then stop

The bar has six points. The first four are the suite's: it runs unattended, its exit code can be trusted, it writes a report, and it passes on trunk. The other two are GitHub's: the pipeline runs the suite on every push to trunk, and trunk takes direct pushes.

- Ask the person to open the repo's setup in Mainline. Once the suite command is saved there, the page gives them a command to run in their own checkout, which checks the suite's four points and tells Mainline. It carries a pass that lasts an hour, so they run it themselves and don't paste it to you.
- Then they check the repo against the bar on the same page. You can't see the result from here, so ask them for any point that failed and work on that.
- Trunk taking direct pushes is the team's decision. Explain it and let them change it.
- Finish with a short report: the counts before and after, the suite's time before and after, each test repaired and its cause, what is still in quarantine and since when, what the application gets wrong, and the points of the bar still to clear.

Then stop. Don't start a story.
