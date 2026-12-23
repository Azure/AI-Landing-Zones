"""Hold documentation pull requests until the releases they describe are Latest.

A pull request description may contain lines such as::

    Release: Azure/agent-landing-zone@v7.7.0

The check passes when there is no such line, or when the release marked Latest
in each named repository is at least the declared version. A line that does not
follow the format, or names a repository that does not exist, is ignored with a
warning. If GitHub cannot be queried for a valid line the check fails, and a
re-run resolves it.

The description is untrusted data: it is only matched against fixed patterns.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

LINE = re.compile(r"^[ \t]*Release:[ \t]*(.*?)[ \t]*$", re.IGNORECASE | re.MULTILINE)
DECLARATION = re.compile(
    r"(?P<repo>[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_.-]+)@v(?P<version>\d+\.\d+\.\d+)"
)
TAG = re.compile(r"v?(\d+)\.(\d+)\.(\d+)")
FORMAT = "<owner>/<repository>@vX.Y.Z"


class NotFound(Exception):
    """The GitHub resource does not exist or is not visible."""


class ApiError(Exception):
    """GitHub could not be queried."""


Api = Callable[[str], dict]


@dataclass
class Result:
    passed: list[str] = field(default_factory=list)
    waiting: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    @property
    def blocked(self) -> bool:
        return bool(self.waiting or self.errors)


def gh_api(path: str) -> dict:
    result = subprocess.run(
        ["gh", "api", path], text=True, encoding="utf-8",
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
    )
    if result.returncode == 0:
        return json.loads(result.stdout)
    detail = " ".join(result.stderr.split())[:300]
    if "HTTP 404" in detail:
        raise NotFound(detail)
    raise ApiError(f"{path}: {detail}")


def version(text: str) -> tuple[int, int, int] | None:
    match = TAG.fullmatch(text or "")
    return tuple(int(part) for part in match.groups()) if match else None


def evaluate(api: Api, body: str) -> Result:
    result = Result()
    for raw in LINE.findall(body or ""):
        match = DECLARATION.fullmatch(raw)
        if not match:
            result.warnings.append(f"Ignored 'Release: {raw}'. Use {FORMAT}.")
            continue
        repo, wanted = match["repo"], match["version"]
        label = f"{repo}@v{wanted}"
        try:
            latest = api(f"repos/{repo}/releases/latest").get("tag_name", "")
        except NotFound:
            try:
                api(f"repos/{repo}")
            except NotFound:
                result.warnings.append(f"Ignored 'Release: {raw}'. Repository {repo} was not found.")
            except ApiError as exc:
                result.errors.append(f"{label}: GitHub could not be queried ({exc}). Re-run the check.")
            else:
                result.waiting.append(f"{label}: {repo} has no Latest release yet.")
            continue
        except ApiError as exc:
            result.errors.append(f"{label}: GitHub could not be queried ({exc}). Re-run the check.")
            continue
        current = version(latest)
        if current is None:
            result.errors.append(f"{label}: the Latest tag {latest!r} of {repo} is not a version.")
        elif current >= version(wanted):
            result.passed.append(f"{label}: Latest is {latest}.")
        else:
            result.waiting.append(f"{label}: Latest is {latest}. Waiting for v{wanted} or later.")
    return result


def report(result: Result) -> list[str]:
    lines = ["### Release gate", ""]
    if not (result.passed or result.waiting or result.warnings or result.errors):
        lines.append("No `Release:` line. Nothing to wait for.")
    for prefix, items in (("Ready", result.passed), ("Waiting", result.waiting),
                          ("Warning", result.warnings), ("Error", result.errors)):
        lines.extend(f"- {prefix}: {item}" for item in items)
    if result.waiting:
        lines += ["", "Re-run this check after the release becomes Latest."]
    return lines


def main() -> int:
    repository = os.environ["GITHUB_REPOSITORY"]
    number = os.environ["PR_NUMBER"]
    try:
        # Read the current description so a re-run sees later edits.
        body = gh_api(f"repos/{repository}/pulls/{number}").get("body") or ""
        result = evaluate(gh_api, body)
    except (ApiError, NotFound) as exc:
        result = Result(errors=[f"The pull request could not be read ({exc}). Re-run the check."])
    for item in result.warnings:
        print(f"::warning::{item}")
    for item in result.waiting + result.errors:
        print(f"::error::{item}")
    text = "\n".join(report(result)) + "\n"
    print(text)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with Path(summary).open("a", encoding="utf-8") as output:
            output.write(text)
    return 1 if result.blocked else 0


if __name__ == "__main__":
    sys.exit(main())
