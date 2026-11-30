## ADDED Requirements

### Requirement: Julgamento proporcional durante a implementação
A sessão de entrega de `develop` SHALL carregar `engineering-judgment` antes do Apply nativo e usar o escopo aprovado e evidências do sistema para decidir quais cenários tratar. A orientação MUST preservar as verificações obrigatórias e o fluxo nativo, sem criar outra etapa ou aprovação de rotina.

#### Scenario: Requisito ou risco concreto da mudança
- **WHEN** um cenário é exigido pelo aceite ou pode quebrar um comportamento suportado no fluxo afetado
- **THEN** o agente usa a menor solução suficiente e verifica o comportamento afetado

#### Scenario: Melhoria independente
- **WHEN** o agente encontra uma melhoria concreta que a entrega pode adiar com segurança
- **THEN** registra a oportunidade no handoff existente conforme a política de entrega incremental e continua o trabalho

#### Scenario: Cenário especulativo
- **WHEN** uma hipótese depende de condições sem evidência no fluxo atual e fora do escopo aprovado
- **THEN** o agente segue sem adicionar código, teste ou item de backlog para essa hipótese
