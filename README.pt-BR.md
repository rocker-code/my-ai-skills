# AI Engineering Workflow

[English](README.md) · Português (Brasil)

Skills para levar issues do GitHub até um PR testado com OpenSpec.

## Instalar ou atualizar

```bash
npx skills add rocker-code/my-ai-skills -g -a opencode -a codex -s '*'
```

Repita o mesmo comando para atualizar. Mantenha apenas os `-a` dos agentes que você usa. Veja o [guia de configuração](docs/setup.md) para Claude Code, Google Gemini CLI e pré-requisitos.

## Usar

Para executar o fluxo completo com `develop`, abra `opencode` ou `codex` na pasta do projeto e peça:

| Quero | O que digitar |
|---|---|
| Implementar uma issue | `Cuide da issue: <URL>` |
| Desenvolver um milestone, uma issue por vez | `Cuide deste milestone: <URL>` |
| Fazer o merge do PR manualmente | `Cuide da issue: <URL>, sem merge` |
| Retomar um trabalho interrompido | `Continue de onde parou` |

Para retomar, abra uma nova sessão na worktree em que a issue estava sendo executada.

## Como funciona

![Da conversa com o agente Web e da issue no GitHub ao planejamento, implementação, verificação e merge com OpenSpec.](docs/images/fluxo-my-ai-skills.svg)

[Guia do fluxo](https://github.com/rocker-code/my-ai-skills/wiki/Guia-do-fluxo) · [Configuração de agentes Web](docs/setup.md#agentes-web) · [Changelog](CHANGELOG.md)
