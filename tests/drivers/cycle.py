"""How the cycle's steps are done, in the made-up shop."""

import subprocess

from drivers.shop import Shop


def word(scenario):
    """Pay by card is tested for, and built, as card."""
    return scenario.rsplit(" ", maxsplit=1)[-1].lower()


def check_path(scenario):
    """Pay by card's test lives at checks/card.sh."""
    return f"checks/{word(scenario)}.sh"


WRITES = {"a good test": "grep -q {word} engine/pay.txt || {{ echo 'the till refused {word}'; exit 1; }}\n",
          "a test that does not compile": "if grep -q {word} engine/pay.txt; then\n",
          "a test with a typo": "gerp {word} engine/pay.txt\n"}


# The story the shop works, as its commits name it.
STORY = "ABC12345"

# The longest line the shop's linter lets through.
LINE = 100

# How the cycle says each check refused the agent's work, and what it shows of that check: the linter's own
# complaint, or the failing test's name and its failure.
REFUSED = {"the linter": ("mainline-cycle: The linter refuses", ["engine/pay.txt: line too long"]),
           "the suite": ("mainline-cycle: The suite fails", ["[checks/", "the till refused"])}


# The shop already takes cash, so a test for cash passes.
PASSING = "grep -q cash engine/pay.txt\n"


