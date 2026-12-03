# Engineering workflow

This page tells you how maintainers, contributors and agents work together on Agent Landing Zone. Use it to take one feature from an issue to a validated release.

The workflow combines a [Kanban](https://learn.microsoft.com/devops/plan/what-is-kanban) board, [GitFlow](https://nvie.com/posts/a-successful-git-branching-model/) branching and [spec-driven development](https://github.blog/ai-and-ml/generative-ai/spec-driven-development-with-ai-get-started-with-a-new-open-source-toolkit/) for issues labeled `spec-driven`, with GitHub Copilot working at each step. Work is pulled from the board when someone has capacity, and releases go out when a set of changes is ready.

The process applies to these repositories:

- `Azure/agent-landing-zone` (main repository)
- `Azure/agent-app-mcp`
- `Azure/agent-app-ui`
- `Azure/agent-app-orchestrator`
- `Azure/agent-app-ingestion`

All work is tracked in [Agent Landing Zone Roadmap](https://github.com/orgs/Azure/projects/536).

!!! warning "Rollout in progress"
    Some parts of this workflow are not active yet:

    - The new version of **Roadmap sync** is not installed. Until it runs, no automation sets the status from `Refs` PRs, sets **Publication** or closes issues after a release.
    - The `issue-triage` workflow does not add the `review-triage` label yet.

    The Roadmap columns, the **Publication** field and status sync are active.

This workflow was written for the Agent Landing Zone open-source project, but nothing in it is specific to this project. You can reuse it in your own project: copy the issue templates, the `issue-triage` workflow and the release validation, then change the repository names and the Azure checks.

## Overview

The diagram shows the decisions and loops from issue to validated release. Milestones are planning groups, not release gates. The maintainer can release a ready set of changes before a Milestone is complete. The small numbered circles match the [steps](#steps) below.

![Agent Landing Zone activity diagram](images/engineering-process-activity.png)

## Roadmap board

The Roadmap shows three different kinds of information. Do not use one of them to show another:

| Information | Where it shows | Source |
| --- | --- | --- |
| Work state of the issue | **Status** column | The native GitHub issue status |
| Integration stage | The PRs that refer to the issue with `Refs #N` | The PRs to `develop` and the release PR to `main` |
| Publication stage | **Publication** field | Roadmap sync, from the implementation PRs and release evidence |

The Roadmap has no **Triage** or **Ready for release** column. The `review-triage` label replaces the Triage column. The **Publication** field replaces the Ready for release column and the `ready-for-release` label.

### Status

The Status columns are the native GitHub [issue statuses](https://docs.github.com/en/issues/tracking-your-work-with-issues/learning-about-issues/about-issue-statuses). Status sync is enabled on the Roadmap, so GitHub keeps the issue and its card in sync. A change on the issue moves the card. A move of the card changes the issue.

| Column | Meaning | Issue state |
| --- | --- | --- |
| Backlog | New work and ideas. Pending triage is labeled | Open |
| Todo | Work queued to start. Pending triage is labeled | Open |
| In progress | Work has started and is not complete | Open |
| In Review | A PR for the issue is ready for review | Open |
| Done | Validated and complete, or shipped in a validated Latest release | Closed as completed |
| Not planned | Closed without planned implementation | Closed as not planned |
| Duplicate | Closed as a duplicate of another issue | Closed as duplicate |

Know these sync rules before you move a card:

- New and reopened issues start in **Backlog**.
- A move to **Done** or **Not planned** closes the issue immediately. A move to an open column reopens a closed issue.
- A move to **Duplicate** does not change the issue. To mark a duplicate, close the issue as a duplicate on the issue page and select the original issue.
- Do not move work that needs a release to **Done** by hand. The move closes the issue at once, without the Roadmap sync checks. Roadmap sync closes this work after its Latest release is validated (step 12). The exceptions are [Work without a release](#work-without-a-release) and [Hotfixes](#hotfixes).
- Draft items in the Project are not issues. They have no issue status.

GitHub and Roadmap sync also change the status of open issues automatically. These status changes never close or reopen an issue.

**GitHub** changes the status on assignments and on changes to PRs in the issue's **Development** section. These changes move an issue forward only. The one exception is an issue in **In Review**, which goes back to **In progress** when its last ready linked PR leaves review.

| Event | From | To |
| --- | --- | --- |
| A person is assigned | No status or Backlog | Todo |
| Copilot or another agent is assigned | No status, Backlog or Todo | In progress |
| A linked draft PR is opened or reopened | No status, Backlog or Todo | In progress |
| A linked PR is ready for review, or a linked draft PR is marked ready | No status, Backlog, Todo or In progress | In Review |
| The last ready linked PR goes back to draft, closes without merge or is unlinked | In Review | In progress |

In this table, a linked PR is a PR in the issue's **Development** section. That link is optional (step 6). GitHub does not react to a PR that only refers to the issue with `Refs #N`. The merge of a linked PR into `develop` does not change the status. When a linked PR merges into `main`, GitHub closes the issue (step 6).

**Roadmap sync** sets the status from the PRs that refer to the issue with `Refs #N`. It runs every hour, so a change can take up to one hour.

| PRs that refer to the issue | Status |
| --- | --- |
| One or more PRs are open and ready for review | In Review |
| No PR is ready for review, and one or more PRs are drafts or merged | In progress |
| All PRs were closed without merge | In progress, only if the issue is in In Review. Otherwise no change. |
| No PR | No change |

- Release PRs, from `release/x.y.z` to `main`, and back-merge PRs, from `main` or `release/x.y.z` to `develop`, do not count.
- For the status, a spec PR counts the same as an implementation PR.
- After the PRs merge, the issue goes back from **In Review** to **In progress**. A merged PR can also move an issue from **Backlog** or **Todo** to **In progress**.
- When the PRs give a status, they decide it. If you move the card to a different column that keeps the issue open, Roadmap sync moves it back on the next run.
- If you remove the `Refs` line from a PR, that PR no longer counts. If no other PR refers to the issue, Roadmap sync does not change the status. Move the card yourself.

GitHub changes the status only when the person who causes the change has triage access or higher. Roadmap sync uses a maintainer's credentials, so it also sets the status for PRs from other contributors. Issue statuses are in public preview. Status sync works because the Roadmap and the five repositories belong to the same organization.

### Triage label

| Label | Meaning | Added by | Removed by |
| --- | --- | --- | --- |
| `review-triage` | Maintainer review is pending | `issue-triage` workflow, during the first triage (step 2) | The maintainer, after a decision (step 3) |
| `triaged` | Automated triage finished. It does not show that a maintainer confirmed the issue. | `issue-triage` workflow | Not removed |
| `needs-info` | The requester must answer questions | `issue-triage` workflow | `issue-triage` workflow or the maintainer |

An automatic status change can move an issue to another column before the maintainer review. For example, an assignment moves it to Todo, and a PR can move it to In progress. The `review-triage` label still shows that the review is pending. To find these issues, open the **Board** view of the Roadmap and filter with `label:review-triage`. Other views can hide some issues.

### Publication

**Publication** is a single-select field in the Roadmap. It shows if a change is available to users. It is independent from the status.

| Value | Meaning |
| --- | --- |
| `Unpublished` | The issue has an [implementation PR](#pull-requests). A PR is still open or a draft, or the merged change is not in a published release yet. |
| `Pre-release` | All implementation PRs of the issue are merged and in a published pre-release. |
| `Release` | All implementation PRs of the issue are merged and in a release that was validated and promoted to Latest. |
| Empty | The issue has no implementation PR, for example during triage, planning or a spec PR, or for a hotfix (see [Hotfixes](#hotfixes)). |

Roadmap sync sets the value automatically. No label or manual step is necessary. The first implementation PR, draft or ready, sets the value to `Unpublished`. The value stays `Unpublished` while an implementation PR of the issue is open or a draft. When all implementation PRs are merged, only a published release changes the value. If all implementation PRs close without merge, Roadmap sync does not change the value.

Roadmap sync never changes a `Release` value. If a new implementation PR opens later, a `Release` value stays, and Roadmap sync reports the issue. A `Pre-release` value goes back to `Unpublished`. Status sync does not change the value. Publication does not show branch or PR stages. A merge to `develop` or `main` does not change it.

Publication alone does not close an issue. Roadmap sync closes an issue only with a completion record (step 12). Work without a release can also get a value (see [Work without a release](#work-without-a-release)).

### Pull requests

Each PR refers to its issue with a `Refs #N` line in its description (step 6). These PRs show the integration stage. There is no field for it.

| What the PRs show | Integration stage |
| --- | --- |
| An implementation PR to `develop` is open | Implementation or review in progress |
| All implementation PRs of the issue are merged to `develop`, and no open release PR to `main` includes them | Integrated, not selected for a release yet |
| An open release PR to `main` includes them, with `Refs #N` | Release in preparation |
| The release PR is merged to `main`, and Publication is `Unpublished` | Waiting for publication |

An **implementation PR** refers to the issue with `Refs`, targets `develop` or `main`, and is open, a draft or merged. Roadmap sync finds these PRs automatically. It uses them to set Publication and to close the issue. These PRs with `Refs` are not implementation PRs:

- A spec PR or an ADR PR, which changes only files in `specs/` or `docs/adr/`.
- A release PR, from `release/x.y.z` to `main`.
- A back-merge PR, from `main` or `release/x.y.z` to `develop`.
- A PR to another branch, for example a hotfix PR to `release/x.y.z`.
- A PR that was closed without merge.

Spec, ADR, release and back-merge PRs do not show that the implementation is integrated or complete.

Other PRs to `develop` or `main` with `Refs` are implementation PRs, also when they change only tests, CI or documentation. A release tag is a snapshot of the whole repository, so a test change is part of a release when its commit is in the tag. This does not mean that the test files are deployed.

### Roadmap sync

**Roadmap sync** is a maintainer automation. It runs every hour in a local GitHub Copilot session, with a maintainer's GitHub credentials. It works only on open `agent-landing-zone` issues in the Roadmap that are not in **Done**. It does these tasks only:

- Sets the status to **In Review** or **In progress** from the PRs that refer to the issue with `Refs` (see [Status](#status)). It changes the issue status, and status sync moves the card.
- Sets **Publication** from the implementation PRs and the releases (see [Publication](#publication)). A release contains a PR when the merge commit of the PR is in the release tag. For components, Roadmap sync checks the commits pinned in the release's `manifest.json`. The PRs can be in any of the five repositories.
- Closes an issue as completed only when Publication is `Release` and the completion record confirms the implementation (step 12). For `Release`, the Latest release must be validated with Bicep and Terraform and promoted by `release-validation.yml`.

**Completion record.** The maintainer keeps a local completion record for Roadmap sync and edits it by hand. Roadmap sync reads it and never changes it. Roadmap sync needs the record only to close an issue. The record does not change Publication. For each issue, the record tells if the implementation is complete. When it is complete, the record also gives:

- The exact list of merged implementation PRs, for example `Azure/agent-landing-zone#130` and `Azure/agent-app-ui#45`.
- The SHA-256 hash of the issue description that the maintainer reviewed.

Roadmap sync closes an issue with `Release` only when all these conditions are true:

- The record has the issue and marks the implementation as complete.
- The PRs in the record are exactly the merged implementation PRs of the issue.
- The issue description did not change after the review. Its hash is the same as in the record.

Before it closes the issue, Roadmap sync checks again that the issue, its PRs and the Latest release did not change during the run. If a condition is false, the issue stays open with `Release`, and Roadmap sync reports it as blocked. Roadmap sync also reports an issue as blocked in these cases:

- The issue has implementation PRs, and a PR in its **Development** section is not one of them, for example because it has no `Refs` line. Spec, ADR, release and back-merge PRs are not reported. While that PR is open, Publication stays `Unpublished`. After it merges, Roadmap sync does not change Publication.
- The issue has the `Release` value, but the PRs now give a different value, for example because a new implementation PR is open. Roadmap sync keeps `Release`.
- The record has the issue, but the issue has no implementation PR.

Roadmap sync reports its changes, blocked issues and warnings in its Copilot session. When the report is not empty, or a run fails, the maintainer also gets it in Teams. Roadmap sync does not comment on issues or PRs. A PR with a closing keyword gives a warning. That PR counts only if it also has a `Refs` line. A failed run can be run again safely.

## Steps

### 1. Create the issue

**Who:** Anyone. A person or Copilot can open the issue. **Status:** Backlog.

1. Go to **Issues > New issue** in `agent-landing-zone`. Do this also for a change in a component repository.
2. Select a template.
3. Write the problem, the expected result and the acceptance criteria. Each criterion must be verifiable by a test or a manual check. For a bug, the expected behavior is the criterion.

If an issue is opened in a component repository, a maintainer transfers it to `agent-landing-zone`. Triage and Roadmap sync work only on issues in that repository. The new issue starts in **Backlog**, and the Project adds it to the Roadmap. Triage adds the `review-triage` label (step 2).

### 2. Check the issue

**Who:** Copilot (`issue-triage` workflow). **Status:** Backlog.

The `issue-triage` workflow is centralized in `Azure/agent-landing-zone`.
The component repositories direct issue reports to that repository. Triage
runs when an issue is opened or transferred, when its author answers a
`needs-info` question, and when a maintainer manually dispatches the workflow
with an issue number.

**Outcome on the issue:**

- The issue type is set to Bug, Feature or Task, if it has no type.
- One **Automated triage** comment is added. It is a table with the type, affected repositories, possible duplicates, missing information, acceptance criteria (verifiable, not verifiable or missing) and suggested path (`direct` or `spec-driven`, with a reason).
- The `triaged` and `review-triage` labels are added. The workflow may also add `spec-driven` using the criteria below, unless it was previously removed.
- If information needed to reproduce the problem or understand the requested outcome is missing, the comment asks the requester and adds `needs-info`. Maintainer-only investigation details do not trigger questions.

To prepare the comment, the agent searches the five repositories for duplicates, identifies the affected repositories and checks the issue for missing information.

**Requester reply.** When the requester answers in a comment or edits the issue, triage runs again. If the answers are complete, the agent removes `needs-info` without repeating them in another comment. Otherwise it asks the open questions again. After two rounds of questions, it removes `needs-info` and a maintainer follows up. Comments from other people do not start triage.

**Manual reassessment.** For an already triaged issue, the workflow updates
the suggested path and its reason in the existing **Automated triage**
comment instead of adding another comment. It preserves the rest of the
comment, keeps a present `spec-driven` label and does not restore one a
maintainer removed. If the existing comment cannot be identified or edited,
the run fails rather than creating a new one.

The agent adds `review-triage` only during the first triage and never removes
it. It does not change the Milestone, the status or the assignee. It does not
close the issue. A maintainer can add or remove `spec-driven`. Triage does not
automatically re-add it after a removal.

### 3. Set the direction

**Who:** Maintainer. **Human approval.** **Status:** Backlog to Todo.

1. Open the **Board** view of Agent Landing Zone Roadmap and filter by `label:review-triage`.
2. Read the triage comment.
3. If you have guidance, write it on the issue now. Start the comment with `Maintainer guidance:`. Guidance can be a solution idea, a limit or the result of a talk with the requester. The agent reads only what is on GitHub.
4. Select one result:

| Result | Action |
| --- | --- |
| Accept | Add, keep or remove `spec-driven` to confirm the path. Set the Milestone. Remove `review-triage`. Move the issue to **Todo**. |
| Need more information | Wait for the requester to answer the triage questions (`needs-info`). Add your own questions in a comment if needed. Keep `review-triage`. |
| Duplicate | On the issue page, close the issue as a duplicate and select the original issue. Remove `review-triage`. Do not only move the card to **Duplicate**, because that does not change the issue. |
| Not planned | Close the issue as not planned, or move the card to **Not planned**. Both close the issue. Give a short reason. Remove `review-triage`. |

Triage applies these criteria:

- **Feature:** add `spec-driven` by default. Skip it only for static content
  or an existing capability exposed without new product rules or open
  behavior decisions, when the expected result and any option defaults are
  specified.
- **Task:** do not add `spec-driven` automatically, even for complex work.
- **Bug:** use the bug workflow without `spec-driven` by default. Add it only
  when the issue explicitly identifies at least two open behavior decisions
  needed for the fix, each with two observable alternatives.

Repository, file, PR or parameter counts do not independently determine the
path. Triage explains its recommendation, and the current label is the
maintainer's final decision. See the
[triage workflow](https://github.com/Azure/agent-landing-zone/blob/main/.github/workflows/issue-triage.md)
for the complete criteria.

Do triage two times each week, or more.

<a id="4-plan-by-risk"></a>

### 4. Plan the work

**Who:** Copilot or a contributor, and the maintainer. **Human approval.** **Status:** Todo. A spec PR moves the issue to In progress or In Review.

Prepare a plan for the work. Use the current `spec-driven` label to select
the path. The maintainer answers questions and approves the spec before
implementation, or the short plan in the implementation PR:

| Label | Path | Result |
| --- | --- | --- |
| No `spec-driven` label | Issue with acceptance criteria, then a PR. | The short plan is at the top of the implementation PR (step 6). |
| `spec-driven` | Full Spec Kit flow. | A spec PR with `spec.md`, `plan.md` and `tasks.md`. |

Record a hard-to-reverse architecture decision in an ADR in `docs/adr/`,
regardless of which path the label selects.

**Direct path.** Record the short plan in the implementation PR. Go to step 5 to assign the work.

**Spec-driven path.** Spec Kit is central. Use it only in `agent-landing-zone`, also when the code changes in a component repository. The Spec Kit skills run in this sequence:

1. `speckit-specify`: what to build and the acceptance criteria.
2. `speckit-clarify`: questions about open points. The maintainer answers them.
3. `speckit-plan`: the technical plan and the affected repositories.
4. `speckit-tasks`: the tasks, each with its repository.
5. `speckit-analyze`: a check that the three files agree.

Ask GitHub Copilot to plan the issue from `develop`. When it has questions, it writes them as numbered questions and stops. Answer all of them at once. Copilot then completes the plan.

The result is a PR to `develop` with `specs/<number>-<name>/spec.md`, `plan.md` and `tasks.md`.

The spec PR refers to the issue with `Refs #N`, as in step 6. Roadmap sync sets the status from it. A draft spec PR moves the issue to **In progress**, and a ready one moves it to **In Review**. After the merge, the issue goes back to **In progress**. A spec PR does not set Publication, and it does not show that the work is integrated or released.

Planning can read the affected repositories, where access is available, but writes only the spec in `agent-landing-zone`. It does not change component code.

**Request for Copilot:**

```text
Use Spec Kit for this issue. Write spec.md, plan.md and tasks.md in specs/.
Give the repository for each task. Do not change code.
Round 1: run specify and clarify. Write numbered questions in the PR,
with options and a suggestion. Stop until I answer.
Round 2: save my answers in spec.md. Then run plan, tasks and analyze.
In the PR description, refer to the issue with Refs #N.
Do not use closing keywords such as Fixes or Closes.
```

**Approval.** For the spec-driven path, merge the spec PR to `develop`. For the direct path, approve the implementation PR.

Each plan must have a "Maintainer guidance" section. It tells how the agent used each guidance item, or why it did not. Do not approve the plan until all items have an answer.

**ADR (only if necessary).** If the plan has a decision that is hard to reverse, ask Copilot to write an ADR in `docs/adr/` in the plan PR. Examples are repository boundaries, contracts, identity, data and deployment topology. The maintainer reviews the options and sets the ADR status to `Accepted` when they approve the plan.

### 5. Assign the issue

**Who:** Maintainer. **Status:** Todo to In progress.

Assign the issue to a person or Copilot. When assigning Copilot, use base branch `develop`. An agent assignment moves the issue to **In progress** automatically.

A person assignment does not move an issue that is already in Todo. Move it to **In progress** yourself. If you do not, Roadmap sync moves it within an hour after the first PR with `Refs` opens. On the spec-driven path, the merged spec PR already keeps the issue in **In progress**.

### 6. Implement and open the PR

**Who:** The assigned person or Copilot. **Status:** In progress to In Review. **Publication:** Empty to `Unpublished`.

The assignee implements the approved scope, updates tests and documentation, and opens a PR to `develop`. Make the affected repositories available in the working session and use a `feature/<name>` branch in each repository that changes. One session can coordinate the implementation, but each repository still has its own PR, checks and review. For infrastructure changes, keep Bicep and Terraform aligned.

**Bug fixes.** The `agent-landing-zone` repository includes the Spec Kit bug
extension. Start the session there and make the affected code repository
available. Use the same `slug` for all three skills:

1. `/speckit-bug-assess`: investigate the report and propose a fix without
   changing source code.
2. `/speckit-bug-fix`: implement the reviewed fix. If the issue is
   `spec-driven`, approve its plan before implementation.
3. `/speckit-bug-test`: repeat the original reproduction and run relevant
   tests. If the reproduction was not run, report the result as partial.

The skills write their reports under `.specify/bugs/<slug>/`. Keep the reports
together and summarize the diagnosis and verification evidence in the
implementation PR rather than posting a separate issue comment for each step.

**Maintainer:** Make sure that user-facing documentation is updated in [AI Landing Zones](https://github.com/Azure/AI-Landing-Zones).

Keep the central issue and spec as the coordination point for multi-repository work. Every implementation PR refers to the central issue with `Refs` and links to the spec. Separate sub-issues are optional for tracking and do not require separate Copilot assignments.

**Request for Copilot:**

```text
Implement this issue from develop.
Plan: <link to the spec, if there is one>. ADRs: <links, if there are any>.
Start the PR description with the plan: what changes, how to verify it, and the risks.
In each PR description, refer to the issue with Refs #N, or with
Refs Azure/agent-landing-zone#N in a component repository.
Do not use closing keywords such as Fixes or Closes.
If the issue has maintainer guidance, add a "Maintainer guidance" section.
Tell how you used each item, or why you did not.
Change only the approved scope. Include tests and documentation.
Map each acceptance criterion to the test that covers it, or to the manual check and its evidence.
Tell what you validated and what you could not validate.
```

If implementation needs Azure access, make sure GitHub Copilot runs in an environment authenticated to Azure.

When the PR is ready, the maintainer:

1. Confirm that it targets `develop` and that its description refers to the issue with `Refs`, without closing keywords. Fix the description if necessary.
2. Click **Approve and run workflows** if approval is required.
3. Mark the PR **Ready for review** if it is still a draft.
4. Check that the issue moves to **In Review** and that Publication is `Unpublished` within an hour. Roadmap sync makes these changes, so you do not need to move the card. If they do not occur, check the `Refs` line and the base branch of the PR.

**Refer to the issue.** Each PR refers to its issue with a `Refs #N` line in its description. In a component repository, write `Refs Azure/agent-landing-zone#N`. Roadmap sync reads these lines to find the PRs of the issue. It uses them for the status, Publication and the closure of the issue. Without the line, the PR does not count.

Do not use closing keywords, such as `Fixes #N` or `Closes #N`, in PR descriptions or commit messages. In a PR to `develop`, a closing keyword does not link the PR. When a commit with a closing keyword reaches `main`, GitHub closes the issue before the release is validated. Roadmap sync reports a warning for a PR with a closing keyword.

**Development link (optional).** You do not need to link the PR in the issue's **Development** section. If you link it, GitHub also changes the status from the PR, without the wait for Roadmap sync. For a PR in a component repository, add the link from the issue in `agent-landing-zone`. This needs write access.

Do not link a PR to `main`, for example a release PR. `main` is the default branch in the five repositories. When a linked PR merges into the default branch, GitHub closes the issue before the release is validated.

A linked PR still needs its `Refs` line. Without it, Roadmap sync does not count the PR. If the issue also has implementation PRs, Roadmap sync reports the issue and does not close it. Publication then stays `Unpublished` while the linked PR is open. After the merge, Roadmap sync does not change Publication. Spec, ADR, release and back-merge PRs are not reported.

### 7. Review and merge the feature PR

**Who:** Maintainer, Copilot code review and the person or Copilot implementing the change. **Human approval.** **Status:** In Review to In progress. **Publication:** `Unpublished`.

1. In **Reviewers**, select **Copilot**. Copilot code review writes review comments.
2. Read the diff, the checks and the comments.
3. Ask the assignee to address the findings. If Copilot is the assignee, use an `@copilot` comment. A person or Copilot makes the fixes on the same branch.
4. Compare the PR with the spec and the ADRs. Copilot code review does not do this.
5. Check that each acceptance criterion has a test or manual evidence in the PR description. This is the Definition of Done.
6. When the PR is correct and the checks pass, approve and merge it to `develop`.
7. Do not close the issue or move it to **Done**. GitHub keeps the issue in **In Review** after the merge. Within an hour, Roadmap sync moves it back to **In progress**.
8. When all implementation PRs of the issue are merged and the implementation is complete, add the issue to the completion record as complete. List its merged implementation PRs and the SHA-256 hash of the issue description that you reviewed. The record does not change Publication. Roadmap sync needs it only to close the issue (step 12). Publication stays `Unpublished` until a release with the change is published.

If an issue has more than one PR, each PR refers to it with `Refs`. Roadmap sync does not move the issue back to **In progress** while another PR of the issue is ready for review. Publication stays `Unpublished` while an implementation PR of the issue is open or a draft.

### 8. Prepare the release PR

**Who:** Maintainer and Copilot. **Status:** In progress. **Publication:** `Unpublished`.

The Milestone is the plan, not a release gate. The maintainer decides when to prepare a release, including an intermediate release before all Milestone issues are finished. The PRs included in the release confirm what is delivered. An issue goes into the release only if its PR is in the release commit.

1. Create the branch `release/x.y.z` from `develop`.
2. Create a release issue. Assign it to Copilot with the base branch `release/x.y.z`.
3. Copilot, or the maintainer, updates `CHANGELOG.md` and the release notes. For an Agent Landing Zone release, also update `manifest.json`.
4. Build the issue list by comparing the planned Milestone with the PRs merged into the release branch since the previous release. Check the issues that each PR refers to with `Refs` and confirm that the relevant changes are in the release commit. In the release notes, add an `## Issues included` section with each included issue from this repository:

   ```md
   ## Issues included
   - #123
   - #130
   ```

   The list documents the release. Issue closure does not depend on it.

5. If Copilot made a preparation PR, review and merge it to `release/x.y.z`.
6. Open a PR from `release/x.y.z` to `main`. Add one `Refs #N` line for each issue. Do not use closing keywords such as `Closes`, and do not link the PR in the **Development** section of the issues. The merge to `main` must not close the issues. Roadmap sync does not count the release PR for the status or for the closure.

If the release needs a new component version, release the component first. Then point `manifest.json` to the published version.

### 9. Review and merge the release PR

**Who:** Maintainer. **Human approval.** **Status:** In progress. **Publication:** `Unpublished`.

Review the versions, the changelog and the `Issues included` list against the Milestone and merged PRs. Check that the required CI and tests pass. Approve and merge the release PR to `main`. The issues stay open in **In progress**, and Publication stays `Unpublished` until the pre-release is published.

### 10. Cut the release

**Who:** Maintainer, or a local agent with approval. **Human approval.** **Status:** In progress. **Publication:** `Unpublished` to `Pre-release`.

These steps apply to the Agent Landing Zone release. Release components first if needed. Cut the release after the release PR is merged:

1. Confirm the version and component versions, and prepare the release notes, including `## Issues included` and `## Component versions` from `manifest.json`.
2. Publish a pre-release from the release commit on `main`, using that version for the tag and title, for example `v1.2.3`.

   ```text
   gh release create vX.Y.Z --prerelease --title vX.Y.Z --target <release commit> --notes-file notes.md
   ```

GitHub Copilot can run this command with maintainer approval and the exact tag.

Within an hour after the pre-release is published, Roadmap sync sets Publication to `Pre-release` for each issue whose implementation PRs are all merged and in it. An issue with an open or draft implementation PR stays `Unpublished`. The issues stay open.

### 11. Validate in Azure

**Who:** GitHub Actions, or the maintainer for a manual run. **Status:** In progress. **Publication:** `Pre-release`.

The scheduled `release-validation.yml` workflow runs daily at 09:00 UTC. It selects the highest pre-release newer than Latest and validates it. The maintainer can instead start it manually with `release_tag=vX.Y.Z`, `providers=both` and `promote=true`.

The workflow deploys and tests the release in Azure with Bicep and Terraform, one provider at a time. If both pass, it attaches the evidence and makes the release **Latest**. If there is no newer pre-release, the daily run revalidates Latest without promotion.

**Planned: AI quality and safety.** Before a release becomes **Latest**, the validation will also evaluate the deployed solution:

- Quality evaluations, for example groundedness and relevance, with Foundry evaluations.
- Safety evaluations, for example jailbreak attempts and harmful content.
- A red teaming run with the AI Red Teaming Agent against the deployed endpoint.

A release will pass when the results meet a minimum threshold and are not worse than the previous release. The results will be published with the release as a transparency note.

If candidate validation fails, the release stays a pre-release and Publication stays `Pre-release`. Do not make a release Latest manually. Roadmap sync accepts only a Latest release that `release-validation.yml` promoted.

The workflow classifies failures from the failed command's error codes and Azure Service Health incidents that overlap the run and affect the region and a service mentioned in the command. A known product error opens or updates a regression issue in `agent-landing-zone`, with the provider and evidence link. Azure availability or executor failures produce a warning, not a regression issue, regardless of how many days they last.

When the cause is unclear for a candidate, the workflow dispatches a Latest baseline run with the same failed providers, region and hosted-agent resource scope, without promotion. If the baseline passes, it reports a candidate regression with links to both runs. A failing or inconclusive baseline does not prove an Azure outage. The evidence remains visible for maintainer investigation. A regression issue for a tag closes automatically only when that exact tag passes with both providers.

Select one action:

| Cause | Action |
| --- | --- |
| Temporary Azure problem, for example quota, capacity or a timeout | Start `release-validation.yml` again for the same tag. |
| Code or configuration must change | Fix it on a feature branch from `develop`. Make a new version and validate it. |

### 12. Close the issues

**Who:** Roadmap sync and the Roadmap. **Status:** In progress to Done. **Publication:** `Pre-release` to `Release`.

Within an hour after a release becomes Latest, Roadmap sync checks its validation evidence and the component commits pinned in its `manifest.json`. When all implementation PRs of an issue are in the release, Roadmap sync sets Publication to `Release`. It closes the issue as completed only when the [completion record](#roadmap-sync) confirms the implementation. Status sync then moves the card to **Done**. This works for PRs from all five repositories.

Roadmap sync does not comment on the issue. Its report in the Copilot session lists each closed issue with its PRs and the release.

A pre-release never closes an issue. An issue stays open while its release waits for validation, or when Latest does not contain all its implementation PRs. Without a completion record, the issue stays open with `Release`, and Roadmap sync reports it as blocked.

Fix the cause that the report gives, for example a missing record, a missing `Refs` line or a changed issue description. The next run checks the issue again. Do not move the issue to **Done** by hand, because that skips these checks.

Milestone closure is a separate planning decision, not a consequence of publishing a release. Unreleased issues can remain in the Milestone or move to another one when the plan changes.

### Work without a release

Some tasks do not need a release, for example a change to a repository setting or to the Roadmap. If such a task has an implementation PR, Roadmap sync cannot tell it from release work. It sets Publication as for other issues.

When the work is validated, move the card to **Done**, or close the issue as completed. The move closes the issue at once, without the Roadmap sync checks. Add the validation evidence in a comment. Do not use an unrelated release as evidence. You do not need a completion record.

After you close the issue, you can clear Publication. Roadmap sync does not change closed issues, so it does not set the value again. If you clear it before you close the issue, the next run sets it again.

## Hotfixes

Use a hotfix only when the **Latest** release has a defect that blocks users or a security vulnerability, and no workaround exists. All other fixes follow the normal steps.

1. Create the issue in `agent-landing-zone` and explain why it cannot wait for the next release.
2. Create the branch `release/x.y.z` from the Latest release tag, not from `develop`. Use the next patch version.
3. Make the smallest fix on a `feature/<name>` branch from that release branch, and open a PR to it. Refer to the issue with `Refs #N` in the PR description, as in step 6. Review and merge it as in step 7, but do not add the issue to the completion record. If the fix is in a component, release the component first and update `manifest.json`.
4. Open the release PR to `main` and cut the pre-release, as in steps 8 to 10.
5. Start `release-validation.yml` manually with `release_tag=vX.Y.Z`, `providers=both` and `promote=true`. The daily run picks the highest pre-release, which can be a different version.
6. Merge the release branch back into `develop` with a PR that has `Refs #N` in its description.
7. When the hotfix is **Latest**, set Publication to `Release` and close the issue as completed. Add a comment with a link to the release. Roadmap sync cannot do this for a hotfix, because the fix PR merges to the release branch, not to `develop` or `main`. Roadmap sync does not set Publication for the issue.

## Practices and safeguards

These practices apply to every change, in all five repositories:

- **Human approval at the gates.** A maintainer approves the direction, the plan or spec, each PR and each release, and records when the implementation of an issue is complete. Agents propose and implement. They do not publish releases or approve their own work, and they merge only Code Quality maintenance PRs that passed the quality gate.
- **Choose the planning path.** Use Spec Kit for issues labeled `spec-driven` and a short plan in the implementation PR for other issues. Record hard-to-reverse architecture decisions in an ADR, regardless of the path.
- **Protected branches.** Rulesets protect `main` and `develop` from deletion and force pushes, and every change arrives through a PR. Only `release/x.y.z` branches can merge to `main`. Version tags `v*` cannot be moved or deleted.
- **Required quality gate.** The `quality-gate` check must pass before a PR merges to `develop` or `main`. It runs each repository's tests, lint, build and contract checks, and it validates the agents and skills.
- **Copilot code review.** The maintainer requests a Copilot code review on each PR before reviewing it.
- **Infrastructure parity.** Bicep and Terraform stay aligned, and the release is deployed and tested in Azure with both before it becomes **Latest**.
- **Security and quality scanning.** These GitHub features run automatically on each repository:
  - **CodeQL code scanning** for Python, GitHub Actions and, where the repository has it, JavaScript and TypeScript. It runs on PRs and on the default branch.
  - **Secret scanning** for credentials committed to the repository.
  - **Dependabot alerts** for vulnerable dependencies, and **Dependabot version updates** that open weekly PRs to `develop` for packages and GitHub Actions.
  - **Code Quality** findings for maintainability and reliability issues.
- **Daily security summary.** The maintainer receives a daily summary of open security alerts and Code Quality findings across the five repositories.

## Automated maintenance

[Security alerts](https://docs.github.com/en/code-security/getting-started/github-security-features), [Dependabot alerts](https://docs.github.com/code-security/concepts/supply-chain-security/about-dependabot-alerts) and [Code Quality findings](https://docs.github.com/code-security/code-quality) follow a separate flow that runs in parallel with feature work. It uses the same quality gate and the same release. The [automation guide and prompt](https://gist.github.com/placerda/efed13f40ff69c0fe6b376e29c2257c9) explain how to reproduce it.

1. **Collect.** A daily GitHub Copilot automation is configured to read the open Code Quality findings, CodeQL alerts and Dependabot alerts of each repository. It runs locally with the maintainer's GitHub CLI credentials, without a separate PAT secret in the repository. The computer and app must be available.
2. **Fix.** In each repository it fixes up to 15 findings, on a branch from `develop`, in two PRs: one for Code Quality and one for security. It runs the local checks before pushing. It never dismisses an alert, adds a suppression or disables a rule. It explains findings that it could not fix safely.
3. **Merge.** The automation attempts to merge the Code Quality PR to `develop` after the `quality-gate` and other required checks pass, provided GitHub permits the merge. The security PR always waits for maintainer review, as in step 7.
4. **Dependabot.** Dependabot alerts that already have a Dependabot PR are left to that PR. The maintainer merges it after the quality gate passes.
5. **Secrets.** Secret scanning alerts go to the maintainer only.
6. **Release.** The fixes go out with the next release.

The automation sends a summary to the maintainer in Teams when there are new actions, skipped findings or failures. A security alert with high or critical severity in the Latest release follows the hotfix path.