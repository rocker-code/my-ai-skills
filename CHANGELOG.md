# Changelog

## Não lançado

### Corrigido

- A orientação do `develop` passa a reaproveitar execuções e esperas pendentes nas reativações, priorizar notificações nativas e evitar consultas, observadores e mensagens de progresso redundantes, sem alterar o goal ou o ciclo de vida do agente.

## [0.2.0] - 2026-11-30

### Adicionado

- A skill `engineering-judgment` orienta a implementação no `develop`: cobre requisitos e riscos concretos, registra melhorias independentes e descarta cenários especulativos. [#89](https://github.com/rocker-code/my-ai-skills/pull/89)

### Alterado

- A skill `develop` passa a coordenar planejamento e entrega em sessões nativas separadas no OpenCode e no Codex, com retomada pelo SHA verificado e fila sequencial. A revisão de solução entra antes de Propose, e a entrega exige a suíte local no HEAD final. [#86](https://github.com/rocker-code/my-ai-skills/issues/86), [#95](https://github.com/rocker-code/my-ai-skills/pull/95)

- As skills `create-issue` e `refine-issue` passam a atender Web e CLI com um único padrão de autoria. Projetos Web existentes precisam atualizar o bloco de instruções do README. [#85](https://github.com/rocker-code/my-ai-skills/issues/85)

- Instalação e atualização usam o mesmo comando, `npx skills add rocker-code/my-ai-skills -g -a opencode -a codex -s '*'`, em substituição aos instaladores próprios. As skills oficiais do OpenSpec continuam sendo instaladas pelo perfil nativo do projeto. [#93](https://github.com/rocker-code/my-ai-skills/pull/93)

- Protocolos e modelos são distribuídos dentro das skills que os usam. Os helpers do `develop`, incluindo `worktree-reservation` e `workflow-evidence`, passam a ser executados com Python a partir de `scripts/` na pasta da skill instalada. [#93](https://github.com/rocker-code/my-ai-skills/pull/93), [#94](https://github.com/rocker-code/my-ai-skills/pull/94), [#95](https://github.com/rocker-code/my-ai-skills/pull/95)

- A configuração, as especificações e os artefatos do OpenSpec neste repositório passam a usar inglês. [#92](https://github.com/rocker-code/my-ai-skills/pull/92)

- O resumo de validação passa para a descrição do PR, com o SHA testado, os resultados e, quando disponíveis, os IDs de evidência e links das verificações. `workflow-evidence` deixa de publicar comentários; comentários históricos podem ser consultados para verificação. [#96](https://github.com/rocker-code/my-ai-skills/pull/96)

### Removido

- As integrações locais do OpenSpec deixam de vir versionadas no clone. Se as skills estiverem ausentes após clonar ou atualizar o repositório, gere-as pelo OpenSpec no perfil local autorizado. [#78](https://github.com/rocker-code/my-ai-skills/issues/78)

- A proposta antiga de retomada segura no OpenCode ([#61](https://github.com/rocker-code/my-ai-skills/issues/61)) foi retirada da lista de mudanças ativas. [#93](https://github.com/rocker-code/my-ai-skills/pull/93)

## [0.1.0] - 2026-11-27

Primeira versão de desenvolvimento, sem promessa de API estável. Consolida o conteúdo integrado em `main` até a PR [#83](https://github.com/rocker-code/my-ai-skills/pull/83).

### Corrigido

- Inspeção Codex interpreta TOML completo com Tomli 2.5.0 incorporado e licenciado em Python 3.10+, sem pacote ambiente ou download extra. Regras canônicas desabilitadas são reconhecidas independentemente da grafia; configuração inválida bloqueia sem expor valores nem alterar config/auth ou a instalação anterior. Novo par imutável instalador/launcher cobre todos os bytes da dependência. [#77](https://github.com/rocker-code/my-ai-skills/issues/77)

### Adicionado

- Integração global nativa Codex CLI e coexistência com OpenCode usando a mesma fonte canônica, links/paths próprios, ownership verificável e atualização transacional; instalação inicial exige `--agent` explícito e atualizações preservam ou ampliam a seleção. Smokes isolados distinguem execução nativa de backend GitHub fixture, sem restaurar plugin pessoal ou comentários operacionais. [#77](https://github.com/rocker-code/my-ai-skills/issues/77)

- Comando global `worktree-reservation` com detecção segura da raiz do checkout mesmo sob variáveis Git herdadas, resumo operacional com recibos de execução e `--json` para automação; a instalação protege comandos existentes, preserva caminhos com metacaracteres e acompanha a versão ativa pelo instalador público verificado. [#69](https://github.com/rocker-code/my-ai-skills/issues/69)

- Retomada segura de issues e milestones em uma nova sessão OpenCode com `resume-workflow`, reconhecimento de solicitações naturais de continuação e reconciliação dos checkpoints existentes antes de qualquer escrita.

- Geração e atualização de changelogs com a skill `update-changelog`, incluindo criação do arquivo quando ausente e preservação do histórico.

### Alterado

- Removidos os comandos de métricas/eventos do workflow e suas dependências; progresso e retomada usam fontes existentes sem analytics ou comentários operacionais. Histórico e provas de testes/posse preservados. [#76](https://github.com/rocker-code/my-ai-skills/issues/76)

- Ciclo nativo OpenSpec com Verify, simplify opcional e revisão reutilizável por HEAD; retirados gates duplicados, comentários operacionais e Kaizen obrigatório. [#75](https://github.com/rocker-code/my-ai-skills/issues/75)

- O workflow mantém os sandboxes M2T de integração e GraphQL vinculados à worktree entre planejamento, Apply e revisão; no encerramento após entrega e kaizen, limpa apenas seleções comprovadamente próprias antes de remover o checkout, preservando caches compartilhados e recursos de outros trabalhos. [#70](https://github.com/rocker-code/my-ai-skills/issues/70)

- A preparação de PR registra mudanças relevantes em Não lançado; a preparação de release consolida apenas as entradas incluídas na versão antes da validação final.

- A integração OpenSpec usa as skills nativas da versão 2.0 em vez de exigir comandos `/opsx-*` legados. Projetos existentes precisam de inventário e autorização específica antes da migração dos arquivos gerados; a instalação global não inicializa nem atualiza projetos automaticamente. [#71](https://github.com/rocker-code/my-ai-skills/issues/71)

- Orientação de projeto em `AGENTS.md` exige acompanhamento nativo de tarefas em trabalhos com várias etapas, atualizações concisas e aprovação explícita quando necessária por segurança, permissões, custo ou mudança de escopo. [#83](https://github.com/rocker-code/my-ai-skills/pull/83)

### Limitações conhecidas

- A funcionalidade de retomada já integrada está incluída; a comprovação nativa completa e o encerramento da [#61](https://github.com/rocker-code/my-ai-skills/issues/61) continuam pendentes. A PR [#82](https://github.com/rocker-code/my-ai-skills/pull/82), em rascunho e não integrada, não faz parte desta versão. Esta release não declara aprovação de toda a matriz de smokes de retomada.
