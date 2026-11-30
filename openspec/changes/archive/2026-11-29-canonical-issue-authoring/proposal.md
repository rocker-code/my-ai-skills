## Why

A [issue #85](https://github.com/rocker-code/my-ai-skills/issues/85) elimina a divergência entre quatro entradas de autoria. A issue precisa dar a um agente independente contexto suficiente para entregar e verificar o comportamento esperado.

## What Changes

- Unificar a criação e o refinamento em duas skills para Web e CLI, com um padrão proporcional e compartilhado.
- Manter as convenções verificáveis de contrato, interface, tradução e testes conforme o escopo.
- Atualizar documentação e distribuição. O ciclo de execução com OpenSpec e o trabalho de retomada da issue #61 ficam fora do escopo.

## Capabilities

### Modified Capabilities

- `cli-issue-authoring`: ampliar o contrato existente para Web e CLI, com duas entradas comuns.

## Impact

Skills de autoria, protocolo, referências geradas, testes de distribuição e instruções dos projetos Web. Projetos Web existentes precisam copiar a configuração atualizada após o merge.
