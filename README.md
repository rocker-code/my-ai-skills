# AI Engineering Workflow

Português (Brasil) · [English](README.en.md)

Skills e ferramentas para desenvolvimento com IA orientado por issues. O GitHub registra decisões e entregas; o OpenSpec estrutura o planejamento e a implementação.

## Fluxo de trabalho

O fluxo começa no agente Web: você descreve a necessidade, as skills consultam o contexto e criam/refinam a issue no GitHub. Depois, o agente CLI recebe a issue ou milestone e conduz o planejamento, a implementação e a revisão.

OpenSpec é o ciclo obrigatório: Explore → Propose → Apply → Verify → Archive. [`develop`](skills/develop/SKILL.md) coordena duas sessões nativas distintas no mesmo checkout isolado: planejamento, depois implementação e entrega.

O pacote distribui `create-issue`, `refine-issue`, `develop`, `solution-review`, [`engineering-judgment`](skills/engineering-judgment/SKILL.md), `simplify` e `update-changelog`. O `develop` carrega `engineering-judgment` na sessão de implementação para manter o trabalho proporcional ao escopo e aos riscos reais. As skills oficiais OpenSpec vêm separadamente pelo perfil do projeto.

### Retomar após interrupção

Em uma **nova sessão nativa do OpenCode ou Codex**, no checkout correspondente, peça **“continue de onde parou”** ou informe a URL da issue/milestone. `develop` reconcilia Git/GitHub, OpenSpec, evidências e posse antes de retomar. Escopo ou posse ambíguos bloqueiam escrita; teste interrompido exige prova conclusiva. Trocar de agente reaproveita artefatos duráveis e exige comprovar que o escritor anterior parou.

Após uma instalação global atualizada, `worktree-reservation verify --session <id>` verifica a posse a partir de qualquer subdiretório do checkout; informe `--path <checkout>` ao selecionar outra worktree e `--json` para automação. A sessão sempre vem do chamador. Antes da atualização, use o helper em `~/.local/share/my-ai-skills/active/scripts/worktree-reservation` com `--path` explícito.

![Fluxo do AI Engineering Workflow: da ideia à issue, entrega incremental segura, registro de evoluções, recuperação após interrupções, changelog, revisão e merge.](docs/images/fluxo-my-ai-skills.svg)

