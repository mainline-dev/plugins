"""How the steps in tests/dsl do their work. The tester can't read this
folder, so what is here is the coding agent's to write."""

from drivers.cycle import CycleDriver
from drivers.plugins_repo import PluginsRepoDriver


class Driver(CycleDriver, PluginsRepoDriver):
    def __init__(self):
        self.to_close = []

    def close(self):
        for each in self.to_close:
            each.close()

    def __getattr__(self, step):
        """A step nobody has built fails its test by name, so the failure says
        what is missing."""
        if step.startswith("_"):
            raise AttributeError(step)
        raise AssertionError(f"not built yet: the driver can't {step}")
