# Updates & recovery

Use the existing deployment guides for changes to a deployed environment. Choose your
infrastructure provider below and follow the linked procedure, including its
prerequisites, validation and recovery guidance.

`azd init --template Azure/agent-landing-zone --branch latest .` is for a new local project,
not an update or recovery command. For an existing installation, keep its
reviewed source, select the existing environment with
`azd env select <environment-name>` and preserve provider, inputs and private
deployment records. A clean replacement runner must restore that same
revision and the records required by the linked recovery procedure.

| Task | Bicep | Terraform |
| --- | --- | --- |
| Review infrastructure changes | [Review changes](deploy-infra-only.md#review-infrastructure-changes) | [Review or recover](deploy-terraform-infra-only.md#reconfigure-or-recover-the-foundation) |
| Retry a full-stack installation | [Retry the same installation](deploy-full-stack.md#retry-the-same-installation) | [Retry and recover](deploy-terraform-full-stack.md#update-and-recover) |
| Redeploy applications only | [Redeploy applications](deploy-full-stack.md#redeploy-applications-only) | [Application-only changes](deploy-terraform-full-stack.md#update-and-recover) |
| Add MCP server or select NL2SQL tools | [Select, provision and deploy](agent-app-mcp.md#add-to-an-existing-installation) | [Select, provision and deploy](agent-app-mcp.md#add-to-an-existing-installation) |
| Review component outbound access | [Read-only review](deploy-infra-only.md#review-component-egress) | [Provisioning review](deploy-terraform-infra-only.md#step-5-review-and-provision) |
| Review recovery and rollback | [Rollback](deploy-full-stack.md#rollback) | [Update and recover](deploy-terraform-full-stack.md#update-and-recover) |
| Remove the foundation | [Remove the foundation](deploy-infra-only.md#remove-the-foundation) | [Remove the foundation](deploy-terraform-infra-only.md#remove-the-foundation) |
| Remove a full-stack environment | [Remove an environment](deploy-full-stack.md#remove-an-environment) | [Remove the environment](deploy-terraform-full-stack.md#remove-the-environment) |

For failures, use [Troubleshooting](troubleshooting.md). For application
settings, administration and monitoring, use
[Agent Application operations](application.md#operations).

For outbound-access changes, retain the
[policy ownership and subnet boundaries](configuration.md#outbound-access).
Remove owned rules with the current reconciliation workflow
[before reverting hooks](deploy-full-stack.md#outbound-rule-recovery).

For MCP, server compute and startup toolset selection are separate.
`MCP_TOOLSETS=[]` registers zero tools; `["nl2sql"]` needs its declared
catalog/model dependencies, SQL-owner approvals and active metadata version.
Provision matching dependencies and restart/redeploy after toolset changes.

Deselection stops initialization but does not delete retained catalog data or
automatically revoke old grants. Review retirement explicitly; recovery does not run direct SQL
inside the orchestrator. Embedding model/dimension changes need reindexing,
not just a runtime-setting refresh.

## Verify deployment metadata

From the reviewed platform checkout, run:

```bash
python -m config.deployment.metadata --check --environment <environment-name>
```

This read-only resource check loads native `DEPLOYMENT_METADATA` and verifies
the selected context, declared capabilities, live destinations and identities.
It does not publish runtime settings or complete deferred configuration.
Bicep reads the selected successful deployment. Terraform requires the
original initialized native working directory and backend configuration, and
rejects backend changes without reconfiguration or state migration.

For stale cached metadata or overlapping aliases, restore the intended
selection and refresh:

```bash
azd env refresh --environment <environment-name>
python -m config.deployment.metadata --check --environment <environment-name>
```

If the output is missing or incompatible, use a compatible platform checkout
and reprovision with the same provider, original root inputs, application/group
bindings and, for Terraform, original backend. Refresh cannot create a missing
output or reconstruct private binding records.

Repair missing ARM/output/identity read permissions, existing backend access or
private DNS/TLS connectivity without broadening runtime roles or guessing
destinations. Retain the selected operation's actual configuration and Key
Vault permissions. Metadata rejection precedes dependent changes.

Keep hooks and provider outputs from a compatible platform revision.
Do not roll a store-free environment back to store-dependent hooks. Recovery
does not delete an existing store or convert an application's runtime mode in
place. See [runtime configuration mode](configuration.md#runtime-configuration-mode).

## Additional Foundry projects

The configured additional-project list is additive. Removing an entry does
not retire the project, its host or its platform grants. The deployment
metadata lists only currently configured projects. Review the Foundry account
and ownership inventory to identify retained projects.

Preflight rejects invalid names, primary-project collisions, unowned name
collisions and unverified inventory. Restore the selected account and naming
inputs, read permissions and access to the complete inventory before retrying.
Do not delete a project, remove its ownership marker or bypass preflight to
make an update succeed.

Terraform also protects additional projects against implicit destruction.
An incomplete inventory or a proposed destroy can block a plan, including
environment teardown. Project retirement requires separate owner approval and
a reviewed process covering data, hosts, grants and shared resources. It is
not performed by omitting the input.

## Foundry capability-host naming

[Capability-host names](resource-naming.md#foundry-capability-host-names) are
initial-creation inputs. The hooks verify the selected provider, native parent
names and read-only inventory before dependent provisioning. Generic preflight
skip options do not bypass this check.

For a mismatch, restore the original name and parent inputs. Remove a proposed
override only if the existing deployment originally used generated naming.
Keep an established custom input on every subsequent run. For unreadable or
in-progress inventory, restore read access or wait for provisioning to finish
and retry. Do not delete a host, import a service-owned account host or change
its subnet binding to make a naming override succeed.

Native callers outside `azd` must run the same check before preview and apply.
Export the selected environment's subscription, tenant, environment name,
resource-group destinations and location, matching the native operation.
Use composed Bicep parameters or Terraform's resolved diagnostic envelope,
not the raw placeholder file:

```bash
python -m config.deployment.capability_hosts --provider bicep --input infra/bicep/main.parameters.json
python -m config.deployment.capability_hosts --provider terraform --input infra/shared/main.parameters.json
```

Run only the command for the provider selected in `azure.yaml`. The check
evaluates that foundation's shared native naming code locally, without
deploying resources or reading Terraform state. A supplied override therefore
requires the pinned Bicep compiler or Terraform executable, plus ARM read
access to the selected scope. Without overrides, this Python check adds no
inventory or compiler work.

Bicep uses incremental deployment. Terraform checks native inventory for
every enabled, accelerator-managed host, including generated names. Removing
an established custom input therefore cannot authorize a replacement with
the generated name.

Terraform requires a known inventory decision during `plan`. A different
existing name, unreadable inventory or an apply-time-only decision blocks
planning before a host replacement can run. This does not add
`create_before_destroy` to hosts or parent dependencies, or authorize a rename,
automatic import or migration. Restore read access and the last successful
name and parent inputs before planning again. Do not use partial targeting
or state edits to bypass this check.

For deliberate teardown after a rejected change, restore the last successful
inputs before running the provider's normal removal procedure. This applies
to pending parent inputs too, not only the host name.

Inventory is a point-in-time check, not a transaction lock. Use one authorized
writer, rerun verification before applying a saved plan and discard stale
plans. Service singleton enforcement is the final race boundary. Do not
bypass a rejection or delete the current host.

## PostgreSQL data protection

[Optional PostgreSQL recovery/removal](postgresql.md#protection-recovery-and-deliberate-removal)
requires the original immutable creation-intent record and independent server
CanNotDelete lock outside both provider graphs/state. Same-binding protection
recovery is supported; missing/corrupt records are not adoption/deletion permission.
Down/disable/replacement stop before either provider teardown. Manual removal
needs backup/PITR review, exact inventory, consumer shutdown, data-owner approval
and state/discovery reconciliation; preserve shared DNS/RGs. Privileged bypass
and the partial-provision window remain risks. SQL bootstrap is manual and
restartable across two databases, not cross-database atomic.
