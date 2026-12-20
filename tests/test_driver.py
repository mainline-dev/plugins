"""What a step nobody has built does when a test uses it."""

import unittest

from drivers import Driver


class AStepNobodyHasBuilt(unittest.TestCase):
    def test_using_it_fails_the_test_by_the_steps_name(self):
        with self.assertRaisesRegex(AssertionError, "not built yet: the driver can't pay_by_barter"):
            Driver().pay_by_barter()

    def test_a_step_can_ask_whether_the_driver_has_it(self):
        self.assertFalse(hasattr(Driver(), "pay_by_barter"))
        self.assertTrue(hasattr(Driver(), "run_tester"))


if __name__ == "__main__":
    unittest.main()
