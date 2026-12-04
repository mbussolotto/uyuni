# SPDX-FileCopyrightText: 2026 SUSE LLC
#
# SPDX-License-Identifier: GPL-2.0-only
"""Demo of the label: a passing test that black does not reformat."""


def test_passes():
    """It must pass."""
    x = 1
    y = 2
    assert x + 1 == y
