"""What every acceptance test of this repo starts from. A test file in
tests/acceptance has one class for its story, which takes Scenario and the
steps it needs from tests/dsl:

    from dsl.cycle import CycleDSL
    from dsl.scenario import Scenario


    class ABrokenTestGoesBack(CycleDSL, Scenario):
        def test_the_test_doesnt_compile(self):
            ...

Each test is named after its scenario. A step in tests/dsl says what happens
in the words of the story, and hands the work to the driver method of the same
name. A new step does the same, even though its driver method isn't there yet:
the test then fails, saying the driver can't do it. Never import a driver."""

import unittest

from drivers import Driver


class Scenario(unittest.TestCase):
    """One scenario, with a driver of its own that is cleared away after it."""

    def setUp(self):
        self.driver = Driver()
        self.addCleanup(self.driver.close)
