# SPDX-FileCopyrightText: 2026 SUSE LLC
#
# SPDX-License-Identifier: GPL-2.0-only
"""Demo: a passing spacecmd unit test, to see the checks start only when the pull request is ready."""


def test_passes():
    """It must pass."""
    assert 1 + 1 == 2
