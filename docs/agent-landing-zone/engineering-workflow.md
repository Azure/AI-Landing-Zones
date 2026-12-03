# Engineering workflow

This guide explains how work moves from an issue through implementation and review to a validated release. Contributors and Copilot implement approved work. Maintainers set its scope, review PRs and authorize publication.

Track all issues in the [Agent LZ Board](https://github.com/orgs/Azure/projects/536).

The workflow covers [Agent Landing Zone infrastructure](https://github.com/Azure/agent-landing-zone) and the Agent Application repositories for [MCP](https://github.com/Azure/agent-app-mcp), [UI](https://github.com/Azure/agent-app-ui), [Orchestrator](https://github.com/Azure/agent-app-orchestrator) and [Ingestion](https://github.com/Azure/agent-app-ingestion).

## Overview

Development happens on `develop`, where feature PRs merge back into the branch. A release branch then carries the reviewed changes to `main`. A pre-release does not close issues. It must pass Azure validation and be promoted to **Latest** first.

<div class="runbook-diagram" markdown="1">

<div class="runbook-diagram__summary" markdown="1">

Merging a feature does not ship it: the issue stays in **In Review** until a release is published. Bicep and Terraform validation must pass before a pre-release can become **Latest**. The reviewed completion record must also match before the issue moves to **Done**.

Colors separate two kinds of human work. Purple steps are agentic engineering, where a person works with Copilot to write specs, code or releases. Teal steps are human review, where a maintainer reads the result and decides whether to merge it.

</div>

[![Twelve-step engineering workflow showing responsible roles, agentic engineering steps, human reviews, automations, compact decision diamonds and color-coded states.](../media/runbooks/engineering-workflow.svg?v=work-types-20261203)](../media/runbooks/engineering-workflow.svg?v=work-types-20261203){: .runbook-diagram__image aria-label="Open full-size engineering workflow diagram"}

[Open full-size diagram](../media/runbooks/engineering-workflow.svg?v=work-types-20261203){: .runbook-diagram__open}

</div>

This flow covers accepted work that needs a release. Duplicate and not-planned issues end during triage. [Work without a release](#work-without-a-release) and [hotfixes](#hotfixes) follow separate completion rules. Milestones organize planned work but do not gate releases, so maintainers can release a ready subset.

<a id="roadmap-board"></a>

## Agent LZ Board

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

**Moving a card can close or reopen its issue.** Moving it to **Done** or **Not planned** closes it immediately. Moving a closed issue to an open column reopens it. To mark an issue as a duplicate, close it on the issue page and select the original. Moving its card to **Duplicate** does not close it.

New and reopened issues start in **Backlog**. GitHub moves an unstarted issue to **Todo** when a person is assigned, and to **In progress** when an agent is assigned. **Ownership does not mean work is queued:** if you assign an owner only, restore **Backlog** after assignment. A person starting work moves it to **In progress**.

**Roadmap sync** reads `Refs` in PR descriptions and updates open issues every hour:

| PRs for the issue | Result |
| --- | --- |
| At least one open PR is ready for review | **In Review** |
| No ready PR, but at least one draft PR | **In progress** |
| Only merged PRs remain | **In Review**, until completion |
| All PRs closed without merge | Return **In Review** to **In progress** and leave other statuses unchanged. |
| No PR refers to the issue | No change |

Spec PRs also affect Status, but release and back-merge PRs do not. If PR activity indicates a different status, the next sync can overwrite a manual move between open columns.

GitHub can update Status sooner when a PR is linked in the issue's **Development** section. This link is optional and does not replace `Refs`. Avoid linking PRs that target `main`: merging one can close the issue before release validation.

### Labels

<a id="triage-label"></a>

Use labels to record decisions and conditions, not to create extra workflow columns:

| Label | Meaning | Who manages it |
| --- | --- | --- |
| `review-triage` | A maintainer still needs to accept, reject or clarify the issue. | The maintainer flags pending decisions and removes the label after the decision. |
| `triaged` | Automated triage has run. It is **not** maintainer approval. | Triage adds it and retains it. |
| `needs-info` | The requester must provide missing information. | Triage or the maintainer removes it when follow-up is complete. |
| `spec-driven` | Plan with Spec Kit before implementation. | Triage recommends it. The maintainer makes the final decision and can add or remove it. |

Open the **Board** view and filter by `label:review-triage` to find pending decisions, even if an assignment or PR has moved an issue out of Backlog. **Assignment and PR activity do not mean triage is complete.** There is no separate Triage column or `ready-for-release` label.

### Publication

| Value | Meaning |
| --- | --- |
| Empty | No implementation PR is tracked yet, or release publication does not apply. This is normal for planning, spec-only work and completed tasks without a release. |
| `Unpublished` | An implementation PR is open or a draft, or the merged changes are not in a qualifying published release. |
| `Pre-release` | All implementation PRs are merged and included in a published pre-release. |
| `Release` | All implementation PRs are included in a validated release promoted to Latest. |

The sync updates this field for open issues with implementation PRs. It checks commit ancestry and the component versions pinned in the release's `manifest.json`. A merge into `develop` or `main` alone does not count as publication.

An open implementation PR keeps Publication at `Unpublished`, even if earlier work shipped, so a `Pre-release` value can return to `Unpublished`. The sync preserves an existing `Release` value and reports conflicting evidence for review.

**Publication is not completion.** A released issue can remain open until its implementation is confirmed complete. The sync skips closed issues, cards in **Done**, archived items and draft cards. Review historical blank values against evidence instead of bulk-converting Done issues to `Release`.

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

Merged implementation PRs show that work was integrated, while the release tag and manifest show that it was delivered. Neither a release PR nor a merged spec proves that the feature is implemented.

Do not use `Fixes`, `Closes` or other closing keywords in PR descriptions or commit messages. They can close issues as soon as changes reach `main`, before validation. Even when a PR has a Development link, include `Refs`. Missing references are reported and can block publication updates or closure.

### Roadmap sync

This maintainer automation runs every hour in a local Copilot session under the configured GitHub account, so the computer and app must be available. It processes open `agent-landing-zone` issues on the board and looks for PRs across all five repositories.

The automation updates Status and Publication, then closes only issues that meet the completion rules. It never comments on issues or PRs. Each run reports changes, blockers and warnings in the session and sends a summary to the maintainer in Teams. Notification failures are reported too.

**Automatic closure requires all of the following:**

1. All implementation PRs are merged and included in Latest, including pinned component commits.
2. `release-validation.yml` successfully validated Bicep and Terraform and promoted that release.
3. The maintainer's completion record confirms that the implementation is complete, lists the exact merged implementation PRs and matches the SHA-256 hash of the reviewed issue description.
4. The issue, PRs and release still match when the automation rechecks them before closing.

The completion record is the local JSON file configured in the automation. Maintainers update it after reviewing the acceptance criteria. The automation reads the record but must not create or overwrite it. The record controls **closure only**, not Publication.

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

Back up the record before editing it, then run a dry-run before applying changes. If the record is missing, incomplete or stale, the issue stays open. Do not mark work complete just to clear a blocker.

**If a card looks wrong:** review the next run's report, `Refs` lines, PR branches and current issue description. Correct missing references, unmerged PRs or changed completion evidence at the source instead of moving the card manually to **Done**. Work can be released while its completion record is still pending.

## Steps

### 1. Create the issue

**Who:** Anyone. **Status:** Backlog.

Open an issue in `Azure/agent-landing-zone` for infrastructure work or an Agent Application component. Use the template to describe the problem, the expected result and acceptance criteria that can be verified. A maintainer transfers issues opened in a component repository to the central repository.

### 2. Check the issue

**Who:** Copilot through `issue-triage`.

The `issue-triage` workflow checks the issue type, affected repositories, duplicates, missing information and acceptance criteria. It adds one **Automated triage** comment, sets the issue type if needed and adds `triaged`. It may also add `needs-info` or recommend `spec-driven`.

It runs when issues are created or transferred, when requesters respond while `needs-info` is present, or when a maintainer manually dispatches it with an issue number. It follows up with the requester for up to two rounds, then leaves further investigation to the maintainer. A manual reassessment updates the existing recommendation instead of adding another triage comment.

Triage does not assign work, change Milestone or Status, close issues, remove `review-triage` or restore a `spec-driven` label after a maintainer removes it.

### 3. Set the direction

**Who:** Maintainer. **Approval required.**

Add `review-triage` to issues awaiting a maintainer decision. Review the flagged issues and record any constraints or solution guidance in a comment that begins with `Maintainer guidance:`.

| Decision | Action |
| --- | --- |
| Accept | Confirm the `spec-driven` decision, set the Milestone and remove `review-triage`. Keep it in **Backlog** until queued, then move to **Todo**. |
| Need information | Keep `review-triage` and ask the remaining questions. |
| Duplicate | Close as a duplicate, select the original issue and remove `review-triage`. |
| Not planned | Close with that reason, explain why and remove `review-triage`. |

Features use Spec Kit by default. Use the direct path for tasks and for simple static content or an existing capability when its behavior and defaults are already clear. Use the bug workflow for bugs unless the fix requires at least two explicit, unresolved behavior decisions. The [triage criteria](https://github.com/Azure/agent-landing-zone/blob/main/.github/workflows/issue-triage.md) describe the exceptions.

### 4. Plan the work

<a id="4-plan-by-risk"></a>

**Who:** Contributor or Copilot, with maintainer approval.

| Path | Required plan |
| --- | --- |
| Direct, without `spec-driven` | A short plan at the top of the implementation PR: scope, verification and risks. |
| Spec-driven | A separate spec PR to `develop`, containing `spec.md`, `plan.md` and `tasks.md` under `specs/<number>-<name>/`. |

For Spec Kit, run `speckit-specify`, `speckit-clarify`, `speckit-plan`, `speckit-tasks` and `speckit-analyze`. Wait for the maintainer to answer any numbered questions. Merge the approved spec PR before implementation starts. Planning can inspect components, but it writes the spec centrally and does not change application code.

Every plan must address the maintainer guidance on the issue. Regardless of the planning path, record hard-to-reverse decisions about boundaries, contracts, identity, data or deployment in an ADR under `docs/adr/`.

### 5. Assign the issue

**Who:** Maintainer. **Status:** In progress.

Assign the issue to a person or Copilot, using `develop` as Copilot's base branch. Assigning an agent updates Status automatically. When a person starts work, move the card to **In progress**.

### 6. Implement and open the PR

**Who:** Assignee, a person or Copilot. **Publication:** Unpublished once an implementation PR is tracked.

Create a `feature/<name>` branch from `develop` in each affected repository. Implement only the approved scope, add tests and update user-facing documentation in [AI Landing Zones](https://github.com/Azure/AI-Landing-Zones). Keep Bicep and Terraform aligned for infrastructure changes.

Each product repository has its own PR, checks and review. Target these PRs to `develop`, include `Refs` and link to the central spec when one exists. The central documentation site publishes independently from `main`. Map each acceptance criterion to a test or manual evidence, note anything you could not verify and use the central issue to coordinate the work.

For bugs, use `speckit-bug-assess`, `speckit-bug-fix` and `speckit-bug-test` with the same slug. Review the assessment before changing code, keep the reports in `.specify/bugs/<slug>/` and summarize the evidence in the PR.

Open a draft PR while work is in progress. When it is ready, mark it **Ready for review** and approve workflow execution if GitHub asks. The issue then moves to **In Review**. After adding `Refs`, allow up to one hour for GitHub to add the PR to the issue's Development section.

### 7. Review and merge the feature PR

**Who:** Maintainer and reviewers. **Approval required.**

1. Request Copilot code review and read the diff, findings and required checks.
2. Compare the implementation with the spec, ADRs, maintainer guidance and acceptance criteria.
3. Have the assignee fix findings on the same branch.
4. Approve and merge to `develop` after the checks pass.
5. After all implementation PRs are merged and the scope is complete, update the [completion record](#roadmap-sync) with the exact PR set and reviewed issue-body hash.

Merged work stays in **In Review** until delivery. Publication remains `Unpublished` until the changes appear in a qualifying pre-release. Do not move release work to **Done** just because its PR merged.

### 8. Prepare the release PR

**Who:** Maintainer and Copilot.

Choose the changes that are ready to ship. You do not have to include every issue in a Milestone. Create `release/x.y.z` from `develop`, then update the version, `CHANGELOG.md` and release notes. Release changed components first and update the umbrella `manifest.json` with their compatible published versions.

Build the `## Issues included` list from merged implementation PRs, not from the Milestone alone, and add a `## Component versions` table from the manifest. These lists describe the release. They do not authorize issue closure.

Review and merge any preparation PR into the release branch, then open the release PR to `main`. Add `Refs #N` for every included issue, but do not use closing keywords or link these issues in the PR's Development section.

### 9. Review and merge the release PR

**Who:** Maintainer. **Approval required.**

Review the selected commits, component versions, changelog, release notes and required CI. After approval, merge the PR to `main`. The issues remain open and Publication stays `Unpublished`.

### 10. Cut the release

**Who:** Maintainer, or an agent with explicit publication approval.

Publish the exact release commit as a **pre-release**, with the tag as the title:

```text
gh release create vX.Y.Z --prerelease --title vX.Y.Z --target <release commit> --notes-file notes.md
```

Do not publish an umbrella release directly as Latest. On the next sync, issues whose implementation PRs are all included move to `Pre-release`, but remain open.

### 11. Validate in Azure

**Who:** `release-validation.yml`.

Run the workflow with `release_tag=vX.Y.Z`, `providers=both` and `promote=true`. Its daily 09:00 UTC schedule can also select the highest pre-release newer than Latest. If there is no newer pre-release, the scheduled run revalidates Latest without promoting anything.

The workflow deploys and tests both Bicep and Terraform, attaches the evidence and promotes the release to **Latest** only if both pass. If validation fails, use the report to identify the provider and command that failed.

| Failure | Action |
| --- | --- |
| Temporary Azure or executor problem | Resolve the cause and rerun validation for the same tag. |
| Product code or configuration defect | Fix it through `develop`, publish a new patch pre-release and validate it. |
| Cause unclear | Investigate the evidence and baseline results. Do not assume an Azure outage or promote manually. |

A failed candidate remains a pre-release until validation succeeds.

### 12. Close the issues

**Who:** Roadmap sync, after the release and completion checks.

The sync sets Publication to `Release` when all implementation PRs are in validated Latest. It closes the issue as completed only when the reviewed completion record also matches. GitHub's status sync then moves the card to **Done**.

If evidence is missing or changed, the issue stays open and the report explains why. Update the reviewed evidence or finish the remaining work instead of changing Status manually. Milestone closure is a separate planning decision.

### Work without a release

Repository settings, board maintenance and independently published documentation may not need a product release. Validate the result and record the evidence in the issue, then close it as completed or move it to **Done**.

Do not attach an unrelated release to these tasks. Publication can remain empty or be cleared after closure. The sync skips closed issues and will not restore the value. This manual path does not need a completion record.

## Hotfixes

Use a hotfix only when a blocking defect or security vulnerability affects Latest and has no workaround.

1. Open a central issue explaining why the fix cannot wait.
2. Create `release/x.y.z` from the Latest tag, using the next patch version.
3. Implement and review the fix in a feature PR to that release branch. Include `Refs`. Release components first if needed and update the manifest.
4. Review the release PR to `main`, publish the pre-release and explicitly dispatch validation for that tag with both providers and promotion enabled.
5. Merge the release branch back to `develop`, with `Refs` and without closing keywords.
6. After validated promotion to Latest, set Publication to `Release` and close the issue with a link to the release.

Because hotfix PRs target a release branch, automatic Publication and closure do not apply. The maintainer completes the final step.

## Practices and safeguards

- **Human approval:** approve scope, plans, PRs and publication. Agents do not approve their own work or publish releases without permission.
- **Protected branches:** changes to the five product repositories use PRs and the required `quality-gate`. Release PRs to `main` also require the release-branch check. Do not force-push protected branches or move published tags.
- **Evidence:** verify acceptance criteria, preserve compatibility and report gaps. A passing build alone does not prove deployment, authorization or infrastructure parity.
- **Security:** CodeQL, secret scanning, Dependabot and Code Quality identify findings. Do not suppress findings or disable checks to obtain a passing result.

## Automated maintenance

Maintenance runs alongside feature work and follows the same checks and release process. See the [automation guide and prompt](https://gist.github.com/placerda/efed13f40ff69c0fe6b376e29c2257c9) for setup details.

The daily local Copilot automation checks Code Quality, CodeQL and Dependabot findings across all five repositories. For each repository, it fixes up to 15 findings by opening separate quality and security PRs from `develop`. It reports anything it cannot fix safely.

Quality PRs can merge automatically after required checks pass, if GitHub permits it. Security PRs and existing Dependabot PRs wait for maintainer review. The automation reports secret-scanning findings but does not handle them. Changes ship in a normal release unless they meet the hotfix criteria.

The maintainer receives a Teams summary of actions, skipped findings and failures. Keep the computer and app available for local automation runs.