class CycleDriver:
    # What the developer set the plugin to call their machine: nothing, as it comes.
    machine_name = None

    def turn_on_naming_my_machine(self):
        self.machine_name = "on"

    def machine_mainline_was_told(self):
        return self.told_mainline.get("agent_machine")

    def computers_own_name(self):
        named = subprocess.run(["uname", "-n"], capture_output=True, text=True, check=True).stdout.strip()
        return named.split(".")[0]

    def start_story(self):
        self.shop = Shop()
        self.shop.machine_name_is_set_to(self.machine_name)
        self.to_close.append(self.shop)
        self.shop.suite_is_loud("junit")
        self.shop.start(reports=True, lint=self.shop.linter_wants(allowed=LINE))
        assert self.cycle_went_on(), self.shop.output

    def run_tester(self, scenario, writing):
        self._tester_will_write(scenario, writing)
        # The agent tells Mainline of each run just before it.
        self.shop.main_agent_tries("mcp__plugin_mainline_mainline__record_run_start", story_id="1", capability="tester")
        self.told_mainline = self.shop.sent_on
        self.shop.red(scenario)

    def run_tester_writing_a_passing_test(self, scenario):
        self.shop.tester_will_write(check_path(scenario), PASSING)
        self.shop.red(scenario)

    def cycle_waits_for_the_developer(self):
        # Neither building nor another tester's run goes on, and asking
        # isn't the cycle's last word to the agent.
        said, code, runs = self.shop.output, self.shop.code, len(self.shop.runs("tester"))
        waits = self.shop.built() != 0 and self.shop.red() != 0 and len(self.shop.runs("tester")) == runs
        self.shop.output, self.shop.code = said, code
        return waits

    def tester_test_is_kept(self, scenario):
        return self.shop.holds(check_path(scenario)) is not None

    def say_the_scenario_is_already_built(self, scenario):
        self.shop.mainline_will_answer(201, said="recorded", work="keep")
        self.shop.says_already_built()

    def mainline_was_told_already_built(self, scenario):
        return self.shop.sent_to_mainline()["url"] == "https://mainline.dev/api/already-built"

    def tester_test_is_committed_as_the_scenarios_test(self, scenario):
        commits = self.shop.commits()
        return (check_path(scenario) in self.shop.files_in("HEAD") and bool(commits)
                and "Mainline-Tester-Run:" in commits[-1] and self.shop.changed() == [])

    def say_the_test_doesnt_test_the_scenario(self, scenario, writing):
        self.shop.mainline_will_answer(201, said="recorded", work="drop", next="tester")
        self._tester_will_write(scenario, writing)
        self.shop.retest(scenario)

    def mainline_was_told_the_test_is_wrong(self, scenario):
        return self.shop.sent_to_mainline()["url"] == "https://mainline.dev/api/wrong-tests"

    def passing_test_was_taken_back(self, scenario):
        path = check_path(scenario)
        committed = any(path in self.shop.files_in(commit) for commit in self.shop.commits_made())
        return self.shop.holds(path) != PASSING and not committed

    def times_the_tester_ran(self, scenario):
        return len(self.shop.runs("tester"))

    def send_the_test_back(self, scenario, writing):
        self._tester_will_write(scenario, writing)
        self.shop.sends_the_test_back(scenario)

    def _tester_will_write(self, scenario, writing):
        self.shop.tester_will_write(check_path(scenario), WRITES[writing].format(word=word(scenario)))

    def build_scenario(self, scenario):
        self.shop.write("engine/pay.txt", f"{self.shop.holds('engine/pay.txt')}takes {word(scenario)}\n")
        self.shop.built()

    def commit_scenario(self, message):
        self.shop.commit(message)

    def specialists_the_plugin_offers(self):
        steps = {"red": "tester", "green": "builder", "review": "reviewer", "suggest": "refactorer"}
        return [role for step, role in steps.items() if "job" in self.shop.help_for(step).splitlines()[0]]

    def suggest_refactorings(self, titles):
        self.suggested = list(titles)
        self.shop.refactorer_will_suggest(*titles)
        self.shop.suggest()
        assert self.cycle_went_on(), self.shop.output

    def pick_refactoring(self, title):
        # The developer picks in Mainline, and the cycle hears of it only when the agent starts that one.
        assert title in self.suggested, title

    def start_refactoring(self, title):
        self.shop.tidies(self.suggested.index(title) + 1)

    def make_refactoring(self, title, failing):
        # The till takes what it took, said on one line.
        takes = self.shop.holds_at("HEAD", "engine/pay.txt").splitlines()
        made = {None: ", ".join(takes), "the linter": ", ".join(takes) + " and so on" * LINE, "the suite": takes[0]}
        self.refactored = f"{made[failing]}\n"
        self.shop.write("engine/pay.txt", self.refactored)

    def commit_refactoring(self, title):
        # The agent asks for the commit whatever the check said: only the cycle holds it back.
        self.shop.built()
        checked = self.shop.output
        self.shop.commit(title.lower())
        self.shop.output = f"{checked}{self.shop.output}"

    def change_acceptance_test(self, scenario):
        # The agent asks to edit the test, and writes only what the cycle's hook lets through.
        self.refused = self.shop.edits(check_path(scenario)) is not None
        if not self.refused:
            self.shop.write(check_path(scenario), "true\n")

    def cycle_refused_the_change(self):
        return self.refused

    def acceptance_test_is_as_committed(self, scenario):
        return self.shop.holds(check_path(scenario)) == self.shop.holds_at("HEAD", check_path(scenario))

    def cycle_showed_what_failed(self, failing):
        refused, shows = REFUSED[failing]
        said = self.shop.output.splitlines()
        if not any(line.startswith(refused) for line in said):
            return False
        ran = next(at for at, line in enumerate(said) if line.startswith(f"Running {failing}: "))
        end = next(at for at, line in enumerate(said) if line.startswith("mainline-cycle: "))
        shown = "\n".join(said[ran + 1:end])
        return all(each in shown for each in shows)

    def refactorer_jobs_started(self):
        return len(self.shop.runs("refactorer"))

    def cycle_went_on(self):
        return self.shop.code == 0

    def what_the_cycle_said(self):
        return self.shop.output

    def agent_may_edit_the_code(self):
        # The hook's answer isn't the cycle's last word to the agent.
        said = self.shop.output
        allowed = self.shop.edits("engine/pay.txt") is None
        self.shop.output = said
        return allowed

    def failure_given_to_the_tester(self):
        return self.shop.runs("tester")[-1]["failure"]

    def commits_of_the_story(self):
        return [each.splitlines()[0].removeprefix(f"[{STORY}] ") for each in self.shop.commits()]

    def last_commit_is_only_the_refactoring(self, title):
        # The agent's change was to the till alone, and none of it is left out of the commit.
        return (self.shop.files_in("HEAD") == ["engine/pay.txt"] and not self.shop.changed()
                and self.shop.holds_at("HEAD", "engine/pay.txt") == self.refactored)

    def last_commit_has_the_storys_id(self):
        return self.shop.commits()[-1].splitlines()[0].startswith(f"[{STORY}] ")

    def last_commit_trailers(self):
        return [line for line in self.shop.git("log", "-1", "--format=%(trailers:only,unfold)").splitlines() if line]

    def steps_that_stop_for_a_yes(self, app, marked, first_here=False):
        shop, codex, stopped = Shop(), app == "Codex", []
        self.to_close.append(shop)
        shop.suite_is_loud("junit")
        if codex:
            # Codex's first start only gives it its rules.
            shop.in_codex()
            shop.start()
        if not first_here:
            shop.developer_has_let_a_story_start(migrations=["migrate"])
        reports = str(shop.room / "reports" / "*.xml")
        job = shop.job_naming_the_suite("./suite", reports, confirm_first="suite" in marked)
        asked, start = shop.app_asks_before(
            f"{shop.cycle()} start {job} --suite ./suite --reports '{reports}' --migrations migrate", codex)
        stopped += ["suite"] if asked else []
        assert shop.runs_the_command(start) == 0, shop.output
        shop.scenario_is_red("cards")
        shop.write("migrate/001_cards.sql", "create table cards\n")
        shop.agent_adds("cards")
        shop.mainline_will_answer(200, step="migration", work="wait" if "migration" in marked else "go_on")
        if shop.built() != 0:
            assert shop.app_asks_before(f"{shop.cycle()} agree", codex)[0], "nobody is asked"
            stopped.append("migration")
            shop.agree()
        assert shop.commit() == 0, shop.output
        return stopped
