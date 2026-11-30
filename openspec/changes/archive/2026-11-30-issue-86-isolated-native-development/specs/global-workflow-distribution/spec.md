# Spec Delta

## ADDED Requirements

### Requirement: Catálogo de seis skills próprias
A distribuição global SHALL oferecer exatamente `create-issue`, `refine-issue`, `develop`, `solution-review`, `simplify` e `update-changelog` como skills próprias. MUST manter a integração OpenSpec oficial separada e não distribuir especialistas de plataforma próprios.

#### Scenario: Instalação ou atualização de um ou dos dois CLIs
- **WHEN** a instalação ou atualização verifica OpenCode, Codex ou ambos conforme a seleção autorizada
- **THEN** cada CLI selecionado descobre as mesmas seis skills pelos caminhos gerenciados e mantém as skills oficiais do perfil local; entradas antigas comprovadamente gerenciadas são removidas e arquivos ou skills de outra origem são preservados ou tratados pelo procedimento explícito de conflito

#### Scenario: Comando de desenvolvimento ou retomada
- **WHEN** um usuário de um dos CLIs selecionados pede para cuidar de uma issue ou milestone ou retomar desenvolvimento interrompido
- **THEN** a orientação global aponta para `develop`, respeita as regras locais e não concede autorização nova nem encaminha para entradas retiradas
