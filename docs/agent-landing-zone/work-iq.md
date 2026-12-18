# Work IQ

Work IQ queries the signed-in user's Microsoft 365 context, including documents,
email and meetings. A Foundry IQ `workIQ` knowledge source retrieves that
context at request time. It does not copy the Microsoft 365 corpus into a
landing-zone index or require Agent App Ingestion.

The platform supplies a source-registration template. **The native reference
application does not load the Work IQ connector settings or forward its
source-specific assertion.** This guide separates that shipped provisioning
support from the application integration you must implement and validate.

<span id="choose-an-integration"></span>
## Choose the Work IQ integration

Work IQ is available through two different Foundry integration paths. Select
the path before configuring identity or an agent.

| Integration | How the agent receives Microsoft 365 context | Support documented here |
| --- | --- | --- |
| `workIQ` knowledge source | A Foundry IQ knowledge base queries the registered remote source and returns grounding to its knowledge-base tool. | The platform source-registration path and its delegated assertion contract. |
| Work IQ MCP tool | A Foundry agent calls the standard MCP tool through a project connection. | A separate integration that the native reference application does not register or provision. See [Callable Work IQ MCP tools are a different integration](#direct-work-iq-mcp-is-different). |

The paths have different connection, authentication and runtime contracts.
A Work IQ MCP project connection does not register a `workIQ` knowledge source,
and a registered knowledge source does not attach Work IQ MCP tools to an
agent. This page's provisioning and application requirements describe the
knowledge-source path unless a section explicitly says otherwise.

<div class="runbook-diagram" markdown="1">

<div class="runbook-diagram__summary" markdown="1">

**Which Work IQ path does the application need?**

1. Use a `workIQ` knowledge source when the agent needs grounding through a
   Foundry IQ knowledge base. The platform can register the source, but the
   application must still carry the user assertion that authorizes retrieval.
2. Use a Work IQ MCP tool when the agent needs a callable Foundry tool through a
   project connection. The reference application does not register this tool
   automatically.
3. Both paths use delegated user context and require tenant enablement, billing,
   consent and compatible Microsoft 365 permissions. Neither project connection
   nor source registration creates the other integration.

</div>

[![Two Work IQ integration paths. Option 1 uses a Foundry IQ knowledge base and registered workIQ source in Azure AI Search. Option 2 calls Work IQ as a standard MCP tool through a Microsoft Foundry project connection. Both use delegated user access and require tenant setup, billing, consent and user permissions. The paths are separate integrations.](../media/runbooks/work-iq.svg?v=2f4f62b8c8a5)](../media/runbooks/work-iq.svg?v=2f4f62b8c8a5){: .runbook-diagram__image aria-label="Open full-size Work IQ integration paths diagram"}

[Open full-size diagram](../media/runbooks/work-iq.svg?v=2f4f62b8c8a5){: .runbook-diagram__open}

</div>

<span id="check-hosted-support-first"></span>
<span id="product-support-and-application-readiness"></span>
<span id="tenant-and-governance-requirements"></span>

## Before you start

Microsoft's [Work IQ knowledge-source guide](https://learn.microsoft.com/azure/search/agentic-knowledge-source-how-to-work-iq)
defines the knowledge-source preview documented on this page. The
[tenant enablement guide](https://learn.microsoft.com/microsoft-365/copilot/extensibility/work-iq/enable-work-iq)
requires usage-based billing, an Azure subscription/resource group and
assignment of querying users. It also provisions the Work IQ service principal
needed for the delegated permission to become available. Microsoft 365 Copilot
licensing does not replace that billing setup.

You need a tenant/billing administrator, an Entra administrator authorized to
grant consent and create federation, a Search source administrator, and an
application owner who can implement the credential path. Search Service
Contributor is the recommended keyless knowledge-object management role.
Private Azure resources still need permitted access to Microsoft 365 and Entra.

!!! warning "Preview and action scope"
    Work IQ can invoke capabilities that perform actions, not only retrieve
    information. Approve trusted applications/users, permissions, billing and
    data handling before a pilot. The preview has no SLA and is not recommended
    for production. Do not describe this integration as guaranteed read-only.

## How to prepare a Work IQ pilot

<span id="prepare-the-tenant"></span>
<span id="configure-the-authentication-contract"></span>
<span id="configure-authentication"></span>
<span id="authentication-contract"></span>

### 1. Prepare tenant access and federation

Initialize the environment through the [full-stack deployment guide](deploy-full-stack.md).
Enable Work IQ billing and assign pilot users. Follow the
[official Entra authentication procedure](https://learn.microsoft.com/azure/search/agentic-knowledge-source-how-to-work-iq#set-up-microsoft-entra-authentication)
for a customer-owned application exposing `access_as_user`.
The application needs delegated `WorkIQAgent.Ask` permission and administrator
consent. The application also needs a federated credential trusting Search's
managed identity.

Record the application's client ID and the federated credential's **object
ID**. Neither is the Search principal ID. Creating the source does not create
these Entra objects or grant consent. If Search does not exist yet, provision
the foundation with Work IQ disabled, establish federation using its actual
identity, then enable and reprovision the source.

### 2. Declare the source before provisioning it

In root `main.parameters.json`, merge these entries into
`parameters.additionalAppConfigurationSettings.value`. Preserve existing
host/mode entries. Values are strings; `agent-lz` is the shared label:

```json
[
  { "name": "WORK_IQ_ENABLED", "value": "true", "label": "agent-lz" },
  { "name": "WORK_IQ_KNOWLEDGE_SOURCE_NAME", "value": "work-iq-pilot", "label": "agent-lz" }
]
```

These are source-setup keys, not native capability switches. Their defaults
are `false` and an empty source name. There is no declared environment mapping
for those two keys; setting same-named `azd` variables alone does not publish
them. Both providers publish explicit additional settings before Search setup.
See [Application settings](application-settings.md) for ownership and effective values.

The following nonsecret identity inputs have an explicit deployment environment
publication path:

```bash
azd env set WORK_IQ_APPLICATION_ID "<work-iq-app-client-id>"
azd env set WORK_IQ_FEDERATED_CREDENTIAL_ID "<federated-credential-object-id>"
azd env set FOUNDRY_IQ_API_VERSION "2026-08-01-preview"
```

Set `WORK_IQ_TENANT_ID` only when the app is in another tenant; it is also a
published nonsecret UUID. Retain `RETRIEVAL_BACKEND=foundry_iq`. The template
uses `workIQParameters.entraAppAuthentication`; the default Blob API
`2026-05-01-preview` is incompatible with this implemented source contract.

### 3. Provision and inspect the knowledge objects

1. Run `azd provision` through the selected deployment guide after the
   identity inputs and source declaration are ready.
2. In Search, inspect the source's app/federation values and its reference
   in the intended knowledge base. Confirm the names are distinct from other
   sources.

Missing bindings, incompatible API settings or unverified Work IQ consent fail
setup rather than silently dropping the source.

Platform setup reconciles its named sources and knowledge base. Later
provisioning can overwrite manual edits. Use reviewed template changes for
platform-owned objects, or separate names and explicit ownership for
operator-managed objects. Neither provider provisions Microsoft 365 billing,
user assignment or consent.

### 4. Implement the application credential and retrieval path

For this knowledge-source path, use the knowledge-base Toolbox integration or
explicitly integrate the direct connector.
[Foundry IQ](foundry-iq.md#native-tools-and-the-accelerator-boundary) explains
why the generated `CognitiveSearch` connection is not the native `RemoteTool`
MCP connection. The native reference application consumes the knowledge base;
it does not automatically consume a separate Work IQ MCP project connection.
Merely enabling `FOUNDRY_IQ_ENABLED` does not implement Work IQ user
delegation.

For the direct-connector recipe, the application must obtain and validate the
original user assertion for the Work IQ app, including `access_as_user`.
It must forward that assertion to the connector in trusted invocation context.
The connector sends the raw assertion in
`x-ms-query-work-iq-source-authorization`. It must not be a Search-audience
token or a workload managed-identity token.

The available UI helper/connector code defines
`x-client-work-iq-assertion`, but the native Responses UI does not call that
helper. Native `ToolIdentity` carries no Work IQ assertion. You must implement
the missing acquisition/forwarding/invocation wiring, or configure and prove
the equivalent native service connection contract. Do not put assertions in
prompts, tool arguments, saved history, checkpoints or logs.

When reusing the UI helper, `WORK_IQ_APPLICATION_ID` must match
`OAUTH_AZURE_AD_CLIENT_ID`, and the optional Work IQ tenant must match the UI's
OAuth tenant. The helper does not exchange an assertion for a separate Work IQ
app. Any confidential OBO client secret stays server-side as a Key Vault
reference; follow [Sign-in & access](application-auth.md).

Publish/deploy the custom integration only after registration, consent and
federation are verified. Source/identity/binding changes require the matching
setup and application redeployment, not just provider refresh. For a direct
connector, `FOUNDRY_IQ_MAX_RUNTIME_SECONDS` defaults to `120`; that setting is
not loaded by native MCP tool composition.

<span id="verify-before-connecting-users"></span>
<span id="diagnose-or-back-out"></span>

<span id="acceptance-and-recovery"></span>

## Verify and recover

Use a known Microsoft 365 document and two pilot accounts with different
permissions. The allowed user must receive the expected answer and source
reference. The denied user's retrieved content and citations must exclude the
document. Missing/expired/wrong-audience assertions must fail, not retry under
the workload identity. Concurrent sessions must not share credentials or content.

Verify actual source activity, not just provisioning or container health.
Source omission is not successful Work IQ grounding. A Foundry call ID does
not substitute for the source's required user assertion. Record application
version, knowledge-base/source names and nonsecret correlation IDs without
logging tokens or Microsoft 365 content.

Recovery restores the prior compatible publication/settings and removes only
the pilot source reference. Do not delete shared tenant objects or other
knowledge sources. Revoking pilot-only consent, assignments and federation
requires the relevant administrator's separate approval.

<span id="direct-work-iq-mcp-is-different"></span>

## Callable Work IQ MCP tools are a different integration

The [Work IQ MCP product](https://learn.microsoft.com/microsoft-365/copilot/extensibility/work-iq/mcp/overview)
exposes callable tools, not this `workIQ` knowledge source. The
[Foundry connection quickstart](https://learn.microsoft.com/microsoft-365/copilot/extensibility/work-iq/mcp/quickstart/foundry)
uses the Work IQ MCP endpoint in a Foundry project connection, delegated OAuth,
the `WorkIQAgent.Ask` permission and an OAuth redirect URI.

The connection is then added to a portal-managed Foundry agent or toolbox.
Review the live
connection schema, available tools and approval behavior in the official guide;
do not copy those portal choices into application settings.

That connection is not created by Agent App MCP Server and does not
automatically attach its tools to this reference application's code-defined
Agent or Workflow. A portal-managed Prompt Agent does not replace the
application's registered tool list.

To adopt Work IQ MCP here, follow
[How to add another Foundry tool](agent-tools.md#how-to-add-another-foundry-tool):
verify the selected host and SDK, provision the project connection and
authorization, then change and publish the orchestrator's tool composition.
Validate delegated consent, real tool calls, source permissions, timeouts and
tool approval behavior before enabling it.

Use the [Foundry Work IQ tool guidance](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/work-iq)
to distinguish the standard MCP path from the separate built-in A2A preview
tool. Neither path replaces the tenant billing, consent or user-permission
requirements documented for Work IQ.
