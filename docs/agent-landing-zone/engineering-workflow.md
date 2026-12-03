# Engineering workflow

Use this process to take a change from an issue to a validated release. Contributors and Copilot implement the work. Maintainers approve its scope, review the PRs and authorize publication.

Track all issues in [Agent Landing Zone Roadmap](https://github.com/orgs/Azure/projects/536). The process covers the `Azure/agent-landing-zone` infrastructure repository and its four Agent Application repositories: `agent-app-mcp`, `agent-app-ui`, `agent-app-orchestrator` and `agent-app-ingestion`.

## Overview

Work starts from `develop`. Feature PRs return to `develop`. A release branch takes the reviewed changes to `main`. Publishing a pre-release does **not** close its issues: the release must first pass Azure validation and become **Latest**.

<div class="runbook-diagram" markdown="1">

<div class="runbook-diagram__summary" markdown="1">

**Issue, implementation, review, release.** Merged work stays In Review.
Bicep and Terraform validation make a pre-release eligible for Latest.
Reviewed completion evidence is also required before the issue moves to Done.

</div>

[![Twelve-step engineering workflow with one block per step, compact decision diamonds and color-coded human, automated, waiting and completed states.](../media/runbooks/engineering-workflow.svg?v=4487d848)](../media/runbooks/engineering-workflow.svg?v=4487d848){: .runbook-diagram__image aria-label="Open full-size engineering workflow diagram"}

[Open full-size diagram](../media/runbooks/engineering-workflow.svg?v=4487d848){: .runbook-diagram__open}

</div>

The diagram shows accepted work that needs a release. Duplicate and not-planned issues stop at triage. [Work without a release](#work-without-a-release) and [hotfixes](#hotfixes) have separate completion rules. Milestones organize planned work, not release gates: a maintainer can release a ready subset.

## Roadmap board

Each field answers a different question:

| Field | What it tells you |
| --- | --- |
| **Status** | Where the work stands. It is synchronized with the native GitHub issue status. |
| **Publication** | Whether the implementation is unpublished, in a pre-release or in a validated release. |
| **Labels** | Whether triage needs review, information is missing or Spec Kit is required. |
| **Milestone** | The planning group for the issue, not proof that it shipped. |
| **PRs with `Refs`** | Which changes implement the issue and where they have been integrated. |

### Status

| Column | Meaning |
| --- | --- |
| **Backlog** | New or accepted work that is not queued to start. |
| **Todo** | Work selected to start next. |
| **In progress** | Work is underway, including draft PRs. |
| **In Review** | A PR is ready for review, or merged work is waiting for release and completion. |
| **Done** | Completed work. The issue is closed as completed. |
| **Not planned** | The issue is closed without a planned implementation. |
| **Duplicate** | The issue was closed as a duplicate of another issue. |

**Moving a card can close or reopen its issue.** Moving it to **Done** or **Not planned** closes it immediately. Moving a closed issue to an open column reopens it. To mark a duplicate, close it on the issue page and select the original issue. Moving a card to **Duplicate** alone does not do that.

New and reopened issues start in **Backlog**. GitHub moves an unstarted issue to **Todo** when a person is assigned, and to **In progress** when an agent is assigned. **Ownership does not mean work is queued:** if you assign an owner only, restore **Backlog** after assignment. A person starting work moves it to **In progress**.

**Roadmap sync** reads PR descriptions with `Refs` and updates open issues every hour:

| PRs for the issue | Result |
| --- | --- |
| At least one open PR is ready for review | **In Review** |
| No ready PR, but at least one draft PR | **In progress** |
| Only merged PRs remain | **In Review**, until completion |
| All PRs closed without merge | Return **In Review** to **In progress**. Other statuses stay unchanged. |
| No PR refers to the issue | No change |

Spec PRs also affect Status. Release and back-merge PRs do not. A manual move between open columns can be overwritten on the next run when the PRs indicate a different status.

GitHub can update status sooner for PRs linked in the issue's **Development** section. That link is optional and does not replace `Refs`. Do not link a PR targeting `main`: merging a linked PR into the default branch can close the issue before release validation.

### Labels

<a id="triage-label"></a>

Use labels for decisions and conditions, not as extra workflow columns:

| Label | Meaning | Who manages it |
| --- | --- | --- |
| `review-triage` | A maintainer still needs to accept, reject or clarify the issue. | The maintainer flags pending decisions and removes the label after the decision. |
| `triaged` | Automated triage has run. It is **not** maintainer approval. | Triage adds it and retains it. |
| `needs-info` | The requester must provide missing information. | Triage or the maintainer removes it when follow-up is complete. |
| `spec-driven` | Plan with Spec Kit before implementation. | Triage recommends it. The maintainer makes the final decision and can add or remove it. |

Open the **Board** view and filter by `label:review-triage` to find flagged decisions, including issues that an assignment or PR has already moved out of Backlog. **Assignment and PR activity do not confirm triage.** There is no separate Triage column and no `ready-for-release` label.

### Publication

| Value | Meaning |
| --- | --- |
| Empty | No implementation PR is tracked yet, or release publication does not apply. This is normal for planning, spec-only work and completed tasks without a release. |
| `Unpublished` | An implementation PR is open or a draft, or the merged changes are not in a qualifying published release. |
| `Pre-release` | All implementation PRs are merged and included in a published pre-release. |
| `Release` | All implementation PRs are included in a validated release promoted to Latest. |

The sync sets this field for open issues with implementation PRs. It checks commit ancestry, including the component versions pinned by the release's `manifest.json`. A merge into `develop` or `main` is not publication.

An open implementation PR keeps the value at `Unpublished`, even if earlier work shipped. A `Pre-release` value can therefore return to `Unpublished`. An existing `Release` is preserved and conflicting evidence is reported for review.

**Publication is not completion.** A released issue can remain open until its implementation has been confirmed complete. Closed issues, cards in Done, archived items and draft cards are not updated by the sync. Historical blank values need a separate evidence-based review, not a bulk conversion of Done to Release.

### Pull requests

Add an explicit reference to the central issue in every PR description:

```text
Refs #123
```

In a component repository, use:

```text
Refs Azure/agent-landing-zone#123
```

| PR kind | Affects Status | Counts toward Publication |
| --- | --- | --- |
| Implementation to `develop` or `main` | Yes | Yes, including code, tests, CI and documentation |
| Spec or ADR only, under `specs/` or `docs/adr/` | Yes | No |
| Release branch to `main` | No | No, it carries the implementation commits |
| Back-merge from `main` or a release branch to `develop` | No | No |
| Hotfix implementation to a release branch | Can affect Status | No automatic Publication, use the [hotfix procedure](#hotfixes) |
| Closed without merge | Can end an active review | No |

Merged implementation PRs show integration. The release tag and its manifest show delivery. Neither a release PR nor a merged spec proves that the feature is implemented.

Do not use `Fixes`, `Closes` or other closing keywords in PR descriptions or commit messages. They can close issues when the changes reach `main`, before validation. A Development link still needs `Refs`: missing references are reported and can block publication updates or closure.

### Roadmap sync

This maintainer automation runs hourly in a local Copilot session using the configured GitHub account. The computer and app must be available. It processes open `agent-landing-zone` issues on the board and finds PRs across the five repositories.

It updates Status and Publication, then closes eligible issues. It does not comment on issues or PRs. Changes, blockers and warnings appear in the session and are sent to the maintainer in Teams. Notification failures must also be reported.

**Automatic closure requires all of the following:**

1. All implementation PRs are merged and included in Latest, including pinned component commits.
2. `release-validation.yml` successfully validated Bicep and Terraform and promoted that release.
3. The maintainer's completion record confirms that the implementation is complete, lists the exact merged implementation PRs and matches the SHA-256 hash of the reviewed issue description.
4. The issue, PRs and release still match when the automation rechecks them before closing.

The completion record is the local JSON file configured in the automation. A maintainer updates it after reviewing the acceptance criteria. The automation reads it but must not create or overwrite it. It controls **closure only**, not Publication.

Example entry in that file:

```json
{
  "schema_version": 1,
  "issues": {
    "123": {
      "publication_required": true,
      "implementation_complete": true,
      "required_prs": [
        "Azure/agent-landing-zone#130",
        "Azure/agent-app-ui#45"
      ],
      "issue_body_sha256": "<SHA-256 of the reviewed UTF-8 issue body>"
    }
  }
}
```

Keep a backup before editing the record and run a dry-run before applying it. If the record is missing, incomplete or stale, the issue stays open. Do not mark an issue complete just to clear a blocker.

**If a card looks wrong:** check the next run's report, the `Refs` lines, PR branches and current issue description. A missing reference, an unmerged PR or changed completion evidence needs correction at its source, not a manual move to Done. Work can be released while its completion record is still pending.

## Steps

### 1. Create the issue

**Who:** Anyone. **Status:** Backlog.

Open the issue in `Azure/agent-landing-zone`, including work for a runtime component. Use the template and provide the problem, expected result and verifiable acceptance criteria. A maintainer transfers component-repository issues to the central repository.

### 2. Check the issue

**Who:** Copilot through `issue-triage`.

Triage checks the type, affected repositories, duplicates, missing information and acceptance criteria. It adds one **Automated triage** comment, sets the issue type if absent and adds `triaged`. It can also add `needs-info` or recommend `spec-driven`.

The workflow runs on new or transferred issues, requester responses while `needs-info` is present, and manual dispatch with an issue number. It follows up with the requester for at most two rounds, then leaves further investigation to the maintainer. Manual reassessment updates the existing recommendation instead of adding another triage comment.

Triage does not assign work, change the Milestone or Status, close issues, remove `review-triage` or restore a `spec-driven` label that a maintainer removed.

### 3. Set the direction

**Who:** Maintainer. **Approval required.**

Flag issues awaiting a decision with `review-triage`. Review that queue and record constraints or solution guidance in an issue comment beginning with `Maintainer guidance:`.

| Decision | Action |
| --- | --- |
| Accept | Confirm the `spec-driven` decision, set the Milestone and remove `review-triage`. Keep it in **Backlog** until queued, then move to **Todo**. |
| Need information | Keep `review-triage` and ask the remaining questions. |
| Duplicate | Close as a duplicate, select the original issue and remove `review-triage`. |
| Not planned | Close with that reason, explain why and remove `review-triage`. |

Features use Spec Kit by default. Simple static content or exposure of an existing capability can use the direct path when behavior and defaults are already clear. Tasks use the direct path. Bugs use the bug workflow unless fixing them requires at least two explicit, unresolved behavior decisions. See the [triage criteria](https://github.com/Azure/agent-landing-zone/blob/main/.github/workflows/issue-triage.md) for the precise exceptions.

### 4. Plan the work

<a id="4-plan-by-risk"></a>

**Who:** Contributor or Copilot, with maintainer approval.

| Path | Required plan |
| --- | --- |
| Direct, without `spec-driven` | A short plan at the top of the implementation PR: scope, verification and risks. |
| Spec-driven | A separate spec PR to `develop`, containing `spec.md`, `plan.md` and `tasks.md` under `specs/<number>-<name>/`. |

For Spec Kit, run `speckit-specify`, `speckit-clarify`, `speckit-plan`, `speckit-tasks` and `speckit-analyze`. Stop for the maintainer's answers to numbered questions. Merge the approved spec PR before implementation starts. Planning can inspect components but writes the spec centrally and does not change application code.

Every plan addresses the issue's maintainer guidance. Add an ADR under `docs/adr/` for hard-to-reverse decisions about boundaries, contracts, identity, data or deployment, regardless of the planning path.

### 5. Assign the issue

**Who:** Maintainer. **Status:** In progress.

Assign a person or Copilot. Use `develop` as Copilot's base branch. Agent assignment updates Status automatically. A person starting work moves the card to **In progress**.

### 6. Implement and open the PR

**Who:** Assignee. **Publication:** Unpublished once an implementation PR is tracked.

Create `feature/<name>` from `develop` in each affected repository. Implement only the approved scope, add tests and update user-facing documentation in [AI Landing Zones](https://github.com/Azure/AI-Landing-Zones). Keep Bicep and Terraform aligned for infrastructure changes.

Each product repository has its own PR, checks and review. These PRs target `develop`, include `Refs` and link to the central spec when one exists. The central documentation site publishes independently from its `main` branch. Map acceptance criteria to tests or manual evidence, and state what could not be verified. Keep the central issue as the coordination point.

For bugs, use `speckit-bug-assess`, `speckit-bug-fix` and `speckit-bug-test` with the same slug. Review the assessment before changing code. Keep the reports in `.specify/bugs/<slug>/` and summarize the evidence in the PR.

Open a draft while work is incomplete. When ready, mark it **Ready for review** and approve workflow execution if GitHub requires it. The issue moves to **In Review**. Allow up to one hour for references without a Development link.

### 7. Review and merge the feature PR

**Who:** Maintainer and reviewers. **Approval required.**

1. Request Copilot code review and read the diff, findings and required checks.
2. Compare the implementation with the spec, ADRs, maintainer guidance and acceptance criteria.
3. Have the assignee fix findings on the same branch.
4. Approve and merge to `develop` after the checks pass.
5. Once all implementation PRs are merged and the scope is complete, update the [completion record](#roadmap-sync) with the exact PR set and reviewed issue-body hash.

Merged work remains **In Review** while waiting for delivery. Publication stays `Unpublished` until the changes are published. Do not move release work to **Done** after merging a PR.

### 8. Prepare the release PR

**Who:** Maintainer and Copilot.

Select the ready changes, not necessarily every issue in a Milestone. Create `release/x.y.z` from `develop`. Update the version, `CHANGELOG.md` and release notes. Release changed components first, then update the umbrella `manifest.json` to the compatible published versions.

Build the `## Issues included` list from the actual merged implementation PRs, not the Milestone alone. Include a `## Component versions` table sourced from the manifest. The issue list describes the release but does not authorize issue closure.

Review any preparation PR into the release branch, then open the release PR to `main`. Add `Refs #N` for each included issue. Do not use closing keywords or Development links to the issues.

### 9. Review and merge the release PR

**Who:** Maintainer. **Approval required.**

Check the selected commits, component versions, changelog, release notes and required CI. Approve and merge to `main`. The issues stay open and Publication stays `Unpublished`.

### 10. Cut the release

**Who:** Maintainer, or an agent with explicit publication approval.

Publish the exact release commit as a **pre-release**, with the tag as the title:

```text
gh release create vX.Y.Z --prerelease --title vX.Y.Z --target <release commit> --notes-file notes.md
```

Never publish an umbrella release directly as Latest. Issues whose implementation PRs are all included become `Pre-release` on the next sync. They remain open.

### 11. Validate in Azure

**Who:** `release-validation.yml`.

Dispatch the workflow with `release_tag=vX.Y.Z`, `providers=both` and `promote=true`. Its daily 09:00 UTC run can also select the highest pre-release newer than Latest. Without a newer pre-release, the daily run revalidates Latest without promotion.

The workflow deploys and tests Bicep and Terraform, attaches the evidence and promotes the release to **Latest** only after both pass. Read the report for the failing provider and command if validation fails.

| Failure | Action |
| --- | --- |
| Temporary Azure or executor problem | Resolve the cause and rerun validation for the same tag. |
| Product code or configuration defect | Fix it through `develop`, publish a new patch pre-release and validate it. |
| Cause unclear | Investigate the evidence and baseline results. Do not assume an Azure outage or promote manually. |

A failed candidate remains a pre-release. Only successful validation promotes it.

### 12. Close the issues

**Who:** Roadmap sync, after the release and completion checks.

The sync sets `Release` when all implementation PRs are in validated Latest. It closes the issue as completed only when the reviewed completion record also matches. Native status synchronization then moves the card to **Done**.

If evidence is missing or changed, the issue stays open and the report explains the blocker. Update the reviewed evidence or complete the remaining work, not the Status column. Milestone closure remains a separate planning decision.

### Work without a release

Repository settings, board maintenance and independently published documentation may not need a product release. Validate the result and record evidence in the issue, then close it as completed or move it to **Done**.

Do not attach an unrelated release to these tasks. Publication can remain empty, or be cleared after closure. The sync skips closed issues and will not restore the value. No completion record is needed for this manual path.

## Hotfixes

Use a hotfix only for a blocking defect or security vulnerability in Latest without a workaround.

1. Open a central issue explaining why the fix cannot wait.
2. Create `release/x.y.z` from the Latest tag, using the next patch version.
3. Implement and review the fix in a feature PR to that release branch. Include `Refs`. Release components first if needed and update the manifest.
4. Review the release PR to `main`, publish the pre-release and explicitly dispatch validation for that tag with both providers and promotion enabled.
5. Merge the release branch back to `develop`, with `Refs` and without closing keywords.
6. After validated promotion to Latest, set Publication to `Release` and close the issue with a link to the release.

Hotfix PRs target a release branch, so automatic Publication and closure do not apply. The maintainer performs the final step.

## Practices and safeguards

- **Human approval:** approve scope, plans, PRs and publication. Agents do not approve their own work or publish releases without permission.
- **Protected branches:** changes to the five product repositories use PRs and the required `quality-gate`. Release PRs to `main` also require the release-branch check. Do not force-push protected branches or move published tags.
- **Evidence:** verify acceptance criteria, preserve compatibility and report gaps. A passing build alone does not prove deployment, authorization or infrastructure parity.
- **Security:** CodeQL, secret scanning, Dependabot and Code Quality identify findings. Do not suppress findings or disable checks to obtain a passing result.

## Automated maintenance

Maintenance runs alongside feature work and uses the same checks and releases. The [automation guide and prompt](https://gist.github.com/placerda/efed13f40ff69c0fe6b376e29c2257c9) describe its setup.

The daily local Copilot automation reads Code Quality, CodeQL and Dependabot findings across the five repositories. Per repository, it fixes up to 15 findings in separate quality and security PRs from `develop`. It reports anything it cannot fix safely.

Quality PRs can merge automatically after required checks pass and GitHub permits the merge. Security and existing Dependabot PRs wait for maintainer review. Secret scanning findings are reported, not handled automatically. Changes ship in a normal release unless the hotfix criteria apply.

The maintainer receives a Teams summary of actions, skipped findings and failures. The computer and app must remain available for local automations.
