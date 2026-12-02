# Deployment prerequisites

Share this page with your Azure, network and identity teams before the first `azd provision`.
Each section names the team that does the work. Skip a task when its **Applies when** condition is not true for your deployment.

## Deployment identity

The **deployment identity** is the identity that runs `azd provision` and `azd deploy`. Every Azure permission on this page is for this identity.

| Where you run azd | Deployment identity | Get its object ID |
| --- | --- | --- |
| Your computer | Your user account. You sign in with `az login` and `azd auth login`. | `az ad signed-in-user show --query id -o tsv` |
| Pipeline, for example Azure DevOps or GitHub Actions | The service principal or managed identity of the pipeline connection | `az ad sp show --id <client-id> --query id -o tsv` |
| Jumpbox with its managed identity | The jumpbox managed identity | `az vm identity show -g <group> -n <vm> --query principalId -o tsv` |

If a different identity runs `azd deploy` later, see [Another identity deploys the application](#another-identity-deploys-the-application).

The deployment identity is not an application identity. The template creates the application managed identities and gives them their [runtime roles](../bicep/permissions.md).

## Information to send with the request

Send these values to each team:

- Deployment identity: name, object ID and type (`User` or `ServicePrincipal`).
- Tenant ID, subscription ID and region (`AZURE_LOCATION`).
- The three [resource groups](configuration.md#resource-group-destinations): Foundry (`AZURE_RESOURCE_GROUP`), application (`AZURE_APP_RESOURCE_GROUP`) and network (`AZURE_NETWORK_RESOURCE_GROUP`).
- Method: Bicep or Terraform. Scope: full stack or infrastructure only.
- Network: public or private (`NETWORK_ISOLATION`). List the resources that you reuse from other teams.
- Models: name, version, deployment type and capacity of each item in [`modelDeploymentList`](configuration.md#model-deployments-and-external-ai-gateway).
- Full stack: agent host (Hosted agent or Container Apps), reference web UI and Agent App MCP Server.

## Sections by team

| Section | Team | Applies when |
| --- | --- | --- |
| [Azure permissions](#azure-permissions) | Azure RBAC administrator | Always |
| [Shared resources](#shared-resources) | Owner of each reused network, DNS or monitoring resource | You reuse a resource outside the three resource groups |
| [Subscription and region](#subscription-and-region) | Subscription or platform administrator | Always |
| [Microsoft Entra ID](#microsoft-entra-id) | Microsoft Entra administrator | Full stack. Infrastructure only with a Hosted agent needs only the Foundry audience. |
| [Terraform state](#terraform-state) | Owner of the Terraform state storage | Terraform |
| [Deployment computer](#deployment-computer) | The person who deploys | Always |

## Azure permissions

**Team:** Azure RBAC administrator. Subscription **Owner** is not required.

The deployment identity needs two roles:

- **Contributor** creates and configures the resources.
- **Role Based Access Control Administrator** lets `azd provision` and `azd deploy` assign roles to the application managed identities and to the deployment identity. Contributor cannot assign roles. **User Access Administrator** also works, but it gives more access than the deployment needs.

Choose one option. See [how to assign Azure roles](https://learn.microsoft.com/azure/role-based-access-control/role-assignments-portal).

**Option A (recommended): The administrator creates the resource groups**

1. Create the three resource groups.
2. On each resource group, assign **Contributor** and **Role Based Access Control Administrator** to the deployment identity.
3. Before the first `azd provision`, the person who deploys runs `azd env set CREATE_RESOURCE_GROUPS false`.

**Option B: The deployment creates the resource groups**

On the subscription, assign **Contributor** and **Role Based Access Control Administrator** to the deployment identity. Subscription scope is necessary because you cannot assign a role on a resource group that does not exist yet.

### Additional Azure roles

| Applies when | Assign to the deployment identity | Scope |
| --- | --- | --- |
| Hosted agent and `GRANT_HOSTED_AGENT_PROJECT_MANAGER=false`. The default is `true`, and then the template assigns **Foundry Project Manager**. | **Foundry User** | Foundry project |
| Your organization uses a custom role instead of Contributor, and the role does not allow Azure Container Registry (ACR) Tasks | **Container Registry Tasks Contributor** | Container registry in the application resource group |

### Roles the template assigns

Do not request these roles. During provision, the template assigns them to the deployment identity so that it can configure the services. New role assignments can take several minutes to apply. If a step fails with an authorization error just after provision, wait and run it again.

<details markdown="1">
<summary>Service roles the template assigns to the deployment identity</summary>

| Resource scope | Roles for the selected service |
| --- | --- |
| App Configuration store | App Configuration Data Owner |
| Key vault | Key Vault Contributor, Key Vault Secrets Officer |
| Azure AI Search service | Search Service Contributor, Search Index Data Contributor, Search Index Data Reader |
| Workload storage account | Storage Blob Data Contributor |
| Workload Azure Cosmos DB for NoSQL account | Cosmos DB Built-in Data Contributor |
| Foundry account | Cognitive Services OpenAI User, Cognitive Services User |
| Foundry project | Foundry Project Manager, for a Hosted agent when `GRANT_HOSTED_AGENT_PROJECT_MANAGER=true` |
| Speech resource | Cognitive Services Contributor, Cognitive Services User |
| Container registry | AcrPush, AcrPull |

</details>

### Another identity deploys the application

**Applies when** the infrastructure already exists and a different identity runs only `azd deploy`, for example an application team pipeline. Skip it when the identity that ran `azd provision` also runs `azd deploy`.

`azd deploy` also changes Azure resources. It builds the images, updates the agent host and assigns runtime roles to the application identities. Provision assigned the service roles only to the identity that ran it. Assign these to the new identity:

1. **Contributor** and **Role Based Access Control Administrator** on the Foundry and application resource groups.
2. Each role in [Roles the template assigns](#roles-the-template-assigns), on the same resource, and each row of [Additional Azure roles](#additional-azure-roles) that applies.
3. **Contributor** on the network resource group, when the deployment created the egress firewall. `azd deploy` updates the firewall policy rules.
4. **Cloud Application Administrator**, when you deploy [Agent App MCP Server](#agent-app-mcp-server).

## Shared resources

**Team:** the owner of each reused resource.
**Applies when** you reuse a resource outside the three resource groups. Roles on the three resource groups do not give access to these resources.

| You reuse | Setting | Assign to the deployment identity | The owner also |
| --- | --- | --- | --- |
| A virtual network (VNet) | `USE_EXISTING_VNET=true` and `EXISTING_VNET_RESOURCE_ID` | **Network Contributor** on the VNet. The template creates subnets in it (`DEPLOY_SUBNETS=true` by default) and connects private endpoints to them. | Agrees the [subnet plan](network-isolation.md#allocate-subnets-and-agree-ownership) |
| A resource group for private endpoints | `AZURE_PE_RESOURCE_GROUP_NAME`, or `SIDE_BY_SIDE=false` with an existing VNet. `SIDE_BY_SIDE=false` uses the VNet resource group. | **Network Contributor** on that resource group | Checks the [placement checklist](network-isolation.md#multi-resource-group-placement-checklist) |
| A hub VNet for peering | `HUB_INTEGRATION_CREATE_HUB_PEERING=true` | **Network Contributor** on the hub VNet, or a custom role with `Microsoft.Network/virtualNetworks/peer/action`. See [peering permissions](https://learn.microsoft.com/azure/virtual-network/virtual-network-manage-peering#permissions). | Creates the hub-to-spoke peering and return routes. See the [peering checklist](network-isolation.md#hub-and-spoke-peering-and-routing-checklist). |
| Hub private DNS zones | `EXISTING_PRIVATE_DNS_ZONE_<ZONE>_RESOURCE_ID` | **Private DNS Zone Contributor** on each zone, or a custom role with `Microsoft.Network/privateDnsZones/join/action` | Links each zone to the VNet or forwards DNS. See the [hub DNS checklist](network-isolation.md#byo-hub-private-dns-checklist). |
| DNS records managed by Azure Policy | `POLICY_MANAGED_PRIVATE_DNS=true` | Nothing | Confirms that the policy creates the records for each zone |
| A Log Analytics workspace | `EXISTING_LOG_ANALYTICS_WORKSPACE_RESOURCE_ID` | **Log Analytics Contributor** on the workspace, or a custom role with `Microsoft.OperationalInsights/workspaces/read` and `Microsoft.OperationalInsights/workspaces/sharedKeys/action`. The template sends diagnostic logs to the workspace. See [workspace access](https://learn.microsoft.com/azure/azure-monitor/logs/manage-access#azure-rbac). | Nothing |
| An Application Insights resource | `EXISTING_APPLICATION_INSIGHTS_RESOURCE_ID` | **Reader** on the resource. The template reads its connection string to connect Foundry. | Gives you the connection string for `EXISTING_APPLICATION_INSIGHTS_CONNECTION_STRING` |

### Approve Search private links

**Applies when** `NETWORK_ISOLATION=true` and Foundry IQ uses a native Blob source.
After provision, an owner of the document storage account and of the Foundry account approves the pending private endpoint connections from Azure AI Search. The workflow does not approve them. Use the [approval procedure](https://learn.microsoft.com/azure/search/search-indexer-howto-access-private#2---approve-the-private-endpoint-connection). See [Search shared private links](configuration.md#search-shared-private-links).

## Subscription and region

**Team:** subscription or platform administrator.

1. **Budget.** Approve the [cost estimate](sizing-cost-planner.md#estimate). Charges start when provision creates resources.
2. **Azure Policy.** In the Azure portal, open **Policy > Assignments** and select the subscription. Find policies with the `Deny` effect that block the plan: region, resource type, SKU, public network access, private DNS or required tags. For each conflict, change the plan or get a [policy exemption](https://learn.microsoft.com/azure/governance/policy/concepts/exemption-structure). A denied resource stops `azd provision`.
3. **Model quota.** For each model in `modelDeploymentList`, check that the region supports its name, version and deployment type. Check that free quota is equal to or more than its `sku.capacity`. The default models are `gpt-5-nano` and `text-embedding-3-large`, with capacity 100 each. Run `az cognitiveservices usage list --location <region>`. Quota does not reserve capacity. See [models and quota](sizing-cost-planner.md#models-and-quota) and [regional considerations](../bicep/regional-considerations.md#recommended-practice).
4. **Search quota.** Check the Azure AI Search service quota in the region. See [Search region and quota](configuration.md#search-region-and-quota).
5. **Resource providers.** Register each missing provider for the services you select. Run `az provider register --namespace <namespace>`, or use [the Azure portal](https://learn.microsoft.com/azure/azure-resource-manager/management/resource-providers-and-types#register-resource-provider). Registration needs `<namespace>/register/action` on the subscription. Contributor on the subscription has it. The preflight check does not register providers.
6. **Partner models.** **Applies when** `modelDeploymentList` has a [partner model sold through Azure Marketplace](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-from-partners). A user who can buy Marketplace offers accepts the offer in the subscription. Skip this step for Azure OpenAI models, such as `gpt-5-nano`.

### Resource providers

| Selection | Provider namespaces |
| --- | --- |
| Core deployment, network and monitoring | `Microsoft.Resources`, `Microsoft.Authorization`, `Microsoft.ManagedIdentity`, `Microsoft.Network`, `Microsoft.Insights`, `Microsoft.OperationsManagement`, `Microsoft.AlertsManagement` |
| Foundry and its backing services | `Microsoft.CognitiveServices`, `Microsoft.Storage`, `Microsoft.DocumentDB`. For Azure AI Search, `Microsoft.Search`. |
| Container Apps and image registry | `Microsoft.App`, `Microsoft.ContainerRegistry` |
| Key Vault, App Configuration, Log Analytics | `Microsoft.KeyVault`, `Microsoft.AppConfiguration`, `Microsoft.OperationalInsights`, respectively |
| Optional resources | Jumpbox: `Microsoft.Compute`. Durable Task Scheduler: `Microsoft.DurableTask`. PostgreSQL: `Microsoft.DBforPostgreSQL`. Grounding with Bing: `Microsoft.Bing`. |

For a delegated subnet, also check the **VNet subscription**: `Microsoft.App` for Container Apps, `Microsoft.PowerPlatform` for Power Platform or `Microsoft.Web` for App Service integration.

<span id="full-stack"></span>

## Microsoft Entra ID

**Team:** Microsoft Entra administrator.
**Applies when** you deploy the full stack with the reference web UI. The steps follow [Configure login in order](application-auth.md#configure-login-in-order).

**Before `azd provision`:**

1. **Register the UI application.** Create a single-tenant app registration and expose `api://<client-id>/user_impersonation`. Follow [Register the UI application](application-auth.md#1-register-the-ui-application). A user can do this when the tenant lets users register applications. Otherwise, the user needs the [Application Developer](https://learn.microsoft.com/entra/identity/role-based-access-control/permissions-reference#application-developer) role.
2. **Add the delegated permissions.** In the UI app registration, open **API permissions**. Add the UI API's delegated `user_impersonation`. In `user_delegated` mode (the default), also add the Foundry resource's delegated `user_impersonation`. Follow [Authorize delegated Foundry calls](application-auth.md#2-authorize-delegated-foundry-calls).
3. **Grant consent.** When tenant policy requires admin consent, a **Cloud Application Administrator** grants it. Follow [Grant tenant-wide admin consent](https://learn.microsoft.com/entra/identity/enterprise-apps/grant-admin-consent).
4. **Give the Foundry audience.** Give the person who deploys the approved value for `HOSTED_AGENT_RESOURCE_SCOPE`, for example `https://ai.azure.com/.default`. An infrastructure-only deployment with a Hosted agent also needs this value before provision.

**After `azd provision`:**

1. **Add the redirect URI.** Add the frontend HTTPS URL to the UI app registration. Follow [Register the final HTTPS callback](application-auth.md#3-register-the-final-https-callback).
2. **Create the client credential.** Follow [Store credentials and publish UI settings](application-auth.md#4-store-credentials-and-publish-ui-settings).

### Agent App MCP Server

**Applies when** you deploy Agent App MCP Server.
During `azd deploy`, the deployment identity uses Microsoft Graph to create the MCP API app registration and its service principal. It also assigns the `MCP.Invoke` app role to the callers. Assign the [Cloud Application Administrator](https://learn.microsoft.com/entra/identity/role-based-access-control/permissions-reference#cloud-application-administrator) Microsoft Entra role to the deployment identity. See [how to assign Microsoft Entra roles](https://learn.microsoft.com/entra/identity/role-based-access-control/manage-roles-portal) and [MCP authentication](agent-app-mcp.md#authentication-and-endpoint).

### Directory read for pipelines

**Applies when** the deployment identity is a service principal that cannot read Microsoft Entra ID. Azure roles do not give directory read. Set `AGENTLZ_COMPONENT_IDENTITIES` instead. See [resource group permissions](configuration.md#resource-group-permissions).

## Terraform state

**Team:** owner of the Terraform state storage.
**Applies when** you deploy with Terraform. Skip this section for Bicep.

1. Create or choose a storage account and a blob container outside the three resource groups. The Agent Landing Zone does not create them. Use Microsoft Entra authentication. Follow [Prepare remote state](deploy-terraform-infra-only.md#step-3-prepare-remote-state-outside-the-workload).
2. Assign to the deployment identity: **Reader** on the storage account and **Storage Blob Data Contributor** on the container.
3. Run only one deployment at a time for each state file. azd runs Terraform without state locking. See [State protection](deploy-terraform-infra-only.md#state-protection).

## Deployment computer

**Team:** the person who deploys.

| Install | Applies when |
| --- | --- |
| [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli) | Always |
| [Azure Developer CLI (azd)](https://learn.microsoft.com/azure/developer/azure-developer-cli/install-azd) | Always |
| [Git](https://git-scm.com/downloads) | Always |
| [PowerShell 7](https://learn.microsoft.com/powershell/scripting/install/installing-powershell) | Always |
| [Python 3.12 with the hook dependencies](deploy-full-stack.md#prepare-python) | Always |
| Bash, jq and curl | Linux or macOS |
| [Terraform, in the supported version](deploy-terraform-infra-only.md#prerequisites) | Terraform |
| azd agents extension: `azd extension install azure.ai.agents` | Full stack with a Hosted agent. Skip it for Container Apps. |
| [Docker](https://docs.docker.com/get-started/get-docker/) | `BUILD_MODE=local` |

Network access:

- **Git:** The computer needs read access to the Git repositories of the components you select.
- **Private network** (`NETWORK_ISOLATION=true`): The computer must resolve private endpoint names to private IP addresses and reach them. Use the jumpbox, a VPN or a runner in the VNet. Follow [Connect DNS and routes](private-access.md#3-connect-dns-and-routes).
- **Private image builds:** Builds run in an ACR Tasks agent pool in the VNet (`DEPLOY_ACR_TASK_AGENT_POOL`), or with Docker on a computer in the VNet. The pool does not connect your computer to the VNet. See [Private image builds](configuration.md#private-image-builds).

Deployment access does not give runtime or user access. See [runtime roles](../bicep/permissions.md).
