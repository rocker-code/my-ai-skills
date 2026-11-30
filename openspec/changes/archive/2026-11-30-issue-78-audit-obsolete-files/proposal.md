# Proposal

## Why

A [issue #78](https://github.com/rocker-code/my-ai-skills/issues/78), revista no corpo às 18:02:16Z, conclui a limpeza da árvore de `main` após #85 e #86. O checkpoint já removeu dois arquivos obsoletos; falta retirar do índice as integrações locais geradas pelo OpenSpec e corrigir os consumidores que presumem que elas vêm no clone.

## What Changes

- Preservar as exclusões verificadas de `docs/images/fluxo-my-ai-skills.png` e `tests/fixtures/milestone-monitor-opencode-2.2.5.json`, os SVGs ativos, o histórico e os arquivos necessários aos consumidores atuais.
- Retirar do versionamento `.agents/` e `.claude/` na raiz e ignorar somente essas duas árvores na raiz. Preservar os bytes e a funcionalidade das skills oficiais nas cópias locais geradas.
- Manter as seis skills próprias: `create-issue`, `refine-issue`, `develop`, `solution-review`, `simplify` e `update-changelog`. Corrigir os consumidores diretamente afetados em `main`: a preparação da fixture de `develop` e a afirmação sobre Verify nos dois READMEs.
- Aplicar a decisão sobre a tarefa 2.3: checar consumidores, referências e Git; executar os checks obrigatórios e os testes existentes afetados. Os smokes ponta a ponta de invocação nativa, entrega, fila e retomada ficam fora da #78. Registrar os caminhos removidos e os checks no PR normal após Verify e Archive.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

Nenhuma. As specs vigentes separam o catálogo global das skills locais oficiais, já exigem preparação local autorizada para integração incompleta e não exigem que um clone versione os arquivos gerados. A preparação isolada de fixtures mantém as verificações existentes; a decisão da issue altera a seleção de provas desta limpeza, sem alterar requisitos de bootstrap ou de entrega. Manter o `skip_specs: true` nativo.

## Impact

Índice e ignore da raiz, dois READMEs e a preparação da fixture de `develop`. Um clone limpo continua com `openspec/config.yaml`, specs e changes e não ganha skills locais implicitamente. A distribuição global e seus pins permanecem iguais. A Wiki é um repositório separado: registrar as referências externas já quebradas, sem publicação na Wiki nesta entrega de `main`.
