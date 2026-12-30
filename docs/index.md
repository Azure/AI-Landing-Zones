---
template: home.html
description: Azure reference architectures and deployable foundations for AI applications and agents.
hide:
  - toc
---

<svg class="home-sr-only" aria-hidden="true"><symbol id="home-arrow" viewBox="0 0 24 24"><path d="M5 12h14m-5-5 5 5-5 5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></symbol><symbol id="home-chevron" viewBox="0 0 24 24"><path d="m6 9 6 6 6-6" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></symbol></svg>

<section class="hero" id="top" markdown="1">

<div class="ignite-announce" id="ignite-2026">
<a class="ignite-pill" href="https://www.youtube.com/watch?v=YCsWHd7VDOk" data-ignite-video="https://www.youtube-nocookie.com/embed/YCsWHd7VDOk?autoplay=1&amp;rel=0"><span class="ignite-pill__play" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M9 7.2v9.6c0 .8.9 1.3 1.6.8l7.3-4.8c.6-.4.6-1.2 0-1.6L10.6 6.4C9.9 5.9 9 6.4 9 7.2z" fill="currentColor"/></svg></span> <span class="ignite-pill__event">Ignite 2026</span> <span class="ignite-pill__title">Production-ready Microsoft Foundry agents with Azure AI Landing Zones</span> <span class="ignite-pill__cta">Watch the session</span> <svg class="ignite-pill__arrow" aria-hidden="true"><use href="#home-arrow"/></svg></a>
<dialog class="ignite-video" aria-labelledby="ignite-video-title">
<div class="ignite-video__bar"><button class="ignite-video__close" type="button" data-ignite-close autofocus aria-label="Close video"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 6 12 12M18 6 6 18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg></button></div>
<div class="ignite-video__card">
<div class="ignite-video__frame"></div>
<div class="ignite-video__caption">
<div class="ignite-video__heading">
<p class="ignite-video__eyebrow">Microsoft Ignite 2026 <span aria-hidden="true">&middot;</span> BRK284</p>
<h2 id="ignite-video-title">Production-ready Microsoft Foundry agents with Azure AI Landing Zones</h2>
</div>
<p class="ignite-video__links"><a href="https://ignite.microsoft.com/en-US/sessions/BRK284" target="_blank" rel="noopener">Session details<span class="home-sr-only"> (opens in a new tab)</span><svg aria-hidden="true"><use href="#home-arrow"/></svg></a><a href="https://www.youtube.com/watch?v=YCsWHd7VDOk" target="_blank" rel="noopener">Watch on YouTube<span class="home-sr-only"> (opens in a new tab)</span><svg aria-hidden="true"><use href="#home-arrow"/></svg></a></p>
</div>
</div>
</dialog>
</div>

# Build AI.<span>On solid ground.</span> { #ai-landing-zones }

Reference architectures and deployable Azure foundations for your AI applications and agents.

<div class="actions">
<a class="home-button home-button--primary" href="#implementations">Deploy AI Landing Zone <svg aria-hidden="true"><use href="#home-arrow"/></svg></a>
<a class="home-button" href="#reference-architectures">Explore the architectures <svg aria-hidden="true"><use href="#home-arrow"/></svg></a>
</div>

<p class="foundation-note">Bicep and Terraform &nbsp;&middot;&nbsp; Built on <a href="https://aka.ms/AVM">Azure Verified Modules</a></p>

</section>

<section class="section" markdown="1">

## Choose your landing zone. { #choose-your-path }

