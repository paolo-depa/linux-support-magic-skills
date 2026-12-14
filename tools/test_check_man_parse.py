#!/usr/bin/env python3
"""Tests for tools/check-man's parse_unit around leading option wrappers.

The tool is loaded as tools/test_man.py loads it, so no subprocess is needed.
Every case here is pure parsing and touches no network and no report folder.
"""

import importlib.machinery
import importlib.util
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
loader = importlib.machinery.SourceFileLoader("check_man_parse", str(HERE / "check-man"))
spec = importlib.util.spec_from_loader(loader.name, loader)
man = importlib.util.module_from_spec(spec)
loader.exec_module(man)


class EnvWrapperTest(unittest.TestCase):
    """`env` options that take an argument must not become the tool name."""

    def unit(self, command):
        unit = man.parse_unit(command)
        self.assertIsNotNone(unit, command)
        return unit

    def test_env_unset_names_the_wrapped_tool(self):
        # Shape of a real row: the variable name after -u is an argument.
        unit = self.unit("env -u DEBUGINFOD_URLS readelf -h")
        self.assertEqual(unit.tool, "readelf", unit)
        self.assertEqual(unit.flags, ["-h"], unit)

    def test_env_ignore_environment_names_the_wrapped_tool(self):
        # -i takes no argument, so the next word is already the tool.
        unit = self.unit("env -i readelf -h")
        self.assertEqual(unit.tool, "readelf", unit)
        self.assertEqual(unit.flags, ["-h"], unit)

    def test_env_assignment_names_the_wrapped_tool(self):
        # Regression guard: the NAME=value form was already handled.
        unit = self.unit("env DEBUGINFOD_URLS= readelf -h")
        self.assertEqual(unit.tool, "readelf", unit)
        self.assertEqual(unit.flags, ["-h"], unit)


class SudoWrapperTest(unittest.TestCase):
    """Regression guard for the `sudo` wrapper, which keeps its own handling."""

    def test_sudo_user_option_names_the_wrapped_tool(self):
        unit = man.parse_unit("sudo -u root readelf -h")
        self.assertIsNotNone(unit, "sudo -u root readelf -h")
        self.assertEqual(unit.tool, "readelf", unit)
        self.assertEqual(unit.flags, ["-h"], unit)


if __name__ == "__main__":
    unittest.main()
