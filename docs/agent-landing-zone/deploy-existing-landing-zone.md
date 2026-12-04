# Deploy to an existing landing zone

## Objective

Deploy the Agent Application into a landing zone that your organization
already operates. This guide is for application and platform teams whose
Azure team owns the subscription, network, DNS and the Azure services the
application uses.

## When to use

Choose the path that matches how the infrastructure was created.

| Situation | Path |
| --- | --- |
| The Agent Landing Zone infrastructure was already provisioned with the Bicep or Terraform infrastructure-only flow. | [Infrastructure already deployed with Bicep or Terraform](#infrastructure-already-deployed-with-bicep-or-terraform) (`azd deploy`) |
| The Azure team has already created Foundry, AI Search, Cosmos DB, Storage, App Configuration, Container Registry and the Container Apps environment without the Bicep or Terraform templates. `azd provision` will not run. | [Resources provisioned by your Azure team](#resources-provisioned-by-your-azure-team) (step&nbsp;by&nbsp;step) |
| You start from an empty subscription. | [Get started](get-started.md), or a full deployment with [Bicep](deploy-full-stack.md) or&nbsp;[Terraform](deploy-terraform-full-stack.md) |

`azd deploy` needs a prior `azd provision` from the same environment. When
your Azure team provisioned the resources, you replace its checks with the
manual steps below. [Validated releases](validated-releases.md) do not
cover these steps.

## Infrastructure already deployed with Bicep or Terraform

Use this path when the Agent Landing Zone infrastructure was provisioned
with [Bicep infrastructure only](deploy-infra-only.md) or
[Terraform infrastructure only](deploy-terraform-infra-only.md). Add the
application with `azd deploy` and no new provision, as described in
[deploy to an infrastructure-only environment](deploy-full-stack.md#deploy-to-an-infrastructure-only-environment).

## Resources provisioned by your Azure team

Use this path only when the Azure team has already created the application
resources and will not let the Bicep or Terraform deployment create them.

The Bicep and Terraform templates cannot adopt an existing Foundry account, application AI
Search, Cosmos DB, Storage, App Configuration, Key Vault, Container
Registry or Container Apps environment. It reuses only shared platform
resources such as the network, DNS and monitoring. See
[existing resources](configuration.md#existing-resources).

You still reuse the application repositories' deploy scripts, the role
mapping and the Search index templates. You replace the provisioning record
with manual configuration.

### What can be reused

| Asset | Repository | Use |
| --- | --- | --- |
| `scripts/deploy.sh` and `deploy.ps1` | Application repositories | Builds and pushes the image to your registry, then updates the Container App. Runs without azd. |
| `config.appdefinition --assign-roles` | Agent Landing Zone | Assigns component roles when resource IDs are set and apps are tagged. Grants fewer roles than the matrix. |
| `config/search/search.j2` | Agent Landing Zone | RAG index definitions |
| `contracts/platform-outputs-v1.schema.json` | Agent Landing Zone | Schema of the `AGENTLZ_PLATFORM_OUTPUTS` setting in App Configuration |
| `azd deploy`, `config.search.setup`, `config.containerapps.setup` and other configurators that run after provision | Both | Not usable. They need the provisioning record from `azd provision`. |

### Agree on responsibilities and permissions

Agree who does each task before you start. A typical split is:

1. The Azure team creates the resources, private endpoints, DNS records
   and managed identities. It can also assign the runtime roles in Step 3.
2. The application team configures the Container Apps, seeds App
   Configuration, creates the Search index and deploys the images.

Each step needs only scoped roles on the resources it changes, and no step
needs **Owner**. Before you start, share the detailed list below with the
Azure team.

<details markdown="1">
<summary>Permissions for each step</summary>

| Task | Minimum permission | Scope |
| --- | --- | --- |
| Push locally built images | AcrPush | Container&nbsp;registry |
| Build images with ACR Tasks (`BUILD_MODE=acr-task`) | Container&nbsp;Registry&nbsp;Tasks&nbsp;Contributor | Container&nbsp;registry |
| Update Container Apps and their identities | Contributor | Application&nbsp;resource&nbsp;group |
| Seed App Configuration | App&nbsp;Configuration&nbsp;Data&nbsp;Owner | App&nbsp;Configuration&nbsp;store |
| Create the Search index | Search&nbsp;Service&nbsp;Contributor | Search&nbsp;service |
| Create Cosmos DB containers with Azure CLI or ARM | Cosmos&nbsp;DB&nbsp;Operator | Cosmos&nbsp;DB&nbsp;account |
| Create Storage containers | Storage&nbsp;Blob&nbsp;Data&nbsp;Contributor | Storage&nbsp;account |
| Assign the Azure roles from Step 3 | Role&nbsp;Based&nbsp;Access&nbsp;Control&nbsp;Administrator | Target resources or their resource groups |
| Assign Step 3 Cosmos DB data roles | Contributor&nbsp;or&nbsp;a&nbsp;custom&nbsp;role | Cosmos&nbsp;DB&nbsp;account |
| Register the sign-in applications when tenant policy blocks app registration | Application&nbsp;Developer | Microsoft&nbsp;Entra&nbsp;tenant |
| Grant admin consent or register the MCP API | Cloud&nbsp;Application&nbsp;Administrator | Microsoft&nbsp;Entra&nbsp;tenant |

User Access Administrator can also assign the Azure roles, but it has
broader rights. The Azure team can add a condition to the Role Based Access
Control Administrator assignment that allows only the Azure roles in Step 3.

Cosmos DB data roles are not Azure RBAC roles, so Role Based Access Control
Administrator and Cosmos DB Operator cannot assign them. The custom role needs
`sqlRoleDefinitions/read`, `sqlRoleAssignments/read` and
`sqlRoleAssignments/write` on `Microsoft.DocumentDB/databaseAccounts`.

See
[Azure built-in roles for databases](https://learn.microsoft.com/azure/role-based-access-control/built-in-roles/databases),
[role assignment conditions](https://learn.microsoft.com/azure/role-based-access-control/role-assignments-portal-subscription-admin#step-5-add-a-condition),
[Azure permissions](deployment-prerequisites.md#azure-permissions) and
[Microsoft Entra ID](deployment-prerequisites.md#microsoft-entra-id).

</details>

<span id="resource-and-identity-prerequisites"></span>
The matrix below is the shared reference for the Azure team. The first
table lists what to create. The second lists each grant: which identity gets
which role, on which scope and when. It covers
`ORCHESTRATION_HOST=container_apps` and matches the Bicep and Terraform
deployments of the reference application.

<details markdown="1">
<summary>Resource and identity prerequisites for your Azure team</summary>

**Resources to create**

| Resource | What to create and configure |
| --- | --- |
| Foundry account | A chat deployment (`gpt-5-nano`) and an embedding deployment (`text-embedding-3-large`, 3072 dimensions) |
| Foundry project | A project in that account, with a system-assigned identity |
| AI Search | A service with a managed identity, the semantic ranker if you use semantic search and the RAG index from Step 5 |
| Storage account | Blob containers `documents`, `documents-images`, `conversation-cache`, `conversation-documents` and `nl2sql`. Ingestion creates the `jobs` container for its logs. |
| Cosmos DB for NoSQL | A database with the `native-ui-metadata` container (`/principal_id`). For NL2SQL, also `mcp-sources` and `mcp-nl2sql-metadata`, both with `/source_id` and a vector policy. |
| App Configuration | A store with Microsoft Entra authentication and the settings from Step 4 |
| Key Vault | A vault with Azure RBAC and the secrets that your features use |
| Container Registry | A registry that the Container Apps environment and the build host can reach |
| Durable Task Scheduler | A scheduler and a task hub |
| Container Apps | An environment with a workload profile. One app each for the frontend, the orchestrator and the optional ingestion and MCP components, each with its own managed identity. |
| Microsoft Entra | The sign-in and MCP API registrations. See [Sign-in & access](application-auth.md). |

**Role grants**

| Identity | Role | Scope | When |
| --- | --- | --- | --- |
| Orchestrator | Cognitive&nbsp;Services&nbsp;User | Foundry account | Always |
| Orchestrator | Cognitive&nbsp;Services&nbsp;OpenAI&nbsp;User | Foundry account | Always |
| Ingestion | Cognitive&nbsp;Services&nbsp;User | Foundry account | Always |
| Ingestion | Cognitive&nbsp;Services&nbsp;OpenAI&nbsp;User | Foundry account | Always |
| MCP | Cognitive&nbsp;Services&nbsp;OpenAI&nbsp;User | Foundry account | NL2SQL toolset |
| Search service | Cognitive&nbsp;Services&nbsp;User | Foundry account | Always, for the vectorizer |
| Frontend | Foundry&nbsp;Agent&nbsp;Consumer | Foundry project | Always |
| Foundry project | Search&nbsp;Index&nbsp;Data&nbsp;Reader | Search service | Always |
| Foundry project | Storage&nbsp;Blob&nbsp;Data&nbsp;Reader | Storage account | Always |
| Orchestrator | Search&nbsp;Index&nbsp;Data&nbsp;Reader | Search service | Always |
| Frontend | Search&nbsp;Index&nbsp;Data&nbsp;Reader | Search service | Always |
| Ingestion | Search&nbsp;Index&nbsp;Data&nbsp;Contributor | Search service | Always |
| Orchestrator | Storage&nbsp;Blob&nbsp;Data&nbsp;Reader | Storage account | Always |
| Frontend | Storage&nbsp;Blob&nbsp;Data&nbsp;Reader | Storage account | Always |
| Frontend | Storage&nbsp;Blob&nbsp;Delegator | Storage account | Always |
| Ingestion | Storage&nbsp;Blob&nbsp;Data&nbsp;Contributor | Storage account | Always |
| Search service | Storage&nbsp;Blob&nbsp;Data&nbsp;Reader | Storage account | Always |
| Frontend | Cosmos&nbsp;DB&nbsp;Built-in&nbsp;Data&nbsp;Contributor | `native-ui-metadata` container | Workflow mode, history, feedback or private attachments |
| MCP | Cosmos&nbsp;DB&nbsp;Built-in&nbsp;Data&nbsp;Reader | `mcp-sources` and `mcp-nl2sql-metadata` containers | NL2SQL toolset |
| Each app | App&nbsp;Configuration&nbsp;Data&nbsp;Reader | App Configuration store | Always |
| Frontend | Key&nbsp;Vault&nbsp;Secrets&nbsp;User | Each sign-in secret | When the secret exists |
| Orchestrator | Key&nbsp;Vault&nbsp;Secrets&nbsp;User | `AUDIT_HMAC_KEY`, `MCP_API_KEY` and each tool secret | When the secret exists |
| MCP | Key&nbsp;Vault&nbsp;Secrets&nbsp;User | Each SQL secret | When the secret exists |
| Each app | AcrPull | Container registry | Always |
| Frontend | Durable&nbsp;Task&nbsp;Data&nbsp;Contributor | Task hub | Always |
| Orchestrator | Durable&nbsp;Task&nbsp;Data&nbsp;Contributor | Task hub | Always |

Use these commands to check the delivery:

```bash
# Azure role grants for one identity on one resource
az role assignment list --assignee <principal-id> --scope <resource-id> -o table
# Foundry model deployments
az cognitiveservices account deployment list -g <rg> -n <foundry-account> -o table
# Cosmos DB data role grants
az cosmosdb sql role assignment list -g <rg> -a <cosmos-account> -o table
# App Configuration settings
az appconfig kv list --endpoint <app-config-endpoint> --auth-mode login --label agent-lz
# Managed identity of each Container App
az containerapp show -g <rg> -n <app> --query identity
```

Bicep and Terraform grant account-wide Cosmos DB and Key Vault roles only
to custom components. For the reference application, deployment narrows
them to the container and secret scopes above. Hosted orchestration and the
Foundry Agent Service capability host add grants that are not covered here.

</details>

### Step 1: Confirm the resources

Ask the Azure team for the resource ID of each resource in the
[resource and identity prerequisites](#resource-and-identity-prerequisites).
The default names are the code defaults. You can keep other names if you
set them in App Configuration in Step 4.

The applications build Search, Cosmos DB and Blob URLs from the resource name
and the public cloud suffix, such as `search.windows.net`. Private endpoints
must resolve those standard names through private DNS.

### Step 2: Configure each Container App

Configure each app before the first image deployment:

1. Add a managed identity. A system-assigned identity works with the deploy
   scripts. A user-assigned identity must be named
   `uai-ca-<RESOURCE_TOKEN>-<suffix>` in the app resource group, where
   `<suffix>` is `orchestrator`, `dataingest` or `frontend`. The MCP script
   accepts any identity name.
2. Set the environment variables `APP_CONFIG_ENDPOINT`, `AZURE_TENANT_ID`
   and, with a user-assigned identity, `AZURE_CLIENT_ID`.
3. Set the orchestrator's `DURABLE_TASK_SCHEDULER_CONNECTION_STRING` when it
   uses the `container_apps` host.
4. Enable ingress with target port 8080.
5. For the MCP app, configure the registry with the app identity yourself,
   because the MCP deploy script does not do it.
6. To use `--assign-roles`, add the tag `azd-service-name` with the
   component's service name from `app-definition.json`.

The Bicep template sets these values in the Container Apps module of
[`infra/bicep/main.bicep`](https://github.com/Azure/agent-landing-zone/blob/main/infra/bicep/main.bicep),
which you can use as a reference.

### Step 3: Assign roles

Assign the roles in the
[resource and identity prerequisites](#resource-and-identity-prerequisites)
to each identity. Cosmos DB data roles are SQL role assignments, not Azure
RBAC. Use `az cosmosdb sql role assignment create` with the container
scope from the matrix.

The role script below follows the
[capability profiles](https://github.com/Azure/agent-landing-zone/blob/main/config/appdefinition/profiles.py).
They grant fewer roles than the matrix and skip Cosmos DB for the reference
application. Compare the result with the matrix and add the missing roles.
To use it, set the resource IDs in an azd environment of the Agent Landing
Zone repository and run it there:

```bash
azd env set AZURE_RESOURCE_GROUP <foundry-resource-group>
azd env set AZURE_APP_RESOURCE_GROUP <application-resource-group>
azd env set AZURE_NETWORK_RESOURCE_GROUP <network-resource-group>
azd env set APP_CONFIG_RESOURCE_ID <app-configuration-resource-id>
azd env set AI_FOUNDRY_ACCOUNT_RESOURCE_ID <foundry-account-resource-id>
azd env set SEARCH_SERVICE_RESOURCE_ID <search-resource-id>
azd env set STORAGE_ACCOUNT_RESOURCE_ID <storage-resource-id>
azd env set COSMOS_DB_ACCOUNT_RESOURCE_ID <cosmos-resource-id>
azd env set KEY_VAULT_RESOURCE_ID <key-vault-resource-id>
azd env set AZURE_CONTAINER_REGISTRY_RESOURCE_ID <registry-resource-id>
python -m config.deployment.resource_groups --azure-dir .azure --bind-only
python -m config.appdefinition --assign-roles
```

The script accepts only resources in those three resource groups and in the
same subscription. Assign roles by hand for anything outside them.

### Step 4: Seed App Configuration

Write the settings with the label `agent-lz`:

```bash
az appconfig kv set --endpoint <app-config-endpoint> --auth-mode login \
  --label agent-lz --key AI_FOUNDRY_PROJECT_ENDPOINT --value <project-endpoint> --yes
```

| Area | Keys |
| --- | --- |
| Foundry | `AI_FOUNDRY_ACCOUNT_ENDPOINT`, `AI_FOUNDRY_PROJECT_ENDPOINT`, `AI_FOUNDRY_ACCOUNT_NAME`, `AI_FOUNDRY_PROJECT_NAME`, `AI_FOUNDRY_ACCOUNT_RESOURCE_ID`, `AI_FOUNDRY_PROJECT_RESOURCE_ID`, `CHAT_DEPLOYMENT_NAME`, `EMBEDDING_DEPLOYMENT_NAME` |
| Search | `SEARCH_SERVICE_NAME`, `SEARCH_SERVICE_QUERY_ENDPOINT`, `SEARCH_RAG_INDEX_NAME` |
| Cosmos DB and Storage | `DATABASE_ACCOUNT_NAME`, `DATABASE_NAME`, `STORAGE_ACCOUNT_NAME` and the container name keys you override |
| Key Vault | `KEY_VAULT_URI` |
| Application | `ORCHESTRATION_HOST`, `APPLICATION_MODE` and the base URLs `ORCHESTRATOR_BASE_URL` and `INGESTION_BASE_URL` |
| Deploy scripts | `CONTAINER_REGISTRY_NAME`, `CONTAINER_REGISTRY_LOGIN_SERVER`, `CONTAINER_REGISTRY_RESOURCE_ID`, `AZURE_APP_RESOURCE_GROUP`, `SUBSCRIPTION_ID`, `RESOURCE_TOKEN`, `ORCHESTRATOR_APP_NAME`, `DATA_INGEST_APP_NAME`, `FRONTEND_APP_NAME`, `MCP_APP_NAME` |
| Platform outputs | `AGENTLZ_PLATFORM_OUTPUTS`, JSON that matches the [platform outputs schema](https://github.com/Azure/agent-landing-zone/blob/main/contracts/platform-outputs-v1.schema.json) |

The complete list that the Bicep template writes is in the App Configuration module
of `infra/bicep/main.bicep`. Feature pages, such as [NL2SQL](nl2sql.md) and
[Foundry IQ](foundry-iq.md), list the extra settings for that feature.

### Step 5: Create the Search index

Render the RAG index from
[`config/search/search.j2`](https://github.com/Azure/agent-landing-zone/blob/main/config/search/search.j2)
with your embedding endpoint, deployment name and dimensions. Create it with
the Search REST API or the portal. Use the same name as
`SEARCH_RAG_INDEX_NAME`.

The Search service identity needs Cognitive Services User on the Foundry
account for the vectorizer, and Storage Blob Data Reader on Storage for
indexers.

### Step 6: Deploy the images

Clone each application repository and run its deploy script. The script
reads the registry and app name from App Configuration:

```bash
export APP_CONFIG_ENDPOINT=https://<app-config-name>.azconfig.io
az login
./scripts/deploy.sh
```

Repeat for `agent-app-orchestrator`, `agent-app-ingestion`, `agent-app-ui`
and `agent-app-mcp`. Do not run `azd provision` or `azd up` in these
repositories. Their pre-provision hook blocks it.

The person who runs the script needs App Configuration Data Reader, push
rights on the registry and write access to the Container Apps.

With a private registry, set `BUILD_MODE=acr-task` and `ACR_TASK_AGENT_POOL`,
or build from a host inside the network.

## Validate the deployment

1. Each Container App runs the new image and its revision is healthy.
2. Container logs show no App Configuration or authorization errors.
3. The frontend loads and sign-in works.
4. A chat question returns an answer with citations after you ingest a
   document.
5. Traces appear in Application Insights. See
   [Monitoring & audit](application-monitoring.md).

For common errors, see [Troubleshooting](troubleshooting.md).

## Limitations

- Resources provisioned by your Azure team are not covered by validated releases or by
  [Updates & recovery](deployment-operations.md).
- New Agent Landing Zone releases can add App Configuration keys or roles. Compare each
  new release with your settings before you deploy it.
- `azd down` does not remove resources that your Azure team provisioned.

## Related

- [Deployment settings](configuration.md)
- [Network design](network-isolation.md)
- [Deployment prerequisites](deployment-prerequisites.md)
- [Bring your own app](build-your-own-app.md)
