# Design

## Context

Base auditada: `367c17918705a0a81c48ad4d5617cd3342e4039b` (merge de #88/#86). O histórico first-parent e a verificação de ancestralidade confirmam #79/#75 `abf0dbd2370a59169e2a19f314b12efdc9a1b11c`, #80/#76 `58c9b67ee4148748f83539b457d6ddf49fedb4a4` e #81/#77 `12ca324faf2865faa62d16e55715d3ddd0adb53a`. Os entrypoints `issue-audit`, `issue-explore`, `issue-ready`, `workflow-event`, `workflow-report` e módulos exclusivos das métricas já não estavam na árvore. #85 consolidou a autoria; #86 consolidou a execução e retomada em `develop`. Usar os arquivos da árvore pinada e os perfis reconstruídos para verificar o catálogo, não uma instalação local anterior a #86.

### Cobertura da árvore rastreada

`git ls-tree -r -z <base>` identifica os 239 caminhos: 221 arquivos regulares não executáveis, 11 executáveis e 7 symlinks. A tabela agrupa todos os caminhos sem sobreposição. A inspeção combinou nomes/modos, consumidores textuais e por descoberta, histórico dos suspeitos, listas de distribuição, testes e Wiki. O inventário pode ser reproduzido fora da árvore de trabalho.

| Grupo | Total | Consumidor, finalidade ou verificação |
|---|---:|---|
| Raiz: `.gitignore`, `AGENTS.md`, `CHANGELOG.md`, dois READMEs | 5 | Configuração do Git, orientação local, releases e entrada pública bilíngue. Verificar caminhos relativos e URLs `blob/main`. |
| Ativos em `docs/images/` | 13 | Dois SVGs de visão geral nos READMEs, dez SVGs detalhados na Wiki e um PNG exportável candidato. |
| Runtime em `scripts/` | 10 | Helpers de contexto GitHub, evidência/testes, preflight, diagnóstico e reserva. Considerar execução direta, imports de módulos adjacentes, chamadas documentadas, testes e cópia no pacote. |
| Instalação/distribuição em `scripts/` | 5 | `install-global`, `install.sh`, `update.sh`, `sync-skill-references`, `vendor/TOMLI.md`: bootstrap pinado, atualização, geração e licença/proveniência ativa. |
| Skills de distribuição e referências em `skills/` | 19 | Seis `SKILL.md` descobertos pelo instalador e 13 referências entregues. O sincronizador e `test_instrumentation_distribution.py` mapeiam as cópias para as fontes em `protocol/` e `templates/`. |
| Descoberta nativa local em `.agents/skills/` e `.claude/skills/` | 15 | Sete skills OpenSpec e marcador de alvo (opencode, codex, claude own-files); sete symlinks Claude resolvem para alvos rastreados. A existência de gerador não elimina o consumidor direto no checkout. |
| Protocolos e templates | 14 | Nove fontes de políticas e cinco templates; alguns são copiáveis/manuais, inclusive os de GitHub. O template de PR e o de integração também alimentam cópias de `develop`. |
| OpenSpec | 124 | Configuração (1), specs vigentes (12) e seu marcador (1), mudança #61 ativa e alheia (4), arquivos históricos e marcador de archive (106). Preservar o conteúdo preexistente. |
| Testes e fixtures | 34 | 14 módulos/runners e 20 fixtures. Conferir discovery unittest, runners nativos explícitos e fixtures de preflight/attempt-log, inclusive sample de lock sob `node_modules` e `vendor`. |
| GitHub workflows | 0 | Sem caminhos `.github/` na base; API retornou zero workflows e lista de regras de `main` vazia durante Explore. Reconsultar regras/checks efetivos ao entregar. |

## Goals / Non-Goals

- **Goals:** reduzir arquivos rastreados com prova positiva de substituição ou retirada do único consumidor e verificar a ausência de regressões nos pontos de entrada suportados.
- **Non-Goals:** alterar a Wiki, o conteúdo de contratos ao vivo, o instalador pinado, o catálogo, M2T ou a seleção de testes; transformar o inventário pontual em comando, relatório versionado ou novo gate.

## Decisions

### Excluir somente os caminhos provados

| Caminho | Obsolescência e substituição | Consumidores examinados / vínculo |
|---|---|---|
| `tests/fixtures/milestone-monitor-opencode-2.2.5.json` | Entrada sintética de `tests/test_milestone_monitor_runtime.py`, que carregava o JSON explicitamente (`ddbb189`, `11483f3`). `79f8104` removeu esse teste, o monitor/observer e seus contratos. A fixture permaneceu órfã; não é um recibo de execução arquivado. Para a execução atual, os smokes nativos constroem as próprias fixtures, e `develop` lê evidência corrente. | Sem leitor pelo caminho ou nome na base, sem descoberta genérica de fixtures do monitor, sem link na Wiki, sem inclusão nos componentes do manifesto. Sobra da retirada do monitor #43, alinhada a #76, não parte já executada em #75/#76. |
| `docs/images/fluxo-my-ai-skills.png` | `b982458` substituiu a imagem embutida pelo SVG editável; `d823cb3` manteve o SVG no README enxuto e `be1cb67` atualizou os SVGs ativos no fluxo de #86. O PNG é um export derivado antigo. | Ambos READMEs e a Wiki exibem SVG. Na Wiki `a89d854c8822c0ed709a1c96b39c1a4b1e387172`, o único uso do nome PNG é como destino de exportação do Inkscape, válido sem arquivo rastreado. Sem link direto na árvore pinada; `docs/` não é publicado pelo instalador. Sobra documental, não trabalho de #75/#76/#77. |

O instalador coleta `skills`, `protocol`, `templates` e `scripts` recursivamente em `manifest_for`; a lista de skills deriva dos `SKILL.md`, não de uma lista de caminhos dos candidatos. Por isso, os dois alvos não exigem reancorar o bootstrap, fabricar atualização do manifesto nem alterar scripts de distribuição. Confirmar esse resultado no candidato e remover em conjunto qualquer referência operacional exclusiva comprovada. Se surgir consumidor ativo, manter o arquivo; não remover substituindo seu consumidor por fallback.

### Manter suspeitos com evidência

- Os dez `fluxo-*.dark.svg` são embeds atuais dos guias PT/EN na Wiki apesar de não aparecerem nos READMEs. `workflow-status` é invocado pelos guias e copiado pelo fluxo legado documentado nos dois idiomas; também é coberto pelo teste de helpers portáteis.
- `.agents/skills/` e os links `.claude/skills/` são superfícies de descoberta local. As referências copiadas são o bundle autônomo por skill; consolidar removendo cópias quebraria esse contrato. Nenhum duplicado ativo foi demonstrado fora desse mecanismo.
- `test_instrumentation_distribution.py` tem nome histórico, mas verifica catálogo, links, sync, Tomli/licença e ausência de coletores aposentados. As negações de regressão (inclusive `test_update_removes_retired_helpers_without_touching_personal_files`) e as notas históricas de remoção em README/CHANGELOG não são callers mortos.
- `templates/github/{decision,question,review}.md` são modelos manuais distribuídos por travessia recursiva; não foi provada obsolescência dos consumidores manuais. Preservar também os templates usados por `develop`, as fixtures de preflight/attempt-log, os smokes explícitos e os marcadores OpenSpec.
- Os arquivos históricos e a mudança ativa #61 não são candidatos. Contratos e testes de reserva, rollback, integridade, evidência de testes, review e merge permanecem vigentes.

## Risks / Trade-offs

- Consumidor implícito ou fora da árvore → revisar globs, symlinks, imports, manifests, Wiki atual e links documentados; conservar em caso de dúvida. A alternativa de excluir por grep vazio quebraria embeds e instalação legada.
- Tratar fixture ou descrição de PR como prova de merge/descoberta nativa → usar receipts, identidade/checkout e término nos smokes reais quando autorizados; declarar limitações por cenário. Não substituir teste obrigatório por comparação de inventário.
- Usar a execução de instalação compartilhada → executar em HOME/XDG/CODEX_HOME e repositórios descartáveis; testar atualização de base para candidato real, com verificação de posse, manifestos e reversão do harness. A mudança é reversível por revert normal; nenhum estado, schema ou passo de migração é introduzido.
