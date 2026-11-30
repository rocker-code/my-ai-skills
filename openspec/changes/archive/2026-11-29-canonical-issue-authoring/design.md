## Context

As quatro entradas atuais distribuem cópias geradas de um protocolo Web. O instalador global enumera diretórios com `SKILL.md` e já remove links aposentados cuja propriedade consegue verificar.

## Goals / Non-Goals

Permitir o mesmo fluxo de autoria com um conector Web ou a integração GitHub do CLI. Preservar as convenções de cada projeto e manter as etapas de solução no OpenSpec.

## Decisions

- Usar `protocol/ISSUE_AUTHORING.md` como fonte única. Distribuir cópias geradas com as duas skills para instalação isolada e apontar os projetos Web diretamente para a fonte em `main`.
- Deixar nas skills apenas a seleção e os passos próprios de criação ou refinamento. Concentrar no protocolo os requisitos comuns e as seções condicionais.
- Usar linguagem de domínio, uma entrega verificável por issue e dependências explícitas, princípios observados em [to-tickets](https://github.com/mattpocock/skills/blob/main/skills/engineering/to-tickets/SKILL.md), com [licença MIT](https://github.com/mattpocock/skills/blob/main/LICENSE). A redação é própria e o pacote segue usando OpenSpec para planejar a solução.
- Reusar a seleção e limpeza verificável do instalador. Atualizar o teste de distribuição para cobrir o upgrade a partir de uma instalação com as duas entradas aposentadas.

## Risks / Trade-offs

- Configuração Web já copiada pode apontar para arquivos removidos. Publicar instruções completas para substituição após o merge.
- Cópias geradas podem divergir. Conferir os bytes contra a fonte e a estabilidade de duas sincronizações.
