"""What the tester can learn from the files it may read. A DSL step can do
work of its own only with what its file imports, so those files import the
DSL and nothing else. The launcher hides the drivers and the code."""

import ast
import pathlib

FOLDERS = ("tests/acceptance", "tests/dsl")
ALLOWED = {"dsl", "unittest"}
# The one file that opens the driver, by its name alone.
OPENS_THE_DRIVER = ("tests/dsl/scenario.py", "drivers")


def imported(tree):
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            yield from (each.name for each in node.names)
        elif isinstance(node, ast.ImportFrom):
            yield "." * node.level + (node.module or "")


def behind_the_dsl(top):
    """Each import in those files that isn't the DSL's."""
    found = []
    for path in sorted(path for folder in FOLDERS for path in (pathlib.Path(top) / folder).rglob("*.py")):
        name = path.relative_to(top).as_posix()
        for module in imported(ast.parse(path.read_text())):
            if module.split(".")[0] not in ALLOWED and (name, module) != OPENS_THE_DRIVER:
                found.append(f"{name} imports {module}")
    return found
