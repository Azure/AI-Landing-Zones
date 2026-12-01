# Deployment prerequisites

Send this checklist to your infrastructure team before `azd provision`. Include the deployment identity (user or pipeline), tenant, subscription, region and resource group names.
For infrastructure only, skip **Full stack**. For Bicep, skip **Terraform state**.

## Azure permissions

Ask the Azure RBAC administrator for these grants for the **deployment identity**. Subscription **Owner** is not required.

| Task | Access to request | Scope |
| --- | --- | --- |
| Deploy resources | **Contributor** or equivalent | Each destination resource group: Foundry, application and network |
| Create missing groups | `Microsoft.Resources/subscriptions/resourceGroups/write` | Subscription. Skip if all groups already exist. |
| Assign roles | `Microsoft.Authorization/roleAssignments/write`, for example through **Role Based Access Control Administrator** | Each role assignment scope. Contributor alone cannot assign roles. |
| Use shared resources | Ask the owner for access to the shared resource. For example, to join a subnet, request `Microsoft.Network/virtualNetworks/subnets/join/action`. | The external subnet, private DNS zone or monitoring resource |

**Do not request roles the template assigns.** Both deployment methods configure services, even in infrastructure-only mode. If you reuse a resource, check the deployment identity's existing access with its owner.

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
| Speech resource | Cognitive Services Contributor, Cognitive Services User |
| Container registry | AcrPush, AcrPull |

For hosted project authoring, see [Full stack](#full-stack). These assignments are for the deployment identity, not for application users.

</details>

## Subscription and region

- **Subscription:** Approve the [estimated cost](sizing-cost-planner.md). Check that Azure Policy allows the selected regions, services, SKUs and network settings.
- **Region and quota:** Check support for each service, model version and deployment type. For new model deployments, request enough unused quota for the `sku.capacity` values in your `modelDeploymentList`. Check quota by subscription, region, model and deployment type. [Quota does not reserve capacity](../bicep/regional-considerations.md).
- **AI terms:** Complete any Responsible AI acknowledgment the selected service requires. For a [partner model sold through Azure Marketplace](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-from-partners), an authorized purchaser must accept the offer in the target subscription.

### Resource providers

In **Subscriptions > Resource providers**, have the administrator register missing providers for the selected services. Registration needs `<namespace>/register/action` on the subscription. The preflight check does not register providers.

| Selection | Provider namespaces |
| --- | --- |
| Core deployment, network and monitoring | `Microsoft.Resources`, `Microsoft.Authorization`, `Microsoft.ManagedIdentity`, `Microsoft.Network`, `Microsoft.Insights`, `Microsoft.OperationsManagement`, `Microsoft.AlertsManagement` |
| Foundry and its backing services | `Microsoft.CognitiveServices`, `Microsoft.Storage`, `Microsoft.DocumentDB`. For Azure AI Search, `Microsoft.Search`. |
| Container Apps and image registry | `Microsoft.App`, `Microsoft.ContainerRegistry` |
| Key Vault, App Configuration, Log Analytics | `Microsoft.KeyVault`, `Microsoft.AppConfiguration`, `Microsoft.OperationalInsights`, respectively |
| Optional resources | Jumpbox: `Microsoft.Compute`. Durable Task Scheduler: `Microsoft.DurableTask`. PostgreSQL: `Microsoft.DBforPostgreSQL`. Grounding with Bing: `Microsoft.Bing`. |

For a delegated subnet, check the **VNet subscription** as well: `Microsoft.App` for Container Apps, `Microsoft.PowerPlatform` for Power Platform or `Microsoft.Web` for App Service integration.

## Deployment computer

Install [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli), [Azure Developer CLI](https://learn.microsoft.com/azure/developer/azure-developer-cli/install-azd), Git, PowerShell 7 and [Python 3.12 with the hook dependencies](deploy-full-stack.md#prepare-python). On Linux or macOS, add Bash, jq and curl.

For private endpoints, the deployment computer must resolve the service names to private IP addresses and reach them over the VNet or VPN. An Azure Container Registry (ACR) Tasks pool does not provide this connection.

## Terraform state

- Supply an existing storage account and blob container **outside all workload resource groups**. Grant the Terraform identity **Reader** on the account and **Storage Blob Data Contributor** on the container.
- Install the [supported Terraform version](deploy-terraform-infra-only.md#prerequisites). The runner must reach the backend and provider and module registries. For shared state, [authorize one writer and queue runs](deploy-terraform-infra-only.md#state-protection) because azd disables state locking.

## Full stack

- **Reference web UI:** Before provision, register a single-tenant app in Microsoft Entra ID. Expose `api://<client-id>/user_impersonation` and add it as a delegated permission. For `user_delegated` mode, also add Foundry's delegated `user_impersonation`. Obtain consent as required by tenant policy. Add the final HTTPS redirect URI after provision. See [sign-in setup](application-auth.md#configure-login-in-order).
- **Hosted agent:** Install the `azure.ai.agents` azd extension. The publisher needs read access on the Foundry account and authoring access on the target project. The template grants **Foundry Project Manager** when hosted prerequisites and `grantHostedAgentProjectManager` are enabled. Otherwise, request **Foundry User** or equivalent on that project.
- **Image builds:** Give the runner read access to the selected Git repositories. On the target registry, `az acr build` needs ACR Tasks permissions, such as **Container Registry Tasks Contributor**. Private remote builds need a VNet-connected ACR Tasks pool. Local component builds need Docker and push access (`AcrPush` on a standard RBAC registry). See [build modes](deploy-full-stack.md#component-builds-and-deployment-destinations).
- **Agent App MCP Server:** Authorize the deployment identity to create the MCP API app registration and service principal in Microsoft Entra ID and assign the `MCP.Invoke` app role to the caller. See [MCP authorization](agent-app-mcp.md).

Deployment access does not grant [runtime or user access](../bicep/permissions.md).
