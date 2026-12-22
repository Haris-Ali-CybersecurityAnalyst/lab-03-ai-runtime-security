// Custom table and direct-ingestion rule for AI security events.
param location string = resourceGroup().location
param workspaceName string

@description('Principal ID of the managed identity that runs the gateway.')
param gatewayPrincipalId string

var columns = [
  { name: 'TimeGenerated', type: 'datetime' }
  { name: 'EventId', type: 'string' }
  { name: 'UserName', type: 'string' }
  { name: 'Decision', type: 'string' }
  { name: 'Reason', type: 'string' }
  { name: 'PromptSha256', type: 'string' }
  { name: 'DocumentCount', type: 'int' }
]

resource workspace 'Microsoft.OperationalInsights/workspaces@2023-09-01' existing = {
  name: workspaceName
}

resource table 'Microsoft.OperationalInsights/workspaces/tables@2023-09-01' = {
  parent: workspace
  name: 'AISecurityEvents_CL'
  properties: {
    retentionInDays: 30
    schema: { name: 'AISecurityEvents_CL', columns: columns }
  }
}

resource rule 'Microsoft.Insights/dataCollectionRules@2023-03-11' = {
  name: 'ai-security-events-dcr'
  location: location
  kind: 'Direct'
  dependsOn: [table]
  properties: {
    streamDeclarations: { 'Custom-AISecurityEvents_CL': { columns: columns } }
    destinations: { logAnalytics: [{ name: 'sentinel', workspaceResourceId: workspace.id }] }
    dataFlows: [
      {
        streams: ['Custom-AISecurityEvents_CL']
        destinations: ['sentinel']
        transformKql: 'source'
        outputStream: 'Custom-AISecurityEvents_CL'
      }
    ]
  }
}

// Monitoring Metrics Publisher, scoped to this one rule.
var publisher = '3913510d-42f4-4e42-8a64-420c390055eb'

resource grant 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  scope: rule
  name: guid(rule.id, gatewayPrincipalId, publisher)
  properties: {
    principalId: gatewayPrincipalId
    principalType: 'ServicePrincipal'
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', publisher)
  }
}

output immutableId string = rule.properties.immutableId
output ingestionEndpoint string = rule.properties.endpoints.logsIngestion
