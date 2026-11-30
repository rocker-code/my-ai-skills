# cli-issue-authoring Specification

## Purpose
Garantir que pedidos naturais de autoria no Web e no CLI produzam issues verificáveis com um padrão compartilhado e preservem o ciclo de implementação.

## Requirements

### Requirement: Autoria CLI com padrão compartilhado
Web e CLI SHALL usar as skills `create-issue` e `refine-issue` e aplicar um único padrão de autoria voltado a um agente que recebe a issue em uma sessão nova.

#### Scenario: Pedido natural de criação no CLI
- **WHEN** o usuário pede para criar uma issue no CLI
- **THEN** a issue apresenta contexto, comportamento, escopo, decisões, dependências aplicáveis, critérios observáveis e cenários proporcionais ao risco
- **AND** uma issue simples pode agrupar itens e omitir seções sem conteúdo aplicável
- **AND** um contrato, system design, wireframe, design aprovado ou i18n aplicável permanece explícito

#### Scenario: Pedido natural de criação no Web
- **WHEN** o usuário pede para criar a mesma issue no Web
- **THEN** o agente segue o mesmo padrão de comportamento, aceite e cenários usado no CLI

#### Scenario: Refinamento pontual
- **WHEN** o usuário pede uma revisão pontual de issue
- **THEN** o agente atualiza os pontos afetados e preserva decisões e conteúdo fora do escopo

### Requirement: Compatibilidade e limite de execução
A autoria SHALL encerrar no backlog, usar acesso GitHub autorizado para publicar, verificar a alteração e relatar lacunas de acesso ou evidência.

#### Scenario: Migração de instruções sem mudar o Web
- **WHEN** a distribuição é atualizada e o projeto Web consulta as instruções vigentes
- **THEN** existem duas entradas de autoria e a configuração Web referencia essas mesmas entradas
- **AND** pedidos de execução continuam no fluxo existente, com Explore e Propose responsáveis pelo planejamento da solução

#### Scenario: Integração de escrita indisponível
- **WHEN** o usuário solicita publicação e o agente não tem acesso autorizado de escrita
- **THEN** o agente entrega um rascunho e informa que a publicação não ocorreu

### Requirement: Referências portáveis
As skills de autoria SHALL receber cópias geradas das referências necessárias quando distribuídas isoladamente.

#### Scenario: Sincronização repetida
- **WHEN** as referências são geradas duas vezes
- **THEN** correspondem às fontes oficiais e a segunda execução não produz diferenças
