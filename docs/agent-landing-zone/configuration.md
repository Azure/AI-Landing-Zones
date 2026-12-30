<span id="configuration"></span>

# Deployment settings

This page is the reference for the settings that shape what `azd provision` creates.
Use it to choose and set values before you provision, and to check what changes when you update them.

Related:

- Permissions: [Deployment prerequisites](deployment-prerequisites.md)
- Commands in order: [deployment guides](index.md#infrastructure-and-application)
- Runtime behavior after deployment: [Application settings](application-settings.md)
- Network design: [Network design](network-isolation.md)

## Deployment inputs

A setting lives in one of three places. Set deployment inputs before `azd provision`.

| Place | What goes there | How you set it |
| --- | --- | --- |
| azd environment | Mapped environment inputs, such as `ENABLE_CHAT_HISTORY` | `azd env set <NAME> <value>`. |
| Root `main.parameters.json` | Native parameters in `parameters.<name>.value`, such as the App Configuration declarations | Edit the file with typed JSON. A native parameter has no automatic environment mapping. |
| App Configuration | Application runtime settings, normally under the `agent-lz` label | Follow [Application settings](application-settings.md), including ownership and reload requirements. |

App Configuration declarations go in the native parameter `additionalAppConfigurationSettings`.

<span id="example-what-to-set-where-and-when"></span>

### Example: turn on chat history and Search retrieval

This example applies to an environment that already selects Azure AI Search.
`ENABLE_CHAT_HISTORY` goes in the azd environment. `SEARCH_RETRIEVAL_ENABLED` goes in `additionalAppConfigurationSettings` in root `main.parameters.json`. Set both before `azd provision`.

1. Set the azd environment input:

    ```bash
    azd env set ENABLE_CHAT_HISTORY true
    ```

2. Append the runtime key in root `main.parameters.json`. Keep the existing entries:

    ```json
    "additionalAppConfigurationSettings": { "value": [
      ...existing entries...,
      {
        "name": "SEARCH_RETRIEVAL_ENABLED",
        "value": "true",
        "label": "agent-lz"
      }
    ] }
    ```

3. Run `azd provision`, then `azd deploy`.

### Initialization and setting order

1. [Initialize the project with azd](deploy-full-stack.md#step-1-initialize-the-project) in a new empty directory. `azd init` creates and selects the environment. Do not run `azd env new` again.
2. Run later commands from the directory that contains root `azure.yaml`, `manifest.json` and `main.parameters.json`.
3. Before `azd provision`:
   - Select the infrastructure provider in root `azure.yaml`.
   - Confirm the subscription and region.
   - Set the deployment inputs and root parameters.
   - Terraform only: configure the existing remote state backend.
4. Run `azd provision`. Complete the required identity and service configuration. Then run `azd deploy`.

Do not use `azd init --up` before these choices are ready.

### Turn on an application feature

| Feature type | Examples | How to set it |
| --- | --- | --- |
| Product feature | `ENABLE_CHAT_HISTORY`, `ENABLE_USER_FEEDBACK`, `ENABLE_PRIVATE_ATTACHMENTS` | `azd env set` before `azd provision`. See [Enable a product feature](application-settings.md#enable-a-product-feature). |
| Agent capability | `SEARCH_RETRIEVAL_ENABLED`, `FOUNDRY_IQ_ENABLED`, `MULTIMODAL_ENABLED` | Add an `additionalAppConfigurationSettings` entry. See [Configure an agent capability](application-settings.md#configure-an-agent-capability). |

- **Product feature:** provisioning adds the metadata resources and grants. Setting the value only in App Configuration does not work.
- **Agent capability:** use `name`, a string `value` and the label `agent-lz`. There is no azd mapping. Meet the capability's requirements first.

### Rules for every input

- Keep booleans, numbers, arrays and objects as native JSON types. For example, `allowedIpRanges` takes an array and has no `ALLOWED_IP_RANGES` mapping.
- Do not edit or commit generated files: `infra/bicep/main.parameters.json`, `infra/terraform/main.tfvars.json`, `infra/shared/main.parameters.json` and `.azure/`. The hooks regenerate them.
- Use the same reviewed root `main.parameters.json` on every runner.
- Store secret values in Key Vault. Runtime settings and cached azd outputs cannot redirect deployment resources or identities.

<details markdown="1"><summary>More about generated inputs and state</summary>

| Kind | Where it lives | How to use it |
| --- | --- | --- |
| Generated provider input | Bicep's `infra/bicep/main.parameters.json` or Terraform's `infra/terraform/main.tfvars.json` | Read it for diagnosis. Never edit resolved values as the source of a change. |
| Generated metadata or script state | Native provider outputs or local records that the deployment workflow writes | Let the workflow produce it. See [generated values](#generated-values-and-script-state). |

App Configuration is not the source for deployment discovery.

</details>

## Settings at a glance

| Area | Main settings | Default | Details |
| --- | --- | --- | --- |
| Resource groups | `AZURE_RESOURCE_GROUP` and its app and network siblings | Three groups: `rg-<environment-name>`, `-app`, `-network` | [Destinations](#resource-group-destinations) |
| Naming | `RESOURCE_NAMING_MODE` | `caf` | [Naming](#resource-naming) |
| Runtime configuration | `APP_RUNTIME_CONFIGURATION_MODE` | `appConfig` | [Mode](#runtime-configuration-mode) |
| Application Cosmos DB | `DEPLOY_COSMOS_DB` | `false`, selected automatically when required | [Cosmos DB](#application-cosmos-db) |
| PostgreSQL | `DEPLOY_POSTGRESQL` | `false` | [PostgreSQL](#optional-application-postgresql) |
| Agent App MCP Server | `DEPLOY_AGENT_APP_MCP`, `MCP_TOOLSETS` | `false`, `[]` | [MCP Server](#agent-app-mcp-server-selection) |
| Agent App Ingestion | `DEPLOY_INGESTION_CONTAINER_APP` | `false` for new environments | [Ingestion](#ingestion-application-selection) |
| Models and AI Gateway | `DEPLOY_MODEL_DEPLOYMENTS` | `true` | [Models](#model-deployments-and-external-ai-gateway) |
| Native AI Gateway | `AI_GATEWAY_ENABLED`, `AI_GATEWAY_MODE` | `false`, `new` | [Native Gateway](#native-azure-ai-gateway) |
| Search | `DEPLOY_SEARCH_SERVICE`, `AZURE_SEARCH_LOCATION` | `true`, `AZURE_LOCATION` | [Search](#search-region-and-quota) |
| Network isolation | `NETWORK_ISOLATION` | `false` | [Network](#network-and-security) |
| Firewall | `DEPLOY_AZURE_FIREWALL`, `AZURE_FIREWALL_SKU` | `true`, `Basic` | [Firewall](#firewall-sku-and-management-networking) |
| Subnets | `DEPLOY_SUBNETS`, `vnetAddressPrefixes` | `true`, `["192.168.0.0/21"]` | [Subnets](#subnet-creation-and-addressing) |
| Hub integration | `HUB_INTEGRATION_*` | Not configured | [Hub](#hub-integration) |
| Existing resources | `EXISTING_*` resource IDs | None. New resources are created | [Existing](#existing-resources) |
| Outbound access | `components[].egress` | Declared by each component | [Outbound](#outbound-access) |
| Native execution | `ORCHESTRATION_HOST`, `APPLICATION_MODE` | `hosted`, `conversational` | [Execution](#native-execution-selection) |
| Workload profiles | `WORKLOAD_PROFILES` | Dedicated `main` profile | [Profiles](#container-apps-workload-profiles) |
| Builds | `BUILD_MODE`, `DEPLOY_ACR_TASK_AGENT_POOL` | Chosen automatically, `true` | [Builds](#private-image-builds) |
| Package feeds | `additionalAcrTaskBuildFqdns` | `[]` | [Feeds](#application-specific-package-feeds) |
| Terraform backend | `TF_STATE_*`, `ARM_ENVIRONMENT` | No default backend | [Backend](#terraform-backend-settings) |

## Environment boundaries

Use separate azd environments and resource groups for DEV, TEST and PROD.
Separate subscriptions add stronger administrative and quota boundaries.
Permissions, identities and dedicated stores enforce the boundaries below.

<details markdown="1"><summary>What to keep separate for each environment</summary>

| Boundary | Keep separate |
| --- | --- |
| Target and deployment access | Resource group or subscription, azd environment and environment-scoped deployment identity. DEV must not deploy to PROD. |
| Runtime access | Component identities, grants and Entra registrations, or explicitly separated callbacks and consent. |
| Configuration and secrets | App Configuration store and endpoint, and Key Vault. The `agent-lz` label is shared by convention. It does not separate environments. |
| Data | Sources, indexes, conversation and history stores, and retention. Use approved test data instead of copying production documents. |
| Network and builds | DNS, routes, private endpoints and a connected runner. An ACR build pool does not connect the deployment host. |

</details>

Keep in mind:

- Do not copy local `.azure` deployment state between DEV, TEST and PROD.
- An `environments/` folder is not loaded automatically. Apply its settings explicitly.

<details markdown="1"><summary>More about environment files and local state</summary>

- You can version-control approved nonsecret inputs.
- Local `.azure` contains private deployment state. The hooks copy it to child projects.
- Those child workspaces need the same protection. You cannot safely copy them between environments.

</details>

## Deployment parameters

These settings shape the core resources. Set them before the first provision.

### Resource naming

Names resolve before the first provision. If you change a name later, the deployment can create new resources instead of updating existing ones.
[Resource naming](resource-naming.md) explains defaults, overrides and name stability.

| Setting | Default | What it does |
| --- | --- | --- |
| `RESOURCE_NAMING_MODE` | `caf` | `caf` uses Cloud Adoption Framework prefixes and naming tokens. `legacy` keeps older names built from a resource token. |
| `AI_FOUNDRY_ACCOUNT_CAPABILITY_HOST_NAME` | Empty, generated name | Optional explicit name for the Foundry account capability host. |
| `AI_FOUNDRY_PROJECT_CAPABILITY_HOST_NAME` | Empty, generated name | Optional explicit name for the Foundry project capability host. |

The capability host names map to the native parameters `aiFoundryAccountCapabilityHostName` and `aiFoundryProjectCapabilityHostName`.

Keep in mind:

- Capability host names apply only when the hosts are first created.
- A supplied value must have 1-255 ASCII letters, digits, hyphens or underscores. It must begin with a letter or digit.
- An account override is not supported with agent-subnet injection, because the service owns that host. A project override is still supported.

<details markdown="1"><summary>More about capability host names</summary>

- The two names are independent.
- Null and empty values keep the generated names: an explicit account-host name and a project-host name.
- The deployment uses supplied names exactly.
- Disabled capabilities reject overrides.

See [formats, examples and limits](resource-naming.md#foundry-capability-host-names).

</details>

### Resource group destinations

These inputs choose the resource groups that receive workload resources. Set them before the first provision.
New environments use three groups: Foundry and grounding, application, and workload networking.

| Setting | Default | What it does |
| --- | --- | --- |
| `AZURE_RESOURCE_GROUP` | `rg-<environment-name>` | Foundry and grounding resources. Also the azd root deployment group. |
| `AZURE_APP_RESOURCE_GROUP` | `<AZURE_RESOURCE_GROUP>-app` | Application resources. |
| `AZURE_NETWORK_RESOURCE_GROUP` | `<AZURE_RESOURCE_GROUP>-network` | Workload-owned network resources. |
| `CREATE_RESOURCE_GROUPS` | `true` for new environments | `true` creates missing application and network groups. `false` requires them to exist. |

The native parameters are `applicationResourceGroupName` and `networkResourceGroupName`.
The application group holds Container Apps, the registry, App Configuration, Key Vault, application Cosmos DB and monitoring.

Keep in mind:

- All workload destinations must be in `AZURE_SUBSCRIPTION_ID`.
- Existing environments keep their mapping. The defaults apply only on the first run.
- With `false`, a missing application or network group stops the deployment before services are provisioned.

For three pre-created groups:

```bash
azd env set AZURE_RESOURCE_GROUP rg-ai
azd env set AZURE_APP_RESOURCE_GROUP rg-app
azd env set AZURE_NETWORK_RESOURCE_GROUP rg-net
azd env set CREATE_RESOURCE_GROUPS false
```

<details markdown="1"><summary>Use two groups or one group</summary>

For two groups, set `AZURE_NETWORK_RESOURCE_GROUP` to `rg-ai` to keep networking with Foundry, or `rg-app` to keep it with the application.
For one group, select the same name for all destinations:

```bash
azd env set AZURE_RESOURCE_GROUP rg-workload
azd env set AZURE_APP_RESOURCE_GROUP rg-workload
azd env set AZURE_NETWORK_RESOURCE_GROUP rg-workload
```

</details>

<details markdown="1"><summary>More about resource group destinations</summary>

- Names can be equal. One, two or three distinct groups can hold the three destinations.
- Run the normal `azd provision` for every change. Do not replace it with three manual deployments.
- The **Agent azd** interface is shared by the product's Bicep path and its integrated Terraform path. Both use the compatible components pinned by the platform manifest. For direct shared-module use or portal deployment, follow those implementations' input references.
- An explicitly supplied `AZURE_RESOURCE_GROUP` name is kept.
- `CREATE_RESOURCE_GROUPS` is a strict boolean (`true` or `false`). It does not disable azd's normal creation of the root group.
- The hook saves the defaults in the selected azd environment before provision. They do not change existing environments automatically.
- For long custom root names, generated names include a stable hash and suffix. They stay within Azure's 90-character limit.
- These inputs do not enable services, change network isolation or create a platform hub. Existing VNet, DNS and hub settings still apply.
- Existing network and private endpoint overrides keep their own rules.
- With `true`, existing groups are reused without changing their tags or location. Only missing application and network groups are created.
- azd creates the Foundry root group itself. New application and network groups do not receive the `azd-env-name` tag.
- Each `azd provision` runs the selected provider across all configured destinations. Bicep uses its resource-group-scoped root and scoped modules. Terraform uses its repository-owned configuration.
- Hosted image preparation remains part of application deployment.

</details>

#### Resource group permissions

Use the [Azure permissions checklist](deployment-prerequisites.md#azure-permissions) for existing groups, group creation, role assignments and shared resources.

Keep in mind:

- After a partial failure, fix the cause and retry with the same destinations. Do not delete groups as an automatic rollback.
- For **Bicep**, the `predown` guard blocks `azd down` when groups are split. Arrange an owner-reviewed, separately authorized cleanup.

<details markdown="1"><summary>More about identity lookup and Terraform removal</summary>

- Review every destination and shared dependency before any [environment removal](deploy-full-stack.md#remove-an-environment).
- The deployment reads each Container App's managed identity client ID through Azure Resource Manager, including system-assigned identities. It does not need Microsoft Entra directory read.
- To supply the IDs explicitly, set `AGENTLZ_COMPONENT_IDENTITIES` to a nonsecret JSON map of Container App component names to managed-identity client IDs.
- The workflow records the mapping with the environment and uses the deploying identity's permissions. Preserve that mapping for provisioning, deployment and recovery.
- For **Terraform**, the guard verifies the original common group binding, `terraform-resource-groups.json` and `terraform-backend.json`. It then permits the native state-scoped destroy across the recorded owned and existing groups.
- The Terraform guard rejects missing records or retargeted groups or backend settings. See [Terraform removal](deploy-terraform-infra-only.md#remove-the-foundation).

</details>

### Values set by azd or by you

| Setting | Default | What it does |
| --- | --- | --- |
| `AZURE_ENV_NAME` | Set by `azd init` | Environment name. Used to derive resource names. |
| `AZURE_LOCATION` | None. You set it | Primary Azure region. Set it before provision so the first-run hook can create the additional groups. |
| `AZURE_PRINCIPAL_ID` | Resolved automatically | Object ID of the identity that runs `azd provision`. Used to grant service setup roles. |
| `AZURE_PRINCIPAL_TYPE` | `User` | `User` or `ServicePrincipal`. Explicit service identities use `ServicePrincipal`. |

Keep in mind:

- For certificate, OIDC or custom managed-identity authentication, set `AZURE_PRINCIPAL_ID` and `AZURE_PRINCIPAL_TYPE` explicitly. See [Terraform authentication](deploy-terraform-infra-only.md#step-2-authenticate-and-select-the-target).
- Use the caller's object ID, not its client ID. These inputs are not credentials.

<details markdown="1"><summary>More about these values</summary>

- A **principal** is a user or service identity. Its **object ID** identifies that identity in the Entra directory. It is not an application's client ID.
- `azd init` creates and selects the environment for a new project. `azd env new` creates an additional environment.
- azd resolves `AZURE_PRINCIPAL_ID` for Bicep. Terraform preprovision detects a missing value for ordinary CLI, service-principal and managed-identity authentication.
- Terraform caller detection also infers `AZURE_PRINCIPAL_TYPE`.
- `azd deploy` does not use `AZURE_PRINCIPAL_ID`.

</details>

<span id="inputs-that-use-bicep-defaults"></span>

### Shared template defaults

These mappings have no inline default in `main.parameters.json`. When unset, they use the template defaults below.

| Setting | Default | What it does |
| --- | --- | --- |
| `NETWORK_ISOLATION` | `false` | Set `true` explicitly for private production. See [Network design](network-isolation.md). |
| `AZURE_AI_FOUNDRY_LOCATION` | Empty | Leave empty or set it to the `AZURE_LOCATION` value. A different value fails. |
| `AZURE_COSMOS_LOCATION` | Deployment region | Region for Agent Application Cosmos DB. |
| `USE_UAI` | `false` | Uses user-assigned managed identities instead of system-assigned identities. |
| `ENABLE_AGENTIC_RETRIEVAL` | `false` | Enables the template's agentic retrieval resource configuration. |
| `USE_EXISTING_VNET` | `false` | Deploys into a virtual network you already have when network isolation is enabled. |
| `EXISTING_VNET_RESOURCE_ID` | Empty | Resource ID required when reusing a virtual network. |
| `SIDE_BY_SIDE` | `true` | Places private endpoints and DNS zones side by side, not in the existing VNet's resource group. |

Keep in mind:

- Public endpoints are only for approved evaluations without sensitive data.

<details markdown="1"><summary>More about shared template defaults</summary>

- Jumpbox, Bastion and firewall also depend on their component flags.
- `AZURE_AI_FOUNDRY_LOCATION` is not a separate region. The Microsoft Foundry account uses `AZURE_LOCATION`.
- `ENABLE_AGENTIC_RETRIEVAL` is separate from the Agent Application setting `RETRIEVAL_BACKEND`.

</details>

For `SIDE_BY_SIDE`, see the private endpoint group order in [General](#general).

### General

| Setting | Default | What it does |
| --- | --- | --- |
| `DEPLOYMENT_MODE` | `standalone` | Declares deployment intent for tags and preflight. |
| `POLICY_MANAGED_PRIVATE_DNS` | `false` | Lets Azure Policy manage private DNS zone groups and records. Use it instead of existing private DNS zone IDs. |
| `APP_RUNTIME_CONFIGURATION_MODE` | `appConfig` | Selects runtime delivery, not deployment discovery. See [runtime configuration mode](#runtime-configuration-mode). |
| `DEPLOY_COSMOS_DB` | `false`, selected automatically when required | Adds application Cosmos DB. See [Application Cosmos DB](#application-cosmos-db). |
| `ENABLE_COSMOS_ANALYTICAL_STORAGE` | `false` | Enables the Agent Application Cosmos DB analytical store. |
| `AZURE_SEARCH_LOCATION` | Empty, uses `AZURE_LOCATION` | Region for the Agent Application Search service and the Foundry Agent Service Search service. |
| `AZURE_SPEECH_LOCATION` | Empty, deployment region | Region for Azure AI Speech. |
| `AZURE_PE_LOCATION` | Empty, deployment region | Region for private endpoints. |
| `AZURE_PE_RESOURCE_GROUP_NAME` | Empty | Explicit private endpoint group. See the order below. |
| `EXISTING_APPLICATION_INSIGHTS_CONNECTION_STRING` | None | Sends telemetry to an Application Insights resource you already have. |

Keep in mind:

- `ailz-integrated` does not attach a hub or override component flags. Supply the hub, routing, resource reuse and DNS inputs explicitly.
- A supported `EXISTING_*` resource ID selects reuse. Naming and deployment flags control resource creation. See [Existing resources](#existing-resources) and [Foundry backing resources](#foundry-backing-resources).

<details markdown="1"><summary>More about the private endpoint group and reuse inputs</summary>

- With `POLICY_MANAGED_PRIVATE_DNS`, agree policy coverage, VNet links and readiness with the DNS owner.
The deployment chooses the private endpoint resource group in this order:

1. The explicit `AZURE_PE_RESOURCE_GROUP_NAME` override (native parameter `privateEndpointResourceGroupName`).
2. When it is empty, `USE_EXISTING_VNET=true` with `SIDE_BY_SIDE=false` uses the existing VNet's group.
3. Otherwise, it uses the resolved network group (`AZURE_NETWORK_RESOURCE_GROUP`).

New Foundry-root environments initialize a separate network group. Existing single-group environments keep their mapping.

Generic application Cosmos DB can also be selected explicitly, without MCP or the orchestrator. Foundry backing storage is separate.

Supported `EXISTING_*` inputs select reuse, subject to each resource's conditions. They are listed in [Network and security](#network-and-security). Foundry backing-service reuse uses [native parameters](#foundry-backing-resources).

</details>

#### Runtime configuration mode

`APP_RUNTIME_CONFIGURATION_MODE` selects how runtime settings reach the application. Set it in the selected azd environment.

| Mode | Store selection | Runtime delivery |
| --- | --- | --- |
| `appConfig` | Requires a provisioned, usable store | Existing centralized settings, feature flags and Key Vault references under `agent-lz` |
| `containerEnv` | `deployAppConfig` may be false or true | Curated Container App environment settings and secret references, without store discovery or publication |
| `none` | Independent of store presence | No new runtime configuration injection |

To omit the store, set `parameters.deployAppConfig.value` to the JSON boolean `false` in root `main.parameters.json`. That native parameter has no environment mapping.

Keep in mind:

- A provisioned store does not select `appConfig` mode.
- The bundled Agent Application, Agent App MCP Server and `samples/custom-app/containerapp` require App Configuration.

<details markdown="1"><summary>More about store-free deployments</summary>

- `samples/custom-app/hosted` reads platform-injected `FOUNDRY_PROJECT_ENDPOINT` directly, without `APP_CONFIG_ENDPOINT`.
- This setting does not delete an existing store or migrate an application's runtime mode in place.
- Both providers still run the selected Foundry, Search, governance, Container Apps and panel configuration, using verified metadata.
- Selected features keep their real prerequisites, including Key Vault operations and private connectivity.
- A custom store-free application must own compatible runtime configuration and declare its dependencies.

</details>

#### Application Cosmos DB

The default [application layout](application.md#default-deployment) does not create application Cosmos DB resources or their dedicated identity.
The deployment selects application Cosmos DB automatically when a selected feature requires it.

| Setting | Default | What it does |
| --- | --- | --- |
| `DEPLOY_COSMOS_DB` | `false`, selected automatically when required | `true` adds application Cosmos DB for an additional storage requirement. |
| `COSMOS_VECTOR_SEARCH_ENABLED` | Off | Lets a custom application select generic vector capability without the reference catalog. |

These selections require application Cosmos DB:

- `APPLICATION_MODE` set to `workflow` or `both`, even when `ENABLE_CHAT_HISTORY=false` and `ENABLE_USER_FEEDBACK=false`, their defaults.
- Enabled history, feedback or private attachments.
- The explicitly selected NL2SQL toolset.
- A custom component that declares another application storage requirement.

For an additional application storage requirement, opt in before provisioning:

```bash
azd env set DEPLOY_COSMOS_DB true
```

Keep in mind:

- Do not omit a store that a selected consumer requires. Do not enable ingestion just to supply metadata storage.
- An explicit `DEPLOY_COSMOS_DB=false` that conflicts with a required consumer fails. Unset it for automatic selection, or set it to `true`.

<details markdown="1"><summary>More about application Cosmos DB</summary>

- Enabling Cosmos alone does not deploy MCP or enable vector search.
- For an existing deployment, review the provision preview. Keep the account until its consumers and data-retention requirements are reviewed.
**Execution state.** Foundry backing storage is independent. Native Hosted execution uses Foundry persistence. Durable Container Apps execution uses Durable Task Scheduler (DTS). Neither uses application Cosmos as a duplicate execution checkpoint store.

**UI metadata.** The UI consumes `DATABASE_ACCOUNT_NAME`, `DATABASE_NAME` and `NATIVE_UI_METADATA_CONTAINER`:

- The container defaults to `native-ui-metadata`, with partition key `/principal_id` and owner `tid:oid`.
- Its grant is assigned only to the frontend.
- Existing `COSMOS_DB_ENDPOINT` and `COSMOS_DB_ACCOUNT_RESOURCE_ID` outputs remain conditional. No separate native endpoint key is introduced.
- UI metadata contains descriptors and references, not bytes, transcripts or tokens.
- With conversational mode and every product flag off, bounded volatile UI owner maps are lost on restart.

**NL2SQL.** The NL2SQL toolset uses the same application account for its separate approved-source and vector-metadata containers. Grants go to the MCP identity, not the orchestrator.

**Selection rules.**

- Keep deployment selection consistent with the application definition. Review all consumers before you change it.
- A deliberately set or persisted `false` is not silently overridden.
- Explicit selection also works for generic storage without MCP or the reference orchestrator, including a custom `AGENTLZ_APP_DEFINITION`.
- Custom Cosmos capabilities can declare the dependency directly.

**Vector capability.** Normal application Cosmos is serverless. NL2SQL selects vector capability and its catalog policies. A retained catalog preserves them. Generic Cosmos by itself does not enable vector search.

**Direct template use.** Direct foundation-template deployments also default `deployCosmosDb` to `false`. Set it to `true` when application storage is needed.

</details>

### Optional application PostgreSQL

`DEPLOY_POSTGRESQL` adds an optional application PostgreSQL server in both providers. Choose it before the first provision.

| Setting | Default | What it does |
| --- | --- | --- |
| `DEPLOY_POSTGRESQL` | `false` | Strict boolean that adds the optional PostgreSQL server. |

For enterprise deployments, explicitly select `NETWORK_ISOLATION=true` before
first provision. PostgreSQL uses Private Link/private DNS with public access
disabled, regardless of common allowlists. This recommendation does not change
the shipped `NETWORK_ISOLATION=false` default.

Server defaults: version 16, Burstable `Standard_B1ms`, 32 GiB storage, 7-day backup, HA `Disabled`, geo-backup `false` and auto-grow `false`. These are a development profile, not a production SLA.

Keep in mind:

- Fresh custom ACA deployments supply the administrator object ID, name and type explicitly.
- Adding PostgreSQL to an existing environment, disabling it or replacing its mode is blocked.

<details markdown="1"><summary>More about PostgreSQL inputs</summary>

- Restricted public access through a dedicated ACA NAT remains a [secondary Basic configuration option](postgresql.md#configure-either-provider), only where organizational policy permits it. It is not the recommended enterprise path.
- PostgreSQL does not select MCP or NL2SQL, and it does not replace Cosmos DB.
- Typed operator ranges and existing PostgreSQL DNS zone IDs have no string environment aliases.
- [Optional PostgreSQL](postgresql.md) lists all inputs, validations, flat `agent-lz` keys and manual SQL grants.
- It also covers recovery and removal with the separate `CanNotDelete` protection lock, which is managed outside the provider state.

</details>

### Agent App MCP Server selection

`DEPLOY_AGENT_APP_MCP` adds the optional Agent App MCP Server. Set it before provision. Tools are selected separately with `MCP_TOOLSETS`.

| Setting | Default | What it does |
| --- | --- | --- |
| `DEPLOY_AGENT_APP_MCP` | `false` | Adds server compute and authentication only. Does not select SQL or catalog, model or secret access. |
| `MCP_TOOLSETS` | `[]` | Runtime setting under `agent-lz`. `[]` registers zero tools. The only supported nonempty value is `["nl2sql"]`. |
| `MCP_SQL_SECRET_NAMES` | `[]` | Optional SQL password-secret names for secret-scoped MCP vault grants. Never put passwords here. |

For SQL, set both before provision and deploy:

```bash
azd env set DEPLOY_AGENT_APP_MCP true
azd env set MCP_TOOLSETS '["nl2sql"]'
```

Keep in mind:

- Unknown names, duplicates and invalid values stop the deployment with an error. In the reference application, nonempty toolsets require server compute selection.
- `DEPLOY_AGENT_APP_MCP` is rejected for custom definitions before Azure calls. Custom applications may explicitly supply `MCP_TOOLSETS` as runtime configuration and declare their own compute, dependencies and permissions.
- The deployer needs directory rights for app registration and app-role assignments, separate from ARM permissions.
- An empty server keeps mandatory tenant, audience, app-role and client restrictions but receives no NL2SQL catalog, model or secret grants.

Use the [MCP component guide](agent-app-mcp.md#select-and-deploy) for fresh and existing-installation steps.

<details markdown="1"><summary>More about NL2SQL resources and grants</summary>

- Both settings are independent of `ORCHESTRATION_HOST=hosted|container_apps` and `APPLICATION_MODE=conversational|workflow|both`.
- Tools are selected through `MCP_TOOLSETS`, not new tool-specific Bicep or Terraform parameters. The default `[]` initializes no NL2SQL clients or dependencies.
- Custom-application toolsets add no automatic reference catalog or model resources.
- Only when NL2SQL is selected, Bicep and Terraform create the Cosmos dependency when absent, or reuse the compatible application account that this deployment manages.
- Provision captures and preserves the existing capability set and data. It adds `EnableNoSQLVectorSearch` and provisions `mcp-sources` and `mcp-nl2sql-metadata`, partitioned by `/source_id`.
- The metadata vector policy uses `/embedding`, `float32`, cosine, `quantizedFlat` and the selected model dimensions (default `3072`). Model selection and dimensions must resolve before policies are provisioned.
- In-place changes to an existing catalog's name or dimensions are rejected. Use an explicit migration and reindexing plan instead.
- Incompatible throughput or policies fail explicitly. The deployment does not recreate accounts or containers, convert shared throughput or choose an unrelated external or Foundry backing account.
- The MCP identity receives catalog read, model access and only the required secret grants. The importer has separately authorized catalog write access.
- SQL users and grants remain the SQL owner's responsibility.

</details>

<details markdown="1"><summary>More about authentication and generated settings</summary>

- The deployment helper configures the Entra API registration, service principal and `MCP.Invoke` app role automatically.
- It creates or reuses the registration by the exact application object ID recorded in App Configuration.
- There is no broad ARM-token authentication fallback.
- Do not manually copy generated endpoint or authentication settings. Generated settings are published under `agent-lz`. See the [MCP settings](application-settings.md#agent-app-mcp-contract).
- Selection does not enable `DEPLOY_SEARCH_SERVICE`, create Search indexes or grant Search access. Other retrieval consumers keep their own Search requirements.

</details>

<details markdown="1"><summary>More about changing or removing MCP</summary>

- Toolsets are read only at startup. Changes require a restart or redeployment.
- Setting `MCP_TOOLSETS=[]` stops NL2SQL registration and dependency initialization. It does not automatically revoke old roles.
- Disabling server compute does not delete catalog metadata.
- The retained `COSMOS_VECTOR_SEARCH_ENABLED` marker preserves vector capability.
- The catalog account, container declarations and vector policies are retained for owner-reviewed safe cleanup.

</details>

<span id="ingestion-application-selection"></span>

### Agent App Ingestion selection

`DEPLOY_INGESTION_CONTAINER_APP` adds the optional Agent App Ingestion component.
It is independent of the native host, application mode and product metadata.

| Setting | Default | What it does |
| --- | --- | --- |
| `DEPLOY_INGESTION_CONTAINER_APP` | `false` for new environments | `true` selects the component and its infrastructure requirements. `false` omits it from later deployments. |

Keep in mind:

- `false` does not delete existing resources and grants.
- `true` does not grant users upload permission.

<details markdown="1"><summary>More about ingestion selection</summary>

- Existing environments keep their selection. They do not adopt the new-environment default.
- Your source and index arrangement must support omission. See [Ingestion](ingestion.md) for supported source combinations and the native private-input boundary.
- Pre-provision persists the boolean and publishes it under label `agent-lz`.
- Custom definitions keep only their declared components and resource requirements. This reference setting does not add ingestion to them.

</details>

### Model deployments and external AI Gateway

Set `DEPLOY_MODEL_DEPLOYMENTS=false` (`deployModelDeployments = false`) when all model inference goes through an external AI Gateway, with zero local Foundry model deployments.

| Setting | Default | What it does |
| --- | --- | --- |
| `DEPLOY_MODEL_DEPLOYMENTS` | `true` | Maps to `deployModelDeployments` in Bicep and Terraform. `false` skips local chat and embedding deployments. |

Keep in mind:

- With `false`, an empty native `modelDeploymentList = []` does not fall back to default deployments.
- Regional model quota preflight checks are skipped.

<details markdown="1"><summary>More about responsible AI settings</summary>

- Features that need a local Foundry planning or embedding deployment keep their validation guards. Examples are Foundry IQ MCP planning models, or NL2SQL vector embeddings unless externally satisfied.
- With `DEPLOY_MODEL_DEPLOYMENTS=false`, `config.aifoundry.setup` still configures the account-level Responsible AI (RAI) policy and [custom blocklist](#custom-rai-blocklist), but skips association with a local model.

</details>

### Native Azure AI Gateway

Set `AI_GATEWAY_ENABLED=true` to route Orchestrator model calls and MCP NL2SQL model calls through a native Azure AI Gateway (`Microsoft.ApiManagement/aigateways`). It is off by default; without it, model calls go directly to Foundry. Azure API Management is not a mode here: APIM-based gateways belong to the [AI Gateway Landing Zone](../ai-gateway-landing-zone/index.md). `AI_GATEWAY_TYPE` is no longer accepted.

| Setting | Default | What it does |
| --- | --- | --- |
| `AI_GATEWAY_ENABLED` | `false` | Turns on Gateway routing. Requires `APP_RUNTIME_CONFIGURATION_MODE=appConfig` and the bundled Orchestrator, on Hosted or Container Apps. MCP is optional. A Hosted Orchestrator needs a public Gateway. |
| `AI_GATEWAY_MODE` | `new` | `new` creates a workload-owned Gateway. `existing` uses an administrator-owned Gateway without changing it. |
| `AI_GATEWAY_NAME` | Empty | Name of the new Gateway, 3 to 24 lowercase characters. Required in `new` mode. |
| `AI_GATEWAY_RESOURCE_ID`, `AI_GATEWAY_ENDPOINT` | Empty | Resource ID and HTTPS hostname URL of the existing Gateway. Required in `existing` mode. |
| `AI_GATEWAY_BACKEND_SUBNET_ID` | Empty | Optional existing subnet for private Gateway-to-Foundry traffic, dedicated and delegated only to `Microsoft.App/environments` in the Gateway region. When set, Agent LZ uses it instead of creating `ai-gateway-subnet`. Checked, never created or changed. `new` mode only. |
| `AI_GATEWAY_REQUEST_LIMIT_COUNT`, `AI_GATEWAY_REQUEST_LIMIT_PERIOD` | `0`, `minute` | Optional request limit per caller identity on the workload model aliases. Period is `minute`, `hour` or `day`. `new` mode only. |
| `AI_GATEWAY_TOKEN_LIMIT_COUNT`, `AI_GATEWAY_TOKEN_LIMIT_PERIOD` | `0`, `minute` | Optional token limit per caller identity, with the same periods. `new` mode only. |
| `AI_GATEWAY_TELEMETRY_ENABLED` | `true` | Exports Gateway metrics, logs and traces to the workload Log Analytics workspace when one is deployed. `false` turns it off. `new` mode only. |
| `EXISTING_PRIVATE_DNS_ZONE_AI_GATEWAY_RESOURCE_ID` | Empty | Existing hub `privatelink.<cluster>.ai.gateway.azure.com` zone for the Gateway private endpoint. `new` mode with `NETWORK_ISOLATION=true` only. |
| `AI_GATEWAY_DIRECT_ROUTE_CONFIRMED` | Empty | Set to `true` only on a retry of a turn-off Agent LZ already recorded, after you checked that every earlier caller calls Foundry directly. A Hosted turn-off needs it. A `true` already set when the turn-off starts is never reused. Set `false`, retry, then confirm in a new retry. Remove it when the turn-off finishes. |

Keep in mind:

- Every Gateway setting is an azd environment value (`azd env set`). Both Bicep and Terraform deployments read them.
- `modelDeploymentList` must declare exactly one chat and one embedding deployment, even with `DEPLOY_MODEL_DEPLOYMENTS=false`. Their names are the model aliases the applications call.
- Foundry IQ Search-to-model calls and MCP tool and Toolbox calls do not go through the Gateway. There is no silent fallback to direct calls.
- With `NETWORK_ISOLATION=true`, the Gateway uses a private endpoint in `pe-subnet` and leaves through `ai-gateway-subnet`, which Agent LZ creates on first use, or through the subnet you supply.
- Each Hosted publication is a caller. In `new` mode Agent LZ grants each one the role, and `APPLICATION_MODE=both` has two. Hosted cannot use a private Gateway yet.

See [Native AI Gateway](native-ai-gateway.md) for the network layout, roles, procedure and rollback.

### Search region and quota

`AZURE_SEARCH_LOCATION` sets the region for both newly created Search services. Change it when Search must run outside the primary region.

| Setting | Default | What it does |
| --- | --- | --- |
| `AZURE_SEARCH_LOCATION` | Empty, uses `AZURE_LOCATION` | Region for new Search services and for their availability and quota checks. |
| `DEPLOY_SEARCH_SERVICE` | `true` | Deploys the Agent Application Search service. |

Keep in mind:

- Search quota must cover every enabled service. That is the application Search service, plus a separate Foundry backing Search service when needed.
- Bypassing preflight does not resolve region mismatches or insufficient quota. See [Search preflight region and quota](troubleshooting.md#search-preflight-region-and-quota).

<details markdown="1"><summary>More about Search region resolution</summary>

- The Foundry backing service is needed when the selected component requires Foundry Agent Service and you supply no existing backing Search resource. With both paths enabled, you need quota for two services.
- `AZURE_SEARCH_LOCATION` resolves the Bicep `searchServiceLocation`. An unset or empty value falls back to `AZURE_LOCATION`.
- Provider availability and Search quota checks use the Search region, not the primary region, when you set an override.
- Reusing a Foundry Search resource does not request a new service for that path.
- Host-specific provider flags are derived. They are not additional public native settings.

</details>

### Retrieval

These inputs select and name the knowledge objects configured during provisioning.
[Foundry IQ](foundry-iq.md) explains sources, retrieval and user authorization.

| Setting | Default | What it does |
| --- | --- | --- |
| `RETRIEVAL_BACKEND` | `foundry_iq` | Selects the retrieval arrangement for service configuration. |
| `FOUNDRY_IQ_PATTERN` | `azureBlob` | Native Blob source processing and knowledge-base setup. |
| `FOUNDRY_IQ_KNOWLEDGE_SOURCE_KIND` | `azureBlob` | Blob connector for the knowledge source. |
| `FOUNDRY_IQ_API_VERSION` | `2026-05-01-preview` | Azure AI Search API version used for Foundry IQ objects. |
| `FOUNDRY_IQ_IS_ADLS_GEN2` | `false` | `true` when the source account is Azure Data Lake Storage (ADLS) Gen2. |

Keep in mind:

- Creating an object does not populate an existing index or grant document access.
- Do not disable permission checks to force an index update.

<details markdown="1"><summary>Knowledge object names</summary>

| Setting | Default | What it does |
| --- | --- | --- |
| `KNOWLEDGE_BASE_NAME` | `knowledge-base` | Knowledge base name. |
| `KNOWLEDGE_BASE_CONNECTION_NAME` | `knowledge-base-connection` | Foundry project connection to the knowledge base. |
| `FOUNDRY_IQ_KNOWLEDGE_SOURCE_NAME` | `knowledge-base-blob-ks` | Knowledge source name. |
| `FOUNDRY_IQ_SEARCH_INDEX_NAME` | `agent-lz-index` | Search index name. |

</details>

<details markdown="1"><summary>More about retrieval defaults</summary>

- The runtime default of a standalone component can differ from `RETRIEVAL_BACKEND`.
- ADLS Gen2 is Blob storage with a hierarchical directory namespace.
- Other provisioned defaults are billing plan `free`, semantic configuration `default`, storage container `documents` and content extraction mode `standard`.
- The legacy security-field default is `metadata_security_id`, with its add-on disabled.
- Native permission filtering instead uses `userIds`, `groupIds` and `rbacScope` annotations.
- Provisioning preserves documents and custom schema on compatible indexes. It rejects incompatible annotations.

</details>

### Additional native source identities

These optional identity inputs are nonsecret UUIDs for extra native sources.

| Setting | Default | What it does |
| --- | --- | --- |
| `WORK_IQ_APPLICATION_ID` | None | Work IQ app's application (client) ID. |
| `WORK_IQ_FEDERATED_CREDENTIAL_ID` | None | Object ID of the credential that trusts the Search principal, not the principal ID. |
| `WORK_IQ_TENANT_ID` | None | App tenant ID for cross-tenant Work IQ configuration. |
| `SHAREPOINT_INDEXED_APPLICATION_ID` | None | SharePoint ingestion app's application (client) ID. |
| `SHAREPOINT_INDEXED_FEDERATED_CREDENTIAL_APPLICATION_ID` | None | Application (client) ID of the federated Search managed identity, not a credential object ID. |

Keep in mind:

- These settings do not register Entra apps, grant tenant consent or remove source licensing and billing requirements. See [Work IQ](work-iq.md) and [SharePoint](sharepoint.md) for administrator setup.

<details markdown="1"><summary>More about source identity inputs</summary>

- Enable each source with its compatible API version, name and bindings. Incomplete enabled sources fail before resource changes.
- An incomplete enabled source fails instead of disappearing from a mixed knowledge base.
- The functional source guides own the compatibility requirements.
- Explicit deployment environment values are published under `agent-lz`.
- Omission invents no identity. An explicit empty value clears that setting.

</details>

### Explicit shared-source permission options

| Setting | Default | What it does |
| --- | --- | --- |
| `FOUNDRY_IQ_INGESTION_PERMISSION_OPTIONS` | `["rbacScope"]` when omitted or null | Permission metadata options for native ingestion. |

Keep in mind:

- An explicit JSON `[]` has a different meaning. It can opt a supported active non-ADLS native Blob source into shared-source metadata.
- Invalid input and unsupported active combinations stop the deployment with an error.

<details markdown="1"><summary>More about shared-source permission options</summary>

- This is not a permission grant or a repair for authentication or private-link failures.

</details>

Follow the [shared-source permission metadata guide](foundry-iq.md#shared-source-permission-metadata) for source constraints, audience review, allow and deny acceptance, and recovery.

### Protected download configuration

Downloads reuse the provisioned storage and Search bindings. There is no separate permission-bypass input.
Use [protected citation downloads](application-auth.md#protected-citation-downloads) for runtime settings, consent and source-access requirements.

## Network and security

These settings apply mainly when `NETWORK_ISOLATION=true`.
[Network design](network-isolation.md) explains connectivity and DNS requirements.

| Setting | Default | What it does |
| --- | --- | --- |
| `DEPLOY_AZURE_FIREWALL` | `true` | Deploys Azure Firewall for egress control. |
| `AZURE_FIREWALL_SKU` | `Basic` | Selects the matching firewall and policy SKU. See [Firewall SKU](#firewall-sku-and-management-networking). |
| `ENABLE_FIREWALL_DNS_PROXY` | `false` | Turns on DNS proxy on a local `Standard` firewall. See [DNS proxy](#opt-in-firewall-dns-proxy). |
| `DEPLOY_ACR_TASK_AGENT_POOL` | `true` | Deploys a VNet Container Registry agent pool to build images without a local Docker host. Created only when `NETWORK_ISOLATION=true`. |
| `DEPLOY_JUMPBOX` | Same as `NETWORK_ISOLATION` | Deploys a Windows jumpbox virtual machine. |
| `DEPLOY_BASTION` | On with isolation and jumpbox | Deploys Azure Bastion unless an existing Bastion is selected. |
| `BASTION_SKU_NAME` | `Standard` | Bastion SKU. Tunneling is disabled by default. |
| `DEPLOY_NAT_GATEWAY` | On with isolation and jumpbox | Deploys a NAT gateway unless an existing gateway is selected. |
| `ENABLE_ACS_MEDIA_EGRESS` | `false` | Opens firewall egress for Azure Communication Services media. |
| `DEPLOY_GROUNDING_WITH_BING` | `false` | Deploys Grounding with Bing Search. |
| `DEPLOY_KEY_VAULT` | `true` | Deploys the Agent Application Key Vault. |
| `DEPLOY_VM_KEY_VAULT` | `false` | Deploys a separate Key Vault for the jumpbox. |
| `DEPLOY_LOG_ANALYTICS` | `true` | Deploys a Log Analytics workspace unless an existing workspace is selected. |
| `ENABLE_PRIVATE_LOG_ANALYTICS` | `true` | Configures Azure Monitor Private Link with isolation, unless a central workspace is reused. |
| `ALLOW_MIXED_OBSERVABILITY_WORKSPACES` | `false` | Allows Application Insights and Log Analytics from different sources. |
| `DEPLOY_SEARCH_SERVICE` | `true` | Deploys the Agent Application Search service. |
| `DEPLOY_SPEECH_SERVICE` | `false` | Deploys Azure AI Speech (SKU `S0`). |
| `DEPLOY_STORAGE_ACCOUNT` | `true` | Deploys the document storage account. |

Keep in mind:

- Declare additional runtime destinations in the application's [`components[].egress`](build-your-own-app.md#runtime-egress-declarations). Do not use a blanket network exception or an App Configuration key.
- [Review the component plan](deploy-infra-only.md#review-component-egress) before provisioning. External firewall policies are report-only.

### Firewall SKU and management networking

New isolated standalone deployments use `AZURE_FIREWALL_SKU=Basic`.
Select `Standard` explicitly when you need DNS proxy, network-rule FQDN filtering or greater capacity.

<details markdown="1"><summary>Subnets and IPs by firewall topology</summary>

| Topology | Local firewall data subnet and IP | Local management subnet and IP | GatewaySubnet |
| --- | --- | --- | --- |
| Standalone Basic | Required | Required | Explicit reservation only |
| Standalone Standard | Required | None | Explicit reservation only |
| External hub, with or without gateway | No IP. Data subnet only if explicitly reserved | None | Explicit local reservation only |
| Public, not isolated | None | None | None |

</details>

Keep in mind:

- Basic supports application HTTP(S) FQDN rules and IP or service-tag network rules. Check its approximately 250 Mbps capacity class against build, image-download and ingestion peaks.
- Basic also needs a subnet named exactly `AzureFirewallManagementSubnet`, a /26 or larger range, and a separate Standard static public IP and management NIC configuration.
- For external hub egress, explicitly disable local firewall deployment. Configure the approved external next hop or route table.

<details markdown="1"><summary>More about firewall networking</summary>

- A deployment-mode label alone does not configure egress or change hub resources.
- Basic is supported for isolated standalone deployments. External hub firewalls keep their own SKU and ownership.
- Both local SKUs use `AzureFirewallSubnet`.
- Keep management networking free of generic NSGs, workload default routes, NAT, delegations and service endpoints.
- Validate externally managed subnet routing with the network owner.
- Workload routes use the data-plane private IP.

</details>

### Opt-in firewall DNS proxy

Turn on the DNS proxy only for a topology that deliberately uses the firewall as its DNS forwarding path.

| Setting | Default | What it does |
| --- | --- | --- |
| `ENABLE_FIREWALL_DNS_PROXY` | `false` | Maps to the Bicep boolean `enableFirewallDnsProxy` (default `false`). Sets `dnsSettings.enableProxy` on a `Standard` firewall. |

Keep in mind:

- The proxy requires an isolated local `Standard` firewall. If you enable it with Basic, the deployment stops with an error, because a Basic firewall policy has no DNS settings.
- Enabling the proxy does **not** redirect VNet or VPN clients to the firewall or rewrite their DNS configuration.

<details markdown="1"><summary>More about the DNS proxy</summary>

- It applies only when the `deployAzureFirewall` and `networkIsolation` gates enable firewall deployment.
- Before you disable it, confirm that the deployed DNS path does not depend on it. Then reprovision.
- The matching deployment guide applies the selection through normal provisioning.
- The proxy is independent of the build-feed egress allowlist.
- Client DNS routing and private-zone resolution remain separate requirements.
- A proxy cannot repair missing zone links, VPN routes or application authentication.

</details>

### Subnet creation and addressing

Choose [subnet ownership](network-isolation.md#allocate-subnets-and-agree-ownership) first. These switches control which subnets the deployment creates and manages.

| Setting | Default | What it does |
| --- | --- | --- |
| `DEPLOY_SUBNETS` | `true` | Global creation switch for new and existing VNets (`deploySubnets`). |
| `DEPLOY_AZURE_FIREWALL_SUBNET` | `null` (auto) | Follows the local isolated firewall requirement. |
| `DEPLOY_AZURE_FIREWALL_MANAGEMENT_SUBNET` | `null` (auto) | Used only by a standalone Basic firewall. |
| `DEPLOY_GATEWAY_SUBNET` | `false` | Reserves a subnet for a separately configured local gateway. |
| `DEPLOY_AI_GATEWAY_SUBNET` | `true` | Allows Agent LZ to create `ai-gateway-subnet` when a private `new` AI Gateway is first turned on. It does not create the subnet by itself. |
| Other `DEPLOY_*_SUBNET` switches | `true` | Create the matching subnet. |

Keep in mind:

- Creation also requires network isolation and the global switch. The management subnet also requires an active standalone Basic firewall, even when its switch is explicitly `true`.
- A `false` switch means "do not create or manage this subnet". It does **not** disable its consumer. Each enabled consumer needs an existing, valid subnet in the selected VNet, or must be disabled explicitly.

<details markdown="1"><summary>All subnet creation switches</summary>

- For a fresh deployment without Power Platform integration, omit that reservation with `azd env set DEPLOY_POWER_PLATFORM_SUBNET false`.
- Disabling application PE subnet creation still requires an existing [application PE subnet](#application-private-endpoint-subnet) when application private endpoints are enabled.
- Managed subnet writes in an existing VNet require `deployNsgs=true`.
| Native root parameter | Environment input | Subnet purpose |
| --- | --- | --- |
| `deploySubnets` | `DEPLOY_SUBNETS` | Global creation switch for new and existing VNets |
| `deployAgentSubnet` | `DEPLOY_AGENT_SUBNET` | Foundry Agent Service |
| `deployAcaEnvironmentSubnet` | `DEPLOY_ACA_ENVIRONMENT_SUBNET` | Container Apps environment |
| `deployPeSubnet` | `DEPLOY_PE_SUBNET` | Foundry and grounding private endpoints |
| `deployAzureBastionSubnet` | `DEPLOY_AZURE_BASTION_SUBNET` | Bastion |
| `deployAzureFirewallSubnet` | `DEPLOY_AZURE_FIREWALL_SUBNET` | Firewall |
| `deployAzureFirewallManagementSubnet` | `DEPLOY_AZURE_FIREWALL_MANAGEMENT_SUBNET` | Basic firewall management |
| `deployGatewaySubnet` | `DEPLOY_GATEWAY_SUBNET` | VPN and ExpressRoute reservation |
| `deployAppGatewaySubnet` | `DEPLOY_APP_GATEWAY_SUBNET` | Application Gateway |
| `deployJumpboxSubnet` | `DEPLOY_JUMPBOX_SUBNET` | Jumpbox |
| `deployDevopsBuildAgentsSubnet` | `DEPLOY_DEVOPS_BUILD_AGENTS_SUBNET` | Build agents |
| `deployApplicationPeSubnet` | `DEPLOY_APPLICATION_PE_SUBNET` | Application private endpoints |
| `deployPowerPlatformSubnet` | `DEPLOY_POWER_PLATFORM_SUBNET` | Power Platform |
| `deployAiGatewaySubnet` | `DEPLOY_AI_GATEWAY_SUBNET` | Native AI Gateway outbound, created on first private use |

</details>

<details markdown="1"><summary>More about subnet creation</summary>

- No consumer is silently disabled or redirected to another subnet.
- An isolated new VNet is still created when subnet creation is disabled. Configuration fails if an enabled workload requires a subnet that is absent.
- For an existing VNet, only selected subnets are created or updated, through serialized child deployments. Its entire subnet collection is not replaced.
- Opting out of a subnet's creation does not remove its existing NSG association.
- Creation switches are not deletion commands. They also do not guarantee that every previously submitted subnet in a deployment-owned VNet is preserved. Azure can reject removal of occupied subnets.
- `deployAiFoundrySubnet` controls the Foundry Agent Service subnet association, not subnet creation. Use `deployAgentSubnet` for creation ownership.

</details>

#### Network selection examples

For a new isolated environment, set `azd env set NETWORK_ISOLATION true`, then apply the matching selection.

For a **new VNet**, keep the default names and address plan unless your network owner requires different ranges:

```bash
azd env set USE_EXISTING_VNET false
azd env set DEPLOY_SUBNETS true
```

For an **existing VNet with template-managed subnets**, replace the placeholder with its full ARM resource ID and match the subnet inputs to the approved plan:

```bash
azd env set USE_EXISTING_VNET true
azd env set EXISTING_VNET_RESOURCE_ID <existing-vnet-resource-id>
azd env set DEPLOY_SUBNETS true
```

For **externally managed subnets**, use the same existing-VNet inputs but set `azd env set DEPLOY_SUBNETS false`.
Confirm that all required subnets already exist with the configured names, prefixes, delegations and NSG requirements.
Then continue with the selected deployment guide. These inputs do not configure peering, DNS forwarding or runner connectivity.

#### Default subnets

The new VNet's default address space is `192.168.0.0/21`. You can override names and ranges with the [subnet inputs](configuration.md#subnet-creation-and-addressing).

<div class="subnet-address-plan responsive-reference">
<table role="table">
<thead role="rowgroup">
<tr role="row">
<th scope="col" role="columnheader">Purpose</th>
<th scope="col" role="columnheader">Default name</th>
<th scope="col" role="columnheader">Default CIDR</th>
</tr>
</thead>
<tbody role="rowgroup">
<tr role="row">
<th scope="row" role="rowheader">Foundry Agent Service</th>
<td role="cell" data-label="Default name"><code>agent-subnet</code></td>
<td role="cell" data-label="Default CIDR"><code>192.168.0.0/24</code></td>
</tr>
<tr role="row">
<th scope="row" role="rowheader">Container Apps environment</th>
<td role="cell" data-label="Default name"><code>aca-environment-subnet</code></td>
<td role="cell" data-label="Default CIDR"><code>192.168.1.0/24</code></td>
</tr>
<tr role="row">
<th scope="row" role="rowheader">Foundry/grounding private endpoints</th>
<td role="cell" data-label="Default name"><code>pe-subnet</code></td>
<td role="cell" data-label="Default CIDR"><code>192.168.2.0/26</code></td>
</tr>
<tr role="row">
<th scope="row" role="rowheader">Bastion</th>
<td role="cell" data-label="Default name"><code>AzureBastionSubnet</code></td>
<td role="cell" data-label="Default CIDR"><code>192.168.2.64/26</code></td>
</tr>
<tr role="row">
<th scope="row" role="rowheader">Firewall</th>
<td role="cell" data-label="Default name"><code>AzureFirewallSubnet</code></td>
<td role="cell" data-label="Default CIDR"><code>192.168.2.128/26</code></td>
</tr>
<tr role="row">
<th scope="row" role="rowheader">VPN/ExpressRoute reservation</th>
<td role="cell" data-label="Default name"><code>GatewaySubnet</code></td>
<td role="cell" data-label="Default CIDR"><code>192.168.2.192/26</code></td>
</tr>
<tr role="row">
<th scope="row" role="rowheader">Application Gateway</th>
<td role="cell" data-label="Default name"><code>AppGatewaySubnet</code></td>
<td role="cell" data-label="Default CIDR"><code>192.168.3.0/27</code></td>
</tr>
<tr role="row">
<th scope="row" role="rowheader">Jumpbox</th>
<td role="cell" data-label="Default name"><code>jumpbox-subnet</code></td>
<td role="cell" data-label="Default CIDR"><code>192.168.3.64/27</code></td>
</tr>
<tr role="row">
<th scope="row" role="rowheader">Build agents</th>
<td role="cell" data-label="Default name"><code>devops-build-agents-subnet</code></td>
<td role="cell" data-label="Default CIDR"><code>192.168.3.96/27</code></td>
</tr>
<tr role="row">
<th scope="row" role="rowheader">Application private endpoints</th>
<td role="cell" data-label="Default name"><code>application-pe-subnet</code></td>
<td role="cell" data-label="Default CIDR"><code>192.168.3.128/26</code></td>
</tr>
<tr role="row">
<th scope="row" role="rowheader">Basic firewall management</th>
<td role="cell" data-label="Default name"><code>AzureFirewallManagementSubnet</code></td>
<td role="cell" data-label="Default CIDR"><code>192.168.3.192/26</code></td>
</tr>
<tr role="row">
<th scope="row" role="rowheader">Power Platform</th>
<td role="cell" data-label="Default name"><code>powerplatform-subnet</code></td>
<td role="cell" data-label="Default CIDR"><code>192.168.4.0/24</code></td>
</tr>
<tr role="row">
<th scope="row" role="rowheader">Native AI Gateway outbound (on first use)</th>
<td role="cell" data-label="Default name"><code>ai-gateway-subnet</code></td>
<td role="cell" data-label="Default CIDR"><code>192.168.5.0/24</code></td>
</tr>
</tbody>
</table>
</div>

Subnet delegations:

- **Foundry Agent Service, Container Apps environment and native AI Gateway outbound:** `Microsoft.App/environments`.
- **Power Platform:** `Microsoft.PowerPlatform/enterprisePolicies`.
- **All other subnets in this plan:** no delegation.

Keep in mind:

- **Prepared subnets are not deployed services.** They do not deploy VPN and ExpressRoute gateways, create a Power Platform enterprise policy or associate a Power Platform environment. Those integrations need separate setup.
- Keep the reserved name `GatewaySubnet`. Do not attach an NSG, default-route UDR or delegation to it.

<details markdown="1"><summary>More about specific subnets</summary>

- The table is an address plan, not an unconditional resource inventory. With isolation off, no VNet or subnets are provisioned. `ai-gateway-subnet` is created only when a private `new` AI Gateway is first turned on, and kept afterwards.
- Firewall data subnet creation defaults to the local firewall requirement. The management subnet is used only by a standalone Basic firewall.
- GatewaySubnet is opt-in. Shared-hub services do not require these reservations in the spoke.
- See the [application private endpoint subnet](#application-private-endpoint-subnet) for its consumers and required separation from Foundry and grounding endpoints.
- **Native AI Gateway outbound** is the Gateway's path to the private Foundry account. It is dedicated, has an NSG and holds no private endpoints. The Gateway private endpoint goes in `pe-subnet`. The `/24` default leaves room to grow. See [Native AI Gateway](native-ai-gateway.md#network-layout).
- Deployments from v7.7.0 or earlier can have `ai-gateway-subnet` delegated to `Microsoft.Web/serverFarms`, the earlier API Management reservation. Agent LZ keeps it unchanged. See [upgrading an earlier deployment](native-ai-gateway.md#upgrade-an-earlier-deployment).
- **Power Platform:** the `/24` is a capacity default, not a platform minimum. Size it for environment demand: about 25–30 IPs per production environment or 6–10 per nonproduction environment, plus five subnet-reserved IPs. See [Power Platform subnet sizing](https://learn.microsoft.com/power-platform/admin/vnet-support-overview#estimating-subnet-size-for-power-platform-environments).

</details>

#### Names and address ranges

You can override subnet names and prefixes in root `main.parameters.json` or through environment inputs. The deployment keeps your explicit values.

Set `vnetAddressPrefixes.value` as an explicit array in root `main.parameters.json` (default `["192.168.0.0/21"]`). There is no `VNET_ADDRESS_PREFIXES` environment mapping.
For example, merge this complete address plan into the root file's `parameters` object before first provision, if `10.20.0.0/21` is approved and does not overlap connected networks:

```json
{
  "vnetAddressPrefixes": {"value": ["10.20.0.0/21"]},
  "agentSubnetPrefix": {"value": "10.20.0.0/24"},
  "acaEnvironmentSubnetPrefix": {"value": "10.20.1.0/24"},
  "peSubnetPrefix": {"value": "10.20.2.0/26"},
  "azureBastionSubnetPrefix": {"value": "10.20.2.64/26"},
  "azureFirewallSubnetPrefix": {"value": "10.20.2.128/26"},
  "azureFirewallManagementSubnetPrefix": {"value": "10.20.3.192/26"},
  "gatewaySubnetPrefix": {"value": "10.20.2.192/26"},
  "azureAppGatewaySubnetPrefix": {"value": "10.20.3.0/27"},
  "jumpboxSubnetPrefix": {"value": "10.20.3.64/27"},
  "devopsBuildAgentsSubnetPrefix": {"value": "10.20.3.96/27"},
  "applicationPeSubnetPrefix": {"value": "10.20.3.128/26"},
  "powerPlatformSubnetPrefix": {"value": "10.20.4.0/24"},
  "aiGatewaySubnetPrefix": {"value": "10.20.5.0/24"}
}
```

Keep in mind:

- A subnet override does not resize the VNet. For a reused VNet, its existing address space applies.
- CIDRs must be aligned IPv4 ranges, inside the VNet and not overlapping other requested or existing subnets.

<details markdown="1"><summary>Subnet name and prefix inputs</summary>

- Names must be unique. Required names and prefixes cannot be empty. Reserved service names keep their required spellings.
- Invalid ranges fail. They are not replaced with defaults.
**Subnet names**

| Native name parameter | Name environment input |
| --- | --- |
| `agentSubnetName` | `AZURE_AGENT_SUBNET_NAME` |
| `acaEnvironmentSubnetName` | `AZURE_ACA_ENVIRONMENT_SUBNET_NAME` |
| `peSubnetName` | `AZURE_PE_SUBNET_NAME` |
| `azureBastionSubnetName` | `AZURE_BASTION_SUBNET_NAME` |
| `azureFirewallSubnetName` | `AZURE_FIREWALL_SUBNET_NAME` |
| `azureFirewallManagementSubnetName` | `AZURE_FIREWALL_MANAGEMENT_SUBNET_NAME` |
| `gatewaySubnetName` | `AZURE_GATEWAY_SUBNET_NAME` |
| `azureAppGatewaySubnetName` | `AZURE_APP_GATEWAY_SUBNET_NAME` |
| `jumpboxSubnetName` | `AZURE_JUMPBOX_SUBNET_NAME` |
| `devopsBuildAgentsSubnetName` | `AZURE_DEVOPS_BUILD_AGENTS_SUBNET_NAME` |
| `applicationPeSubnetName` | `AZURE_APPLICATION_PE_SUBNET_NAME` |
| `powerPlatformSubnetName` | `AZURE_POWER_PLATFORM_SUBNET_NAME` |
| `aiGatewaySubnetName` | `AZURE_AI_GATEWAY_SUBNET_NAME` |

**Subnet address prefixes**

| Native prefix parameter | Prefix environment input |
| --- | --- |
| `agentSubnetPrefix` | `AZURE_AGENT_SUBNET_PREFIX` |
| `acaEnvironmentSubnetPrefix` | `AZURE_ACA_ENVIRONMENT_SUBNET_PREFIX` |
| `peSubnetPrefix` | `AZURE_PE_SUBNET_PREFIX` |
| `azureBastionSubnetPrefix` | `AZURE_BASTION_SUBNET_PREFIX` |
| `azureFirewallSubnetPrefix` | `AZURE_FIREWALL_SUBNET_PREFIX` |
| `azureFirewallManagementSubnetPrefix` | `AZURE_FIREWALL_MANAGEMENT_SUBNET_PREFIX` |
| `gatewaySubnetPrefix` | `AZURE_GATEWAY_SUBNET_PREFIX` |
| `azureAppGatewaySubnetPrefix` | `AZURE_APP_GATEWAY_SUBNET_PREFIX` |
| `jumpboxSubnetPrefix` | `AZURE_JUMPBOX_SUBNET_PREFIX` |
| `devopsBuildAgentsSubnetPrefix` | `AZURE_DEVOPS_BUILD_AGENTS_SUBNET_PREFIX` |
| `applicationPeSubnetPrefix` | `AZURE_APPLICATION_PE_SUBNET_PREFIX` |
| `powerPlatformSubnetPrefix` | `AZURE_POWER_PLATFORM_SUBNET_PREFIX` |
| `aiGatewaySubnetPrefix` | `AZURE_AI_GATEWAY_SUBNET_PREFIX` |

The allocation table lists defaults, not mandatory ranges. The same managed subnet's current range is not counted twice in the overlap check. Reserved names and service-specific size, delegation and NSG requirements still apply.

</details>

<span id="optional-application-private-endpoint-subnet"></span>

### Application private endpoint subnet

Application private endpoints use their own configured subnet, regardless of how many resource groups you use.

| Setting | Default | What it does |
| --- | --- | --- |
| `AZURE_APPLICATION_PE_SUBNET_NAME` | `application-pe-subnet` | Dedicated application private endpoint subnet name. |
| `AZURE_APPLICATION_PE_SUBNET_PREFIX` | `192.168.3.128/26` | Aligned IPv4 CIDR for the subnet. |

The native parameters are `applicationPeSubnetName` and `applicationPeSubnetPrefix`.
Enabled application Cosmos DB, Key Vault, App Configuration, Container Apps, ACR and Azure Monitor Private Link Scope private endpoints use this subnet.
Foundry and grounding private endpoints use `peSubnetName` and `peSubnetPrefix`, which default to `pe-subnet` at `192.168.2.0/26`.

Customize the name and prefix before first provision, using your approved address plan:

```bash
azd env set AZURE_APPLICATION_PE_SUBNET_NAME snet-app-pe
azd env set AZURE_APPLICATION_PE_SUBNET_PREFIX <approved-ipv4-subnet-cidr>
```

Keep in mind:

- The subnet needs a distinct name and an aligned IPv4 CIDR of `/29` or shorter. Empty required names and prefixes fail explicitly.
- With `DEPLOY_APPLICATION_PE_SUBNET=false` or `DEPLOY_SUBNETS=false`, application endpoints still use this configured subnet. It must already exist and meet the enabled consumers' requirements.

<details markdown="1"><summary>More about the application private endpoint subnet</summary>

- There is no fallback to the Foundry PE subnet.

</details>

### Hub integration

These settings connect the spoke to an existing hub. [Hub integration](network-isolation.md#plan-dns-and-routing-together) explains the network design.

| Setting | Default | What it does |
| --- | --- | --- |
| `HUB_INTEGRATION_HUB_VNET_RESOURCE_ID` | None | Resource ID of the hub virtual network. |
| `HUB_INTEGRATION_CREATE_HUB_PEERING` | `true` | Creates spoke-to-hub peering for a newly created spoke VNet. |
| `HUB_INTEGRATION_PEERING_ALLOW_GATEWAY_TRANSIT` | `false` | Allows gateway transit on the peering. |
| `HUB_INTEGRATION_PEERING_USE_REMOTE_GATEWAYS` | `false` | Uses the hub gateways from the spoke. |
| `HUB_INTEGRATION_EGRESS_NEXT_HOP_IP` | None | Private IP of the hub firewall, used as the default route. |
| `HUB_INTEGRATION_EXISTING_ROUTE_TABLE_RESOURCE_ID` | None | Route table to attach instead of creating one. |

Keep in mind:

- The hub owner supplies reverse peering. With an existing VNet, both peering directions are managed externally.
- The external next hop and the existing route table are mutually exclusive.

<details markdown="1"><summary>More about hub integration</summary>

- Agree return routes and gateway-transit settings with the hub owner.
- Disable local firewall, Bastion or NAT creation explicitly when the hub supplies them. `DEPLOYMENT_MODE=ailz-integrated` does not do this or change hub resources.

</details>

### Existing resources

Supported resource-ID inputs select reuse instead of creation:

- `EXISTING_VNET_RESOURCE_ID`
- `EXISTING_JUMPBOX_RESOURCE_ID`
- `EXISTING_BASTION_RESOURCE_ID`
- `EXISTING_NAT_GATEWAY_RESOURCE_ID`
- `EXISTING_LOG_ANALYTICS_WORKSPACE_RESOURCE_ID`
- `EXISTING_APPLICATION_INSIGHTS_RESOURCE_ID`

Existing private DNS zones, such as hub-owned zones, use `EXISTING_PRIVATE_DNS_ZONE_<ZONE>_RESOURCE_ID`, where `<ZONE>` is one of:

`COGSVCS`, `OPENAI`, `AISERVICES`, `SEARCH`, `DURABLE_TASK`, `COSMOS`, `BLOB`, `KEYVAULT`, `APPCONFIG`, `CONTAINERAPPS`, `ACR`, `AZUREMONITOR`, `OMSOPSINSIGHTS`, `ODSOPSINSIGHTS`, `AZUREAUTOMATION`, `APPINSIGHTS`.

Keep in mind:

- The zone owner must provide the required VNet links or resolver forwarding, separately from network peering.
- Policy-managed DNS and explicit existing-zone IDs are mutually exclusive. With `POLICY_MANAGED_PRIVATE_DNS=true`, Azure Policy manages DNS records instead of the template.
- Use the [existing hub Private DNS checklist](network-isolation.md#byo-hub-private-dns-checklist) for zone mapping details.

<details markdown="1"><summary>More about existing private DNS zones</summary>

The checklist covers:

- AMPLS zone mapping: `privatelink.monitor.azure.com` rather than `privatelink.applicationinsights.io`, plus `privatelink.agentsvc.azure-automation.net`.
- Foundry backing Cosmos DB: `privatelink.documents.azure.com`.
- Internal APIM: `privatelink.azure-api.net`.
- Internal Container Apps `<defaultDomain>` static `A` records.

With policy-managed DNS, agree policy coverage and links with the DNS owner.

</details>

### Foundry backing resources

Foundry Agent Service can create a separate Search, Storage and Cosmos DB set. That set is independent of application Search, document storage and conversation storage.
Use these settings only to reuse a compatible, dedicated backing set for the same Foundry instance.

| Native root parameter | Default | Resource to reuse |
| --- | --- | --- |
| `aiSearchResourceId` | None | Foundry backing Search service. |
| `aiFoundryStorageAccountResourceId` | None | Foundry backing Storage account. |
| `aiFoundryCosmosDBAccountResourceId` | None | Foundry backing Cosmos DB account. |

Keep in mind:

- These are **native root parameters**, not mapped environment variables. Do not point them at arbitrary shared application stores.
- Turning off application Cosmos DB does not remove Foundry backing needs.

<details markdown="1"><summary>More about Foundry backing resources</summary>

- A name override or disabled creation flag does not set up supported reuse.
- Review the resolved resources and [complete Search quota](#search-region-and-quota) before provisioning.

</details>

## Outbound access

Running components declare their outbound destinations through [`components[].egress`](build-your-own-app.md#runtime-egress-declarations).
The selected workloads determine the plan, including optional and additive components. Build-package access is [separate](#application-specific-package-feeds).

| Deployment | What happens to firewall rules |
| --- | --- |
| `NETWORK_ISOLATION=false` | No component firewall reads or writes. Declarations do not create a firewall. |
| Isolated with a deployment-managed firewall | Reconciles only marked application rules in `AgentLzComponentEgress`, priority 400. |
| Isolated with an external firewall | Reports required rules and components without egress declarations. Never reads or changes the external policy. |

Keep in mind:

- Declarations do not replace private endpoints, DNS, routes or authorization.
- Every isolated deployment needs `Microsoft.Network/virtualNetworks/subnets/read` on the workload VNet. Managed policies also need `Microsoft.Network/firewallPolicies/ruleCollectionGroups/read` and `write` on the deployment policy.
- With an external firewall, the network owner compares the report with their policy and applies approved changes. A report does not prove that egress is allowed.

<details markdown="1"><summary>More about declarations and saved plans</summary>

- For example, the supplied orchestrator and ingestion declare `openaipublic.blob.core.windows.net` over HTTPS on port 443 for cold-cache tokenizer initialization.
- The UI has no additional fixed destination. Configured SharePoint, SQL, MCP and other custom destinations need their own review.
- A missing or stale saved plan stops apply before Azure access. Do not copy plans or outputs between environments.

</details>

Use the [review procedure](deploy-infra-only.md#review-component-egress) for local and resolved read-only reports.
Use [rollback](deploy-full-stack.md#outbound-rule-recovery) for rule removal before reverting hooks.

### Policy ownership

<details markdown="1"><summary>More about how managed rules are reconciled</summary>

- The reconciler does not write the parent policy.
- Shared destination, protocol and port tuples produce one rule, with sources and ownership combined across components.
- Removing one owner narrows sources where possible. The rule remains until its final declared owner disappears.
- Enabled components without declarations keep their owned requirements.
- Other rules and collections are preserved, including unmarked entries inside the component group.
- Ownership collisions, malformed marked rules, conflicting priorities or concurrent changes fail. They are not silently adopted or overwritten.

</details>

### Source scope and saved plans

<details markdown="1"><summary>More about source scope and saved plans</summary>

- Rules use the provisioned Container Apps or Foundry agent subnet prefixes, including existing-VNet selections. They do not use the whole VNet or `*`.
- Every workload sharing a source subnet can use the union of its destinations. Existing platform rules can also permit traffic. Subnet scope is not component isolation.
- Preprovision saves the reviewed declaration plan at `.azure/<environment-name>/component-egress-plan.json`.
- Postprovision and predeploy resolve the provisioned prefixes and print the plan before managed reconciliation.
- Deferring postprovision defers its reconciliation, not the predeploy connectivity and plan checks.

</details>

<span id="hosted-agent"></span>

## Native execution selection

These settings choose how the application runs. Behavior (`APPLICATION_MODE`) is separate from hosting (`ORCHESTRATION_HOST`) and retrieval.

| Setting | Default | What it does |
| --- | --- | --- |
| `APPLICATION_MODE` | `conversational` | `conversational`, `workflow` or `both`. |
| `ORCHESTRATION_HOST` | `hosted` | `hosted` or `container_apps`. Selects the native execution host. |
| `ENABLE_CHAT_HISTORY` | `false` | Turns on chat history. |
| `ENABLE_USER_FEEDBACK` | `false` | Turns on user feedback. |
| `ENABLE_PRIVATE_ATTACHMENTS` | `false` | Turns on owner-bound inline conversational input and UI metadata. Not ingestion or corporate publication. |
| `NATIVE_TOOL_SECRET_NAMES` | `[]` | JSON array of tool secret names, not values. Grant only the consuming component. |

<details markdown="1"><summary>Values the deployment generates (do not set them)</summary>

| Generated setting | What it holds |
| --- | --- |
| `HOSTED_AGENT_BASE_URL` | Hosted conversational publication endpoint, when selected |
| `HOSTED_WORKFLOW_BASE_URL` | Separate Hosted workflow publication endpoint, when selected |
| `DURABLE_TASK_SCHEDULER_CONNECTION_STRING` | Official nonsecret managed-identity backend binding for the durable client and worker |

</details>

Keep in mind:

- The only public native deployment settings are `ORCHESTRATION_HOST` and `APPLICATION_MODE`. Set them before provision. The UI is included automatically.
- Set `ENABLE_CHAT_HISTORY`, `ENABLE_USER_FEEDBACK` and `ENABLE_PRIVATE_ATTACHMENTS` with `azd env set` before provision, then deploy. They are not Bicep or Terraform parameters. See [Enable a product feature](application-settings.md#enable-a-product-feature).
- Hosted does not enable history. Workflow mode or `both` always selects UI metadata storage.
- Attachments allow at most three files, 64 KiB per file and 256 KiB for the serialized inline turn. See [Private attachments](conversations.md#private-attachments).

See [Agent hosting](hosted-agents.md), [Workflows & human input](workflows.md) and [Application settings](application-settings.md).

<details markdown="1"><summary>More about Hosted with both modes</summary>

- On Hosted, select `APPLICATION_MODE=both` for both modes. The deployment prepares two publications and passes both endpoints to the UI.
- The conversational publication gets the derived process mode `conversational`. The separate workflow publication gets `workflow`. These process inputs are not extra public deployment settings.
- Each publication's single-mode process input takes precedence over the shared application value. A common App Configuration store does not turn Hosted `both` into a single publication.
- When attachments are enabled, keep `ENABLE_PRIVATE_ATTACHMENTS=true` in the shared setting that the UI reads. The conversational publication also keeps `true`. Only the workflow publication gets `false`.
- Endpoint and binding values are generated application settings, not extra host choices. Do not construct scheduler endpoints or set internal host flags.

</details>

<details markdown="1"><summary>More about Container Apps execution</summary>

- On Container Apps, use the official standalone Durable Extension worker and DTS, with the stable native registration names `agent-lz-conversation` and `agent-lz-research-review`.
- Azure Functions, Dapr and public worker HTTP ingress are not required.
- Use the provisioned nonsecret managed-identity scheduler binding: `Endpoint=<actual provisioned output>;TaskHub=agent-lz;Authentication=ManagedIdentity`.
- Keep the same binding compatible with the native worker and the UI client. Do not build the endpoint from a guessed hostname or change authentication on one side only.

</details>

<details markdown="1"><summary>More about features, tools and secrets</summary>

- The deployment selects the metadata dependencies for history, feedback and attachments, and publishes the values under `agent-lz`. Keep functional capability declarations [separate](#initialization-and-setting-order).
- Workflow mode, `both` or enabled history, feedback or attachments declares UI metadata storage directly.
- MCP, Foundry IQ and Search are tools and capabilities, not application modes or competing strategy names.
- Graph, host, identity, persistence and publication changes require a compatible deployment. Functional parameters follow scoped App Configuration refresh and per-run snapshots.
- `DEPLOY_AGENT_APP_MCP=false` keeps the optional MCP server unselected. Selecting it derives the consuming MCP connection and registration, not SQL.
- Explicit `MCP_TOOLSETS=["nl2sql"]` requires the application catalog. Catalog and SQL access belong to the MCP identity, not the native execution host.
- `NATIVE_TOOL_SECRET_NAMES` is a platform grant declaration. The native runtime does not use it to load secrets or enable tools.
- Workflow attachments are unsupported. A workflow-only application with attachments enabled is rejected. See [Private attachments](conversations.md#private-attachments) for the MIME, encoding and owner rules.
- Native Search, Foundry IQ, MCP and multimodal registration default to off. The integrated MCP deployment coordinates registration when selected.
- Configured infrastructure alone does not onboard SQL or populate its catalog.

</details>

### Container Apps workload profiles

The Container Apps `profile_name` resolves against the configured `workloadProfiles` in both Bicep and Terraform. Set them with `WORKLOAD_PROFILES` or the native `workloadProfiles` parameter.

| Setting | Default | What it does |
| --- | --- | --- |
| `WORKLOAD_PROFILES` | Includes the dedicated `main` profile | Workload profiles for the Container Apps environment (`workloadProfiles`). |

Each application's `profile_name` resolves to:

- **`"main"`** when `"main"` is present in `workloadProfiles` (the default dedicated profile).
- **`"Consumption"`** when overridden to Consumption-only (`[]` or `[{"name": "Consumption", "workloadProfileType": "Consumption"}]`).
- **The single custom dedicated profile** when both `"main"` and `"Consumption"` are omitted and exactly one custom profile is declared.

Keep in mind:

- Explicit per-application `profile_name` selections are kept when they match a configured profile.
- Unknown `profile_name` values, or several profiles without `"main"` or `"Consumption"`, stop the deployment before it starts.

### Hosted foundation and publication inputs

These inputs prepare hosting resources and metadata.
The [default application layout](application.md#default-deployment) and [Hosted agents](hosted-agents.md) explain the application capabilities.

| Setting | Default | What it does |
| --- | --- | --- |
| `HOSTED_AGENT_NAME` | `agent-app-orchestrator` | Name of the hosted agent in the Foundry project. |
| `HOSTED_AGENT_IMAGE` | `agent-app-orchestrator` | Repository name of the agent image in Container Registry. |
| `HOSTED_AGENT_CONTAINER_CPU` | `2` | CPU recorded in provisioning metadata. |
| `HOSTED_AGENT_CONTAINER_MEMORY` | `4Gi` | Memory recorded in provisioning metadata. |
| `GRANT_PROJECT_TRACE_EVALUATION_READER` | `false` | Opt-in reader access for scheduled trace evaluations. |
| `GRANT_PROJECT_PROTECTED_TRACE_CONTENT_READER` | `false` | Strict opt-in access to protected trace content. |

<details markdown="1"><summary>What the trace reader grants assign</summary>

- `GRANT_PROJECT_TRACE_EVALUATION_READER` (`grantProjectTraceEvaluationReader`) supports scheduled trace evaluations (`azure_ai_traces`). It grants the Foundry project managed identity `Reader` on Application Insights and `Log Analytics Data Reader` on the linked Log Analytics workspace.
- `GRANT_PROJECT_PROTECTED_TRACE_CONTENT_READER` (`grantProjectProtectedTraceContentReader`) grants `Privileged Monitoring Data Reader` to the Foundry project managed identity. An Azure ABAC v2.0 condition restricts workspace table reads to `AppGenAIContent` when `Protected`.

</details>

Keep in mind:

- CPU and memory values are metadata only. Provisioning metadata alone does not resize or republish a running application.

<details markdown="1"><summary>Where related settings are documented</summary>

- Use the generated compatible host-specific application definitions for registration names, CPU, memory, entrypoints and protocols. A change requires a reviewed definition and compatible publication. See [host capacity requirements](sizing-cost-planner.md#application-hosting).
- Native package and publication constraints: [Agent hosting](hosted-agents.md#validation-rules).
- Owner-bound discovery and product metadata: [Conversations & files](conversations.md#continuity-settings).
- Process bootstrap values are distinct from the dynamically refreshed functional parameters in [Application settings](application-settings.md).

</details>

## Deployment controls

These settings control hook execution and application selection. The selected application also affects the resource footprint.

| Setting | Default | What it does |
| --- | --- | --- |
| `BUILD_MODE` | Unset, chosen automatically | `local` uses Docker on the deployment host. `acr-task` uses Azure Container Registry. |
| `RUN_FROM_JUMPBOX` | Unset | `false`, `0`, `no` or `skip` defers isolated post-provision. A truthy value requests private connectivity checks. |
| `AZURE_SKIP_NETWORK_ISOLATION_WARNING` | Unset | `true` defers isolated post-provision configuration, unless `RUN_FROM_JUMPBOX` explicitly requests a connectivity check. |
| `RAI_BLOCKLIST_ON_FAILURE` | `auto` | Controls whether post-provision can continue after a transient failure of the [custom RAI blocklist](#custom-rai-blocklist). |
| `PREFLIGHT_SKIP` | Unset | `true` skips regional and infrastructure preflight checks, not application-definition or topology validation. |
| `AGENTLZ_REGIONAL_PREFLIGHT_SKIP` | Unset | `true` skips only the regional quota and availability check. |
| `AGENTLZ_APP_DEFINITION` | Unset | Path to a custom application definition. See [Custom applications](build-your-own-app.md). |

Keep in mind:

- Preflight skip flags are diagnostic controls. They are not a supported fix for quota, region, permission or network failures.
- Explicit `BUILD_MODE=local` fails if Docker is unusable. It does not fall back silently.

<details markdown="1"><summary>How the build mode is chosen</summary>

- A truthy `RUN_FROM_JUMPBOX` requests checks even when the warning flag is set. It does not provide connectivity.
1. An explicit `BUILD_MODE` takes precedence.
2. When it is unset, component scripts apply recognized `USE_DOCKER` values. `true`, `1` or `yes` select local. `false`, `0` or `no` select ACR Tasks.
3. Without either override, network isolation or a configured task pool selects ACR Tasks.
4. Otherwise, usable Docker selects local, and unavailable Docker selects ACR Tasks.

</details>

### Custom RAI blocklist

Bicep and Terraform use the same Foundry post-provision hook. It tries to apply the custom blocklist up to three times for transient errors such as throttling, timeouts or HTTP 500. Set `RAI_BLOCKLIST_ON_FAILURE` in the selected `azd` environment before provisioning or rerunning the hook.

| Value | When retries are exhausted |
| --- | --- |
| `auto` (default) | Continue with a warning only if `config/aifoundry/raiblocklist.json` has no nonblank patterns, as shipped. Stop if you defined terms. |
| `warn` | Allow a warning even with custom terms. Use only if you accept that those terms might not be enforced on prompts and responses. |
| `fail` | Stop even if the list is empty. Use `azd env set RAI_BLOCKLIST_ON_FAILURE fail` if your controls require the list. |

When continuing, the hook keeps the existing list in the policy or omits its references only if Foundry confirms it is absent. The content filters still apply. Unknown list state, invalid settings, permission errors and failures applying the policy or associating it with a selected model still stop setup. See [Recover from a blocklist warning](troubleshooting.md#custom-rai-blocklist-warning-or-failure).

### Private image builds

The isolated remote build path requires a VNet ACR Task agent pool. `DEPLOY_ACR_TASK_AGENT_POOL` creates that pool only when isolation is enabled.

Keep in mind:

- The pool does not connect the deployment host or grant it build permissions.
- Hosted orchestrator image preparation always uses ACR Tasks. `BUILD_MODE=local` does not change that path or the isolated custom source-build path.
- Without a pool, the root predeploy guard also requires `BUILD_MODE=local`, and every remaining service must support it.

See [Hosted agents](hosted-agents.md), [Custom applications](build-your-own-app.md#source-pinning) and [pool diagnostics](troubleshooting.md#acr-task-agent-pool-is-missing).

<details markdown="1"><summary>More about building without the pool</summary>

- For components that support local Docker, a VNet-connected Docker host is an alternative.
- Hosted image preparation and isolated custom source builds still need the private pool, unless an already-built immutable digest avoids the build.

</details>

### Application-specific package feeds

The default build allowlist includes verified package feeds and common language and OS package registries. Add hosts only when a component's dependencies need them.

| Setting | Default | What it does |
| --- | --- | --- |
| `additionalAcrTaskBuildFqdns` | `[]` | Extra build-only package hosts. Native root parameter in `main.parameters.json`. |
| `extendFirewallForAcrTaskBuilds` | `true` | Adds the build-egress package rules for the ACR Task agent pool. |

Keep in mind:

- Declare additional hosts in `parameters.additionalAcrTaskBuildFqdns.value` in root `main.parameters.json`. It is an explicit array, not an `azd` environment variable.
- This is a build-only allowlist, not a runtime or general Internet exception. It does not allow every mirror recorded in a custom application's lockfile.
- The connected runner needs the same reviewed parameter file to keep the setting on later provisions.
- Do not enable public registry access, allow all Internet egress, disable TLS verification, or change dependency integrity hashes to work around a failed build.

See [Package installation fails inside the build pool](troubleshooting.md#package-installation-fails-inside-the-build-pool) for diagnosis.

<details markdown="1"><summary>More about the default feeds and rules</summary>

- The root deployment defaults include dependency-verified package feed destinations, through the scoped infrastructure build-egress configuration. Provisioning applies the additional hosts.
- The exact component commit's `resolved` URLs and download redirects determine its build needs.
- The Agent Application orchestrator frontend lockfile uses `ms-feed-2.pkgs.visualstudio.com`, `ms-feed-12.pkgs.visualstudio.com`, `ms-feed-17.pkgs.visualstudio.com`, and `ms-feed-25.pkgs.visualstudio.com`.
- Their public package downloads redirect to `*.vsblob.vsassets.io`. These four exact feeds and the redirect content delivery network (CDN) are in the Agent Landing Zone default build allowlist.
- `packages.microsoft.com` is already in the OS-package rule and does not need an additional entry.
- With `extendFirewallForAcrTaskBuilds=true` (the default) and an ACR Task agent pool in use, the feeds, redirect CDN and additional hosts are allowed only from the build-agent subnet over HTTPS on port 443.
- They are not added to jumpbox, application or agent-subnet rules.
- Disabling the build-egress extension removes these package rules. Re-enabling it restores them.
- This egress rule has no DNS-proxy dependency and does not change client DNS.

</details>

## Terraform backend settings

Terraform stores state in an Azure Storage account that you create first. Place it outside every workload resource group. `azd down` does not delete it. For setup commands, see [backend preparation](deploy-terraform-infra-only.md#step-3-prepare-remote-state-outside-the-workload).

| Variable | Value |
| --- | --- |
| `TF_STATE_RESOURCE_GROUP` | Resource group of the storage account |
| `TF_STATE_STORAGE_ACCOUNT` | Storage account name |
| `TF_STATE_CONTAINER` | Container name |
| `TF_STATE_SUBSCRIPTION_ID` | Subscription of the storage account. Default: `AZURE_SUBSCRIPTION_ID` |
| `ARM_ENVIRONMENT` | `public`, `usgovernment` or `china`. See [Azure cloud](#azure-cloud) |

- **State file:** `agent-landing-zone/${AZURE_ENV_NAME}.tfstate`
- **Authentication:** Microsoft Entra ID. See [Terraform state access](deployment-prerequisites.md#terraform-state).

### One writer per state file

`azd` runs Terraform without state locking. For shared and production environments:

- Allow only one authorized identity to write to each state file.
- Queue runs for the same state file. Do not cancel a run in progress.

Your pipeline enforces this, not the backend. See the [single-writer policy](deploy-terraform-infra-only.md#state-protection).

### Runner records

- On first use, the hooks record the backend binding. Later runs verify it.
- A new runner needs the original backend, resource group and environment records. Do not rebuild these files by hand.

<details markdown="1"><summary>More about runner records</summary>

- The provider in root `azure.yaml` applies to the whole checkout, not to each azd environment.

</details>

### Azure cloud

The hooks pass `ARM_ENVIRONMENT` to the backend and use the matching storage DNS suffix:

| Cloud | Storage DNS suffix |
| --- | --- |
| `public` | `core.windows.net` |
| `usgovernment` | `core.usgovcloudapi.net` |
| `china` | `core.chinacloudapi.cn` |

- **Azure CLI sign-in:** the active CLI cloud and subscription must match the selection.
- **Process credentials:** set `ARM_ENVIRONMENT` explicitly. Values in azd and in the process must agree.
- The hooks do not change global cloud or sign-in settings.

## Generated values and script state

The deployment produces these values. They are not settings you edit freely.

| Value or record | What it is |
| --- | --- |
| `DEPLOYMENT_METADATA` | Versioned native Bicep or Terraform output for deployment discovery. |
| Hosted preparation and deployment state | Script-managed handoff, not a public host boolean. |
| `RETRIEVAL_AUTH_MODE` | Platform-published `native_search` authorization setting, not a permission bypass. See [delegated retrieval](foundry-iq.md#delegated-native-retrieval). |
| `KEY_VAULT_URI` | Infrastructure output for the deployed vault. Empty when there is no vault. |
| Local binding records | The original application, provider, group and backend bindings. |
| `COSMOS_VECTOR_SEARCH_ENABLED` | Application-layer vector capability/retention state, not a new foundation output. |

Keep in mind:

- Do not set internal flags to bypass missing foundation or image prerequisites.
- Use the deployed `KEY_VAULT_URI` for bootstrap. Do not construct it from a cloud DNS suffix.
- Preserve local binding records for updates, recovery and removal. Refreshing outputs does not recreate immutable bindings.

<details markdown="1"><summary>More about generated values</summary>

- `DEPLOYMENT_METADATA` contains context, resource states, model, app and identity mappings, and named data children. It does not contain runtime settings or secret values.
- Custom applications can explicitly select generic vector capability with `COSMOS_VECTOR_SEARCH_ENABLED`, independently of the reference catalog.
- The deployment preserves the `COSMOS_VECTOR_SEARCH_ENABLED` marker for retained NL2SQL catalogs.

</details>

### Search shared private links

For isolated native Blob setup, infrastructure publishes `SEARCH_SHARED_PRIVATE_LINKS` as a JSON array under `agent-lz`.
Each entry records the owned `name`, `groupId` and `privateLinkResourceId`. It is generated metadata, not an operator override or runtime retrieval setting.

Keep in mind:

- Each link must be `Approved` and `Succeeded` before native source creation.
- An authorized administrator must approve target private endpoint connection requests. The workflow never approves them automatically.

<details markdown="1"><summary>More about the shared private link check</summary>

- Use the [shared-link approval procedure](https://learn.microsoft.com/en-us/azure/search/search-indexer-howto-access-private) to identify the correct request.
- See [private-link diagnostics](troubleshooting.md#search-shared-private-links-are-not-ready) for pending approval, propagation, timeouts and retry.
- Configuration verifies the exact Search links, target IDs and groups before dependent changes and native source creation.
- The check applies to isolated `foundry_iq` native `azureBlob` sources. It does not apply to `searchIndex` or inactive native ingestion.
- It covers the application Search links to document Blob storage (`blob`) and the deployment Foundry account (`openai_account`, `foundry_account`, `cognitiveservices_account`). It does not cover the separate Foundry Search service or unrelated links.
- The source-side GET must match the declared name, target and group, and its resource ID when present.
- Target requests can have opaque or paginated identifiers.
- The runner reuses its existing Azure credential. It needs Search shared-link read access, not target connection write access or a new secret.
- Source readiness does not require the runner to read opaque target requests.

</details>

<span id="runtime-settings"></span>

## Configuration publication

This section explains who publishes and owns runtime values.
Use [Application settings](application-settings.md) for runtime configuration tasks and effective-value checks. [Conversations & files](conversations.md) covers native-state and product-metadata ownership.

Keep in mind:

- In `appConfig` mode, post-provision publishes runtime settings to Azure App Configuration with the label `agent-lz`, the label for platform-owned settings.
- Reprovisioning does not publish the application. It must preserve the images and revisions that the application deployment workflow manages.

<details markdown="1"><summary>More about deployment metadata</summary>

- Deployment tooling reads `DEPLOYMENT_METADATA` from the selected successful Bicep deployment or the original initialized Terraform backend. Keep read access to deployment outputs, selected ARM resources and identities.
- The tooling verifies the environment, application, declared inputs, destinations and live resource bindings before dependent changes.
- You need that read access in addition to the configuration permissions required by each selected operation. Terraform also needs its existing Entra-authenticated backend access.
- `AGENTLZ_PLATFORM_OUTPUTS` remains a separate runtime-v1 document, published under `agent-lz` only in `appConfig` mode. It is not the deployment metadata document.
- Hosted preparation and publication handoffs also remain separate.

</details>

### Configuration ownership and declarations

Declare additional App Configuration entries in root `parameters.additionalAppConfigurationSettings.value`.
Each entry has `name` and a string `value`, plus optional `label` and `contentType`. The deployment preserves declared labels, content types and literal values.

Keep in mind:

- Keep the exact reviewed declaration, including required private inputs, on every runner. A missing required declaration fails. Outputs and Terraform state are not substitutes.
- If an entry sets a deployment-generated routing, identity or evidence key to a different value, the deployment stops with an error.
- Runtime Key Vault-reference overrides fail explicitly. Manage those references through their declared secret consumer and provisioning owner.

<details markdown="1"><summary>More about ownership and publication</summary>

- Do not create per-key azd variables to transport declarations.
- Terraform manages foundation connections, model metadata and input-driven settings.
- Shared postprovision queries existing key names, not values. It seeds **only missing defaults**, preserving existing values, content types and Key Vault-reference metadata.
- `config.deployment.appconfig` updates runtime-owned keys according to the product's single ownership inventory. It reads intent from the declared parameter document and the selected azd environment.
- The publisher's optional `--input <path>` selects that exact parameter document.

</details>

### Effective settings

Change foundation-owned settings in their declared inputs. Change runtime-owned settings through their publisher.
Changing deployment selection, RBAC or infrastructure requires the matching full workflow, not just a key edit.

Keep in mind:

- Custom application definitions validate settings but do not publish them. The application must publish its own runtime settings.
- An accepted write does not prove that a running process loaded the value. Use [effective-value checks](application-settings.md#overrides-and-effective-values) for precedence and reload behavior.

<details markdown="1"><summary>More about effective settings</summary>

- A missing-only default seed does not make every key operator-owned.

</details>

The [Deploy full stack](deploy-full-stack.md#change-a-runtime-setting) guide provides commands, including [secret rotation](deploy-full-stack.md#rotate-a-secret) for versioned and unversioned Key Vault references.
