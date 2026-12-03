/*
 * SPDX-FileCopyrightText: 2026 SUSE LLC
 *
 * SPDX-License-Identifier: GPL-2.0-only
 */
package com.redhat.rhn.domain.org;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

/** Throwaway: a failing assertion and an exception, to see how the workflow shows them. */
public class WorkflowCheckTest {

    @Test
    public void failsOnPurpose() {
        assertEquals(3, 1 + 1, "this failure is on purpose");
    }

    @Test
    public void errorsOnPurpose() {
        throw new IllegalStateException("this error is on purpose");
    }
}
