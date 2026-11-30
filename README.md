# AI Engineering Workflow

Português (Brasil) · [English](README.en.md)

Skills e ferramentas para desenvolvimento com IA orientado por issues. O GitHub registra decisões e entregas; o OpenSpec estrutura o planejamento e a implementação.

## Fluxo de trabalho

O fluxo começa no agente Web: você descreve a necessidade, as skills consultam o contexto e criam/refinam a issue no GitHub. Depois, o agente CLI recebe a issue ou milestone e conduz o planejamento, a implementação e a revisão.

OpenSpec é o ciclo obrigatório: Explore → Propose → Apply → Verify → Archive. [`develop`](skills/develop/SKILL.md) coordena duas sessões nativas distintas no mesmo checkout isolado: planejamento, depois implementação e entrega.

O pacote distribui `create-issue`, `refine-issue`, `develop`, `solution-review`, [`engineering-judgment`](skills/engineering-judgment/SKILL.md), `simplify` e `update-changelog`. O `develop` carrega `engineering-judgment` na sessão de implementação para manter o trabalho proporcional ao escopo e aos riscos reais. As skills oficiais OpenSpec vêm separadamente pelo perfil do projeto.

### Retomar após interrupção

Em uma **nova sessão nativa do OpenCode ou Codex**, no checkout correspondente, peça **“continue de onde parou”** ou informe a URL da issue/milestone. `develop` reconcilia Git/GitHub, OpenSpec, evidências e posse antes de retomar. Escopo ou posse ambíguos bloqueiam escrita; teste interrompido exige prova conclusiva. Trocar de agente reaproveita artefatos duráveis e exige comprovar que o escritor anterior parou.

![Fluxo do AI Engineering Workflow: da ideia à issue, entrega incremental segura, registro de evoluções, recuperação após interrupções, changelog, revisão e merge.](docs/images/fluxo-my-ai-skills.svg)

