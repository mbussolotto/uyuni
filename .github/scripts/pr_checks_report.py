#!/usr/bin/python3

# SPDX-FileCopyrightText: 2026 SUSE LLC
#
# SPDX-License-Identifier: Apache-2.0

"""Comment on a pull request with the result of its test workflows, once they have all finished.

Usage: pr_checks_report.py REPOSITORY HEAD_OWNER HEAD_BRANCH HEAD_SHA

It never runs code of the pull request: it only reads the GitHub API.
"""

import json
import os
import subprocess
import sys

WORKFLOWS = [
    "Java unit tests with PostgreSQL",
    "Python backend unit tests with PostgreSQL",
    "Schema migration tests with PostgreSQL",
    "Schema migration tests with PostgreSQL for reportdb",
    "spacecmd unit tests",
    "susemanager unit tests",
]
MARKER = "<!-- uyuni-pr-checks-report -->"
MAX_FAILURES = 10
ICONS = {
    "success": "✅ passed",
    "failure": "❌ failed",
    "cancelled": "⚪ cancelled",
    "timed_out": "❌ timed out",
}


def gh(*args, **kwargs):
    """Run the GitHub CLI and return its standard output"""
    result = subprocess.run(
        ["gh", *args], check=True, capture_output=True, text=True, **kwargs
    )
    return result.stdout


def api(path, *args):
    """Read a JSON document from the GitHub API"""
    return json.loads(gh("api", path, *args))


def find_pull_request(repo, owner, branch, sha):
    """The open pull request with this head: GitHub leaves the list of the run empty for forks"""
    pulls = api(f"repos/{repo}/pulls?head={owner}:{branch}&state=open&per_page=100")
    for pull in pulls:
        if pull["head"]["sha"] == sha:
            return pull
    return None


def latest_runs(repo, sha):
    """The most recent run of each test workflow for the commit"""
    path = f"repos/{repo}/actions/runs?head_sha={sha}&event=pull_request&per_page=100"
    runs = api(path)["workflow_runs"]
    latest = {}
    for run in sorted(runs, key=lambda r: r["created_at"]):
        if run["name"] in WORKFLOWS:
            latest[run["name"]] = run
    return latest


def failed_tests(repo, run):
    """The failures that the workflow wrote as annotations, without the generic ones"""
    messages = []
    run_id = run["id"]
    for job in api(f"repos/{repo}/actions/runs/{run_id}/jobs")["jobs"]:
        if job["conclusion"] != "failure":
            continue
        job_id = job["id"]
        for note in api(f"repos/{repo}/check-runs/{job_id}/annotations?per_page=50"):
            text = " ".join(note["message"].split())
            if (
                note["annotation_level"] == "failure"
                and note.get("title")
                and not text.startswith("Process completed")
            ):
                messages.append(text)
    return messages


def code(text):
    """Text as inline code: a test name or a message cannot add markdown, links or mentions"""
    return "`" + text.replace("`", "'")[:300] + "`"


def build_report(repo, pull, runs):
    commit = pull["head"]["sha"][:9]
    lines = [
        MARKER,
        "## Test results",
        "",
        f"Commit {commit}",
        "",
        "| Check | Result | Run |",
        "| --- | --- | --- |",
    ]
    details = []
    for name in WORKFLOWS:
        run = runs.get(name)
        if run is None:
            continue
        result = ICONS.get(run["conclusion"], run["conclusion"])
        url = run["html_url"]
        lines.append(f"| {name} | {result} | [run]({url}) |")
        if run["conclusion"] == "failure":
            messages = failed_tests(repo, run)
            if messages:
                details.append(f"**{name}**")
                details.append("")
                details += [f"- {code(message)}" for message in messages[:MAX_FAILURES]]
                if len(messages) > MAX_FAILURES:
                    details.append(
                        f"- and {len(messages) - MAX_FAILURES} more, see the run"
                    )
                details.append("")
    skipped = [name for name in WORKFLOWS if name not in runs]
    if skipped:
        lines += ["", "Not started for this pull request: " + ", ".join(skipped) + "."]
    if details:
        lines += ["", "Failed tests:", ""] + details
    return "\n".join(lines).rstrip() + "\n"


def post(repo, number, body):
    """Create the comment, or update the one of an earlier commit"""
    comments = api(f"repos/{repo}/issues/{number}/comments?per_page=100")
    existing = [c["id"] for c in comments if MARKER in c["body"]]
    if existing:
        gh(
            "api",
            "-X",
            "PATCH",
            f"repos/{repo}/issues/comments/{existing[0]}",
            "-f",
            f"body={body}",
        )
        print(f"Updated the comment {existing[0]}")
    else:
        gh(
            "api",
            "-X",
            "POST",
            f"repos/{repo}/issues/{number}/comments",
            "-f",
            f"body={body}",
        )
        print("Created the comment")


def main():
    repo, owner, branch, sha = sys.argv[1:5]
    pull = find_pull_request(repo, owner, branch, sha)
    if pull is None:
        print("No open pull request has this commit as its head: nothing to report")
        return 0
    if pull["draft"]:
        print("The pull request is a draft: nothing to report")
        return 0
    runs = latest_runs(repo, sha)
    if not runs:
        print("No test workflow ran for this commit")
        return 0
    unfinished = [name for name, run in runs.items() if run["status"] != "completed"]
    if unfinished:
        print("Still running, the last one to finish reports: " + ", ".join(unfinished))
        return 0
    body = build_report(repo, pull, runs)
    if os.environ.get("DRY_RUN"):
        print(body)
        return 0
    post(repo, pull["number"], body)
    return 0


if __name__ == "__main__":
    sys.exit(main())
