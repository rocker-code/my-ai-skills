# Tasks

## 1. Auditoria pinada e remoções

- [x] 1.1 Confirmar HEAD limpo igual ao pin de planejamento, reserva própria e ancestralidade dos três merges do design; conferir `git ls-tree -r -z <base>` contra os 239 caminhos e reproduzir a busca dos dois candidatos no código, histórico, discovery, manifestos e Wiki atual. Se a base ou os consumidores divergirem, reconciliar antes de excluir.
- [x] 1.2 Excluir somente os dois caminhos aprovados cuja prova se mantiver. Checar o diff por caminho, basename, import, links relativos/URLs locais, targets de symlink, referências geradas, receitas de instalação e workflows efetivos. Remover na mesma alteração eventual referência operacional exclusiva comprovada. Confirmar os SVGs e a receita de exportação e rodar `python3 -m unittest discover -s tests -p 'test_instrumentation_distribution.py'`; reproduzir o sync em cópia descartável, comparar os outputs e preservar referências históricas e asserções negativas.

## 2. Provas integradas antes do archive

- [x] 2.1 Aplicar o pre-flight de `protocol/TEST_STRATEGY.md`: confirmar política e versões reais (Python, Git, gh, jq, OpenSpec 2.x, runtimes), discovery, checkout/SHA montado, fixtures/rollback, isolamento HOME/XDG/CODEX_HOME, endpoints e executáveis antes dos runs. Usar scratch; sem credenciais/instalação real ou alterações no projeto principal.
- [ ] 2.2 Rodar `python3 -m unittest discover -s tests -p 'test_global_install.py'` e `python3 -m unittest discover -s tests -p 'test_install_launcher.py'`. Confirmar em ambiente descartável instalação inicial e atualização de revisão anterior para candidato nos três perfis (#77), via receitas de launcher verificadas; comparar manifestos, alvos/ausências, bytes esperados, seleção preservada, ausência de arquivos obsoletos e rollback/arquivos não gerenciados conforme testes existentes.
- [ ] 2.3 Exercitar descoberta real via `python3 tests/smoke_global_opencode.py` e `python3 tests/smoke_global_codex.py` em perfis isolados e provar invocação das cinco skills onde geradas. Reusar os cenários autorizados dos runners para jornada de issue (`journey`), fila (`queue-delivered` e bloqueio em `queue-manual`/`queue-blocked`), retomada (`resume-plan`, `resume-pr`) e ausência de recuo entre runtimes. Usar somente um provedor explicitamente autorizado para cenários de modelo; manter GitHub fixture-local e exigir receipts de execução (sem PR/merge real de teste). Sem capacidade/autorização, registrar a lacuna como NOT RUN ou bloqueada; discovery, testes dos validadores e provas históricas não passam por prova da jornada.
- [x] 2.4 Verificar que arquivos anteriormente arquivados e #61 são byte a byte iguais à base, nenhuma spec vigente mudou, os links/targets ativos continuam válidos e regras/checks atuais do GitHub foram examinados. Usar `openspec validate issue-78-audit-obsolete-files --type change --strict` e `openspec validate --specs --strict`; investigar falhas comparáveis na base conforme a política. Vincular as evidências aos critérios abaixo.

## Acceptance and test evidence

AC1–AC9 correspondem, na ordem, aos critérios da issue #78. As provas da implementação estão pendentes; os comandos exploratórios na base não certificam o candidato.

| Cenário | Critérios / risco | Tarefa | Prova a registrar |
|---|---|---|---|
| T1: ausência de consumidores ativos | AC1–AC4; exclusão errada ou referência órfã | 1.1–1.2 | Inventário no SHA, contagem, histórico, revisão de nomes/imports/globs e manifesto; diff com apenas exclusões confirmadas e ajustes comprovados. |
| T2: instalação e update | AC4–AC5; perda de seleção, licença, integridade ou rollback | 2.1–2.2 | Check real de OpenCode-only, Codex-only e dual, testes do launcher e casos de update/rollback existentes, todos com HOME isolado e candidato efetivo. |
| T3: descoberta e ciclo OpenSpec 2.0 | AC5–AC6; skill indisponível ou não invocada | 2.3 | Runners nativos, receipts e prova por agente de Explore, Propose, Apply, Verify (quando configurado) e Archive; validação estrita registrada. |
| T4: entrega e fila sequencial | AC6–AC7; revisão/merge sem gates, próxima issue prematura | 2.3 | `journey` e fila em fixture controlada: revisar o HEAD exato, merge quando permitido e fechamento confirmado antes da próxima issue; manual/bloqueio não avança. |
| T5: recuperação de interrupção | AC7; reserva perdida, nova PR, evidência fictícia ou tomada de posse | 2.3 | Receipts nativos de retomada e testes existentes de reserva, evidência, validadores de smoke e guardas obrigatórias no discovery completo. |
| T6: preservar histórico e contratos | AC3, AC8; reescrita de arquivo ou spec vigente | 2.4 | Comparação de arquivos preexistentes, validação OpenSpec e notas no PR sobre suspeitos retidos. |
| T7: integridade da distribuição, docs e CI | AC4, AC7, AC9; link, import, sync, workflow ou gate quebrado | 1.2, 2.4, follow-up | Teste focado de distribuição/referências, checagem do diff/render/CI, suíte obrigatória no HEAD exato; no PR listar removidos, motivos, retidos, runs e não executados. |

## Workflow follow-up

- Depois da prova pré-archive, executar a skill nativa Verify, validar estritamente e arquivar com a skill nativa. Confirmar que o único archive novo é #78 e que os arquivos históricos existentes e as specs vigentes continuam iguais à base. Atualizar o changelog pelo fluxo vigente.
- No candidato final limpo, registrar e verificar `python3 -m unittest discover -s tests` segundo `protocol/TEST_STRATEGY.md`; não substituir a prova local por CI. Confirmar gates hospedados aplicáveis, revisão independente, autorização e HEAD exato antes de qualquer merge. Relatar separadamente testes passados, falhas, bloqueios ou NOT RUN, e vincular evidência à descrição compacta do PR.
