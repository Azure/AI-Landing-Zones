---
render_macros: false
---

# Deployment prerequisites

Prepare the Azure subscription, deployment identity and runner before `azd provision`.
If the infrastructure is already in place, start with [Deploy the application only](#deploy-application-only).

## Choose your deployment path {#choose-your-path}

Bicep and Terraform use the same Agent Landing Zone template.

- **Infrastructure only:** `azd provision` creates and configures the Azure foundation without publishing an application.
- **Full stack:** Provision the foundation, complete any post-provision setup, then run `azd deploy` to publish the application.

| Method | What you need | Deployment guides |
| --- | --- | --- |
| Bicep (default) | Keep Bicep in `azure.yaml`. No separate state store. | [Full stack](deploy-full-stack.md) · [Infrastructure only](deploy-infra-only.md) |
| Terraform | Select Terraform in `azure.yaml`, install Terraform and set up [remote state](#terraform-state). | [Full stack](deploy-terraform-full-stack.md) · [Infrastructure only](deploy-terraform-infra-only.md) |

### Deploy the application only {#deploy-application-only}

If you are not changing the foundation, skip the checks for creating Azure resources.
Check [deployment runner access](#deployment-computer) and use the setup and permissions for your path.

- **Foundation provisioned with the Agent Landing Zone template:** Keep the original azd environment, checkout, provisioning inputs, application binding and component selection. Finish any deferred private configuration and the [sign-in setup for the reference web UI](#full-stack), if selected. Then run `azd deploy` without provisioning again. If you add a component that needs infrastructure, such as Agent App MCP Server, provision the change first. See [Infrastructure already deployed with Bicep or Terraform](deploy-existing-landing-zone.md#infrastructure-already-deployed-with-bicep-or-terraform).
- **Application resources created by your Azure team without the template:** `azd deploy` needs a provisioning record from the same azd environment. To deploy the reference application manually to Container Apps, follow [Resources provisioned by your Azure team](deploy-existing-landing-zone.md#resources-provisioned-by-your-azure-team). This is different from letting the template provision the workload while it [reuses shared resources](configuration.md#existing-resources), such as a VNet, private DNS or monitoring.

For a template-provisioned environment, the same identity can run both commands, or a separate user or pipeline can publish the application.
If you use a separate identity, grant it [deploy-only access](#another-identity-deploys-the-application) first.

<span id="prerequisite-summary"></span>

## Subscription and region

- **Subscription:** Confirm the tenant ID, subscription ID and target region. Use the same tenant and subscription in Azure CLI and azd.
- **Budget:** Use the [cost planner](sizing-cost-planner.md#estimate) to estimate charges for your configuration. Get budget approval before provisioning, even for infrastructure only.
- **Models:** For each model in `modelDeploymentList`, check that the region supports its version and deployment type. Available quota must cover `sku.capacity`. See [Models and quota](sizing-cost-planner.md#models-and-quota).
- **Azure AI Search:** Count both application and Foundry backing services. Check the [regional quota for each Search tier](configuration.md#search-region-and-quota) you plan to create.
- **Azure Policy:** A standard deployment does not need a policy assignment. In **Policy > Assignments**, check existing and inherited `Deny` rules that apply to the target subscription and resource groups.

<details markdown="1">
<summary>What Azure Policy can block</summary>

- **Allowed locations, types and SKUs:** Use an allowed region and service tier. For example, check the VM size if you enable a jumpbox.
- **Public network access:** If policy blocks public access to Storage or other services, use the [private deployment path](network-isolation.md). If policy manages private DNS, confirm coverage and network links with your DNS team.
- **Required tags:** Include the required keys and approved values. For example, set `CostCenter` when you create the resource groups if policy requires it there.

Change the deployment to meet the rule first.
Request a [policy exemption](#policy-exemption) only if the rule still blocks a required resource or setting.

</details>

## Register Azure resource providers {#resource-providers}

In **Subscriptions > your subscription > Resource providers**, check for **Registered** next to each core namespace and each service you plan to create.
Bicep and Terraform use the same list.

| Include when you deploy | Namespaces to check |
| --- | --- |
| Core landing zone | `Microsoft.Resources`, `Microsoft.Authorization`, `Microsoft.ManagedIdentity`, `Microsoft.Network`, `Microsoft.Insights`, `Microsoft.OperationsManagement`, `Microsoft.AlertsManagement` |
| Foundry and its Storage and Cosmos DB backing resources | `Microsoft.CognitiveServices`, `Microsoft.Storage`, `Microsoft.DocumentDB` |
| Azure AI Search | `Microsoft.Search` |
| Container Apps or Azure Container Registry | `Microsoft.App` for Container Apps, `Microsoft.ContainerRegistry` for the registry |
| Key Vault | `Microsoft.KeyVault` |
| App Configuration | `Microsoft.AppConfiguration` |
| Log Analytics workspace | `Microsoft.OperationalInsights` |
| Other selected services | Speech: `Microsoft.CognitiveServices`. Storage: `Microsoft.Storage`. Cosmos DB: `Microsoft.DocumentDB`. Jumpbox: `Microsoft.Compute`. Durable Task Scheduler: `Microsoft.DurableTask`. PostgreSQL: `Microsoft.DBforPostgreSQL`. Grounding with Bing: `Microsoft.Bing`. |

For a delegated subnet, check registration in the **VNet's subscription**: `Microsoft.App` for Container Apps, `Microsoft.PowerPlatform` for Power Platform or `Microsoft.Web` for App Service integration.

<details markdown="1">
<summary>Check registration and register missing namespaces</summary>

1. Check each namespace in the portal, or run `az provider show --subscription <subscription-id> --namespace Microsoft.Search --query registrationState -o tsv`. Replace `Microsoft.Search` with the namespace to check.
2. For each required namespace that is not `Registered`, a subscription Contributor or another administrator with the provider's `register/action` permission can register it. For example: `az provider register --subscription <subscription-id> --namespace Microsoft.Search --wait`.
3. Use the preflight findings for the selected configuration. `RP_NOT_REGISTERED` names a blocking provider and why it is used. `RP_NOT_REGISTERED_OPTIONAL` does not block the current selection. The check does not register providers.

</details>

<span id="who-needs-to-act"></span>

## Deployment identity and access {#azure-permissions}

The **deployment identity** is the user account, service principal or managed identity that runs `azd`.
Grant deployment roles to that identity, not to the [managed identities the application uses at runtime](../bicep/permissions.md).
If one identity provisions the infrastructure and another deploys the application, check both rows that apply.

<span id="deployment-identity"></span>

<details markdown="1">
<summary>Find the deployment identity and its object ID</summary>

- **Your computer:** Sign in with `az login` and `azd auth login`. Run `az ad signed-in-user show --query id -o tsv`.
- **Pipeline or user-assigned managed identity:** Use the identity of the pipeline connection or the managed identity you selected. Run `az ad sp show --id <client-id> --query id -o tsv`.
- **Jumpbox system-assigned managed identity:** Run `az vm identity show -g <group> -n <vm> --query principalId -o tsv`.

Send the returned **object ID**, not the client ID, with each request.

</details>

### Azure RBAC roles

For the standard deployment, the deployment identity uses **Contributor** to create or update resources and **Role Based Access Control Administrator** to assign roles.
It does not need **Owner** or **User Access Administrator**.
See [Assign Azure roles](https://learn.microsoft.com/azure/role-based-access-control/role-assignments-portal).

**Least privilege:** Use resource group scope instead of subscription scope when possible.
Add a [condition](https://learn.microsoft.com/azure/role-based-access-control/delegate-role-assignments-portal) to the Role Based Access Control Administrator assignment so it cannot assign **Owner**, **User Access Administrator** or **Role Based Access Control Administrator**.
The template does not assign those roles.

| Deployment scenario | Recommended identity and scope for both roles |
| --- | --- |
| You plan to use resource groups created before provisioning (recommended) | Grant the roles to the identity that runs `azd provision` on each group used for Foundry, application and network resources. [Set the group names](#deployment-resource-groups) and run `azd env set CREATE_RESOURCE_GROUPS false` before provisioning. |
| You plan to let `azd provision` create the resource groups | Grant the roles to the identity that runs `azd provision` on the target subscription, because the groups do not exist yet. This is broader access. Prefer pre-created groups. |
| A different identity will run `azd deploy` | Use the Foundry and Application resource groups for that identity. See the [deploy-only checklist](#another-identity-deploys-the-application) for narrower scopes and additional access. |

<span id="deployment-resource-groups"></span>

<details markdown="1">
<summary>Which resource groups must exist before provisioning?</summary>

If the deployment identity cannot create resource groups, pre-create every group below, including the Foundry root group.
For an environment named `dev`, the default names are:

- **rg-dev** (`AZURE_RESOURCE_GROUP`): Foundry and grounding resources, and the optional native AI Gateway. This is the azd root group.
- **rg-dev-app** (`AZURE_APP_RESOURCE_GROUP`): Application hosting, registry, configuration, secrets, data and monitoring.
- **rg-dev-network** (`AZURE_NETWORK_RESOURCE_GROUP`): Network resources the deployment creates.

Set the [actual group names in azd](configuration.md#resource-group-destinations) if they differ or if one group serves several destinations.
`CREATE_RESOURCE_GROUPS=false` prevents creation of missing application and network groups.
It does not disable the normal azd creation of the root group.

</details>

### Additional Azure roles by scenario {#scenario-roles}

Use every row that matches your deployment.
Request a role only if the deployment identity lacks the required access.

<span id="shared-resources"></span>
<span id="state-roles"></span>
<span id="additional-azure-roles"></span>

| If you plan to... | Role and scope for the deployment identity |
| --- | --- |
| Create subnets and connect private endpoints in an existing VNet outside your deployment resource groups | **Network Contributor** on the existing **VNet**. This does not grant access to create resources in the VNet's resource group. |
| Create private endpoint resources in a separate resource group, such as one managed by your network team | **Network Contributor** on the **resource group that will contain the private endpoints**. With an existing VNet and `SIDE_BY_SIDE=false`, this is the VNet's resource group. |
| Have the deployment peer a new spoke VNet with an existing hub VNet | **Network Contributor** on the **hub VNet**, or a custom role with `Microsoft.Network/virtualNetworks/peer/action`. The hub team configures reverse peering and return routes. |
| Connect private endpoints to DNS zones managed by your network team | **Private DNS Zone Contributor** on **each zone**, or a custom role with `Microsoft.Network/privateDnsZones/join/action`. Skip this role if Azure Policy creates the records. |
| Send diagnostic logs to another team's Log Analytics workspace | **Log Analytics Contributor** on the **workspace**, or a custom role with `Microsoft.OperationalInsights/workspaces/read` and `Microsoft.OperationalInsights/workspaces/sharedKeys/action`. |
| Send Foundry telemetry to an existing Application Insights resource | **Reader** on the **Application Insights resource**. Get the connection string from its owner. |
| Store the Terraform [state file](#terraform-state) in a separate Azure Storage account | **Reader** on the **state storage account** to look up its Blob endpoint, and **Storage Blob Data Contributor** on the **state container** to read and write the file. |
| Have your Azure team manage project access for a Hosted agent | The automatic **Foundry Project Manager** grant applies only to the bundled Hosted orchestrator. Set `GRANT_HOSTED_AGENT_PROJECT_MANAGER=false` to skip it. For a custom Hosted component, the template never grants it. In both cases, the identity that deploys the agent must be able to read the project and create or update agents. If it lacks this access, ask your administrator to grant **Foundry User** on the **Foundry project**. See [when access is checked](#hosted-checks). |

<span id="hosted-checks"></span>

<details markdown="1">
<summary>When does the template check Hosted agent access?</summary>

By default, for the bundled Hosted orchestrator, the template grants **Foundry Project Manager** on the project to the identity that runs `azd provision`.
It does not make this grant for a custom Hosted component.
If a different pipeline runs `azd deploy`, that pipeline does not inherit the grant.

- **The project exists:** The check verifies that the deployment identity can read the project and read and write agents. If an existing role already grants those permissions, no additional role is needed for this check.
- **The template will create the project:** Before provisioning, the check looks for project read permission inherited from the Foundry resource group or subscription. It does not grant agent access. After the project exists, verify the agent permissions of the identity that runs `azd deploy`.

**Foundry User** lets the identity create an agent version.
It does not, by itself, let the identity create a project connection or an Agent Application.
See [Hosted agent permissions](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

</details>

For shared networking, agree on [subnets, DNS and routing](network-isolation.md#allocate-subnets-and-agree-ownership) with the network owner.

<span id="roles-the-template-assigns"></span>

<details markdown="1">
<summary>Roles assigned automatically to the identity that runs azd provision</summary>

During `azd provision`, the template grants the roles below to the provisioning user or pipeline identity for the services you select.
These roles let that identity configure the services. They are not application runtime roles.
**Do not request these roles separately if the same identity runs both commands.**
If a different identity runs `azd deploy`, ask the resource administrators to grant that identity the applicable roles at the scopes below before deployment.

| Assign on | Role | What it lets the deployment identity do |
| --- | --- | --- |
| App Configuration store | App Configuration Data Owner | Write settings used by the application. |
| Key vault | Key Vault Contributor, Key Vault Secrets Officer | Configure the vault and manage secrets required by selected components. |
| Azure AI Search service | Search Service Contributor, Search Index Data Contributor, Search Index Data Reader | Configure Search and read or update index data. |
| Workload storage account | Storage Blob Data Contributor | Read and write workload blobs. This is separate from Terraform state storage. |
| Workload Azure Cosmos DB for NoSQL account | Cosmos DB Built-in Data Contributor | Read and write application data. This is a Cosmos DB data role, not an Azure IAM role. |
| Foundry account | Cognitive Services OpenAI User, Cognitive Services User | Read the account and use model deployments during agent setup. |
| Foundry project | Foundry Project Manager, for the bundled Hosted orchestrator when the [automatic assignment](#hosted-checks) is enabled | Create and configure the Hosted agent. |
| Speech resource | Cognitive Services Contributor, Cognitive Services User | Configure and use Speech. |
| Container registry | AcrPush, AcrPull | Push built images and pull them for deployment. |

Allow time for new role assignments to take effect before you retry an authorization failure.

</details>

<span id="before-azd-deploy"></span>

### Deploy-only identity {#another-identity-deploys-the-application}

If a different user or pipeline runs `azd deploy`, keep the [original azd environment](#deploy-application-only).

- **Recommended Azure RBAC:** Grant that identity **Contributor** and **Role Based Access Control Administrator** on both resource groups: Foundry (`AZURE_RESOURCE_GROUP`) and Application (`AZURE_APP_RESOURCE_GROUP`). These are not the minimum scopes.
- **Resource access:** Grant the applicable [service roles](#roles-the-template-assigns), [Foundry project access](#additional-azure-roles) and [shared-resource roles](#shared-resources). [Runtime roles](../bicep/permissions.md) go to the application identities.
- **Private deployment with Azure Firewall:** `azd deploy` reads the workload subnet prefixes and builds the application's [outbound rules](configuration.md#outbound-access). In both cases below, grant `Microsoft.Network/virtualNetworks/subnets/read` on the workload VNet.
  - **Template created the firewall policy:** `azd deploy` writes the rules to the `AgentLzComponentEgress` rule collection group and does not change other rules. Also grant `Microsoft.Network/firewallPolicies/ruleCollectionGroups/read` and `write` on that policy. **Contributor** on the Network resource group also works, but grants more access.
  - **Network team manages the policy:** `azd deploy` does not read or change the policy. It prints the required rules in its output. Send that list to the network team to review and apply. See [Review component egress](deploy-infra-only.md#review-component-egress).
- **Terraform only:** Grant access to the existing state backend for [deployment metadata checks](deploy-terraform-full-stack.md#deploy-the-application).
- **azd settings:** Do not change `AZURE_PRINCIPAL_ID` or `AZURE_PRINCIPAL_TYPE`. `azd deploy` does not use them. Provisioning uses them to grant the [roles above](#roles-the-template-assigns), so keep them set to the provisioning identity.

<details markdown="1">
<summary>Scope deploy-only permissions to individual resources</summary>

Grant the deploy-only identity permission to update the resources it changes.
Keep read access to the role assignments that the hooks verify.
Grant `Microsoft.Authorization/roleAssignments/write` only where a hook needs to create a role assignment.

**Example:** If a hook grants the application's managed identity access to a Key Vault secret, scope that role-assignment permission to the secret instead of the entire Application resource group.

</details>

### Microsoft Entra ID

Complete only the rows that match your deployment.
Azure RBAC roles do not replace these Microsoft Entra permissions and settings.

<span id="full-stack"></span>
<span id="agent-app-mcp-server"></span>

| If you plan to... | Required setup |
| --- | --- |
| Deploy the reference web application with Microsoft Entra ID sign-in | **Before full-stack provisioning:** [Register the UI application](application-auth.md#configure-login-in-order), add its delegated permissions and obtain any required consent. If registration is restricted, ask your Microsoft Entra administrator to register the application or grant you **Application Developer**.<br>**Before you deploy the UI:** Finish any pending registration and consent. Configure the [final redirect URI and client credential](application-auth.md#3-register-the-final-https-callback). |
| Provision infrastructure for a Hosted agent in Foundry | Before `azd provision`, set `HOSTED_AGENT_RESOURCE_SCOPE` to the approved Foundry audience followed by `/.default`. **Example:** If your endpoint accepts tokens for `https://ai.azure.com`, use `https://ai.azure.com/.default`. See [Choose and validate the token scope](#hosted-agent-token-scope). |
| Deploy Agent App MCP Server and authorize applications to call it | Assign **Cloud Application Administrator** in the Microsoft Entra tenant to the identity that runs `azd deploy`. Use time-bound activation, such as Privileged Identity Management, when available. The hook registers the API, creates its service principal and grants `MCP.Invoke` to callers. See [MCP authentication](agent-app-mcp.md#authentication-and-endpoint). |
| Deploy PostgreSQL | The identity that runs `azd provision` must be able to read the configured PostgreSQL administrator (user, group or service principal) in Microsoft Entra ID. Preflight and provisioning look it up by object ID. A pipeline service principal without this read access fails with `POSTGRESQL_ADMIN_LOOKUP_FAILED`. See [PostgreSQL](postgresql.md). |

<span id="hosted-agent-token-scope"></span>

<details markdown="1">
<summary>Choose and validate the token scope for a Hosted agent</summary>

The **audience** identifies the API that accepts the token.
Confirm it for your endpoint with your identity administrator.
Do not use the Foundry project URL or the UI sign-in scope, `api://<client-id>/user_impersonation`.

Set `HOSTED_AGENT_RESOURCE_SCOPE` to `<approved-audience>/.default`.
The `/.default` suffix tells the SDK to request a token for that API with the permissions already configured or granted.
The same format applies to managed-identity token requests and to the reference UI's user-delegated exchange.
The suffix does not grant access.

If you use a gateway, confirm whether it validates its own token or forwards a token for the backend.
A gateway's audience is not automatically the Foundry audience, or the audience of Azure services the agent calls, such as Search or Storage.
Verify that the token's `aud` claim matches what the receiving API expects, then test an authenticated call.
See [Hosted agent authentication](application-auth.md#hosted-retrieval-identity-boundary).

</details>

### Other approvals

- **Marketplace partner model:** A subscription Owner or Contributor accepts the offer. A private offer can also require billing-account access.
- **Private Foundry IQ with a native Blob source:** After provisioning, the Storage and Foundry account administrators [approve the pending private endpoint connections](configuration.md#search-shared-private-links) so Search can read the documents. <span id="approve-search-private-links"></span>
- **Azure Policy exemption:** Request one only if a required resource cannot meet the applicable rule. Send the policy assignment ID from `RequestDisallowedByPolicy`, the affected resource and the reason to the policy owner. The approver needs [write access at the exemption scope and exempt permission on the assignment](https://learn.microsoft.com/azure/governance/policy/concepts/exemption-structure#required-permissions). Do not grant those permissions to the deployment identity for routine deployments. <span id="policy-exemption"></span>

<span id="information-to-send-with-the-request"></span>

<details markdown="1">
<summary>What to send with a permission request</summary>

Include the identity name, object ID and type, the tenant and subscription IDs, the region, the requested roles and the target resource IDs.
Specify Bicep or Terraform, full stack or infrastructure only, public or private, the agent host, the UI and MCP choices and, if relevant, the model requirements.

</details>

## Deployment computer or pipeline runner {#deployment-computer}

- **Tools:** Azure CLI, Azure Developer CLI (azd), Git and [Python 3.12 with the hook dependencies](deploy-full-stack.md#prepare-python). On Windows, PowerShell 7. On Linux or macOS, Bash, jq and curl. For a pipeline, see [runner prerequisites](azure-devops.md#prerequisites).
- **Hosted agent:** Run `azd extension install azure.ai.agents`.
- **Local builds:** Install Docker only if a selected component builds locally (`BUILD_MODE=local`).
- **Private deployment:** Run `azd` from a computer that can resolve and reach the workload's private endpoints. Use a jumpbox or self-hosted runner in the workload VNet or a connected VNet. From your workstation, use an existing private network connection or follow the [point-to-site VPN guide](private-access.md). Verify that service hostnames resolve to private IP addresses and that the service ports are reachable. An ACR Tasks agent pool runs [private image builds](configuration.md#private-image-builds), but it does not give the computer that runs `azd` network access. <span id="private-runner"></span>
- **Git access:** Give the runner access to the selected source repositories if it lacks a pinned checkout. Private repositories need Git credentials, separate from Azure RBAC. An immutable image digest skips the build, not a required checkout.

## Terraform only: prepare state storage {#terraform-state}

Terraform uses a state file to track the resources it manages.
**Before the first provision**, create or reuse a storage account and blob container.
The landing zone does not create them. Skip this section for Bicep.

| Item | Requirement |
| --- | --- |
| Storage account | Use an account that supports Azure Blob Storage and Microsoft Entra authentication. The template does not require a specific SKU or access tier. **Example:** general-purpose v2 (`StorageV2`), `Standard_LRS`, Hot. Choose redundancy based on your recovery requirements. |
| Location | Keep the account outside all landing zone resource groups and outside the resources this Terraform deployment manages. It must survive `azd down`. Do not use the workload storage account the template creates. |
| Blob container | Use a container with no anonymous access, for example `tfstate`. Terraform creates the state blob for each environment. For `dev`, the key is `agent-landing-zone/dev.tfstate`. |
| Access | Grant the [two state storage roles](#state-roles) to the identity that runs Terraform. From the runner, verify that the Blob endpoint resolves and is reachable over HTTPS. For a private endpoint, check private DNS and routing to the storage account. |
| Concurrent runs | Queue operations that use the same state file. The verified azd version runs Terraform plan and apply with `-lock=false`. For shared environments, use one authorized pipeline and let each run finish before the next starts. |

<details markdown="1">
<summary>Which values do I need from the storage administrator?</summary>

- `TF_STATE_RESOURCE_GROUP`: the resource group that contains the state account.
- `TF_STATE_STORAGE_ACCOUNT`: the storage account name.
- `TF_STATE_CONTAINER`: the blob container name.
- `TF_STATE_SUBSCRIPTION_ID`: required only if the state account is in a different subscription.

Agree on backups or retention and on how to restore the state file.
See [Prepare remote state](deploy-terraform-infra-only.md#step-3-prepare-remote-state-outside-the-workload) and [Create a storage account and container](https://learn.microsoft.com/azure/developer/terraform/store-state-in-azure-storage#2-configure-remote-state-storage-account).

</details>

**Tools:** Install a Terraform version compatible with the template.
The [deployment guide](deploy-terraform-infra-only.md#prerequisites) lists Terraform **1.13.0** and azd **1.37.1** as tested versions, not minimum versions.
