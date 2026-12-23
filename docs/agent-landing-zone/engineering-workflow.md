# Engineering workflow

This guide explains how work moves from an issue through implementation and review to a validated release. Contributors and Copilot implement approved work. Maintainers set its scope, review PRs and authorize publication.

Track all issues in the [Agent LZ Board](https://github.com/orgs/Azure/projects/536).

The workflow covers [Agent Landing Zone infrastructure](https://github.com/Azure/agent-landing-zone) and the Agent Application repositories for [MCP](https://github.com/Azure/agent-app-mcp), [UI](https://github.com/Azure/agent-app-ui), [Orchestrator](https://github.com/Azure/agent-app-orchestrator) and [Ingestion](https://github.com/Azure/agent-app-ingestion).

## Overview

Development happens on the `develop` branch, where feature PRs are merged. A release branch then carries the reviewed changes from `develop` to `main`. Publishing a pre-release does not close issues. The release-validation workflow runs the Azure checks after publication and promotes the release to **Latest** only after both Bicep and Terraform pass. **Latest** is the release GitHub marks as current for users.

<div class="runbook-diagram" markdown="1">

<div class="runbook-diagram__summary" markdown="1">

Merging a feature does not ship it: the issue stays in **In Review** until it is closed. Publish the release as a pre-release first. The workflow promotes it to **Latest** only after Azure validation passes for both Bicep and Terraform. [Board sync](#board-sync) checks delivery before closing the issue.

Gray marks human work, including review. Purple marks agentic engineering, where you work with Copilot on specs, implementation or releases.

</div>

[![Twelve-step engineering workflow showing responsible roles, human work, agentic engineering steps and automations, compact decision diamonds and color-coded states.](../media/runbooks/engineering-workflow.svg?v=automatic-pre-release)](../media/runbooks/engineering-workflow.svg?v=automatic-pre-release){: .runbook-diagram__image aria-label="Open full-size engineering workflow diagram"}

[Open full-size diagram](../media/runbooks/engineering-workflow.svg?v=automatic-pre-release){: .runbook-diagram__open}

</div>

This flow covers accepted work that needs a release. Duplicate and not-planned issues end during triage. [Work without a release](#work-without-a-release) and [hotfixes](#hotfixes) follow separate completion rules. Milestones organize planned work but do not gate releases, so maintainers can release a ready subset. [Concepts behind the steps](#concepts-behind-the-steps) explains the board, hotfixes and Copilot automations behind these steps.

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

Features use [Spec Kit](https://github.com/github/spec-kit) by default. Use the direct path for tasks and for simple static content or an existing capability when its behavior and defaults are already clear. Use the bug workflow for bugs unless the fix requires at least two explicit, unresolved behavior decisions. The [triage criteria](https://github.com/Azure/agent-landing-zone/blob/main/.github/workflows/issue-triage.md) describe the exceptions.

### 4. Plan the work

<a id="4-plan-by-risk"></a>

**Who:** Contributor or Copilot, with maintainer approval.

| Path | Required plan |
| --- | --- |
| Direct, without `spec-driven` | A short plan at the top of the implementation PR: scope, verification and risks. |
| Spec-driven | A separate spec PR to `develop`, containing `spec.md`, `plan.md` and `tasks.md` under `specs/<number>-<name>/`. |

For Spec Kit, run `speckit-specify`, `speckit-clarify`, `speckit-plan`, `speckit-tasks` and `speckit-analyze`. Wait for the maintainer to answer any numbered questions. Merge the approved spec PR before implementation starts. Planning can inspect components, but it writes the spec centrally and does not change application code. A spec-only or ADR-only PR does not put the issue in **In Review**, even when ready for review.

Every plan must address the maintainer guidance on the issue. Regardless of the planning path, record hard-to-reverse decisions about boundaries, contracts, identity, data or deployment in an architecture decision record (ADR) under `docs/adr/`.

### 5. Assign the issue

**Who:** Maintainer. **Status:** In progress.

Assign the issue to a person or Copilot, using `develop` as Copilot's base branch. Assigning an agent updates Status automatically. When a person starts work, move the card to **In progress** only if implementation review has not started.

### 6. Implement and open the PR

**Who:** Assignee or Copilot. **Publication:** Unpublished until release.

Create `feature/<name>` from `develop`. Implement scope, add tests and update the documentation.

Open one PR per repository to `develop`. Include `Refs #<issue>`, spec link and acceptance evidence.

To open a PR manually, replace the placeholders and run this command. It only opens the PR.

```powershell
gh pr create --repo "<owner>/<repo>" --base develop --head "feature/<name>" --title "<title>" --body "Refs #<issue>"
```

For bugs, document reproduction, expected and actual behavior and logs. Fix the cause, add a regression test and summarize the result.

Open the documentation PR in this site's repository at the same time, so it is reviewed with the code. If it describes behavior that is not yet in **Latest**, add one line per release it depends on to its description, for example `Release: Azure/agent-landing-zone@v7.7.0`. The **Release gate** check blocks the merge until each named repository's **Latest** release is that version or later. Documentation PRs without the line are not affected. See [Release gate](#release-gate).

Opening an implementation PR moves the issue to **In Review**, even as a draft. Mark a ready PR **Ready for review** and approve workflow if GitHub asks. Board sync reconciles any delayed status.

### 7. Review and merge the feature PR {: #7-review-and-merge-the-feature-pr data-toc-label="7. Review the feature PR" }

**Who:** Maintainer and reviewers. **Approval required.**

1. Request Copilot code review and read the diff, findings and required checks.
2. Compare the implementation with the spec, ADRs, maintainer guidance and acceptance criteria.
3. Have the assignee fix findings on the same branch.
4. Approve and merge to `develop` after the checks pass.
5. Confirm that the implementation PRs cover the issue's acceptance criteria.

The issue remains in **In Review** after the PR merges or closes. Publication remains `Unpublished` until the changes appear in a qualifying pre-release. Do not move release work to **Done** just because its PR merged.

### 8. Prepare the release PR

**Who:** Maintainer and Copilot.

Choose the changes ready to ship; a release need not include every issue in a Milestone. Release changed components first, then update the umbrella `manifest.json` with their compatible published versions.

Run `Prepare release` from `main` in GitHub Actions with version `x.y.z`. It checks the metadata, prepares `release/x.y.z` from `develop` and prints the exact command to open the PR to `main`. Review the branch and issue references before running that command.

Include only changes from merged implementation PRs. Keep verified `Refs #N` lines; do not use closing keywords or add the issues to the PR's Development section. Investigate conflicts or missing evidence before retrying.

### 9. Review and merge the release PR {: #9-review-and-merge-the-release-pr data-toc-label="9. Review the release PR" }

**Who:** Maintainer. **Approval required.**

Review the selected commits, component versions, changelog, release notes and required CI. After approval, merge the PR to `main`. The issues remain open and Publication stays `Unpublished`.

### 10. Cut the release

**Who:** `publish-release.yml`.

After a maintainer merges a qualified release PR, the merged commit's Quality gate runs. When it passes, the publication workflow verifies the release metadata and creates the tag and **pre-release**, using the tag as its title. The PR merge authorizes this automatic pre-release.

Review the published notes and component versions. If publication fails, inspect the workflow run and existing tag and release before any separately approved recovery.

Do not publish an umbrella release directly as Latest. On the next sync, Publication changes to `Pre-release` for issues whose implementation PRs are all included. Those issues stay open in **In Review** until completion.

### 11. Validate in Azure

**Who:** `release-validation.yml`.

The daily 09:00 UTC run selects the highest pre-release newer than Latest, or revalidates Latest if none exists. For a manual run, use this command only when Azure validation is authorized; it creates temporary test resources and does not promote:

```powershell
gh workflow run release-validation.yml --repo Azure/agent-landing-zone --ref main -f release_tag=vX.Y.Z -f providers=both -f promote=false
```

Replace `vX.Y.Z` with the tag to validate. Set `promote=true` only when promotion is authorized. The workflow tests Bicep and Terraform; it promotes to **Latest** only when both pass and syncs the `latest` deployment branch after promotion or successful scheduled revalidation. Eligible capacity failures can retry in another region during the same run. Other unclear failures are reported without an automatic retry. A maintainer may compare a failed pre-release with Latest; this deploys Azure resources but cannot promote. If both fail, the cause remains inconclusive.

| Failure | Action |
| --- | --- |
| Temporary Azure or executor problem | Resolve the cause and rerun validation for the same tag. |
| Product code or configuration defect | Fix it through `develop`, publish a new patch pre-release and validate it. |
| Cause unclear | Investigate the evidence and baseline results. Do not assume an Azure outage or promote manually. |

A failed candidate remains a pre-release until validation succeeds.

After promotion, re-run the **Release gate** check on the documentation PRs waiting for this release, then merge them. If a page names a release that never became **Latest**, for example in What's new, change it to the promoted version first.

### 12. Close the issues

**Who:** Board sync, after the release and delivery checks.

The sync sets Publication to `Release` when all implementation PRs are in validated Latest. After rechecking the issue, PR links and release, it records delivery and closes the issue as completed. GitHub's status sync then moves the card to **Done**.

If delivery evidence is missing or changed, the issue stays open and the report explains why. Resolve the blocker or finish the remaining work instead of changing Status manually. Milestone closure is a separate planning decision.

### Work without a release

Repository settings, board maintenance and independently published documentation may not need a product release. Validate the result and record the evidence in the issue, then close it as completed or move it to **Done**.

Do not attach an unrelated release to these tasks. Publication can remain empty or be cleared after closure. The sync does not change Publication on closed issues.

### Release gate

Merging to `main` in this site's repository publishes the documentation. The **Release gate** check keeps pages about unreleased behavior from going live early. It reads the PR description for lines in this format:

```text
Release: <owner>/<repository>@vX.Y.Z
```

| Description | Result |
| --- | --- |
| No `Release:` line | Passes. Use this for improvements to documentation of behavior already in **Latest**. |
| Each named repository's **Latest** release is the version or later | Passes. |
| A named release is not **Latest** yet | Blocks the merge. Re-run the check after promotion. |
| A line does not match the format, or names a repository that does not exist | Passes with a warning. Fix the line if the PR must wait. |
| GitHub cannot be queried | Blocks the merge. Re-run the check. |

A later version also passes. If `v7.7.0` fails validation and `v7.7.1` becomes **Latest**, the PR waiting for `v7.7.0` can merge. Editing the description runs the check again.

## Concepts behind the steps

The steps show the order of the work. This section explains the ideas behind them: how to read the board, how issues and pull requests are connected, how urgent fixes reach users and what the Copilot automations do. You do not need to learn it all before contributing, but it helps when a card moves unexpectedly or an issue stays open longer than you expected.

<a id="roadmap-board"></a>
<a id="agent-lz-board"></a>

### Reading the Agent LZ Board {: #reading-the-agent-lz-board data-toc-label="Agent LZ Board" }

The [Agent LZ Board](https://github.com/orgs/Azure/projects/536) is the single place where we follow all work. Issues live in `Azure/agent-landing-zone`, even when the code changes in a component repository, so one board shows the whole roadmap.

Each card answers four questions:

| Question | Where to look |
| --- | --- |
| Where does the work stand? | [Status](#status) |
| What did triage find, and is it waiting on anyone? | [Labels](#labels) |
| Has the change reached users? | [Publication](#publication) |
| Which code implements it? | [Pull requests](#pull-requests) that mention the issue with `Refs` |

Milestones group planned work, but they do not tell you whether something has shipped.

You rarely need to update these fields yourself. GitHub and [Board sync](#board-sync) keep them current based on assignments, pull requests and releases. People focus on the decisions: accepting an issue, choosing what starts next and confirming that the work is complete.

### Status: where the work stands {: #status data-toc-label="Status" }

Status tells you where the work is in its journey. A typical issue moves from left to right:

| Column | What it means | How a card usually gets there |
| --- | --- | --- |
| **Backlog** | The issue is accepted or still waiting for a decision, but it is not queued yet. | It was created or reopened. |
| **Todo** | The issue was chosen to start next. | A maintainer queues it, or a person is assigned. |
| **In progress** | Work is being planned or implemented before an implementation PR is opened. | Work starts or a spec or ADR PR is opened. |
| **In Review** | An implementation PR has been opened and the issue has not closed. | An implementation PR to `develop` is opened, including as a draft. It remains here after the PR merges or closes. |
| **Done** | The work is complete and the issue is closed. | Board sync closes it after the release, or a maintainer closes [work without a release](#work-without-a-release). |
| **Not planned** | The issue was closed without an implementation. | A maintainer declined it during triage. |
| **Duplicate** | Another issue already covers the request. | A maintainer closed it as a duplicate. |

For example, when Copilot opens a draft implementation PR with `Refs #123`, the issue moves to **In Review** and remains there after the PR merges or closes. A spec or ADR PR keeps the issue in **In progress** if no implementation PR has been opened.

A few behaviors are worth knowing:

- **Moving a card changes the issue.** Moving a card to **Done** or **Not planned** closes the issue, and moving a closed issue to an open column reopens it. Duplicates work differently: we close them on the issue page and select the original issue, because moving the card alone does not close it.
- **Assignment can move cards.** GitHub moves an issue that has not started to **Todo** when a person is assigned, and to **In progress** when an agent is assigned. When we assign an owner long before the work starts, we move the card back to **Backlog** so **Todo** only shows work that is really queued.
- **Pull requests have the final word.** Board sync recalculates Status from the PRs every hour. A manual move between open columns can be overwritten if the PRs tell a different story.
- **Development links are a shortcut.** Linking a PR in the issue's **Development** section lets GitHub update Status sooner, but `Refs` is still required. GitHub can temporarily move an issue to **In Review** for a linked spec or ADR PR. Board sync corrects this on its next successful run if no implementation PR has been opened. We avoid linking PRs that target `main`, because merging one could close the issue before the release is validated.

### Labels: triage results and pending decisions {: #labels data-toc-label="Labels" }

<a id="triage-label"></a>

Labels are notes about decisions and conditions. They do not create extra steps in the workflow, which is why the board has no Triage column and no `ready-for-release` label.

| Label | What it tells you | Who adds and removes it |
| --- | --- | --- |
| `triaged` | Automated triage has checked the issue. It is not maintainer approval. | Triage adds it and keeps it. |
| `needs-info` | The requester needs to provide missing information. | Triage adds it. Triage or the maintainer removes it after the follow-up. |
| `spec-driven` | The work should be planned with Spec Kit before implementation. | Triage recommends it. The maintainer makes the final decision. |
| `review-triage` | A maintainer still needs to accept, decline or clarify the issue. | The maintainer adds it and removes it after deciding. |

Pending maintainer decisions are found by filtering the **Board** view with `label:review-triage`. The label is more reliable than the column because an assignment or a PR can move an issue out of **Backlog** before the decision is made.

### Publication: whether the change has shipped {: #publication data-toc-label="Publication" }

Status tells you whether the work is done. Publication tells you whether users can get it. Think of it as the delivery tracker for an issue:

| Value | What it means |
| --- | --- |
| Empty | No implementation PR exists yet, or the work does not ship in a release, such as planning, spec-only work or repository settings. |
| `Unpublished` | Implementation has started, but not all of the merged changes are in a published release. |
| `Pre-release` | All implementation PRs are included in a published pre-release that is waiting for Azure validation. |
| `Release` | All implementation PRs are included in **Latest**, with verified validation evidence. |

For example, a fix merged into `develop` shows `Unpublished`. When release `vX.Y.Z` is published as a pre-release, the issue shows `Pre-release`. After Bicep and Terraform validation pass and `vX.Y.Z` becomes **Latest**, the issue shows `Release`.

Board sync updates this field for open issues. A merge into `develop` or `main` is not enough, because the sync checks commit history and the component versions pinned in the release's `manifest.json`. If new implementation work starts after a pre-release, the value returns to `Unpublished` until that work ships too. An existing `Release` value is kept even when later evidence conflicts, and the conflict is reported for review. In that case, `Release` shows the last validated delivery, not proof that every later PR has shipped.

**Publication is not completion.** A released issue can stay open when delivery checks are blocked. Reviewers check the acceptance criteria before merging. The sync does not change Publication on closed issues, cards in **Done**, archived items or draft cards, so older completed issues may have no Publication value. We review those individually instead of updating them in bulk.

### Pull requests: how code links to issues {: #pull-requests data-toc-label="Pull requests" }

Pull requests connect the board to the code. Because issues live in one central repository and code lives in five, each PR description mentions its issue explicitly:

```text
Refs #123
```

In a component repository, the reference includes the central repository:

```text
Refs Azure/agent-landing-zone#123
```

Board sync uses these lines to find the work for each issue. A PR without `Refs` is reported and can delay Publication updates or closure, even when it is linked in the **Development** section.

We do not use `Fixes`, `Closes` or other closing keywords. GitHub would close the issue as soon as the change reached `main`, before the release is validated.

Each kind of PR plays a different role:

| PR | Moves Status | Counts toward Publication |
| --- | --- | --- |
| Implementation to `develop` or `main` | Yes | Yes, including code, tests, CI and documentation |
| Spec or ADR only, under `specs/` or `docs/adr/` | In progress, unless an implementation PR has been opened | No |
| Release branch to `main` | No | No, it only carries the implementation commits |
| Back-merge from `main` or a release branch to `develop` | No | No |
| Hotfix implementation to a release branch | Can move Status | No, the maintainer completes it as part of the [hotfix](#hotfixes) |
| Implementation PR closed without merge | Remains In Review until the issue closes | No |

A merged implementation PR shows that work was integrated. The release tag and manifest show that it was delivered. A release PR or a merged spec does not, on its own, prove that a feature is implemented.

### Hotfixes: urgent fixes to the current release {: #hotfixes data-toc-label="Hotfixes" }

Most fixes follow the normal path: `develop`, then a release branch, then `main`. That path also carries every other change waiting in `develop`. A hotfix creates a shorter path when users cannot wait for the next release.

We use a hotfix only when a blocking defect or security vulnerability affects **Latest** and has no workaround. It works like this:

1. A central issue explains why the fix cannot wait.
2. A `release/x.y.z` branch is created from the **Latest** tag, using the next patch version. It contains only what users already have.
3. The fix is implemented and reviewed in a feature PR to that release branch, with `Refs`. If a component changes, it is released first and the manifest is updated.
4. The release PR to `main` is reviewed, the pre-release is published and validation runs for that tag with both providers and promotion enabled.
5. The release branch is merged back to `develop`, with `Refs` and without closing keywords, so the fix is not lost in the next release.
6. After the release is validated and promoted to **Latest**, the maintainer sets Publication to `Release` and closes the issue with a link to the release.

Because hotfix PRs target a release branch instead of `develop`, Board sync does not update Publication or close the issue. The maintainer completes the last step.

### Copilot automations: hourly and daily upkeep {: #copilot-automations data-toc-label="Copilot automations" }

Two scheduled Copilot automations handle repetitive work for the maintainer:

| Automation | Schedule | What it does |
| --- | --- | --- |
| [Board sync](#board-sync) | Every hour | Keeps Status and Publication current and closes issues that are complete. |
| [Automated maintenance](#automated-maintenance) | Daily | Fixes Code Quality, CodeQL and Dependabot findings through PRs to `develop`. |

Both run as local Copilot sessions under the maintainer's GitHub account, so the computer and Copilot app must be available when they are scheduled. Each run reports its results in the session and sends the maintainer a summary in Teams.

<a id="roadmap-sync"></a>

#### Board sync: how cards move and issues close {: #board-sync data-toc-label="Board sync" }

Board sync is the reason most cards move without anyone touching them. Every hour, it reads `agent-landing-zone` issues on the board, finds the PRs that mention them across all five repositories and compares them with the published releases. It updates Status and Publication on open issues and closes issues that meet the delivery checks. Before closing, it records delivery in an issue comment. For a completed issue already closed without a receipt, it adds one only when it can verify a release containing all implementation PRs. It does not reopen the issue or change its fields. Its report lists changes, blockers and warnings.

Closing an issue needs more care than moving a card. A release proves that code shipped, but not that the issue's acceptance criteria were met. Reviewers must check those criteria before merging. The sync closes an issue only when:

1. All implementation PRs are merged and included in **Latest**, including the pinned component commits.
2. The sync verifies successful Bicep and Terraform evidence for that release from `release-validation.yml`. It accepts qualifying promotion evidence or recorded revalidation of Latest.
3. The issue, PRs and release still match when the sync checks them again right before closing.

No separate manual completion record is required. When a card looks wrong, the report explains why. The cause is usually a missing `Refs` line, an unmerged PR or delivery evidence that needs review. We fix the cause instead of moving the card to **Done** manually, and the next run updates the board.

The receipt links a validated release and the implementation PRs. For a previously closed issue without a receipt, the sync checks published releases in order for one containing all referenced implementation PRs. If the first matching release lacks sufficient validation evidence, it reports a blocker rather than choosing a later release. Existing release links, missing references or incomplete delivery also require review. Standard Bicep and Terraform validation does not necessarily test every feature-specific scenario.

The promotion workflow attaches provider evidence and records it in the release notes. A later successful revalidation of Latest can also provide evidence through its recorded workflow run. Preserve those notes, links and assets when editing a release. If evidence is missing, investigate the run rather than adding an unverified claim or marker.

#### Automated maintenance: daily quality and security fixes {: #automated-maintenance data-toc-label="Automated maintenance" }

Automated maintenance keeps the repositories healthy without competing with feature work. Every day, it checks Code Quality, CodeQL and Dependabot findings in all five repositories. For each repository, it fixes up to 15 findings in separate quality and security PRs from `develop`, and it reports anything it cannot fix safely.

The two kinds of PRs are handled differently. Quality PRs can merge automatically after the required checks pass, if GitHub permits it. Security PRs and existing Dependabot PRs wait for maintainer review. Secret-scanning findings are reported but never handled automatically.

Maintenance PRs follow the same checks and release process as any other change, so their fixes ship in the next normal release. Only a fix that meets the [hotfix](#hotfixes) criteria uses the shorter path. The maintainer's summary lists actions, skipped findings and failures. For setup details, see the [automation guide and prompt](https://gist.github.com/placerda/efed13f40ff69c0fe6b376e29c2257c9).

### Ground rules {: #practices-and-safeguards }

A few principles hold everything together:

- **People approve, agents implement.** Maintainers approve scope, plans, PRs and publication. Copilot can do much of the work, but it does not approve its own changes or publish releases without permission.
- **Protected branches keep history reliable.** Changes to the five product repositories go through PRs and the required `quality-gate` check. Release PRs to `main` also require the release-branch check. We never force-push protected branches or move published tags.
- **Evidence over assumptions.** A change is complete when its acceptance criteria are verified, compatibility is preserved and gaps are reported. A passing build alone does not prove that deployment, authorization or infrastructure parity work.
- **Security findings get fixed, not hidden.** CodeQL, secret scanning, Dependabot and Code Quality find problems early. We do not suppress findings or disable checks just to get a passing result.
