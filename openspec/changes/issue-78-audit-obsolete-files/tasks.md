# Tasks

## 1. Auditoria pinada e remoções

- [x] 1.1 Conferir base, reserva, ancestralidade e os 239 caminhos; revalidar os dois candidatos no código, histórico, discovery, manifestos e Wiki.
- [x] 1.2 Remover os dois arquivos comprovados, preservar SVGs, receita de exportação, histórico e asserções negativas; confirmar o sync e a distribuição no candidato do checkpoint.
- [ ] 1.3 Tirar somente do índice os oito arquivos de `.agents/` e os sete symlinks de `.claude/` e adicionar as duas entradas de ignore ancoradas à raiz. Verificar `git ls-files -- .agents .claude` vazio, `git check-ignore -v` positivo para caminhos da raiz e negativo para equivalentes aninhados, e comparar bytes/modos/targets das cópias locais antes/depois. Atualizar a afirmação sobre Verify nos dois READMEs e conferir paridade.
- [ ] 1.4 Remover as duas leituras de skills versionadas de `tests/smoke_develop.py` conforme o design: gerar a fonte oficial em fixture isolada, usar os mesmos sete entrypoints e manter o teste do Explore contra essa fonte. Rodar `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_smoke_develop.py'` a partir de cópia Git descartável da revisão candidata que não contenha as duas raízes; confirmar que a raiz candidata e o HOME real não são preparados e que não se invocou runtime/modelo. Executar também `test_native_codex_smoke.py` pelos consumidores da preparação/recibos e `test_instrumentation_distribution.py` para as seis skills e referências.

## 2. Provas integradas antes do archive

- [x] 2.1 Registrar preflight, versões verificadas, política e isolamento dos testes do checkpoint. Revalidar somente dependências e pré-condições aplicáveis aos checks da tarefa 2.3; provedores, endpoints e credenciais de modelo não se aplicam.
- [x] 2.2 Registrar os testes existentes de instalação, launcher e a instalação/atualização isolada para o candidato do checkpoint nos três perfis. Reutilizar essas provas quando distribuição e instalação forem idênticas; se a comparação demonstrar mudança nessa superfície, executar os testes existentes afetados.
- [ ] 2.3 Conforme a decisão no corpo da issue, conferir consumidores e referências dos arquivos removidos (T1): caminhos relativos/URLs, nomes de skills, referências históricas, symlinks, descoberta, caminhos dinâmicos de fixtures e manifesto. Confirmar T2 via Git, inclusive num clone sem gerados; `openspec context/list` devem reconhecer o root sem criá-los. Confirmar checks oficiais aplicáveis e executar a suíte obrigatória (`PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests`) no candidato com recibo, além dos testes existentes afetados em 1.4 e da condição de 2.2. Os smokes ponta a ponta de invocação nativa, entrega, fila e retomada não são prova exigida nesta issue.
- [ ] 2.4 No novo candidato, comparar archive preexistente, #61, specs vigentes e `openspec/config.yaml` com a base, conferir a lista exata de caminhos e rodar `git diff --check`, `openspec validate issue-78-audit-obsolete-files --type change --strict` e `openspec validate --specs --strict`. Conferir regras/checks efetivos do GitHub no ponto de entrega.

## Acceptance and test evidence

As provas do checkpoint são atribuídas às revisões em que rodaram. Não substituem as verificações sobre a retirada das duas raízes nem a suíte obrigatória do candidato.

| Critério vigente | Prova a verificar ou registrar |
|---|---|
| T1: nenhuma referência ativa quebrada em `main` | 1.1–1.2: 239 caminhos auditados; Wiki `a89d854c` usa o nome do PNG como destino de exportação. Duas exclusões, sync sem diferenças e 9 testes de distribuição (`evidence:ev-20261130T174715Z-8c98764b`). 1.3–1.4 e 2.3: evidência nova para README, fixture, manifesto e histórico; registrar no PR as referências externas preexistentes da Wiki. |
| T2: raízes não rastreadas e ignoradas | 1.3 e 2.3: índice vazio para as duas raízes, ignore positivo na raiz/negativo abaixo dela, bytes locais e destinos preservados e ausência em clone novo. |
| Checks obrigatórios e testes existentes afetados | Checkpoint: 57 testes do instalador e 8 do launcher (`evidence:ev-20261130T174737Z-0e572ff7`, `evidence:ev-20261130T174805Z-4f8e5981`); launcher base → `f883d20209ce008592d43c4748d9e204fa9642b5` nos três perfis, 48 entradas conferidas (`evidence:ev-20261130T174844Z-17436080`). Candidato novo: registrar os checks de 1.4 e 2.3–2.4, e a constatação da comparação de distribuição de 2.2. |
| Diff restrito e PR verificável | Listar removidos, caminhos corrigidos e resultados reais dos checks no PR; as provas nativas parciais anteriores permanecem no histórico Git e não são gates desta revisão. |

## Workflow follow-up

- Após a evidência pré-archive, executar Verify e Archive nativos. Confirmar que o único archive novo é o de #78 e que os arquivos históricos e contratos vigentes continuam iguais à base. Atualizar o changelog no fluxo vigente.
- Registrar o resultado da suíte obrigatória no HEAD final exato segundo `protocol/TEST_STRATEGY.md`, inclusive quando mudanças de fechamento invalidarem a prova anterior. Abrir o PR pelo fluxo normal, com caminhos e checks realmente executados. Confirmar os gates de entrega e o modo de merge autorizados.
