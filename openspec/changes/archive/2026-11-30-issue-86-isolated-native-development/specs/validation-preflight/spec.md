# Spec Delta

## MODIFIED Requirements

### Requirement: Integração ao fluxo e à revisão

As sessões de planejamento e implementação/entrega em `develop` e o revisor independente, quando exigido, SHALL usar o pré-flight da política de testes compartilhada, sem etapa, comando ou checkpoint de aprovação novos. O revisor MUST verificar que rodada focal não valeu como suíte ampla, divergências de política foram reconciliadas e falhas preexistentes foram classificadas sem aprovar suíte exigida falhando. As cópias distribuídas MUST permanecer idênticas à fonte.

#### Scenario: Distribuição sincronizada
- **WHEN** a política fonte é alterada
- **THEN** todas as cópias embarcadas nas skills e no pacote global vigente são idênticas à fonte após a sincronização
