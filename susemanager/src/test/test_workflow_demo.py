# SPDX-FileCopyrightText: 2026 SUSE LLC
#
# SPDX-License-Identifier: GPL-2.0-only
"""Demo: a susemanager unit test that fails on purpose."""


def test_fails_on_purpose():
    """It must make the workflow fail, and show it."""
    assert 1 + 1 == 3
