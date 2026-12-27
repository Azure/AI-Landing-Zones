# Native AI Gateway

Route the bundled Orchestrator and MCP model calls through a native Azure AI
Gateway (`Microsoft.ApiManagement/aigateways`). The Gateway is optional and off
by default. Without it, model calls go directly to Foundry. Every setting is
listed in [Deployment settings](configuration.md#native-azure-ai-gateway).

## Expected outcome

Orchestrator and MCP NL2SQL model calls reach the Foundry chat and embedding
deployments through one Gateway. The Gateway applies optional per-caller limits
and records who called which model, without prompts or completions.

<div class="runbook-diagram" markdown="1">

<div class="runbook-diagram__summary" markdown="1">

**The Gateway adds a private endpoint, not a subnet.** Callers reach it through
a Gateway-owned private endpoint in `pe-subnet`. The Gateway reaches the
private Foundry account through a backend subnet you supply. The
`ai-gateway-subnet` reserved for APIM is not used.

</div>

[![Shown for new mode with NETWORK_ISOLATION=true. The Orchestrator and MCP Server Container Apps in the Container Apps environment subnet call the Gateway over HTTPS with a Microsoft Entra token, through the Gateway-owned private endpoint in pe-subnet. A private DNS zone linked to the spoke VNet resolves the Gateway hostname. The Gateway has public access disabled and reaches the private Foundry account through a backend subnet you supply, delegated to Microsoft.App/environments, with the Foundry User role. Telemetry goes to Application Insights and Log Analytics without prompts. Dashed lines show the DNS link, telemetry and the unused APIM subnet. Foundry IQ Search-to-model calls and MCP tool and Toolbox calls stay direct.](../media/runbooks/native-ai-gateway.svg?v=4dab1418c668)](../media/runbooks/native-ai-gateway.svg?v=4dab1418c668){: .runbook-diagram__image aria-label="Open full-size native AI Gateway diagram"}

[Open full-size diagram](../media/runbooks/native-ai-gateway.svg?v=4dab1418c668){: .runbook-diagram__open}

</div>

## When to use

| Need | Choice |
| --- | --- |
| Per-caller limits and model telemetry for this workload's Orchestrator and MCP | `new` mode. Agent LZ creates and owns the Gateway. |
| Your platform team already runs a native AI Gateway | `existing` mode. Agent LZ uses it without changing it. |
| An APIM-based gateway shared by many workloads | The [AI Gateway Landing Zone](../ai-gateway-landing-zone/index.md). APIM is not a mode of this setting. |
| A custom application | Not supported. Custom application definitions fail validation when the Gateway is on. |

## What goes through the Gateway

| Call | Route |
| --- | --- |
| Orchestrator chat and Responses calls | Gateway |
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

## Network layout

With `NETWORK_ISOLATION=true`, a `new` Gateway is private. Public network access
is disabled.

| Element | Location | Owner |
| --- | --- | --- |
| Orchestrator and MCP | `aca-environment-subnet` | Unchanged |
| Private endpoint | `pe-subnet` | Agent LZ |
| Private DNS zone | Application resource group | Agent LZ, unless centralized |
| Backend subnet | Subnet you supply | You |
| `ai-gateway-subnet` | Default address plan | Not used, APIM only |

Keep in mind:

- **No subnet is created, delegated or changed for the Gateway.** Supply a
  dedicated backend subnet with `AI_GATEWAY_BACKEND_SUBNET_ID`. It must be in
  the Gateway region and delegated to `Microsoft.App/environments`. Do not
  supply `pe-subnet` or `ai-gateway-subnet`, which is delegated to
  `Microsoft.Web/serverFarms` for APIM outbound integration.
- The private endpoint is named `pe-<gateway>` and uses the group `Gateway`.
- The zone is `privatelink.<cluster>.ai.gateway.azure.com`, linked to the spoke
  VNet. The `<cluster>` part comes from the Gateway, for example
  `privatelink.eastus2-01.ai.gateway.azure.com`.
- With `POLICY_MANAGED_PRIVATE_DNS=true`, Azure Policy owns the zone and Agent LZ
  creates no zone or zone group. With
  `EXISTING_PRIVATE_DNS_ZONE_AI_GATEWAY_RESOURCE_ID`, the endpoint uses your hub
  zone, which must already be linked to the VNet. Agent LZ never changes it.
- Peered and on-premises networks need their own zone link or DNS forwarding.
- With `NETWORK_ISOLATION=false`, the Gateway is public and the backend subnet
  is optional.

## Identities and roles

| Principal | Role | Scope |
| --- | --- | --- |
| Orchestrator and MCP managed identities | **AI Gateway Models User** | Gateway |
| Gateway system-assigned identity | **Foundry User** | Foundry account |
| Gateway system-assigned identity | **Monitoring Metrics Publisher** | Telemetry data collection rule |

Callers request tokens for the `https://ai.gateway.azure.com` audience. In `new`
mode Agent LZ grants all three roles. In `existing` mode the administrator
grants **AI Gateway Models User** to both callers.

## Prerequisites

- `APP_RUNTIME_CONFIGURATION_MODE=appConfig` and the bundled Orchestrator and
  MCP.
- `modelDeploymentList` with exactly one chat and one embedding deployment, also
  with `DEPLOY_MODEL_DEPLOYMENTS=false`.
- With `NETWORK_ISOLATION=true`, a backend subnet as described above.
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
azd env set AI_GATEWAY_BACKEND_SUBNET_ID <subnet-resource-id>
azd provision
```

Skip `AI_GATEWAY_BACKEND_SUBNET_ID` without network isolation. To limit each
caller, also set `AI_GATEWAY_REQUEST_LIMIT_COUNT` or
`AI_GATEWAY_TOKEN_LIMIT_COUNT` and their periods.

Post-provisioning creates the Gateway in the application resource group,
publishes the Foundry provider and the chat and embedding aliases, and grants
the roles. Bicep deployments manage it in a Gateway-only deployment stack named
`agentlz-aigw-<environment>`. Terraform manages it in state. App Configuration
then receives `AI_GATEWAY_ENABLED` and `AI_GATEWAY_ENDPOINT` with label
`agent-lz`.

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
Orchestrator and MCP identities. Agent LZ only reads and validates the Gateway.
Its models, policies, network, telemetry and access stay with the administrator.

## Validation

1. In App Configuration, check that `AI_GATEWAY_ENABLED` is `true` and that
   `AI_GATEWAY_ENDPOINT` is the Gateway URL, both with label `agent-lz`.
2. With network isolation, resolve the Gateway hostname from a host in the VNet.
   It must return a private IP address.
3. Send a chat message. In `new` mode, query `OTelSpans` in the workload Log
   Analytics workspace for the call. See [Administration](operations.md) for the
   recorded fields.

For `401`, `403`, `404` and `429` responses, see
[Troubleshooting](troubleshooting.md).

## Rollback

Set `AI_GATEWAY_ENABLED=false` and run `azd provision`. Agent LZ restores direct
model calls first. It then removes a Gateway it created, with its private
endpoint, DNS zone and telemetry component. It never changes or deletes an
`existing` Gateway or a shared DNS zone. See [Administration](operations.md)
for the remaining role assignment cleanup.
