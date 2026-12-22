"""Mainline story: a team's specialists are the tester, the refactorer and
security."""

from dsl.cycle import CycleDSL
from dsl.scenario import Scenario


class ATeamsSpecialistsAreTheTesterTheRefactorerAndSecurity(CycleDSL, Scenario):
    def test_the_cycle_builds_with_the_coding_agent_only(self):
        self.start_story()
        self.run_tester(writing="a good test")
        self.assertTrue(self.agent_may_edit_the_code())

        self.build_scenario()

        self.assertTrue(self.cycle_went_on())
        self.assertNotIn("builder", self.specialists_the_plugin_offers())