[Veja o fluxo completo na wiki](https://github.com/rocker-code/my-ai-skills/wiki/Guia-do-fluxo).

## Instalar ou atualizar

Use o [skills.sh](https://skills.sh) com Node.js e npm. Para usar o `develop`, tenha Git, `gh`, Python 3.10+, OpenSpec 2.x e o CLI escolhido, OpenCode ou Codex. Autentique o agente e o GitHub separadamente.

```bash
npx skills add rocker-code/my-ai-skills -g -a opencode -a codex -s '*'
```

Repita o mesmo comando para obter o catálogo atual do repositório, incluindo skills novas. Use uma única opção `-a` para escolher apenas um agente. Cada skill leva seus recursos. Os helpers do `develop` rodam com Python a partir da pasta `scripts/` da skill instalada. O OpenSpec fornece suas skills oficiais pelo perfil nativo do projeto.

## Configurar o projeto no agente Web

Para usar as duas skills nas conversas do projeto, mantenha o conector GitHub disponível com acesso ao `rocker-code/my-ai-skills` e aos repositórios de destino. Copie o bloco abaixo para as **instruções do projeto no agente Web** (ChatGPT, Claude ou equivalente). Ele orienta a consulta das instruções atuais no GitHub; não instala skills automaticamente nem altera as configurações da conta por si só.

Não é necessário anexar os arquivos das skills a cada conversa quando o conector consegue lê-los. As regras detalhadas ficam nos protocolos versionados: alterações passam a ser consultadas após o merge em `main`. Atualize este bloco nas configurações se o próprio texto de encaminhamento mudar. Se a leitura pelo conector falhar, o agente deve informar quais fontes não conseguiu consultar, sem afirmar que aplicou a versão atual.

O mesmo texto pode ser usado nas instruções de projeto do ChatGPT, Claude ou de outro agente que aceite descrições persistentes do projeto. A capacidade depende do ambiente: ler instruções não concede acesso ao GitHub nem permissão para criar issues. Se não houver integração de escrita, o agente pode preparar um rascunho, informando que a publicação não foi realizada.

Se o projeto Web já estiver configurado, substitua o bloco antigo pelo bloco abaixo após o merge. A atualização global do CLI não altera as instruções gravadas no projeto Web.

### Instruções para copiar

```text
# Rocker Code — Project Instructions

This project uses AI Engineering Workflow, available at
https://github.com/rocker-code/my-ai-skills, as its reference
for software engineering and GitHub issue management.

## Web agent skills (ChatGPT, Claude or equivalent)

Use these instructions in ChatGPT, Claude or another agent with project instructions.
Use the same issue authoring skills as the CLI. Read access is required for the
workflow and target repositories. Issue changes require an authorized GitHub integration.

At the start of each issue creation or review task, use the available GitHub
integration to read the current main version of the relevant skill and shared protocol:

- Creation: skills/create-issue/SKILL.md
- Review/refinement: skills/refine-issue/SKILL.md
- Protocol: skills/create-issue/references/ISSUE_AUTHORING.md
- Visual design, when applicable: skills/create-issue/references/VISUAL_ARTIFACTS.md

For status questions, use current GitHub evidence read-only. Report the blocker
and one next action. Perform local package updates only on explicit request
using the skills.sh command in the repository README; a Web agent
cannot update a local installation.

Also read the necessary references linked by these files. Reuse the reads within
the same task; refresh them after relevant changes. If a source is inaccessible,
report the limitation and do not invent its contents.

## Working agreement

- Apply the relevant skill to natural requests without requiring a command.
- Follow the shared authoring standard and the target repository's conventions.
- Ask only about material unresolved decisions, and verify authorized changes in GitHub.
- Hand off implementation to the project's CLI workflow with native OpenSpec.

## Forma de trabalho

Aceite pedidos naturais como:
- "Crie uma issue para..."
- "Analise a issue #123."
- "Responda à dúvida desta issue."
- "Revise as issues do milestone."
- "Atualize a especificação considerando o design anexado."

Não exija que o usuário repita estas instruções.
```

## Ciclo simplificado

OpenSpec é o único ciclo: Explore → Propose → Apply → Verify → Archive. O pacote integra GitHub, testes/M2T e entrega, sem audit/ready separados. Uma issue é executada por vez, inclusive planejamento; subagentes atuam apenas na issue ativa. Revisão independente válida do HEAD final é reutilizada. Não há comentários operacionais automáticos. `simplify` é opcional para problema concreto de manutenção, preservando comportamento.

Prioridades: código claro com arquitetura existente, verificação efetiva e melhorias relevantes ainda não rastreadas. Verify oficial é padrão quando suportado e não substitui testes/CI/reviews. Skill ausente não comprova incompatibilidade: inspecione `openspec config list`, preserve a união dos workflows atuais com `verify` no perfil `custom` (`openspec config set workflows '[...]'` e `openspec config set profile custom`) e confira efeitos globais e `openspec update --dry-run --json` antes do update autorizado. Preserve personalizações e reporte limitações reais sem verificador customizado. O OpenSpec gera as skills oficiais localmente, inclusive Verify; um clone novo não inclui esses arquivos.

## Métricas legadas

Os comandos `workflow-event` e `workflow-report` foram removidos. Não há coleta de tempos, analytics nem comentários operacionais automáticos. Comentários e arquivos arquivados antigos permanecem como histórico, sem servir de fonte ativa. Progresso e retomada usam Git/GitHub/OpenSpec, runtime suportado, posse do checkout e provas de testes existentes.

## Usar

Abra uma nova sessão do agente escolhido. No primeiro uso em um projeto, o agente confere a integração OpenSpec 2.x e pede autorização específica antes de inicializar ou atualizar; a instalação global não modifica projetos. Confira descoberta e invocação das skills oficiais `openspec-explore`, `openspec-propose`, `openspec-apply-change`, `openspec-verify-change` e `openspec-archive-change`; comandos `/opsx-*` legados não são exigidos. Habilite Verify pelo perfil oficial preservando workflows existentes; use `--scope project` nas fixtures quando suportado. Preserve ferramentas já configuradas, arquivos personalizados e config/specs/changes; bloqueie conflitos sem forçar. Codex usa skills nativas (`$nome-da-skill`) e execuções novas verificadas; não exige OpenCode nem simula sua API.

Peça **“Cuide da issue: URL”** ou **“Cuide deste milestone: URL”**; acrescente **“sem merge”** se quiser integrar manualmente. O fluxo planeja com OpenSpec, implementa, testa, prepara a PR e revisa; o merge padrão só ocorre após as verificações exigidas. O agente precisa de acesso ao GitHub e de sessões/worktrees isoladas para executar o fluxo completo.

A preparação de PR chama `update-changelog` para registrar mudanças relevantes em **Não lançado**, atualizando o arquivo existente ou criando `CHANGELOG.md`. Também é possível pedir “gere o changelog” diretamente.

[Guia do fluxo e demais recursos](https://github.com/rocker-code/my-ai-skills/wiki/Guia-do-fluxo) · [Wiki](https://github.com/rocker-code/my-ai-skills/wiki)
