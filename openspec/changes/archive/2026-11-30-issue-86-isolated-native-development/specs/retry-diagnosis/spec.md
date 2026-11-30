# Spec Delta

## MODIFIED Requirements

### Requirement: Limite de tentativas não vira aprovação
O limite de tentativas SHALL disparar investigação, não aprovação. Um episódio ativo com última tentativa `fail` MUST permanecer não aprovado; episódio histórico progredido SHALL permanecer não aprovado, mas não bloqueia sozinho a prontidão da obrigação ativa. `blocked` SHALL referenciar bloqueio válido do mesmo episódio. Skip, asserção enfraquecida ou `passed` sem referência à última tentativa `pass` do episódio MUST ser rejeitados.

#### Scenario: Grupo pendente no handoff final
- **WHEN** a validação existente usada pela entrega em `develop` contém episódio ativo cuja última tentativa falhou
- **THEN** o verificador, no modo de handoff final, reporta o episódio como pendente ou bloqueado; a entrega em `develop` MUST parar a preparação do PR

#### Scenario: Bloqueio corretamente classificado no handoff final
- **WHEN** um episódio ativo com última tentativa falha tem resolução `blocked` referenciando bloqueio válido desse episódio
- **THEN** `--final` retorna `valid=true`, `ready=false`, `status=blocked`, `blocker_state` correspondente, nenhuma violação e exit 1; a entrega em `develop` não prossegue na preparação do PR

#### Scenario: Bloqueio de outro grupo não resolve a falha
- **WHEN** uma resolução `blocked` aponta bloqueio de outra obrigação ou episódio
- **THEN** a resolução é inválida e não libera o handoff

#### Scenario: Aprovação antiga seguida de falha
- **WHEN** `passed` referencia tentativa `pass` anterior, mas a última tentativa do episódio ativo falhou
- **THEN** a resolução é inválida e o episódio não é aprovado

#### Scenario: Episódio histórico não é aprovado pela assinatura seguinte
- **WHEN** o episódio A tem última tentativa `fail` e B é aprovado após progresso de A
- **THEN** A tem estado histórico/progredido, nunca `resolved` ou `passed`, e apenas a obrigação ativa B pode satisfazer `--final`

#### Scenario: Bloqueio antigo não aprova nem oculta falha ativa
- **WHEN** B falha após A progredir ou A volta a falhar após B
- **THEN** `--final` permanece `ready=false` até o episódio ativo passar; bloqueio válido continua não pronto

#### Scenario: Resolução por enfraquecimento
- **WHEN** um grupo é marcado resolvido por pular o teste ou enfraquecer a asserção
- **THEN** o verificador rejeita a resolução

#### Scenario: Verificação das tentativas antes de preparar o PR
- **WHEN** houve falha repetida e a entrega em `develop` reconcilia o candidato para preparar o PR
- **THEN** reutiliza o único registro de tentativas ligado às obrigações da matriz e exige `valid=true`, `ready=true` e exit 0 de `attempt-log check --final`; resultado indisponível, inválido ou não pronto impede preparar o PR
- **AND** o revisor independente, quando exigido, confere tentativas, resultado e provas referenciadas sem converter validade estrutural, bloqueio ou replanejamento pendente em aprovação
