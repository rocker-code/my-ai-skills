# Proposal

## Why

A [issue #78](https://github.com/rocker-code/my-ai-skills/issues/78) pede a remoção de sobras comprovadas após a integração de #75, #76 e #77. O checkout auditado também inclui #85 e #86: o catálogo corrente gira em torno de `develop`, não dos adaptadores históricos.

## What Changes

- Inventariar a árvore rastreada em revisão identificada e confrontar os candidatos com consumidores diretos, dinâmicos, gerados, distribuídos e publicados.
- Remover a fixture órfã do monitor e a exportação PNG antiga identificadas no design, após revalidar a prova. Remover junto qualquer referência operacional exclusiva comprovada; preservar o SVG editável e seus consumidores.
- Registrar no PR os caminhos removidos, motivo, suspeitos mantidos e evidências de validação. Preservar histórico, comportamento dos fluxos, políticas de execução e os perfis de instalação.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

Nenhuma. A limpeza não muda os contratos de distribuição, descoberta, atualização ou entrega. Usar a opção nativa `skip_specs` para não inventar um requisito ou mecanismo permanente para esta auditoria.

## Impact

A exclusão planejada afeta uma fixture de testes e um ativo de documentação fora do pacote global. Verificar catálogo, referências, manifestos, instalação/atualização nos três perfis, jornada nativa, recuperação e os gates de PR no candidato final. Modernização da wiki, novo tooling, reestruturação de M2T e alterações contratuais estão fora do escopo.
