# Deploy infra only with Terraform

## Objective

Create and configure the Agent Landing Zone Azure foundation using the native
azd Terraform provider, without building or publishing application images.
Use the product's `infra/terraform/` composition.

To deploy application code as well, use
[Deploy full stack with Terraform](deploy-terraform-full-stack.md).
For the default Bicep path, use
[Deploy infra only with Bicep](deploy-infra-only.md).
[Terraform templates](terraform.md) explains the architecture and
[validation scope](terraform.md#validation-scope).

## Prerequisites

Complete [Deployment prerequisites](deployment-prerequisites.md), including **Terraform state**. From **Microsoft Entra ID**, a Hosted agent needs only the Foundry audience.
Install [Terraform](https://developer.hashicorp.com/terraform/install) at a version supported by the checked-in Terraform configuration and AVM dependencies.
Microsoft documents the native
[azd Terraform provider](https://learn.microsoft.com/azure/developer/azure-developer-cli/use-terraform-for-azd)
as beta. Use Terraform **1.13.0** and azd **1.37.1**, the versions used for
verification.

Review the [network design](network-isolation.md) and [Sizing & cost planner](sizing-cost-planner.md). Infrastructure-only is still billable.

Commands marked `bash` use Bash syntax. Replace every `<placeholder>` with an
approved value. In PowerShell, remove any Bash continuation backslashes and
run the command on one line.

## Procedure

<a id="step-1-get-the-product-source-and-select-terraform-once"></a>

### Step 1: Initialize the project and select Terraform once

Create a **new, empty directory**, outside an existing checkout:

```bash
mkdir agent-landing-zone
cd agent-landing-zone
azd init --template Azure/agent-landing-zone --branch latest .
```

The trailing `.` initializes the current directory rather than creating a
template-named subdirectory. Interactive init asks for an environment name
and creates/selects it; **do not create it again in Step 2**. To supply the
name explicitly, use
`azd init --template Azure/agent-landing-zone --branch latest --environment <environment-name> .`
instead of the init command above. Initialization does not provision resources.
Do not add `--up`: select Terraform and configure its backend and inputs first.

[Prepare Python](deploy-full-stack.md#prepare-python) in this project and
keep its environment active.

In the **root** `azure.yaml`, set these fields while preserving services,
hooks and other settings:

```yaml
infra:
  provider: terraform
  path: infra/terraform
  module: main
```

Run all lifecycle commands from this product root, alongside `azure.yaml`,
`manifest.json` and `main.parameters.json`, not from `infra/terraform/`.
Provider selection applies to the whole project, not to an individual azd
environment; use its Terraform configuration for provisioning, updates and
removal. The template initializes with Bicep by default, so complete the edit
above before provisioning. No separate Terraform template is required.

### Step 2: Authenticate and select the target

Use the dedicated environment created in Step 1:

```bash
az login
azd auth login
az account set --subscription <subscription-id>
azd env set AZURE_SUBSCRIPTION_ID <subscription-id>
azd env set AZURE_RESOURCE_GROUP <dedicated-resource-group>
azd env set AZURE_LOCATION <region>
```

For an existing Terraform environment, select it with
`azd env select <environment-name>` and retain its approved inputs and backend;
do not reinitialize the template.
Confirm the cloud, tenant and subscription for both CLIs and Terraform.
Interactive use needs Azure CLI and azd sessions. Automation can supply
process-scoped `ARM_*` credentials for its selected authentication method.
The hooks do not change global authentication settings.

The supported clouds are `public`, `usgovernment` and `china`.
For CLI authentication, preprovision verifies the selected subscription and
active cloud metadata. For process credentials, select the cloud explicitly:

```bash
azd env set ARM_ENVIRONMENT <public-or-usgovernment-or-china>
```

If `ARM_ENVIRONMENT` is also present in the process, both values must agree.
Preprovision persists the canonical cloud for the backend and generates the
matching `azureCloud` provider/storage context. Do not edit that generated
context.

Preprovision detects a missing caller object ID for ordinary Azure CLI,
service-principal and managed-identity authentication. For certificate, OIDC
or custom managed-identity configurations, supply the caller explicitly:

```bash
azd env set AZURE_PRINCIPAL_ID <caller-object-id>
azd env set AZURE_PRINCIPAL_TYPE <User-or-ServicePrincipal>
```

Use the identity's **object ID**, not its client ID. Detection failures report
the required inputs. Explicit identity inputs do not authenticate the process;
keep credentials out of checked-in files.

Separate environment, resource-group, identity, data and configuration
boundaries by stage. Set the
[resource group destinations](configuration.md#resource-group-destinations)
before first provision. Preserve existing mappings on retries.

### Step 3: Prepare remote state outside the workload

An **existing Azure Storage account and blob container** are required. The
workload does not create or bootstrap them. Keep the backend outside **every**
workload resource group and outside the workload's Terraform-managed resources.
It must remain available after `azd down`.

Confirm the executor has [Terraform state access](deployment-prerequisites.md#terraform-state).
The backend uses Microsoft Entra ID for Blob authentication. Arrange
network access from each deployment runner, restricted access, retention or
backups, and an owner-reviewed recovery process.

Configure the selected azd environment:

```bash
azd env set TF_STATE_RESOURCE_GROUP <state-resource-group>
azd env set TF_STATE_STORAGE_ACCOUNT <state-storage-account>
azd env set TF_STATE_CONTAINER <state-container>
```

`TF_STATE_SUBSCRIPTION_ID` defaults to `AZURE_SUBSCRIPTION_ID`. For a backend in
a different subscription, also set:

```bash
azd env set TF_STATE_SUBSCRIPTION_ID <state-subscription-id>
```

The state key is `agent-landing-zone/${AZURE_ENV_NAME}.tfstate`, giving each
environment its own blob. azd renders the `infra/terraform/provider.conf.json`
template from these settings into `.azure/<environment-name>/infra/terraform/`,
including the canonical `ARM_ENVIRONMENT`, and passes it to `terraform init`.
Confirm the cloud, account, container and environment name
before provisioning; keep `.azure/` metadata private. See the official
[remote-state guidance](https://learn.microsoft.com/azure/developer/azure-developer-cli/use-terraform-for-azd#local-vs-remote-state)
and [Azure Storage backend reference](https://developer.hashicorp.com/terraform/language/backend/azurerm).

#### State protection

azd 1.37.1 passes `-lock=false` to Terraform plan and apply, so these operations
do not acquire the Azure Blob lease used for native state protection.
Use the execution and access controls below; they do not enable backend locking.

- **Individual environments:** local azd may operate the configured remote
  backend. Do not overlap writers to the same state.
- **Shared and production environments:** allow **one authorized
  writer/executor**, normally a pipeline. Restrict state write access to that
  executor and queue all operations without canceling an active run.
- **Serialize by actual state identity:** cloud, backend subscription, storage
  account, container and resolved state key. Branch-scoped concurrency and
  `cancel-in-progress` are insufficient. No other branch, checkout, terminal
  or pipeline may write the same state concurrently.
- **Keep workspaces separate:** each active environment operation needs its own
  checkout/workspace so generated inputs are not overwritten.

#### Private deployment records

Before persisting backend settings, the adapter creates
`.azure/<environment-name>/terraform-backend.json` on first use and verifies it
on subsequent runs. This immutable, nonsecret record binds the backend
subscription, resource group, account, container, resolved key and cloud.
Keep it private with the environment metadata.

Retain the original `resource-groups.json`, `terraform-resource-groups.json`
and application/environment bindings from that same directory. They record
destinations and Terraform group ownership. Restore these original records on
a clean runner before refresh, provisioning or teardown. Output refresh does
not reconstruct them; missing or changed bindings block the operation.

### Step 4: Choose the application and foundation inputs

Even an infrastructure-only deployment binds to an application definition.
Choose the application, topology and ingestion intent before first provision;
one environment binds to one application ID. For a custom definition, follow
[Bring your own app](build-your-own-app.md) and set:

```bash
azd env set AGENTLZ_APP_DEFINITION <path-to-app-definition.json>
```

For the supplied Agent Application, defaults are `ORCHESTRATION_HOST=hosted`
and `APPLICATION_MODE=conversational`, with the UI included automatically and
Agent App Ingestion off. History, feedback and attachments independently
default to off; workflow or `both` always requires UI metadata.
Hosted still needs the approved `HOSTED_AGENT_RESOURCE_SCOPE` before service configuration. Review the
[application and identity choices](deploy-full-stack.md#step-3-choose-the-application-and-network)
and configure [per-user document authorization](application-auth.md) before
deploying the application.

Use private networking for production or sensitive data:

```bash
azd env set NETWORK_ISOLATION true
```

Plan standalone or hub integration, existing VNet/DNS ownership, permitted
egress, models, optional resources and regions using
[Deployment choices](planning.md) and [Deployment settings](configuration.md).
Public endpoints are only for approved, short-lived evaluations without
sensitive data. Do not weaken isolation to recover a failure.

Use documented `azd env set` inputs and the **root `main.parameters.json`** for
structured values. Keep JSON booleans, numbers, arrays and objects in their
native types. For example, an empty public IP allowlist is the existing
`parameters.allowedIpRanges.value` entry set to `[]`.

Preprovision validates the provider/application binding, resolves the shared
topology and runs a typed adapter to generate
`infra/terraform/main.tfvars.json`. This file is ignored by Git and regenerated;
do not edit it.
For Terraform, the generated, ignored `infra/shared/main.parameters.json` is a
preflight-only diagnostic artifact, never a Terraform deployment input. Also leave generated `.azure/`
files to azd.

When a managed jumpbox is enabled and no password is supplied, Terraform owns
the persistent generated password. Treat state and generated inputs as
sensitive; the hooks do not generate a fresh password on each run.

### Step 5: Review and provision

Confirm the selected environment, source revision, provider/path, backend key,
destination groups, approved inputs, quota and permissions before applying.
Review the resolved resources, network exposure, routes and role changes.
The read-only application egress report is:

```bash
python -m config.deployment.egress --plan --environment <environment-name>
```

This report covers application egress only; it is not a Terraform infrastructure
preview. Obtain approval for the infrastructure changes before provisioning.

After the backend, inputs and infrastructure changes are approved:

```bash
azd provision
```

azd invokes Terraform and the shared pre/post-provision hooks. Provisioning
creates the foundation, reconciles access and configures services; it does
not build or publish application images or create a running hosted agent
version. Selected Container Apps may initially have placeholder images.
Reprovisioning must not restore placeholders over deployed application images.

Terraform outputs flow natively into azd without manual copying. Deployment
discovery reads only the approved `DEPLOYMENT_METADATA` output from the original
initialized native backend, after source sensitivity and backend-binding checks.
Preserve the reviewed root inputs, application/group bindings, backend records
and Entra-authenticated state access. The executor also needs read access to
selected ARM resources and identities, plus the operation's configuration rights.
See [metadata recovery](deployment-operations.md#verify-deployment-metadata).

In `appConfig` mode, Terraform publishes foundation-owned App Configuration connections, model
metadata and declared additional settings. Shared postprovision seeds only
missing defaults; the runtime publisher updates its explicitly owned keys.
See [configuration ownership](configuration.md#configuration-ownership-and-declarations).

The shared [platform output reference](deploy-infra-only.md#platform-outputs)
explains `AGENTLZ_PLATFORM_OUTPUTS` and flat keys published in App Configuration
under label `agent-lz`. The platform document is not the full azd output set.

For a compatible custom application, `containerEnv` can omit the store and
`none` performs no runtime injection. Neither mode publishes runtime settings to
a store merely because one exists. Selected platform setup still runs.
See [runtime configuration mode](configuration.md#runtime-configuration-mode).

## Validation

1. Confirm Terraform and **every required configuration step** succeeded.
   Record failures as incomplete even if an outer command returned success.
2. Inventory every destination group and compare new and reused resources with
   the approved inputs. Verify private endpoints in their actual groups.
3. Check backend access and state-key isolation without printing state or
   secrets. Confirm that resources and state refer to this environment.
4. Run the [metadata check](deployment-operations.md#verify-deployment-metadata).
   In `appConfig` mode, also read the expected runtime platform output:

    ```bash
    az appconfig kv show --endpoint <app-configuration-endpoint> \
      --key AGENTLZ_PLATFORM_OUTPUTS --label agent-lz --auth-mode login
    ```

5. From the intended runner, verify private DNS, TLS reachability, approved
   private-link connections and service data-plane roles. Do not expose public
   endpoints to bypass a failed check.
6. Confirm no application image build or publication occurred. A placeholder
   response is not evidence that application sign-in or retrieval works.

Keep the source revision, manifest, provider lock file, nonsecret inputs and
validation results. Protect state, plans, generated inputs, logs and `.azure/`.

## Complete deferred private configuration

If provisioning explicitly deferred service configuration while a connected
host was prepared, keep the same source, provider/path, application binding,
destination mapping, inputs and remote backend on that host.

Securely restore the [original deployment records](#private-deployment-records),
selected environment/application bindings and the exact reviewed parameter
declaration, including any required private declaration. Keep the same backend
and cloud. `azd env refresh` does not restore those records or declared intent.

Missing required declarations fail rather than being reconstructed from
defaults, outputs or state.
After restoring the environment, complete configuration:

```bash
azd env set RUN_FROM_JUMPBOX true
azd env set AZURE_SKIP_NETWORK_ISOLATION_WARNING false
azd hooks run postprovision
```

Verify platform outputs and data-plane readiness before deploying applications.
Do not bypass private-link approval or protected-retrieval gates.

## Reconfigure or recover the foundation

Keep the same provider and remote state. Back up required data and
configuration, preserve names, regions, application layout and group mappings,
and review proposed changes before re-running `azd provision`.
Use the coordinated product source, committed provider lock and reviewed
module versions for each update.

After a failure or interrupted run, pause the queue and confirm the executor
and its Terraform operation have stopped before starting any replacement.
Inspect actual resources and remote state, then recover or retry through the
same authorized executor. Do not use a parallel manual session for recovery.
If executor authority must move, revoke the former writer's access and confirm
it has stopped before authorizing its replacement.

Restore state only under an owner-reviewed recovery plan consistent with
actual resources, with other writes stopped. Reverting code does not restore
data or guarantee rollback.
Preserve state, resource names and security settings during recovery.

Every direct and transitive provider version is pinned exactly, with
Windows/Linux checksums in `infra/terraform/.terraform.lock.hcl`. Native azd
initialization uses `-upgrade`; the exact pins constrain provider selection.
Read-only lock-file validation runs separately in CI, not as an inline azd
option. Review provider and module updates deliberately.

### Hand off existing routing to the network team

This one-time procedure applies only when switching an existing Terraform
deployment to [customer-managed routing](configuration.md#customer-managed-routing)
and its state already contains the route table and default route created for an
explicit next hop. It is not needed for a new deployment. Without the handoff,
Terraform can plan to delete the existing table and route.

1. Pause other Terraform runs. Use the original initialized root and confirm
   the environment's subscription, backend, state key, and workspace. Save a
   verified, access-controlled state backup outside the checkout. State can
   contain secrets.
2. Use `terraform state list` and `terraform state show` to identify the exact
   table resource in `module.network_route_table` and the corresponding
   `azapi_resource.network_default_route` instance. Match both Azure IDs and
   record the existing route and subnet associations.
3. Before changing the routing inputs, use `terraform state rm -dry-run` with
   the two verified instance addresses. Then use `terraform state rm` with
   those same addresses and state locking enabled. Do not select a whole
   module, use a wildcard, or remove subnet or firewall state. This removes
   only Terraform ownership, not the Azure resources.
4. Select customer-managed routing and review the plan before applying. Stop if
   the plan creates, updates, or destroys routing resources, or changes a subnet
   routing association. This procedure does not transfer ownership of
   Terraform-managed VNet, subnet, or firewall resources. After applying,
   verify the original table, route, and subnet associations remain unchanged.
   The network team now owns the preserved routing resources.

To abort before applying, restore the prior inputs and recover the two state
entries under an owner-reviewed plan. Restore the backup only if no other
state writes occurred and it still matches Azure. Otherwise reconcile or
re-import the exact resources instead of replacing newer state. Review a fresh
plan before any apply.

## Add the application later

With the same configured foundation and bound application, continue at
[Deploy the application](deploy-terraform-full-stack.md#deploy-the-application).
`azd deploy` consumes the manifest pins and outputs; another provision is not
required merely to prepare the hosted image.
If a different identity runs `azd deploy`, give it the access in
[Another identity deploys the application](deployment-prerequisites.md#another-identity-deploys-the-application).

## Optional PostgreSQL before first provision

For a fresh custom consumer, choose Basic dedicated ACA NAT/restricted public PG
or isolated PE/DNS, then supply the explicit Entra admin. Follow
[Optional PostgreSQL](postgresql.md) for inputs/defaults, operator access and
manual OID-bound schema CRUD. No bundled runtime/NL2SQL/Cosmos migration occurs.

Preserve `.azure/<environment>/postgresql-binding.json`. Protection/readback
precedes additive discovery; same-binding recovery is supported. Retrofit,
disable and immutable replacement/down are blocked, including Terraform
state-scoped destruction. The independent lock is outside both provider graphs.
Review backups/exact ownership before separately approved removal. Privileged
bypass and the pre-lock partial-provision window remain risks.

## Remove the foundation

Removal is destructive and needs separate authorization. Inventory every
destination and dependent application, back up retained data, and review
Terraform ownership and the deletion scope, including reused resources and
hub/DNS attachments. Do not infer safety from a resource-group name or tag.

Use the same product root, Terraform configuration and selected environment.
The guard verifies the original common group binding,
`terraform-resource-groups.json` and `terraform-backend.json`. Missing records
or changes to the provider, groups or backend address block teardown.

Native azd delegates to **Terraform state-scoped destroy**, including owned
and bring-your-own split-group layouts. The hook does not issue imperative
resource-group deletion. Review the plan and all Terraform-owned groups:
owning a group can put its contents within the destruction boundary.
Bring-your-own groups retain their recorded lookup-only ownership.

At the verified azd **1.37.1**, review without deletion:

```bash
azd down --no-prompt
```

Without `--force`, that Terraform command previews and skips deletion.
After separate deletion approval, interactive `azd down` requests confirmation.
Automation can use `azd down --force` only to explicitly authorize destruction,
through the same single-writer queue. Do not use force or purge as a repair
shortcut or bypass a failed binding check.

The backend storage, container, permissions and recovery data must remain
outside workload teardown and available throughout recovery. Retiring that
backend is a separate owner-approved operation after workload retirement and
retention review. Preserve shared hub, DNS, monitoring and other reused
resources.
