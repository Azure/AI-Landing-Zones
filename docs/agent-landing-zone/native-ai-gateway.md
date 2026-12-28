# Native AI Gateway

Route model calls from the bundled Orchestrator and the optional MCP NL2SQL
tools through a native Azure AI Gateway (`Microsoft.ApiManagement/aigateways`).
The Orchestrator can run on Foundry Hosted or on Container Apps. The Gateway is
optional and off by default. Without it, model calls go directly to Foundry.
Every setting is listed in
[Deployment settings](configuration.md#native-azure-ai-gateway).

## Expected outcome

Orchestrator and MCP NL2SQL model calls reach the Foundry chat and embedding
deployments through one Gateway. The Gateway applies optional per-caller limits
and records who called which model, without prompts or completions.

<div class="runbook-diagram" markdown="1">

<div class="runbook-diagram__summary" markdown="1">

**Callers enter through a private endpoint. The Gateway leaves through its own
subnet.** Container Apps callers reach the Gateway through its private endpoint
in `pe-subnet`. The Gateway reaches the Foundry private endpoint, in the same
`pe-subnet`, through `ai-gateway-subnet`. Agent LZ creates that subnet the first
time you turn on a private Gateway. A Hosted Orchestrator cannot use a private
Gateway yet.

</div>

[![Shown for new mode with NETWORK_ISOLATION=true. The Orchestrator and the optional MCP Server run as Container Apps in the Container Apps environment subnet. They call the Gateway over HTTPS with a Microsoft Entra token, through the Gateway private endpoint in pe-subnet. A private DNS zone linked to the spoke VNet resolves the Gateway hostname. The Gateway, in the Foundry resource group, has public access disabled. It leaves through ai-gateway-subnet, which Agent LZ creates on first use and delegates to Microsoft.App/environments, and reaches the Foundry private endpoint in the same pe-subnet with the Foundry User role. A Hosted Orchestrator in agent-subnet is shown without a connection to the private Gateway. Hosted uses a public Gateway for now. Telemetry goes to Application Insights and Log Analytics without prompts. Foundry IQ Search-to-model calls and MCP tool and Toolbox calls stay direct.](../media/runbooks/native-ai-gateway.svg?v=5849fc24619b)](../media/runbooks/native-ai-gateway.svg?v=5849fc24619b){: .runbook-diagram__image aria-label="Open full-size native AI Gateway diagram"}

[Open full-size diagram](../media/runbooks/native-ai-gateway.svg?v=5849fc24619b){: .runbook-diagram__open}

</div>

## When to use

| Need | Choice |
| --- | --- |
| Per-caller limits and model telemetry for this workload's Orchestrator and MCP | `new` mode. Agent LZ creates and owns the Gateway. |
| Your platform team already runs a native AI Gateway | `existing` mode. Agent LZ uses it without changing it. |
| An APIM-based gateway shared by many workloads | The [AI Gateway Landing Zone](../ai-gateway-landing-zone/index.md). APIM is not a mode of this setting. |
| A custom application | Not supported. Custom application definitions fail validation when the Gateway is on. |

## Supported hosts and networks

| Orchestrator host | Public Gateway | Private Gateway |
| --- | --- | --- |
| Container Apps | Supported | Supported |
| Foundry Hosted | Supported | Blocked until verified |

Keep in mind:

- A `new` Gateway is private with `NETWORK_ISOLATION=true` and public without
  it. An `existing` Gateway is private when its public network access is
  disabled.
- **Hosted with a private Gateway is blocked.** Microsoft has not yet
  documented a supported network path from a Hosted agent to a private
  Gateway, and no private call from a Hosted agent has been verified.
  Provisioning stops before it publishes a route or changes anything. It also
  stops when Agent LZ cannot tell whether an `existing` Gateway is private.
- With Hosted and `NETWORK_ISOLATION=true`, keep the Gateway off or run the
  Orchestrator on Container Apps.

## What goes through the Gateway

| Call | Route |
| --- | --- |
| Orchestrator chat and Responses calls, on Hosted or Container Apps | Gateway |
| MCP NL2SQL chat and embedding calls | Gateway |
| Foundry IQ Search-to-model calls | Direct, unchanged |
| MCP tool discovery and invocation, Foundry Toolbox | Direct, unchanged |

Keep in mind:

- Chat Completions, Responses (including `previous_response_id`) and Embeddings
  are supported. `GET /responses/{id}` is not, so background polling and
  stream resumption are not available on the Gateway route.
- There is no fallback to direct calls. If the Gateway is unreachable, the model
  call fails.
- The model aliases have the names of the chat and embedding deployments in
  `modelDeploymentList`.
- `SEARCH_RETRIEVAL_ENABLED=true` cannot be combined with the Gateway.
  Provisioning rejects it, and the Orchestrator refuses to start with it.

## Network layout

With `NETWORK_ISOLATION=true`, a `new` Gateway is private. Public network access
is disabled. This layout applies to the Container Apps Orchestrator. See
[supported hosts](#supported-hosts-and-networks).

| Element | Location | Owner |
| --- | --- | --- |
| Orchestrator and MCP | `aca-environment-subnet` | Unchanged |
| Gateway | Foundry resource group | Agent LZ |
| Gateway private endpoint | `pe-subnet`, beside the Foundry private endpoint | Agent LZ |
| Private DNS zone | Foundry resource group | Agent LZ, unless centralized |
| Outbound subnet | `ai-gateway-subnet`, created on first use, or a subnet you supply | Agent LZ, or you |

Keep in mind:

- **The outbound subnet is created only when it is needed.** The first
  `azd provision` that turns on a private `new` Gateway creates
  `ai-gateway-subnet` and its NSG, delegates the subnet to
  `Microsoft.App/environments` and connects the Gateway to it. No extra step is
  needed. This uses `DEPLOY_SUBNETS=true` and `DEPLOY_AI_GATEWAY_SUBNET=true`,
  the defaults.
- Nothing is created while the Gateway is off, public or in `existing` mode.
- The name and range come from `AZURE_AI_GATEWAY_SUBNET_NAME` and
  `AZURE_AI_GATEWAY_SUBNET_PREFIX`, by default `ai-gateway-subnet` and
  `192.168.5.0/24`.
- To use a subnet your network team prepared, set
  `AI_GATEWAY_BACKEND_SUBNET_ID`. It must be dedicated, in the Gateway region
  and delegated only to `Microsoft.App/environments`. Agent LZ checks it and
  does not create another subnet or change yours.
- If either creation switch is `false`, supply `AI_GATEWAY_BACKEND_SUBNET_ID`
  or keep the subnet Agent LZ already created. Otherwise provisioning stops
  before it changes routing.
- No private endpoint goes in the outbound subnet. Do not supply `pe-subnet`,
  `agent-subnet` or `aca-environment-subnet`.
- The Gateway private endpoint is named `pe-<gateway>` and uses the group
  `Gateway`. The Foundry private endpoint keeps the group `account`. Each has
  its own IP address in `pe-subnet`.
- The zone is `privatelink.<cluster>.ai.gateway.azure.com`, linked to the spoke
  VNet. The `<cluster>` part comes from the Gateway, for example
  `privatelink.eastus2-01.ai.gateway.azure.com`.
- With `POLICY_MANAGED_PRIVATE_DNS=true`, Azure Policy owns the zone and Agent LZ
  creates no zone or zone group. With
  `EXISTING_PRIVATE_DNS_ZONE_AI_GATEWAY_RESOURCE_ID`, the endpoint uses your hub
  zone, which must already be linked to the VNet. Agent LZ never changes it.
- Peered and on-premises networks need their own zone link or DNS forwarding.
- With `NETWORK_ISOLATION=false`, the Gateway is public and no outbound subnet
  is created. A supplied `AI_GATEWAY_BACKEND_SUBNET_ID` is still checked and
  used.

### Upgrade an earlier deployment

If you already supply `AI_GATEWAY_BACKEND_SUBNET_ID`, nothing changes.

Deployments created with v7.7.0 or earlier can already have an
`ai-gateway-subnet` delegated to `Microsoft.Web/serverFarms`, the earlier
reservation for API Management. Agent LZ keeps it unchanged. It never adopts,
redelegates or deletes it, even when it is empty. To turn on a private Gateway
on such a network, supply a compatible subnet with
`AI_GATEWAY_BACKEND_SUBNET_ID`, or plan the network change separately. There is
no automatic migration.

### Move a Gateway out of the application resource group

Before v7.7.1, Agent LZ created the Gateway, its private endpoint, DNS zone and
telemetry in the application resource group. From v7.7.1 they belong in the
Foundry resource group. To move them, turn the Gateway off first (see
[Rollback](#rollback)), upgrade, then turn it on again. Agent LZ creates a new
Gateway in the Foundry resource group.

With Bicep, provisioning removes the old Gateway stack only after it confirms
the route is off and, for Hosted, that the turn-off finished. If it finds both
stacks, or a stack holds resources outside the Gateway, it stops and deletes
nothing.

With Terraform, the plan changes the resource group of the Gateway resources
it manages. This can delete and recreate them, so review the plan before you
apply it.

Neither path deletes the configured resource groups, the network or its
subnets. A Gateway you manage yourself (`existing` mode) stays as it is.

## Identities and roles

| Principal | Role | Scope |
| --- | --- | --- |
| Each Hosted publication's runtime identity | **AI Gateway Models User** | Gateway `default` workspace |
| Container Apps Orchestrator and MCP managed identities | **AI Gateway Models User** | Gateway `default` workspace |
| Gateway system-assigned identity | **Foundry User** | Foundry account |
| Gateway system-assigned identity | **Monitoring Metrics Publisher** | Telemetry data collection rule |

Callers request tokens for the `https://ai.gateway.azure.com` audience. In `new`
mode Agent LZ grants these roles.

Keep in mind:

- Each Hosted publication gets its own runtime identity on its first
  `azd deploy`. With `APPLICATION_MODE=both` there are two publications, so two
  identities and two grants.
- In `new` mode `azd deploy` grants each publication before it announces the
  endpoint. If the Gateway is recreated, the next `azd provision` grants the
  existing publications again.
- In `existing` mode Agent LZ grants nothing. After `azd deploy` it reports
  each Hosted identity's principal ID with the role and scope. The
  administrator grants them, and the Container Apps identities.

## Prerequisites

- `APP_RUNTIME_CONFIGURATION_MODE=appConfig` and the bundled Orchestrator, on
  Hosted or Container Apps. MCP is optional.
- `modelDeploymentList` with exactly one chat and one embedding deployment, also
  with `DEPLOY_MODEL_DEPLOYMENTS=false`.
- `SEARCH_RETRIEVAL_ENABLED` not set to `true`.
- With Hosted, a public Gateway. With Hosted and `APPLICATION_MODE=both`, two
  different publication names.
- With `NETWORK_ISOLATION=true`, subnet creation turned on (the default) or
  `AI_GATEWAY_BACKEND_SUBNET_ID`.
- With `NETWORK_ISOLATION=true`, the `Microsoft.Network/AllowPrivateEndpoints`
  subscription feature in the `Registered` state. It is a preview feature that
  can need Microsoft approval. Agent LZ never registers it and stops before
  creating the Gateway if it is not registered.

Check the feature:

```bash
az feature show --namespace Microsoft.Network --name AllowPrivateEndpoints --query properties.state
```

## Procedure

### Create a Gateway (`new` mode)

```bash
azd env set AI_GATEWAY_ENABLED true
azd env set AI_GATEWAY_NAME <gateway-name>
azd provision
```

With network isolation, this run also creates `ai-gateway-subnet` the first
time. To use your own subnet instead, run
`azd env set AI_GATEWAY_BACKEND_SUBNET_ID <subnet-resource-id>` before
`azd provision`. To limit each caller, also set
`AI_GATEWAY_REQUEST_LIMIT_COUNT` or `AI_GATEWAY_TOKEN_LIMIT_COUNT` and their
periods.

Post-provisioning creates the Gateway in the Foundry resource group,
publishes the Foundry provider and the chat and embedding aliases, and grants
the roles. Bicep deployments manage it in a Gateway-only deployment stack named
`agentlz-aigw-<environment>`. Terraform manages it in state. App Configuration
then receives `AI_GATEWAY_ENABLED` and `AI_GATEWAY_ENDPOINT` with label
`agent-lz`.

With Hosted, run `azd deploy` as usual. It grants each publication before it
announces the endpoint. If a grant fails, run `azd deploy` again. Grants that
already exist are not duplicated.

### Use an existing Gateway (`existing` mode)

```bash
azd env set AI_GATEWAY_ENABLED true
azd env set AI_GATEWAY_MODE existing
azd env set AI_GATEWAY_RESOURCE_ID <gateway-resource-id>
azd env set AI_GATEWAY_ENDPOINT https://<gateway-hostname>
azd provision
```

Before you provision, the administrator publishes aliases named like the chat
and embedding deployments and grants **AI Gateway Models User** to the
Container Apps Orchestrator and MCP identities. With Hosted, the Gateway must
be public, and the administrator grants the principal IDs that `azd deploy`
reports. Until then, Hosted model calls fail with `403`. Agent LZ only reads
and validates the Gateway. Its models, policies, network, telemetry and access
stay with the administrator.

## Validation

1. In App Configuration, check that `AI_GATEWAY_ENABLED` is `true` and that
   `AI_GATEWAY_ENDPOINT` is the Gateway URL, both with label `agent-lz`.
2. With network isolation, resolve the Gateway hostname from a host in the VNet.
   It must return a private IP address.
3. Send a chat message. With Hosted and `APPLICATION_MODE=both`, test both the
   conversational and the workflow endpoint. In `new` mode, query `OTelSpans`
   in the workload Log Analytics workspace for the call. See
   [Administration](operations.md) for the recorded fields.

For `401`, `403`, `404` and `429` responses, see
[Troubleshooting](troubleshooting.md).

## Rollback

Set `AI_GATEWAY_ENABLED=false` and run `azd provision`. Agent LZ restores direct
model calls first and restarts Container Apps callers. With Hosted it also
stops the running Hosted sessions of every user, without deleting
conversations. Stopping can interrupt a reply in progress. Then it removes a
Gateway it created, with its private endpoint, DNS zone and telemetry
component. It keeps `ai-gateway-subnet` and its NSG, and turning the Gateway on
again reuses them. It never changes or deletes an `existing` Gateway or a
shared DNS zone. See [Administration](operations.md) for the remaining role
assignment cleanup.

With Hosted, the first `azd provision` stops before removing the Gateway,
because new sessions can start after the stop. Check that every Hosted
publication calls Foundry directly, then confirm and run `azd provision`
again. Remove the confirmation when the turn-off finishes:

```bash
azd env set AI_GATEWAY_DIRECT_ROUTE_CONFIRMED true
azd provision
azd env unset AI_GATEWAY_DIRECT_ROUTE_CONFIRMED
```

Agent LZ accepts the confirmation only on a retry of a turn-off it already
recorded. It never reuses a `true` left from an earlier turn-off. If the value
was already `true` when this turn-off started, provisioning asks you to reset
it. Set it to `false` and retry, check the route again, then confirm in a new
retry:

```bash
azd env set AI_GATEWAY_DIRECT_ROUTE_CONFIRMED false
azd provision
azd env set AI_GATEWAY_DIRECT_ROUTE_CONFIRMED true
azd provision
azd env unset AI_GATEWAY_DIRECT_ROUTE_CONFIRMED
```

To see and stop other users' Hosted sessions, the deployment identity needs
the **Foundry User** role on the Foundry project. If Agent LZ cannot stop every
session, for example because it cannot see them all or the stop times out, fix
the cause and run `azd provision` again. It resumes the same turn-off. With
the confirmation set on a retry, it continues even when the stop fails. If no
Orchestrator or MCP Container App can be restarted, Agent LZ asks for the same
confirmation.
