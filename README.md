# AI Landing Zones

The AI Landing Zone provides an enterprise-scale production ready reference architecture with implementation (Portal, Bicep & Terraform) to deploy secure and resilient AI Apps & Agents workloads in Azure. AI Landing Zones includes an Agent Landing Zone and an AI Gateway Landing Zone. You can deploy them together or independently, according to your organization's needs.

![image](/media/AI-Landing-Zone.png)

- The AI Landing Zone is an [application landing zone](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/#platform-landing-zones-vs-application-landing-zones) meant to act as a foundation for various use cases, scenarios and patterns of AI Apps & Agents based workloads which can be deployed with or without [platform landing zone](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/#platform-landing-zones-vs-application-landing-zones).
- The IaC implementations of the AI Landing Zone i.e. Bicep and Terraform are based on [Azure Verified Modules](https://aka.ms/AVM).
- The AI Landing Zone focuses on [AI on Azure Platform](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/scenarios/ai/platform/architectures). A future version of it will cover [AI on Azure Infrastructure](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/scenarios/ai/infrastructure/cycle-cloud).
- The AI Landing Zone has been designed and tested for Azure Public Cloud but can be leveraged in the Azure Government and Sovereign Cloud.
- The AI Landing Zone is able to cover both generative and non-generative scenario per [resource selection guidance CAF AI Scenario](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/scenarios/ai/platform/resource-selection).
- Given the pace of innovation and change in AI, the AI Landing Zone may leverage services in Preview to provide an architecture with latest features.

## Reference Architectures

### Agent Landing Zone

Agent Landing Zone combines an Azure infrastructure foundation with an agent
application using native Microsoft Agent Framework Agents and Workflows.
Foundry Hosted and durable Container Apps execution have separate integrations;
custom ingestion is optional and UI product metadata has separate storage.
See the [Agent Landing Zone guide](https://azure.github.io/AI-Landing-Zones/agent-landing-zone/)
for deployment options and configuration.

#### Standalone

![Standalone Agent Landing Zone reference architecture; Application Gateway is optional and not deployed by default](docs/architecture/media/AI-Landing-Zone-without-platform.png?v=9ab090b2dd0d)

#### With Platform Hub

![Agent Landing Zone with Platform Hub reference architecture; Application Gateway is optional and not deployed by default](docs/architecture/media/AI-Landing-Zone-with-platform.png?v=b1f8cf11f239)

### AI Gateway Landing Zone

The below diagram represents the reference architecture of the AI Gateway Landing Zone which leverages APIM as AI Gateway for centrally managing and serving Foundry models.

![Agent Landing Zone with AI Gateway reference architecture; Application Gateway is optional and not deployed by default](/media/AI-Landing-Zones-APIM.png?v=e54d21a5cdd6)

## Extensible Implementations

The table represents the various reference implementations of the AI Landing Zone based on the service inventory & configuration

### Agent Landing Zone
| Type | Description |
| ----------- | ----------- |
| Infrastructure with Terraform | [Repo](https://github.com/Azure/agent-landing-zone/tree/main/infra/terraform) |
| Infrastructure with Bicep | [Repo](https://github.com/Azure/agent-landing-zone/tree/main/infra/bicep) |
| Infrastructure and agent application with azd and Bicep | [Docs](https://azure.github.io/AI-Landing-Zones/agent-landing-zone/deploy-full-stack/) |
| Infrastructure and agent application with azd and Terraform | [Docs](https://azure.github.io/AI-Landing-Zones/agent-landing-zone/deploy-terraform-full-stack/) |
| Infrastructure through the portal | [![Deploy To Azure](https://learn.microsoft.com/en-us/azure/templates/media/deploy-to-azure.svg)](https://portal.azure.com/#blade/Microsoft_Azure_CreateUIDef/CustomDeploymentBlade/uri/https%3A%2F%2Fraw.githubusercontent.com%2FAzure%2FAI-Landing-Zones%2Frefs%2Fheads%2Fportal%2Fportal%2Ftemplate.json/uiFormDefinitionUri/https%3A%2F%2Fraw.githubusercontent.com%2FAzure%2FAI-Landing-Zones%2Frefs%2Fheads%2Fportal%2Fportal%2Fform.json) |

The infrastructure implementations do not deploy the default agent application.
Use the azd full-stack guides for application integration. Bicep remains the
default provider.

### Foundry Modules (AVM)
| Type | Description |
| ----------- | ----------- |
| Terraform | [Repo](https://registry.terraform.io/modules/Azure/avm-ptn-aiml-ai-foundry/azurerm/latest) |
| Bicep | [Repo](https://github.com/Azure/bicep-registry-modules/tree/main/avm/ptn/ai-ml/ai-foundry) |

### AI Gateway Landing Zone
| Type | Description |
| ----------- | ----------- |
| Terraform | [Repo](https://aka.ms/ailz/aigateway/terraform) |
| Bicep | [Repo](https://aka.ms/ailz/apim) |

## Design Checklist

The AI Landing Zone cover the following design areas which are across the Cloud Adoption Framework and the Well-Architected Framework. In each design area there are design considertion and design recommendations to help you design a greenfield environment and assess a brown field environment using the [AI Landing Zone Checklist](https://azure.github.io/AI-Landing-Zones/architecture/design-checklist/).

![image](/media/AI-Landing-Zone-design-area-checklist.png)

Current Azure Regions that support a full ALZ deployment are:
- australiaeast
- eastus
- francecentral
- germanywestcentral
- japaneast
- koreacentral
- norwayeast
- polandcentral
- southafricanorth
- southeastasia
- spaincentral
- swedencentral
- switzerlandnorth
- uaenorth
- uksouth

This list is based on co-availability of all required services (AI Services, AI Search, Container Apps, Cosmos DB, Container Registry, App Configuration, Key Vault, and zonal Compute) in each region.  Partial deployments in regions that do not support full deployment are not supported.

## Use cases & Scenarios
The AI Landing Zone act as a foundation architecture which can be leveraged to deploy a particular AI usecase & scenario on Azure, such as the below, either with its default architecture or by extending it with additional Azure services as needed.

- Chat Using Azure AI Foundry
- Agents Using Azure AI Foundry
- Document generation
- Conversational Agent
- Build your own copilot
- Content processing
- Conversation knowledge mining
- Modernize your code

## Observability

### AZ AIOps Dashboard

The **AZ AIOps Dashboard** is an optional Azure Monitor Workbook that provides a single-pane-of-glass view of your entire Azure AI/Cognitive Services estate — request volumes, error rates, throttling, model usage, availability, and resource inventory — with no agents, no code, and no external dependencies.

It consumes the Log Analytics Workspace already provisioned by the AI Landing Zone.

| Parameter | Default |
|---|---|
| Subscription | All |
| Resource Group | All |
| Cognitive Services Resource | All |
| Log Analytics Workspace | All |
| Time Range | Last 24 hours |

**Deploy the workbook:**

[![Deploy to Azure](https://aka.ms/deploytoazurebutton)](https://portal.azure.com/#create/Microsoft.Template/uri/https%3A%2F%2Fraw.githubusercontent.com%2Fkrishna-sunkavalli%2Faz-aiops-dashboard%2Fmain%2Fworkbook%2Fazuredeploy.json)

Or deploy manually using the ARM template in [`observability/aiops-dashboard/azuredeploy.json`](./observability/aiops-dashboard/azuredeploy.json).

For details see the [AZ AIOps Dashboard repo](https://github.com/krishna-sunkavalli/az-aiops-dashboard).

## Roadmap
The AI Landing Zone is currently in preview. The roadmap for the project is available [here](https://aka.ms/ailz/roadmap).

## What's New
The latest updates to the AI Landing Zone are documented [here](https://azure.github.io/AI-Landing-Zones/whatisnew/).

## Frequently Asked Questions
The frequently asked questions about the AI Landing Zone are documented [here](https://azure.github.io/AI-Landing-Zones/architecture/faq/).

## Cloud Adoption Framework

The AI landing Zone aligns with the guidance in the [CAF AI Scenario](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/scenarios/ai/). For a holistic implementation of the AI Landing Zone, we recommend to review the [AI Checklist](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/scenarios/ai/#ai-checklists). To understand how to leverage the AI Landing Zone as part of a wider strategy, review the guidance on [AI Strategy](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/scenarios/ai/strategy). AI Landing Zone is part of the AI Ready stage in particular the [AI on Azure platforms (PaaS)](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/scenarios/ai/platform/architectures).

![image](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/scenarios/ai/images/ai-ready.svg)

## Well-Architected Framework

The AI landing Zone aligns with the guidance in the WAF AI workload. For a holistic implementation of the AI Landing Zone, we recommend to review the design methodology, principles and areas of [AI workloads on Azure](https://learn.microsoft.com/en-us/azure/well-architected/ai/).
![image](https://learn.microsoft.com/en-us/azure/well-architected/ai/images/ai-architecture-pattern.png)

## Contributing

This project welcomes contributions and suggestions.  Most contributions require you to agree to a
Contributor License Agreement (CLA) declaring that you have the right to, and actually do, grant us
the rights to use your contribution. For details, visit https://cla.opensource.microsoft.com.

When you submit a pull request, a CLA bot will automatically determine whether you need to provide
a CLA and decorate the PR appropriately (e.g., status check, comment). Simply follow the instructions
provided by the bot. You will only need to do this once across all repos using our CLA.

This project has adopted the [Microsoft Open Source Code of Conduct](https://opensource.microsoft.com/codeofconduct/).
For more information see the [Code of Conduct FAQ](https://opensource.microsoft.com/codeofconduct/faq/) or
contact [opencode@microsoft.com](mailto:opencode@microsoft.com) with any additional questions or comments.

## Trademarks

This project may contain trademarks or logos for projects, products, or services. Authorized use of Microsoft 
trademarks or logos is subject to and must follow 
[Microsoft's Trademark & Brand Guidelines](https://www.microsoft.com/en-us/legal/intellectualproperty/trademarks/usage/general).
Use of Microsoft trademarks or logos in modified versions of this project must not cause confusion or imply Microsoft sponsorship.
Any use of third-party trademarks or logos are subject to those third-party's policies.