[Veja o fluxo completo na wiki](https://github.com/rocker-code/my-ai-skills/wiki/Guia-do-fluxo).

## Instalar ou atualizar

Linux/macOS: requer Git, Python 3.10+, `curl`, `gh`, `jq` e somente o agente selecionado no `PATH`: OpenCode V2 ou Codex CLI com `exec --json/--cd/--ephemeral/--sandbox`. Para usar o workflow, OpenSpec **2.x** é necessário, mas **não precisa estar instalado antes**: o instalador verifica o CLI existente sem substituí-lo, recusa 1.x com instrução para atualizá-lo pela origem, ou instala a distribuição standalone oficial para seu usuário se estiver ausente. Autentique GitHub e o agente separadamente. Preflight/version/help não comprovam autenticação, execução de modelo, subagentes ou revisão independente.

Execute o instalador diretamente do GitHub:

```bash
curl -fsSL https://raw.githubusercontent.com/rocker-code/my-ai-skills/main/scripts/install.sh | sh -s -- --agent opencode
```

O script instala a versão mais recente da `main`. Ele baixa o **instalador** do commit imutável `d1c9f27d757e62e2cab82f156b10fad25dda3574`, confere seu SHA-256 `92fbc187da5e71af1ac5380e6be466d061da26f799ca23512ca94ca01608b310` e só então o usa para instalar a revisão atual, incluindo o comando global `worktree-reservation`.
Esse commit precisa permanecer ancestral da `main`: integre esta PR por **merge commit**, nunca squash/rebase, para publicar o launcher e seu objeto pinado juntos. Se o `curl` falhar, ele avisa, mas o pipeline pode retornar sucesso sem instalar nada. **A verificação não cobre o próprio script obtido de `main`**: revise [seu código](scripts/install.sh) antes de executá-lo ou use a [entrada verificada](#entrada-verificada) abaixo para maior garantia.

Para **atualizar para a versão mais recente da `main`**, execute (somente quando quiser atualizar):

```bash
curl -fsSL https://raw.githubusercontent.com/rocker-code/my-ai-skills/main/scripts/update.sh | sh
```

**Os dois comandos instalam a revisão mais recente ao serem executados.** `update.sh` apenas deixa explícita a intenção de atualizar; ele confia na `main` atual e chama o mesmo instalador verificado. Nenhuma atualização roda em segundo plano. Não use `npx skills update` nem execute o instalador da instalação ativa para atualizar o pacote.

Na primeira instalação, escolha `--agent codex` em vez de `--agent opencode` para usar somente Codex; repita `--agent opencode --agent codex` para ambos. Não há autodetecção nem default implícito. Update sem flags preserva a seleção comprovada; seleção explícita posterior é **aditiva**, inclusive na mesma revisão. Não remove agentes por omissão; runtime mantido ausente bloqueia com diagnóstico.

A inspeção de `config.toml` Codex usa **Tomli 2.5.0** incorporado (puro Python, MIT), igual em Python 3.10+ e no bootstrap standalone, sem pip, pacote ambiente ou download adicional. [Proveniência, licença completa e inspeção offline](scripts/vendor/TOMLI.md). Grafias TOML equivalentes de skills canônicas desabilitadas exigem reconciliação explícita; documento inválido, UTF-8/tipos incompatíveis ou limites de tamanho (1 MiB)/parser bloqueiam sem expor valores nem alterar config/auth ou publicar parcialmente. Isso não resolve toda a precedência/configuração efetiva do runtime. OpenCode-only não carrega o parser.

Um snapshot canônico fica em `${XDG_DATA_HOME:-$HOME/.local/share}/my-ai-skills/versions/<SHA>`, com `active` compartilhado. Manifesto schema 2 registra integrações **disponíveis**, arquivos/modos/origem; `guidance.json` schema 2 vincula a revisão ativa aos agentes **instalados**, caminhos e hashes dos blocos gerenciados. Instalações OpenCode schema 1 são verificadas contra Git confiável antes da migração, sem regravar versões antigas. Links OpenCode ficam em `${XDG_CONFIG_HOME:-$HOME/.config}/opencode/skills`; links Codex em `$HOME/.agents/skills` (não relocados por CODEX_HOME), com orientação em `${CODEX_HOME:-$HOME/.codex}/AGENTS.md`. Ambos apontam para o mesmo `active/skills`. Estado parcial inconsistente após interrupção bloqueia a próxima publicação; links órfãos não são adotados por parecerem gerenciados.

Config/auth/hooks permanecem intocados. CODEX_HOME/XDG alterados, symlinks ancestrais, origem incerta, skills homônimas/desabilitadas ou `AGENTS.override.md` sombreando orientação exigem reconciliação explícita. Colisão em um agente impede publicação nos dois; falha reverte somente efeitos comprovadamente próprios. Diagnóstico local com `--project` não autoriza edição; `--baseline-revision` e `--reconcile-path` autorizam somente paths idênticos ao baseline, com backup.

Use os scripts descartáveis OpenCode e Codex em `tests/smoke_global_*.py` para diagnosticar o bootstrap nativo. Descoberta e invocação sozinhas não comprovam a jornada de `develop`. A prova completa exige perfil efetivo e orçamento autorizados, um supervisor atendendo um pedido natural e evidência nativa dos dois workers. O GitHub de fixture não comprova checks, revisão ou merge hospedados.

Para uma jornada nativa autorizada, execute o script correspondente com `--case journey --authorized-model --provider-url <endpoint> --model <id>`; `--case resume-plan` exercita a retomada. O provedor do fixture é explícito (compatível com OpenAI no OpenCode, Responses API no Codex); use um endpoint isolado aprovado e, se necessário, uma chave dedicada `MY_AI_SKILLS_SMOKE_API_KEY`. Não há reaproveitamento de login pessoal. O supervisor precisa da capacidade de iniciar workers nativos; recibo nativo falho ou incompleto segue sem verificação.

Caches Python (`__pycache__`, `.pyc`, `.pyo`) não bloqueiam a atualização. Arquivos e diretórios extras comuns são preservados na versão anterior, com aviso, ao trocar de revisão; não são migrados. Arquivos oficiais alterados ou ausentes e links simbólicos inesperados continuam bloqueando. A versão de destino mantém a validação estrita de entradas extras desconhecidas.

### Entrada verificada

Para não executar um launcher mutável, confira a origem do SHA/digest literal acima e use o comando abaixo após sua publicação. Ele instala a **revisão pinada**, não a `main` mais recente. Troque somente `--revision` por outro SHA completo previamente revisado para escolher outro pacote; escolha o agente ou ambos conforme explicado acima. Não derive o digest dos próprios bytes baixados.

```bash
( tmp=$(mktemp) && trap 'rm -f "$tmp"' EXIT &&
  curl -fsSL 'https://raw.githubusercontent.com/rocker-code/my-ai-skills/d1c9f27d757e62e2cab82f156b10fad25dda3574/scripts/install-global' -o "$tmp" &&
  python3 -c 'import hashlib,sys;sys.exit(0 if hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest()==sys.argv[2] else 1)' "$tmp" '92fbc187da5e71af1ac5380e6be466d061da26f799ca23512ca94ca01608b310' &&
  python3 "$tmp" --revision d1c9f27d757e62e2cab82f156b10fad25dda3574 --agent codex )
```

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
- Protocol: protocol/ISSUE_AUTHORING.md
- Visual design, when applicable: protocol/VISUAL_ARTIFACTS.md

For status questions, use current GitHub evidence read-only. Report the blocker
and one next action. Perform local package updates only on explicit request
using the verified CLI instructions in the repository README; a Web agent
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

O instalador e o atualizador conferem ao final o pacote, cada integração selecionada e o OpenSpec. Abra uma nova sessão do agente escolhido. No primeiro uso em um projeto, o agente confere a integração OpenSpec 2.x e pede autorização específica antes de inicializar ou atualizar; a instalação global não modifica projetos. Confira descoberta e invocação das skills oficiais `openspec-explore`, `openspec-propose`, `openspec-apply-change`, `openspec-verify-change` e `openspec-archive-change`; comandos `/opsx-*` legados não são exigidos. Habilite Verify pelo perfil oficial preservando workflows existentes; use `--scope project` nas fixtures quando suportado. Preserve ferramentas já configuradas, arquivos personalizados e config/specs/changes; bloqueie conflitos sem forçar. Codex usa skills nativas (`$nome-da-skill`) e execuções novas verificadas; não exige OpenCode nem simula sua API.

Peça **“Cuide da issue: URL”** ou **“Cuide deste milestone: URL”**; acrescente **“sem merge”** se quiser integrar manualmente. O fluxo planeja com OpenSpec, implementa, testa, prepara a PR e revisa; o merge padrão só ocorre após as verificações exigidas. O agente precisa de acesso ao GitHub e de sessões/worktrees isoladas para executar o fluxo completo.

A preparação de PR chama `update-changelog` para registrar mudanças relevantes em **Não lançado**, atualizando o arquivo existente ou criando `CHANGELOG.md`. Também é possível pedir “gere o changelog” diretamente.

[Guia do fluxo e demais recursos](https://github.com/rocker-code/my-ai-skills/wiki/Guia-do-fluxo) · [Instalação legada por projeto](https://github.com/rocker-code/my-ai-skills/wiki/Instalacao-legada) (não necessária para a instalação global) · [Wiki](https://github.com/rocker-code/my-ai-skills/wiki)
