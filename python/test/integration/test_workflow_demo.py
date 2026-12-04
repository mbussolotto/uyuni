# SPDX-FileCopyrightText: 2026 SUSE LLC
#
# SPDX-License-Identifier: GPL-2.0-only
"""Demo: a PostgreSQL integration test that fails on purpose."""


def test_fails_on_purpose():
    """It must make the workflow fail."""
    assert 1 + 1 == 3
