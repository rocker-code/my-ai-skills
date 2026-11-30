# Configurar o AI Engineering Workflow

Português (Brasil) · [English](setup.en.md)

## Agentes CLI

Instale ou atualize as skills globalmente com o [skills.sh](https://skills.sh). Você precisa de Node.js 22.20 ou superior e npm.

| Agente | Opção de instalação | Para abrir |
|---|---|---|
| OpenCode | `-a opencode` | `opencode` |
| Codex CLI | `-a codex` | `codex` |
| Claude Code | `-a claude-code` | `claude` |
| Google Gemini CLI | `-a gemini-cli` | `gemini` |

Para instalar no Claude Code e no Gemini CLI:

```bash
npx skills add rocker-code/my-ai-skills -g -a claude-code -a gemini-cli -s '*'
```

Mantenha apenas as opções dos agentes que você usa. Claude Code e Gemini CLI carregam as skills. O fluxo completo do `develop`, com sessões nativas separadas para planejamento e entrega, está documentado para OpenCode e Codex. [Detalhes de execução](../skills/develop/references/AI_WORKFLOW.md#native-execution-boundaries)

O Gemini CLI continua aceitando autenticação por chave de API. O Google encerrou o login para contas individuais, incluindo Google AI Pro e Ultra, e direciona esses usuários ao Antigravity CLI. [Comunicado do Google](https://developers.google.com/gemini-code-assist/docs/deprecations/code-assist-individuals) · [Agent Skills no Gemini CLI](https://geminicli.com/docs/cli/skills/)

## OpenSpec e GitHub

Para executar o fluxo completo, instale Git, GitHub CLI (`gh`), Python 3.10+ e OpenSpec 2.x. Autentique o agente escolhido e execute `gh auth login`.

No primeiro uso, o agente confere a integração com OpenSpec e pede autorização se precisar inicializar ou atualizar o projeto. O OpenSpec disponibiliza as skills oficiais pelo perfil do projeto.

## Agentes Web

No ChatGPT, Claude ou outro agente Web com instruções persistentes, habilite o acesso ao GitHub para este repositório e para os repositórios de destino. Cole o bloco abaixo nas instruções do projeto. Para publicar ou editar issues, a integração precisa de acesso de escrita.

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
