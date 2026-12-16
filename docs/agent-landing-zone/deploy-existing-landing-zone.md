# Deploy to an existing landing zone

Deploy the Agent Application into a landing zone that your organization already operates.
Use this guide when your Azure team owns the subscription, network, DNS and the Azure services that the application uses.

<span id="objective"></span>
<span id="when-to-use"></span>

## Choose your path

| Your situation | What to do |
| --- | --- |
| The infrastructure was provisioned with the Bicep or Terraform infrastructure-only flow. | Run `azd deploy`. See [Infrastructure already deployed with Bicep or Terraform](#infrastructure-already-deployed-with-bicep-or-terraform). |
| Your Azure team created the application resources without the Agent Landing Zone templates. `azd provision` will not run. | Configure and deploy manually. See [Resources provisioned by your Azure team](#resources-provisioned-by-your-azure-team). |
| You start from an empty subscription. | Use [Get started](get-started.md), or a full deployment with [Bicep](deploy-full-stack.md) or&nbsp;[Terraform](deploy-terraform-full-stack.md). |

`azd deploy` needs a prior `azd provision` from the same environment.
On the manual path, the steps below replace those provisioning checks.
[Validated releases](validated-releases.md) do not cover the manual path.

## Infrastructure already deployed with Bicep or Terraform

Use this path when the infrastructure was provisioned with [Bicep infrastructure only](deploy-infra-only.md) or [Terraform infrastructure only](deploy-terraform-infra-only.md).

1. Use the same azd environment that ran `azd provision`.
2. Run `azd deploy`. Do not provision again.

For details, see [deploy to an infrastructure-only environment](deploy-full-stack.md#deploy-to-an-infrastructure-only-environment).

## Resources provisioned by your Azure team

Use this path only when your Azure team has already created the application resources and will not let the Bicep or Terraform deployment create them.

Infrastructure provisioning (`azd provision` with the Agent Landing Zone Bicep or Terraform templates) always creates the application's own resources: the Foundry account, AI Search, Cosmos DB, Storage, App Configuration, Key Vault, Container Registry and Container Apps environment.
It cannot use instances that your Azure team already created. The application repositories have no infrastructure templates. They only deploy images.

Provisioning can reuse:

- Shared platform resources, such as the VNet, private DNS zones and monitoring. See [existing resources](configuration.md#existing-resources).
- A dedicated backing set for Foundry Agent Service. See [Foundry backing resources](configuration.md#foundry-backing-resources).
- An existing registry for Hosted agent images.

### Overview of the steps

| Step | Who usually does it | Result |
| --- | --- | --- |
| [1. Confirm the resources](#step-1-confirm-the-resources) | Azure team and application team | Resource IDs for every resource |
| [2. Configure each Container App](#step-2-configure-each-container-app) | Application team | Identity, environment variables and ingress |
| [3. Assign roles](#step-3-assign-roles) | Azure team | Runtime roles for each identity |
| [4. Seed App Configuration](#step-4-seed-app-configuration) | Application team | Settings under label `agent-lz` |
| [5. Create the Search index](#step-5-create-the-search-index) | Application team | RAG index |
| [6. Deploy the images](#step-6-deploy-the-images) | Application team | Running Container Apps |

### What you can reuse

You still use the deploy scripts, the role mapping and the Search index templates.
You replace the provisioning record with manual configuration.

| Asset | Repository | Use |
| --- | --- | --- |
| `scripts/deploy.sh` and `deploy.ps1` | Application repositories | Builds and pushes the image to your registry, then updates the Container App. Runs without azd. |
| `config.appdefinition --assign-roles` | Agent Landing Zone | Assigns component roles when resource IDs are set and apps are tagged. Grants fewer roles than the [prerequisites list](#resource-and-identity-prerequisites). |
| `config/search/search.j2` | Agent Landing Zone | RAG index definitions |
| `contracts/platform-outputs-v1.schema.json` | Agent Landing Zone | Schema of the `AGENTLZ_PLATFORM_OUTPUTS` setting in App Configuration |

You cannot use `azd deploy`, `config.search.setup`, `config.containerapps.setup` or other configurators that run after provision.
They need the provisioning record from `azd provision`.

### Agree on responsibilities and permissions

Agree who does each task before you start. A typical split:

1. The Azure team creates the resources, private endpoints, DNS records and managed identities. It can also assign the runtime roles in Step 3.
2. The application team configures the Container Apps, seeds App Configuration, creates the Search index and deploys the images.

Each step needs only scoped roles on the resources it changes. No step needs **Owner**.
Share the two lists below with your Azure team before you start.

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

- **Least privilege:** User Access Administrator can also assign the Azure roles, but it has broader rights. Add a condition to the Role Based Access Control Administrator assignment that allows only the Azure roles in Step 3.
- **Cosmos DB data roles:** these are not Azure RBAC roles, so Role Based Access Control Administrator and Cosmos DB Operator cannot assign them. The custom role needs `sqlRoleDefinitions/read`, `sqlRoleAssignments/read` and `sqlRoleAssignments/write` on `Microsoft.DocumentDB/databaseAccounts`.

See [Azure built-in roles for databases](https://learn.microsoft.com/azure/role-based-access-control/built-in-roles/databases), [role assignment conditions](https://learn.microsoft.com/azure/role-based-access-control/role-assignments-portal-subscription-admin#step-5-add-a-condition), [Azure permissions](deployment-prerequisites.md#azure-permissions) and [Microsoft Entra ID](deployment-prerequisites.md#microsoft-entra-id).

</details>

<span id="resource-and-identity-prerequisites"></span>
The next list is the shared reference for your Azure team: what to create, and which identity gets which role.
It covers `ORCHESTRATION_HOST=container_apps` and matches the Bicep and Terraform deployments of the reference application.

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

**Roles for every app**

| Role | Scope | When |
| --- | --- | --- |
| App&nbsp;Configuration&nbsp;Data&nbsp;Reader | App Configuration store | Always |
| AcrPull | Container registry | Always |

**Orchestrator**

| Role | Scope | When |
| --- | --- | --- |
| Cognitive&nbsp;Services&nbsp;User | Foundry account | Always |
| Cognitive&nbsp;Services&nbsp;OpenAI&nbsp;User | Foundry account | Always |
| Search&nbsp;Index&nbsp;Data&nbsp;Reader | Search service | Always |
| Storage&nbsp;Blob&nbsp;Data&nbsp;Reader | Storage account | Always |
| Durable&nbsp;Task&nbsp;Data&nbsp;Contributor | Task hub | Always |
| Key&nbsp;Vault&nbsp;Secrets&nbsp;User | `AUDIT_HMAC_KEY`, `MCP_API_KEY` and each tool secret | When the secret exists |

**Frontend**

| Role | Scope | When |
| --- | --- | --- |
| Foundry&nbsp;Agent&nbsp;Consumer | Foundry project | Always |
| Search&nbsp;Index&nbsp;Data&nbsp;Reader | Search service | Always |
| Storage&nbsp;Blob&nbsp;Data&nbsp;Reader | Storage account | Always |
| Storage&nbsp;Blob&nbsp;Delegator | Storage account | Always |
| Durable&nbsp;Task&nbsp;Data&nbsp;Contributor | Task hub | Always |
| Cosmos&nbsp;DB&nbsp;Built-in&nbsp;Data&nbsp;Contributor | `native-ui-metadata` container | Workflow mode, history, feedback or private attachments |
| Key&nbsp;Vault&nbsp;Secrets&nbsp;User | Each sign-in secret | When the secret exists |

**Ingestion**

| Role | Scope | When |
| --- | --- | --- |
| Cognitive&nbsp;Services&nbsp;User | Foundry account | Always |
| Cognitive&nbsp;Services&nbsp;OpenAI&nbsp;User | Foundry account | Always |
| Search&nbsp;Index&nbsp;Data&nbsp;Contributor | Search service | Always |
| Storage&nbsp;Blob&nbsp;Data&nbsp;Contributor | Storage account | Always |

**MCP**

| Role | Scope | When |
| --- | --- | --- |
| Cognitive&nbsp;Services&nbsp;OpenAI&nbsp;User | Foundry account | NL2SQL toolset |
| Cosmos&nbsp;DB&nbsp;Built-in&nbsp;Data&nbsp;Reader | `mcp-sources` and `mcp-nl2sql-metadata` containers | NL2SQL toolset |
| Key&nbsp;Vault&nbsp;Secrets&nbsp;User | Each SQL secret | When the secret exists |

**Search service and Foundry project identities**

| Identity | Role | Scope |
| --- | --- | --- |
| Search service | Cognitive&nbsp;Services&nbsp;User | Foundry account, for the vectorizer |
| Search service | Storage&nbsp;Blob&nbsp;Data&nbsp;Reader | Storage account |
| Foundry project | Search&nbsp;Index&nbsp;Data&nbsp;Reader | Search service |
| Foundry project | Storage&nbsp;Blob&nbsp;Data&nbsp;Reader | Storage account |

These grants always apply.

Bicep and Terraform grant account-wide Cosmos DB and Key Vault roles only to custom components.
For the reference application, deployment narrows them to the container and secret scopes above.
Hosted orchestration and the Foundry Agent Service capability host add grants that are not covered here.

**Check the delivery**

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

</details>

### Step 1: Confirm the resources

1. Ask your Azure team for the resource ID of each resource in the [resource and identity prerequisites](#resource-and-identity-prerequisites).
2. Check the names. The default names are the code defaults. You can keep other names if you set them in App Configuration in Step 4.
3. Check private DNS. The applications build Search, Cosmos DB and Blob URLs from the resource name and the public cloud suffix, such as `search.windows.net`. Private endpoints must resolve those standard names through private DNS.

### Step 2: Configure each Container App

Configure each app before the first image deployment:

1. Add a managed identity.
   - **System-assigned:** works with the deploy scripts.
   - **User-assigned:** name it `uai-ca-<RESOURCE_TOKEN>-<suffix>` in the app resource group, where `<suffix>` is `orchestrator`, `dataingest` or `frontend`. The MCP script accepts any identity name.
2. Set the environment variables `APP_CONFIG_ENDPOINT` and `AZURE_TENANT_ID`. With a user-assigned identity, also set `AZURE_CLIENT_ID`.
3. For the orchestrator on the `container_apps` host, set `DURABLE_TASK_SCHEDULER_CONNECTION_STRING`.
4. Enable ingress with target port 8080.
5. For the MCP app, configure the registry with the app identity yourself. The MCP deploy script does not do it.
6. To use `--assign-roles`, add the tag `azd-service-name` with the component's service name from `app-definition.json`.

For reference, see the Container Apps module in [`infra/bicep/main.bicep`](https://github.com/Azure/agent-landing-zone/blob/main/infra/bicep/main.bicep).

### Step 3: Assign roles

Assign the roles in the [resource and identity prerequisites](#resource-and-identity-prerequisites) to each identity.

- **Azure roles:** assign them on the scope in the list.
- **Cosmos DB data roles:** these are SQL role assignments, not Azure RBAC. Use `az cosmosdb sql role assignment create` with the container scope from the list.

#### Optional: assign roles with the script

The role script follows the [capability profiles](https://github.com/Azure/agent-landing-zone/blob/main/config/appdefinition/profiles.py).
It grants fewer roles than the list and skips Cosmos DB for the reference application.
After you run it, compare the result with the list and add the missing roles.

1. In an azd environment of the Agent Landing Zone repository, set the resource IDs.
2. Bind the resource groups and run the script.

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

The script accepts only resources in those three resource groups and in the same subscription.
Assign roles by hand for anything outside them.

### Step 4: Seed App Configuration

Write each setting with the label `agent-lz`. For example:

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

- **Complete list:** see the App Configuration module in `infra/bicep/main.bicep`.
- **Feature settings:** feature pages, such as [NL2SQL](nl2sql.md) and [Foundry IQ](foundry-iq.md), list the extra settings for that feature.

### Step 5: Create the Search index

1. Render the RAG index from [`config/search/search.j2`](https://github.com/Azure/agent-landing-zone/blob/main/config/search/search.j2) with your embedding endpoint, deployment name and dimensions.
2. Create the index with the Search REST API or the portal. Use the same name as `SEARCH_RAG_INDEX_NAME`.
3. Confirm the Search service identity roles. It needs Cognitive Services User on the Foundry account for the vectorizer, and Storage Blob Data Reader on Storage for indexers.

### Step 6: Deploy the images

Repeat these steps for `agent-app-orchestrator`, `agent-app-ingestion`, `agent-app-ui` and `agent-app-mcp`:

1. Clone the application repository.
2. Run its deploy script. The script reads the registry and app name from App Configuration.

```bash
export APP_CONFIG_ENDPOINT=https://<app-config-name>.azconfig.io
az login
./scripts/deploy.sh
```

- **Do not provision:** do not run `azd provision` or `azd up` in these repositories. Their pre-provision hook blocks it.
- **Permissions:** the person who runs the script needs App Configuration Data Reader, push rights on the registry and write access to the Container Apps.
- **Private registry:** set `BUILD_MODE=acr-task` and `ACR_TASK_AGENT_POOL`, or build from a host inside the network.

## Validate the deployment

1. Each Container App runs the new image and its revision is healthy.
2. Container logs show no App Configuration or authorization errors.
3. The frontend loads and sign-in works.
4. A chat question returns an answer with citations after you ingest a document.
5. Traces appear in Application Insights. See [Monitoring & audit](application-monitoring.md).

For common errors, see [Troubleshooting](troubleshooting.md).

## Limitations

- Resources provisioned by your Azure team are not covered by validated releases or by [Updates & recovery](deployment-operations.md).
- New Agent Landing Zone releases can add App Configuration keys or roles. Compare each new release with your settings before you deploy it.
- `azd down` does not remove resources that your Azure team provisioned.

## Related

- [Deployment settings](configuration.md)
- [Network design](network-isolation.md)
- [Deployment prerequisites](deployment-prerequisites.md)
- [Bring your own app](build-your-own-app.md)
