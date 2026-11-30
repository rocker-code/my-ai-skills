# Design

## Context

Base auditada: `367c17918705a0a81c48ad4d5617cd3342e4039b` (merge de #88/#86). O histórico first-parent e a verificação de ancestralidade confirmam #79/#75 `abf0dbd2370a59169e2a19f314b12efdc9a1b11c`, #80/#76 `58c9b67ee4148748f83539b457d6ddf49fedb4a4` e #81/#77 `12ca324faf2865faa62d16e55715d3ddd0adb53a`. Os entrypoints `issue-audit`, `issue-explore`, `issue-ready`, `workflow-event`, `workflow-report` e módulos exclusivos das métricas já não estavam na árvore. #85 consolidou a autoria; #86 consolidou a execução e retomada em `develop`. A revisão parte do checkpoint limpo de Apply `41a315d7092783cc7c988056c079f47e34d81f25`, que já contém as duas exclusões. A decisão no corpo da issue (2026-11-30 18:02:16Z) amplia a limpeza às duas raízes geradas e substitui a prova da tarefa 2.3.

### Cobertura da árvore rastreada

`git ls-tree -r -z <base>` identifica os 239 caminhos: 221 arquivos regulares não executáveis, 11 executáveis e 7 symlinks. A tabela agrupa todos os caminhos sem sobreposição. A inspeção combinou nomes/modos, consumidores textuais e por descoberta, histórico dos suspeitos, listas de distribuição, testes e Wiki. O inventário pode ser reproduzido fora da árvore de trabalho.

| Grupo | Total | Consumidor, finalidade ou verificação |
|---|---:|---|
| Raiz: `.gitignore`, `AGENTS.md`, `CHANGELOG.md`, dois READMEs | 5 | Configuração do Git, orientação local, releases e entrada pública bilíngue. Verificar caminhos relativos e URLs `blob/main`. |
| Ativos em `docs/images/` | 13 | Dois SVGs de visão geral nos READMEs, dez SVGs detalhados na Wiki e um PNG exportável candidato. |
| Runtime em `scripts/` | 10 | Helpers de contexto GitHub, evidência/testes, preflight, diagnóstico e reserva. Considerar execução direta, imports de módulos adjacentes, chamadas documentadas, testes e cópia no pacote. |
| Instalação/distribuição em `scripts/` | 5 | `install-global`, `install.sh`, `update.sh`, `sync-skill-references`, `vendor/TOMLI.md`: bootstrap pinado, atualização, geração e licença/proveniência ativa. |
| Skills de distribuição e referências em `skills/` | 19 | Seis `SKILL.md` descobertos pelo instalador e 13 referências entregues. O sincronizador e `test_instrumentation_distribution.py` mapeiam as cópias para as fontes em `protocol/` e `templates/`. |
| Descoberta nativa local em `.agents/skills/` e `.claude/skills/` | 15 | Sete skills OpenSpec e o marcador `.openspec-target` (opencode, codex, claude own-files); sete symlinks Claude para alvos em `.agents/skills`. Retirar os 15 caminhos do índice em conjunto. |
| Protocolos e templates | 14 | Nove fontes de políticas e cinco templates; alguns são copiáveis/manuais, inclusive os de GitHub. O template de PR e o de integração também alimentam cópias de `develop`. |
| OpenSpec | 124 | Configuração (1), specs vigentes (12) e seu marcador (1), mudança #61 ativa e alheia (4), arquivos históricos e marcador de archive (106). Preservar o conteúdo preexistente. |
| Testes e fixtures | 34 | 14 módulos/runners e 20 fixtures. Conferir discovery unittest, runners nativos explícitos e fixtures de preflight/attempt-log, inclusive sample de lock sob `node_modules` e `vendor`. |
| GitHub workflows | 0 | Sem caminhos `.github/` na base; API retornou zero workflows e lista de regras de `main` vazia durante Explore. Reconsultar regras/checks efetivos ao entregar. |

## Goals / Non-Goals

- **Goals:** reduzir arquivos rastreados e manter operacionais os consumidores ativos, incluindo a suíte num clone que não contém as integrações locais geradas.
- **Non-Goals:** atualizar a Wiki separada, alterar contratos vigentes, instalador pinado, catálogo, M2T ou regras de bootstrap; criar novo gate, reescrever o histórico ou executar smokes nativos ponta a ponta para esta limpeza.

## Decisions

### Preservar as duas exclusões comprovadas

| Caminho | Obsolescência e substituição | Consumidores examinados / vínculo |
|---|---|---|
| `tests/fixtures/milestone-monitor-opencode-2.2.5.json` | Entrada sintética de `tests/test_milestone_monitor_runtime.py`, que carregava o JSON explicitamente (`ddbb189`, `11483f3`). `79f8104` removeu esse teste, o monitor/observer e seus contratos. A fixture permaneceu órfã; não é um recibo de execução arquivado. Para a execução atual, os smokes nativos constroem as próprias fixtures, e `develop` lê evidência corrente. | Sem leitor pelo caminho ou nome na base, sem descoberta genérica de fixtures do monitor, sem link na Wiki, sem inclusão nos componentes do manifesto. Sobra da retirada do monitor #43, alinhada a #76, não parte já executada em #75/#76. |
| `docs/images/fluxo-my-ai-skills.png` | `b982458` substituiu a imagem embutida pelo SVG editável; `d823cb3` manteve o SVG no README enxuto e `be1cb67` atualizou os SVGs ativos no fluxo de #86. O PNG é um export derivado antigo. | Ambos READMEs e a Wiki exibem SVG. Na Wiki `a89d854c8822c0ed709a1c96b39c1a4b1e387172`, o único uso do nome PNG é como destino de exportação do Inkscape, válido sem arquivo rastreado. Sem link direto na árvore pinada; `docs/` não é publicado pelo instalador. Sobra documental, não trabalho de #75/#76/#77. |

### Retirar os gerados do índice e manter a integração oficial

Usar remoção só do índice (`git rm -r --cached -- .agents .claude`), sem apagar os arquivos locais. Incluir literalmente `/.agents/` e `/.claude/` em `.gitignore` para que só as duas raízes sejam ignoradas. Antes e depois, conferir conteúdo/modo dos oito arquivos regulares e os sete destinos de symlink; nenhuma edição das skills, cópia caseira, inclusão delas no pacote global ou limpeza de arquivos pessoais. Em um clone novo, `openspec context --json` e `openspec list --json` ainda encontram o projeto e seus changes por `openspec/`; as duas raízes podem estar ausentes. Usuário que precisa de skills locais segue a preparação oficial autorizada para o perfil efetivo, com inventário e preservação das ferramentas, arquivos e configuração existentes. Ausência de gerados não dispara `init`/`update` no clone, na instalação global, na validação ou na retomada.

| Consumidor | Constatação e ação |
|---|---|
| `tests/smoke_develop.py:269–273,381–382` | `setup` copia a árvore `candidate/.agents/skills` e, em `resume-ambiguous`, lê dela o Explore de referência: um clone novo falha antes da execução. Separar as seis skills próprias (do candidato) das sete skills oficiais (geradas pelo CLI instalado em área descartável da fixture com HOME/XDG isolados, telemetria desabilitada e escopo project quando suportado). Usar o perfil oficial com `explore,propose,apply,verify,archive,sync,update`; copiar os bytes oficiais para os mesmos caminhos efetivos dos runtimes na fixture e retirar o segundo acesso à árvore do candidato, comparando Explore com a fonte oficial usada pela fixture. Preservar catálogo, comparação de bytes/hash, uso em worktrees e atribuição dos recibos. Sem fallback para HOME real, checkout, stubs de skills ou alteração das instruções de workflow da fixture. |
| `tests/test_smoke_develop.py` | Os casos de recuperação chamam `setup` diretamente e via subprocesso durante a descoberta de unittest. Exercitar esse módulo existente, com OpenSpec real instalado, a partir de clone sem as duas árvores. Nenhuma mudança nos seus asserts ou nas exigências dos runners. |
| `tests/smoke_global_opencode.py`, `tests/smoke_global_codex.py`, `tests/test_global_install.py`, `tests/test_native_codex_smoke.py` | Caminhos locais são saídas geradas por init oficial em projetos descartáveis, dados sintéticos ou locais esperados de descoberta. OpenCode/Codex já preparam seus próprios projetos de bootstrap; preservar os runners, unitários de recibos, fixtures e asserções negativas. As chamadas indiretas a `setup` passam a herdar a fonte oficial isolada. |
| `README.md:136`, `README.en.md:136` | Atualizar em paridade a frase que diz que Verify gerado vem no repositório. Explicar que as skills oficiais são geradas localmente e um clone novo não as inclui; conservar o procedimento autorizado existente. |
| `scripts/install-global`, `scripts/install.sh`, `scripts/update.sh` | `COMPONENTS` e `manifest_for` só percorrem `skills`, `protocol`, `templates`, `scripts`; nenhum alvo removido entra nesses manifests. Os caminhos HOME para Codex, diagnósticos locais, orientação de primeiro uso e respectivos testes são consumidores intencionais da integração local ou global, não links para a árvore de origem. Sem edição desses scripts, reancoragem ou mudança de distribuição. |

A spec `global-workflow-distribution` (Primeiro uso de OpenSpec por projeto, Cinco skills oficiais no runtime selecionado e Catálogo de seis skills próprias) exige geração oficial autorizada e as seis skills globais, sem prometer os gerados em Git. `global-workflow-update` preserva configuração/ownership de skills locais e personalizações; `skill-reference-distribution` mantém as cópias autônomas de referências das skills próprias. `issue-delivery` (Verificação oficial e provas reais, Migração coerente dos consumidores) mantém Verify, testes obrigatórios e caminhos ativos. O cenário “Manter agentes e fluxo Web” de `skill-reference-distribution` ainda menciona skills Web já retiradas em #85; esse texto já existia no merge de #85 e fica fora desta limpeza, que não retira skills do catálogo atual. A retirada de gerados e a adaptação da fixture não alteram nenhum desses requisitos, portanto não há delta material nem motivo para criar uma spec de inventário.

### Nomes aposentados, consumidores externos e inventário de Apply

Os diffs de #85 (`a9701d4`) e #86 (`367c179`) e a árvore atual confirmam que `roadmap-status`, `delivery` e os entrypoints substituídos já não existem. A busca em pontos de entrada, scripts, protocolos, referências distribuídas, docs e testes rastreados em `main` não encontrou chamada ativa para uma skill retirada. Menções em CHANGELOG, notas de remoção dos READMEs, catálogos negativos do smoke e casos de migração de pacote anterior são histórico ou cobertura ativa; “Kaizen” em `protocol/AI_WORKFLOW.md` descreve uma prática opcional, sem invocar uma skill retirada. Manter archive, #61, modelos manuais, SVGs, `workflow-status` e arquivos consumidos por testes/instalação.

A Wiki publicada no SHA `a89d854c8822c0ed709a1c96b39c1a4b1e387172` tem consumidores externos já quebrados por #85/#86: `Guia-do-fluxo.md`/`Workflow-guide.md` orientam abrir `roadmap-status` e skills Web removidas e ainda descrevem o fluxo antigo; `Instalacao-global.md`/`Global-installation.md` verificam `apply-issue`; `Instalacao-legada.md`/`Legacy-installation.md` ainda usam `milestone-orchestrator` como exemplo de instalação parcial. As páginas da Wiki em si continuam acessíveis pelos links ativos dos READMEs. Correções diretas identificadas para essa superfície: apontar estado/retomada para a orientação atual de `develop`, substituir o check de `apply-issue` por `develop` e remover as instruções que pedem os arquivos Web/legados ausentes. Registrar essa divergência externa no PR; esse checkout e seu PR de `main` não escrevem na Wiki. O único uso do PNG na Wiki é um destino de exportação ainda válido.

**Conjunto permitido após o checkpoint:** `.gitignore`; os 15 caminhos já rastreados nas duas raízes; `README.md`, `README.en.md`, `tests/smoke_develop.py`; a mudança OpenSpec #78 e seu próprio archive no fechamento, mais `CHANGELOG.md` pelo fluxo de entrega. As duas exclusões do checkpoint permanecem no diff contra a base.

## Risks / Trade-offs

- Uma cópia local ignorada pode esconder quebra do clone → executar os testes existentes afetados e comprovar consumo dos bytes oficiais em cópia descartável sem os gerados no checkout candidato; conferir que a preparação só escreve no diretório da fixture e não usa configuração pessoal.
- Fonte oficial diferente por versão do CLI → registrar a versão real e usar os bytes do gerador dessa instalação, sem editar conteúdo, normalizar texto ou trocar provas nativas por hashes sintéticos. Conservar os bytes já existentes localmente durante a retirada do índice.
- Confundir saída local com dependência versionada → conferir caminhos construídos, symlinks, globs e manifesto. Testar ausência do índice e ignore da raiz com `git ls-files`/`git check-ignore` e controle negativo para diretórios com os mesmos nomes abaixo da raiz.
