# Design

## Context

A sessão de implementação recebe a proposta validada, mas pode encontrar novos cenários ao ler o código.

## Decisions

- A sessão supervisora instrui a sessão de entrega a carregar `engineering-judgment` antes do Apply. A skill guia decisões durante a implementação e usa o handoff existente para evoluções justificadas.
- O instalador atual descobre a skill pelo diretório `skills/`. O catálogo documentado e os fixtures incluem a nova entrada.