<div class="paths" markdown="1">
<div class="path" markdown="1">
<span class="home-anchor" id="architecture"></span>
<h3 id="agent-landing-zone">Agent Landing Zone</h3>
<p>An Azure foundation for AI applications and agents, with a default application built on Microsoft Foundry.</p>
<div class="path-links" markdown="span">
[Get started](agent-landing-zone/get-started.md){ .text-link }
[Documentation](agent-landing-zone/index.md){ .text-link }
[GitHub repository](https://github.com/Azure/agent-landing-zone){ .text-link }
</div>
</div>
<div class="path" markdown="1">
<h3 id="ai-gateway-landing-zone">AI Gateway Landing Zone</h3>
<p>Shared model access for AI applications and agents, using Azure API Management.</p>
<div class="path-links" markdown="span">
[Documentation](ai-gateway-landing-zone/index.md){ .text-link }
[GitHub (Bicep)](https://github.com/Azure-Samples/ai-hub-gateway-solution-accelerator){ .text-link }
[GitHub (Terraform)](https://github.com/Azure/terraform-ai-gateway-landing-zone){ .text-link }
</div>
</div>
</div>

<details class="home-disclosure overview-diagram">
<summary>How the landing zones connect <svg aria-hidden="true"><use href="#home-chevron"/></svg></summary>
<figure>
<img src="https://raw.githubusercontent.com/Azure/AI-Landing-Zones/main/media/AI-Landing-Zone.png" alt="AI Gateway Landing Zone centralizes models as a hub; Agent Landing Zone provides a workload spoke for agents. They can be used together or independently." width="1321" height="743" loading="lazy">
<figcaption>Use either landing zone independently, or combine them. <a href="https://raw.githubusercontent.com/Azure/AI-Landing-Zones/main/media/AI-Landing-Zone.png">Open the original diagram</a>.</figcaption>
</figure>
</details>

</section>

<section class="section" markdown="1">

## Reference architectures. { #reference-architectures }

Explore Agent Landing Zone, integrated with an external AI Gateway Landing Zone, or on its own.

<div class="architecture-workbench" data-home-tabs markdown="1">
<div class="home-tabs" role="tablist" aria-label="Reference architecture" hidden>
<button type="button" role="tab" id="tab-hub" aria-selected="true" aria-controls="architecture-hub">Agent Landing Zone</button>
<button type="button" role="tab" id="tab-gateway" aria-selected="false" aria-controls="architecture-gateway" tabindex="-1">External AI Gateway</button>
<button type="button" role="tab" id="tab-standalone" aria-selected="false" aria-controls="architecture-standalone" tabindex="-1">Standalone</button>
</div>

<div id="architecture-hub" class="architecture-panel" role="tabpanel" aria-labelledby="tab-hub" tabindex="0" markdown="1">
<div class="home-anchor" id="with-platform-hub"></div>
<h3 class="home-panel-title" id="platform-hub-panel-title">Agent Landing Zone</h3>

Agent Landing Zone connects to a platform that provides shared connectivity, DNS and egress services.

<figure class="architecture-figure" markdown="1">
![Agent Landing Zone reference architecture; Application Gateway is optional and not deployed by default](architecture/media/AI-Landing-Zone-with-platform.png?v=6e990004ec95){ width=6400 height=3880 loading=lazy }
<figcaption markdown="block">
[Enlarge the Agent Landing Zone diagram](architecture/media/AI-Landing-Zone-with-platform.png?v=6e990004ec95)

Resource selection and reuse depend on your implementation and settings. Application Gateway is optional and not deployed by default. This reference shows the default hosted application without application Cosmos DB or its private endpoint; Foundry Agent Service's separate backing resources are retained.
</figcaption>
</figure>
</div>

<div id="architecture-gateway" class="architecture-panel" role="tabpanel" aria-labelledby="tab-gateway" tabindex="0" markdown="1">
<h3 class="home-panel-title">Agent Landing Zone with an external AI Gateway</h3>

Combine many Agent Landing Zones as spokes for agents with an external AI Gateway Landing Zone as hub for models. It uses API Management, based on the Citadel Governance Hub, and has its own deployment and connectivity requirements. Agent Landing Zone does not provision it. For the optional Gateway that Agent Landing Zone deploys, see [Native AI Gateway](agent-landing-zone/native-ai-gateway.md).

<figure class="architecture-figure" markdown="1">
![Agent Landing Zone with an external AI Gateway Landing Zone on API Management; Application Gateway is optional and not deployed by default](architecture/media/AI-Landing-Zones-APIM.png?v=e54d21a5cdd6){ width=6400 height=5867 loading=lazy }
<figcaption markdown="block">
[Enlarge the external AI Gateway diagram](architecture/media/AI-Landing-Zones-APIM.png?v=e54d21a5cdd6)

Resource selection and reuse depend on your implementation and settings. Application Gateway is optional and not deployed by default. The Agent Landing Zone portion shows the default hosted application without application Cosmos DB or its private endpoint; Foundry Agent Service's separate backing resources are retained. The API Management gateway shown is external and deployed separately. It is not the native AI Gateway.
</figcaption>
</figure>
</div>

<div id="architecture-standalone" class="architecture-panel" role="tabpanel" aria-labelledby="tab-standalone" tabindex="0" markdown="1">
<div class="home-anchor" id="standalone"></div>
<h3 class="home-panel-title" id="standalone-panel-title">Standalone Agent Landing Zone</h3>

Deploy an independent environment where your team manages the network, without a shared platform hub.

<figure class="architecture-figure" markdown="1">
![Standalone Agent Landing Zone reference architecture; Application Gateway is optional and not deployed by default](architecture/media/AI-Landing-Zone-without-platform.png?v=8698814edeb5){ width=6400 height=4004 loading=lazy }
<figcaption markdown="block">
[Enlarge the standalone diagram](architecture/media/AI-Landing-Zone-without-platform.png?v=8698814edeb5)

Resource selection and reuse depend on your implementation and settings. Application Gateway is optional and not deployed by default. This reference shows the default hosted application without application Cosmos DB or its private endpoint; Foundry Agent Service's separate backing resources are retained.
</figcaption>
</figure>
</div>

<p class="architecture-source" markdown="span">[:octicons-download-16: Download the editable diagrams](architecture/media/AI-Landing-Zones-reference-architectures.drawio){ download }</p>
</div>

[Choose your deployment approach :octicons-arrow-right-24:](agent-landing-zone/planning.md){ .text-link }

</section>

<section class="section" markdown="1">
<span class="home-anchor" id="implementation"></span>
<span class="home-anchor" id="extensible-implementations"></span>
<span class="home-anchor" id="agent-landing-zone_1"></span>
<span class="home-anchor" id="ai-gateway-landing-zone_1"></span>

## Choose your implementation. { #implementations }

<table class="implementation-table" role="table" markdown="1">
<caption class="home-sr-only">Implementation guides and modules for Bicep and Terraform</caption>
<thead role="rowgroup"><tr role="row"><th scope="col" role="columnheader">Implementation</th><th scope="col" role="columnheader">Bicep</th><th scope="col" role="columnheader">Terraform</th></tr></thead>
<tbody role="rowgroup" markdown="1">
<tr role="row" markdown="1">
<th scope="row" role="rowheader">Agent Landing Zone</th>
<td role="cell" data-label="Bicep" markdown="block">[Get started: Deploy your first agent application](agent-landing-zone/get-started.md)

[Full-stack deployment guide](agent-landing-zone/deploy-full-stack.md)

[Infrastructure only](agent-landing-zone/deploy-infra-only.md)</td>
<td role="cell" data-label="Terraform" markdown="block">[Full-stack deployment guide](agent-landing-zone/deploy-terraform-full-stack.md)

[Infrastructure only](agent-landing-zone/deploy-terraform-infra-only.md)</td>
</tr>
<tr role="row" id="gateway-implementation" markdown="1">
<th scope="row" role="rowheader">AI Gateway Landing Zone</th>
<td role="cell" data-label="Bicep" markdown="span">[View implementation](https://aka.ms/ailz/apim)</td>
<td role="cell" data-label="Terraform" markdown="span">[View implementation](https://aka.ms/ailz/aigateway/terraform)</td>
</tr>
<tr role="row" markdown="1">
<th scope="row" role="rowheader" id="foundry-modules">Foundry AVM modules</th>
<td role="cell" data-label="Bicep" markdown="span">[Explore the module](https://github.com/Azure/bicep-registry-modules/tree/main/avm/ptn/ai-ml/ai-foundry)</td>
<td role="cell" data-label="Terraform" markdown="span">[Explore the module](https://registry.terraform.io/modules/Azure/avm-ptn-aiml-ai-foundry/azurerm/latest)</td>
</tr>
</tbody>
</table>

<p class="portal-option">Prefer Azure Portal? <a href="https://portal.azure.com/#blade/Microsoft_Azure_CreateUIDef/CustomDeploymentBlade/uri/https%3A%2F%2Fraw.githubusercontent.com%2FAzure%2FAI-Landing-Zones%2Frefs%2Fheads%2Fportal%2Fportal%2Ftemplate.json/uiFormDefinitionUri/https%3A%2F%2Fraw.githubusercontent.com%2FAzure%2FAI-Landing-Zones%2Frefs%2Fheads%2Fportal%2Fportal%2Fform.json">Open the Agent Landing Zone deployment</a>.</p>
<p class="notice">Designed and tested for Azure public cloud. Validate government and sovereign deployments separately. Some included services may be in preview.</p>
<details class="home-disclosure" markdown="1">
<summary>Additional implementation references <svg aria-hidden="true"><use href="#home-chevron"/></svg></summary>

The [Bicep implementation](https://aka.ms/agenlz) and [Agent Landing Zone Terraform reference](agent-landing-zone/terraform.md) provide additional implementation details. The [shared AI Landing Zone Terraform foundation reference](terraform/index.md) is separate from Agent Landing Zone's integrated application lifecycle.

</details>
</section>

<section class="section" markdown="1">
<span class="home-anchor" id="workloads"></span>
<span class="home-anchor" id="use-cases-scenarios"></span>

## What will you build? { #use-cases }

<div class="use-case"><h3>Knowledge assistants</h3><p>Help employees find answers in organizational policies, procedures and technical documentation.</p></div>
<div class="use-case"><h3>Document processing</h3><p>Extract, classify and summarize information from invoices, contracts and reports.</p></div>
<div class="use-case"><h3>Business process agents</h3><p>Coordinate tasks across business systems, such as service requests and approval workflows.</p></div>

</section>

<section class="section" markdown="1">
<span class="home-anchor" id="design-and-resources"></span>
<div class="guidance-layout" markdown="1">
<header markdown="1">

## Design guidance. { #design-guidance }

Checklist and architecture guidance for your Azure environment.
</header>
<div class="resources" markdown="1">
<span class="home-anchor" id="design-checklist"></span>
<span class="home-anchor" id="design-areas"></span>
<p markdown="span">[**Design checklist** <small>Review identity, networking, data, operations and other design areas.</small> :octicons-arrow-right-24:](architecture/design-checklist.md)</p>
<p id="cloud-adoption-framework" markdown="span">[**Cloud Adoption Framework** <small>Plan AI adoption, from strategy to operations.</small> :octicons-arrow-right-24:](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/scenarios/ai/)</p>
<p id="well-architected-framework" markdown="span">[**Well-Architected Framework** <small>Evaluate AI workload quality and architectural trade-offs.</small> :octicons-arrow-right-24:](https://learn.microsoft.com/en-us/azure/well-architected/ai/)</p>
</div>
</div>

<details class="home-disclosure supporting-diagrams">
<summary>Supporting diagrams <svg aria-hidden="true"><use href="#home-chevron"/></svg></summary>
<div data-home-tabs>
<div class="home-tabs" role="tablist" aria-label="Supporting diagram" hidden>
<button type="button" role="tab" id="tab-design" aria-selected="true" aria-controls="diagram-design">Design areas</button>
<button type="button" role="tab" id="tab-caf" aria-selected="false" aria-controls="diagram-caf" tabindex="-1">CAF</button>
<button type="button" role="tab" id="tab-waf" aria-selected="false" aria-controls="diagram-waf" tabindex="-1">WAF</button>
</div>
<div id="diagram-design" role="tabpanel" aria-labelledby="tab-design" tabindex="0"><h3 class="home-panel-title" id="diagram-design-title">Design areas</h3><figure><img src="https://raw.githubusercontent.com/Azure/AI-Landing-Zones/main/media/AI-Landing-Zone-design-area-checklist.png" alt="AI Landing Zone design areas" width="1013" height="590" loading="lazy"><figcaption><a href="https://raw.githubusercontent.com/Azure/AI-Landing-Zones/main/media/AI-Landing-Zone-design-area-checklist.png">Open the original design areas diagram</a></figcaption></figure></div>
<div id="diagram-caf" role="tabpanel" aria-labelledby="tab-caf" tabindex="0"><h3 class="home-panel-title" id="diagram-caf-title">Cloud Adoption Framework</h3><figure><img src="https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/scenarios/ai/images/ai-ready.svg" alt="Cloud Adoption Framework AI Ready guidance" width="4681" height="906" loading="lazy"><figcaption><a href="https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/scenarios/ai/images/ai-ready.svg">Open the original Cloud Adoption Framework diagram</a></figcaption></figure></div>
<div id="diagram-waf" role="tabpanel" aria-labelledby="tab-waf" tabindex="0"><h3 class="home-panel-title" id="diagram-waf-title">Well-Architected Framework</h3><figure><img src="https://learn.microsoft.com/en-us/azure/well-architected/ai/images/ai-architecture-pattern.png" alt="Well-Architected Framework AI architecture patterns" width="1957" height="779" loading="lazy"><figcaption><a href="https://learn.microsoft.com/en-us/azure/well-architected/ai/images/ai-architecture-pattern.png">Open the original Well-Architected Framework diagram</a></figcaption></figure></div>
</div>
</details>

<details class="home-disclosure" markdown="1">
<summary>More Azure guidance <svg aria-hidden="true"><use href="#home-chevron"/></svg></summary>

Start with the [CAF AI Scenario](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/scenarios/ai/), [AI adoption steps](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/scenarios/ai/#5-how-to-adopt-ai), and [AI strategy](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/scenarios/ai/strategy). For generative and non-generative workloads, consult [AI on Azure Platform](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/scenarios/ai/platform/architectures) and the [resource selection guidance](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/scenarios/ai/platform/resource-selection). For infrastructure-based AI workloads, see [AI on Azure Infrastructure](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ai/infrastructure/ai-azure-infrastructure).

AI Landing Zones provides [workload landing zone](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/) reference architectures and deployable implementations.

</details>

<details class="home-disclosure home-project-notes" markdown="1">
<summary>Project and legal information <svg aria-hidden="true"><use href="#home-chevron"/></svg></summary>
<span class="home-anchor" id="whats-new"></span>
<span class="home-anchor" id="frequently-asked-questions"></span>
<h3 id="roadmap">Roadmap</h3>

AI Landing Zones continues to evolve with new Azure capabilities and workload requirements. Explore the [project roadmap](https://aka.ms/ailz/roadmap) to follow planned improvements and upcoming work across the reference architectures and implementations.

<h3 id="contributing">Contributing</h3>

This project welcomes contributions and suggestions. Most contributions require you to agree to a Contributor License Agreement (CLA) declaring that you have the right to, and actually do, grant us the rights to use your contribution. For details, visit https://cla.opensource.microsoft.com.

When you submit a pull request, a CLA bot will automatically determine whether you need to provide a CLA and decorate the PR appropriately (e.g., status check, comment). Simply follow the instructions provided by the bot. You will only need to do this once across all repos using our CLA.

This project has adopted the [Microsoft Open Source Code of Conduct](https://opensource.microsoft.com/codeofconduct/). For more information see the [Code of Conduct FAQ](https://opensource.microsoft.com/codeofconduct/faq/) or contact [opencode@microsoft.com](mailto:opencode@microsoft.com) with any additional questions or comments.

<h3 id="trademarks">Trademarks</h3>

This project may contain trademarks or logos for projects, products, or services. Authorized use of Microsoft trademarks or logos is subject to and must follow [Microsoft's Trademark & Brand Guidelines](https://www.microsoft.com/en-us/legal/intellectualproperty/trademarks/usage/general). Use of Microsoft trademarks or logos in modified versions of this project must not cause confusion or imply Microsoft sponsorship. Any use of third-party trademarks or logos are subject to those third-party's policies.

</details>
</section>

<footer class="home-footer">
<div><a class="home-footer-brand" href="#top">AI Landing Zones</a><p class="home-copyright">&copy; 2026 Azure AI Landing Zones</p></div>
<nav class="home-footer-links" aria-label="Project resources"><a href="https://aka.ms/ailz/roadmap">Roadmap</a><a href="#contributing">Contributing</a><a href="#trademarks">Trademarks</a><a href="https://github.com/Azure/AI-Landing-Zones">GitHub</a></nav>
</footer>
