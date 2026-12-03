# SPDX-FileCopyrightText: 2026 SUSE LLC
#
# SPDX-License-Identifier: GPL-2.0-only
"""Throwaway: fails only with the main Python version, passes with 3.6."""
import sys


def test_fails_only_on_the_main_python():
    """It must make the workflow fail, and show it."""
    assert sys.version_info < (3, 7)
