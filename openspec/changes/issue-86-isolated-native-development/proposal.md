# Proposal

## Why

A [#86](https://github.com/rocker-code/my-ai-skills/issues/86) consolida uma entrega hoje repartida entre múltiplas skills próprias. A [#85](https://github.com/rocker-code/my-ai-skills/issues/85) já consolidou autoria via [#87](https://github.com/rocker-code/my-ai-skills/pull/87), na base `a9701d493ec0ccd48d23847b0039a7ef1c86cd02`.

## What Changes

- **BREAKING**: distribuir seis skills próprias: `create-issue`, `refine-issue`, `develop`, `solution-review`, `simplify` e `update-changelog`. Migrar referências ativas e remover as demais entradas próprias, inclusive as específicas de plataforma. Preservar as skills oficiais do OpenSpec e a autoria consolidada.
- Usar `develop` para supervisionar uma issue ou milestone. Usar dois workers nativos e sequenciais no mesmo checkout isolado: planejamento com Explore, revisão da solução, Propose e validação; depois Apply, testes, Verify conforme a política, Archive e entrega autorizada.
- Preservar retomada por evidência, reserva exclusiva, salvaguardas M2T, revisão independente quando exigida, CI e autorização de merge. Uma fila aguarda merge e fechamento comprovados da issue ativa e atualização da base antes de começar a seguinte; bloqueio ou espera por merge manual interrompe a fila.
- Transferir a verificação de provas e o bloqueio por tentativa falha para a entrega em `develop`, e a verificação independente de evidências e pré-flight para o revisor quando exigido. Manter a prova por obrigação e a suíte obrigatória no HEAD final limpo.
- Manter `simplify` independente de OpenSpec e acionar Update nativo antes de alterações materiais ao contrato aprovado. Detectar especialistas externos disponíveis por capacidade e relevância em `solution-review`, sem instalação automática.
- Pela decisão aprovada no corpo da #86, migrar para `develop` as provas comportamentais pendentes T1/T5/T7 da #61, no candidato da #86. Preservar #61/#82, tentativas e evidências históricas; a migração não importa grants, infraestrutura de autenticação ou resultados antigos como PASS. Validar somente nos runtimes configurados e pelas rotas autorizadas; manter a limpeza residual para a [#78](https://github.com/rocker-code/my-ai-skills/issues/78).

## Capabilities

### New Capabilities

### Modified Capabilities

- `issue-delivery`: coordenação nativa em duas sessões, sequência de milestone, revisão da solução, controle de alterações materiais e retomada.
- `global-workflow-distribution`: catálogo canônico e orientação de desenvolvimento/retomada em OpenCode e Codex, com atualização segura dos caminhos gerenciados.
- `test-evidence`: reconciliação por obrigação, handoff e suíte final na entrega em `develop` e na revisão independente.
- `retry-diagnosis`: bloqueio da preparação de PR em `develop` enquanto houver tentativa ativa não resolvida.
- `validation-preflight`: preservar a política compartilhada na entrega em `develop` e na revisão independente sem skill de auditoria separada.

## Impact

`skills/`, referências embarcadas, protocolos e templates ativos, `scripts/install-global` e sua cadeia pública pinada, READMEs PT-BR/EN e testes de instalação/runtime. Reutiliza os helpers e interfaces nativas existentes; não introduz runtime de workflow, painel, ledger, métricas ou serviço, nem altera código de aplicações consumidoras.
