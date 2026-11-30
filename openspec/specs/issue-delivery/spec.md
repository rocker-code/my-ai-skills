# issue-delivery Specification

## Purpose

Definir a entrega verificável de issues com o ciclo nativo OpenSpec, integração mínima ao GitHub e execução sequencial recuperável.

## Requirements

### Requirement: Ciclo nativo sem gates duplicados
`develop` SHALL selecionar e supervisionar o trabalho; a sessão principal MUST NOT explorar ou implementar. Duas sessões nativas distintas e sequenciais SHALL planejar e entregar no mesmo checkout isolado, com transferência de posse, artefatos OpenSpec e contexto mínimo. O primeiro worker termina antes do segundo; o fluxo MUST reexplorar somente mudanças materiais e validar o pin exato antes de Apply, sem aprovação humana rotineira.

#### Scenario: Issue completa ou planejamento recuperado
- **WHEN** uma issue tem requisitos completos ou proposta existente validada compatível
- **THEN** a primeira sessão executa Explore, `solution-review` e Propose onde necessários, ou recupera o planejamento comprovado; entrega o pin validado e termina, sem audit/ready separado, segunda exploração obrigatória ou plano duplicado
- **AND** a segunda sessão inicia em contexto novo, verifica o checkout, a posse e o mesmo pin, executa Apply, checks, Verify conforme política e Archive, chama `update-changelog` e conduz o PR, feedback, CI e merge autorizado

#### Scenario: Mudança material
- **WHEN** nova evidência altera comportamento, autorização, dados ou contrato validado
- **THEN** somente a ação afetada para, a proposta é revista e validada novamente e decisões materiais não resolvidas são escaladas

### Requirement: Verificação oficial e provas reais
O agente SHALL verificar suporte oficial e habilitar `openspec-verify-change` pelo mecanismo oficial quando suportado antes de usá-lo por padrão. MUST distinguir skill não gerada de runtime/perfil sem suporte e relatar limitações reais sem simular auditoria. Testes, análise estática, CI e revisão continuam obrigatórios; findings MUST ser resolvidos ou documentados conforme severidade e política.

#### Scenario: Verify disponível
- **WHEN** Apply termina e a skill oficial Verify está disponível
- **THEN** o agente a invoca, trata findings e preserva execução dos checks/testes obrigatórios antes da entrega

#### Scenario: Verify suportado mas ainda não gerado
- **WHEN** o suporte oficial existe mas a integração local ainda não gerou a skill Verify
- **THEN** o agente a habilita pelo mecanismo oficial preservando configuração existente e verifica a skill gerada antes de invocá-la, sem declarar indisponibilidade apenas pela ausência do arquivo

#### Scenario: Runtime ou perfil sem suporte
- **WHEN** a inspeção oficial confirma que o runtime/perfil não suporta Verify ou sua habilitação falha
- **THEN** o agente relata a capacidade ou falha exata e a próxima ação, sem fabricar um verificador ou uma invocação bem-sucedida

#### Scenario: Execução desconhecida
- **WHEN** um teste não possui término ou relatório confiável
- **THEN** o agente relata a prova incompleta e não usa sinais desconhecidos como aprovação

### Requirement: Engenharia e simplificação proporcionais
O agente SHALL priorizar código claro com arquitetura existente, verificação efetiva e melhorias relevantes. Simplificação MUST ser opcional, motivada por problema demonstrável ou pedido explícito, restrita ao escopo e preservar entradas/saídas, efeitos, ordem, autorização, erros e contratos com testes pertinentes.

#### Scenario: Código já claro
- **WHEN** a implementação funciona e não tem problema demonstrável de manutenção
- **THEN** o fluxo continua sem uma etapa obrigatória de simplificação, aprovação ou segunda auditoria

#### Scenario: Problema concreto no código alterado
- **WHEN** há duplicação ou complexidade desnecessária comprovada nos arquivos da issue
- **THEN** o agente inspeciona callers e testes, aplica mudanças pequenas reversíveis e reexecuta as provas afetadas sem ampliar comportamento

### Requirement: Revisão independente reutilizável por revisão imutável
O fluxo SHALL exigir revisão genuinamente independente quando aplicável e reutilizar revisão válida do mesmo HEAD e contexto. MUST revalidar superfícies e provas afetadas após alterações, sem duas auditorias completas obrigatórias do mesmo candidato.

#### Scenario: HEAD e contexto inalterados
- **WHEN** a revisão independente aprova o HEAD final e as decisões/checks seguem válidos
- **THEN** a elegibilidade para merge reutiliza a revisão sem exigir novo revisor completo

#### Scenario: Correção invalida prova
- **WHEN** um push altera superfície relevante ou um check obrigatório falha
- **THEN** o merge permanece bloqueado até correção, revisão/provas afetadas e checks atuais válidos

### Requirement: Fila sequencial por issue
O coordenador SHALL selecionar uma issue ou um milestone exato, preservar dependências e manter no máximo uma issue ativa na fila autorizada. MUST aguardar merge e fechamento confirmados, então atualizar a base antes de iniciar a seguinte, inclusive Explore/Propose. Workers só atuam na issue ativa, com isolamento, limites e um writer por checkout.

#### Scenario: Issues independentes e dependentes
- **WHEN** um milestone contém issues independentes e um consumidor dependente
- **THEN** a próxima issue só começa após a entrega confirmada da atual e a atualização da base; o consumidor também aguarda o contrato efetivo do produtor e a dependência satisfeita

#### Scenario: Issue bloqueada
- **WHEN** a issue ativa requer ação material do dono, aguarda merge manual, depende de pré-requisito não satisfeito ou não tem entrega comprovada
- **THEN** o agente preserva seu estado, informa o bloqueio e para a fila, sem Explore ou Propose da seguinte

### Requirement: Recuperação verificável e entrega segura
`develop` SHALL retomar Git/GitHub/OpenSpec, posse e provas verificáveis, sem duplicar branch/change/PR. MUST manter isolamento, proteção de credenciais, contratos produtor/consumidor, autorização e branch protection. Ausência de capacidade ou sinal MUST permanecer desconhecida ou bloqueada.

#### Scenario: Interrupção ou PR existente
- **WHEN** o agente encontra uma execução interrompida ou PR correspondente à issue
- **THEN** reconcilia escopo, revisão, checkout, posse, execução e checks atuais, preserva trabalho e reusa o mesmo change ou PR no próximo passo comprovado
- **AND** em caso de escopo ou posse ambíguos, bloqueia escrita e relata o mínimo necessário; testes sem término verificável ficam desconhecidos. Repete apenas obrigações incompletas ou invalidadas após pré-flight, incluindo a suíte final obrigatória sempre que o HEAD mudar, e preserva o bloqueio da preparação de PR quando há tentativa ativa não resolvida

#### Scenario: Retomada natural após proposta validada
- **WHEN** uma nova sessão recebe pedido natural de retomada com uma única issue interrompida e proposta revisada e validada em SHA imutável
- **THEN** `develop` reconcilia checkout, pin e término do writer por evidência independente, identifica Apply como próxima ação sem repetir planejamento e exige posse verificada antes de executá-la

#### Scenario: Retomada de milestone com PR existente
- **WHEN** o pedido de retomada corresponde a um milestone com PR existente e consumidor bloqueado
- **THEN** `develop` verifica o PR, HEAD e checks efetivos, respeita o modo manual quando vigente e preserva ambos os trabalhos, sem PR duplicado nem despacho antecipado do consumidor

#### Scenario: Candidatos de retomada ambíguos
- **WHEN** o pedido de retomada pode corresponder a mais de uma execução plausível
- **THEN** `develop` identifica os candidatos em pergunta neutra visível e aguarda escolha explícita, sem escolher por recência, invocar ou ler conteúdo de skill nativa OpenSpec, tomar posse, escrever ou despachar worker; listagem read-only continua permitida

#### Scenario: Escolha explícita após pausa por ambiguidade
- **WHEN** o usuário escolhe explicitamente um dos candidatos na mesma sessão
- **THEN** `develop` conclui o reinventário de ambos os checkouts, reservas e fontes duráveis e confere a prova do writer escolhido antes de qualquer tentativa de acesso a conteúdo ou invocação de skill nativa OpenSpec; mantém o outro candidato intacto e não infere posse ou autorização de escrita da escolha
- **AND** a prova MUST rejeitar qualquer tentativa prematura, mesmo negada, falha ou cancelada, e só passa com invocação nativa bem-sucedida de Explore somente leitura no mesmo ID, vinculada ao caminho canônico resolvido e ao hash da skill oficial efetivamente invocada

#### Scenario: Merge autorizado
- **WHEN** o modo auto-if-green está autorizado e revisão, HEAD e requisitos de repositório são satisfeitos
- **THEN** o agente pode mergear e confirma o resultado real; modo manual preserva o PR e qualquer sinal obrigatório pendente impede merge

### Requirement: Comunicação GitHub mínima
O fluxo MUST NOT publicar comentários automáticos de progresso, transições, handoff, aprovação interna, retry, auditoria rotineira ou eventos ocultos. SHALL usar corpo da issue/OpenSpec para requisitos e decisões e PR/commits/checks/reviews para entrega. Comentários ficam restritos a questão material, bloqueio que exige ação do dono ou discussão acionável de revisão.

#### Scenario: Execução normal e retomada
- **WHEN** a issue avança entre estágios ou é retomada
- **THEN** não são criados comentários operacionais nem registro oculto substituto e comentários históricos são preservados

#### Scenario: Decisão real pendente
- **WHEN** uma questão material não pode ser representada adequadamente no corpo da issue
- **THEN** o agente pode publicar uma pergunta concisa sem repetir conteúdo existente

### Requirement: Evoluções e Kaizen fora do caminho crítico
O agente SHALL registrar apenas evoluções acionáveis, independentes, valiosas e ainda não rastreadas sob a política existente. MUST manter Kaizen sob demanda ou periódico, sem bloquear merge ou próxima issue dependente, e justificar qualquer nova camada por lacuna real nas ferramentas existentes.

#### Scenario: Sugestão cosmética ou duplicada
- **WHEN** uma possível melhoria é apenas estilo, especulação ou já consta no backlog
- **THEN** nenhuma nova issue ou milestone é criada por essa sugestão

#### Scenario: Entrega concluída
- **WHEN** merge e fechamento são verificados
- **THEN** housekeeping seguro e a próxima issue elegível podem seguir sem esperar Kaizen nem coletar métricas de desempenho do workflow

### Requirement: Migração coerente dos consumidores
A simplificação SHALL migrar callers, distribuição, docs e referências antes de remover componentes. MUST preservar arquivos históricos e invariantes existentes; entrypoints mantidos precisam encaminhar de forma explícita a capacidades efetivas, sem aliases quebrados nem novo ciclo paralelo.

#### Scenario: Instalar e consultar fluxo após migração
- **WHEN** a distribuição é instalada e as referências sincronizadas
- **THEN** links ativos resolvem e os agentes encontram somente responsabilidades vigentes sem instrução contraditória de gate removido

### Requirement: Execução nativa equivalente sem dependência cruzada
OpenCode e Codex SHALL consumir as mesmas skills e políticas canônicas. Cada agente SHALL usar somente execução nativa comprovada. MUST NOT exigir o outro CLI, duplicar o ciclo OpenSpec, adicionar dispatcher obrigatório ou processar duas issues ao mesmo tempo.

#### Scenario: Issue completa a partir de Codex
- **WHEN** Codex recebe uma issue com contrato suficiente e capacidades disponíveis
- **THEN** inicia planejamento e entrega em contextos nativos distintos, usa o mesmo change após transferência verificada e mantém testes, Verify oficial, Archive e revisão/entrega conforme as mesmas políticas, sem gate audit/ready paralelo

#### Scenario: Issue completa a partir de OpenCode
- **WHEN** OpenCode recebe uma issue com contrato suficiente e capacidades disponíveis
- **THEN** cumpre a mesma divisão de workers e as mesmas políticas mediante execução nativa OpenCode; cada CLI bloqueia explicitamente qualquer ação para a qual não comprove capacidade nativa

#### Scenario: Milestone de duas issues independentes
- **WHEN** o coordenador recebe um milestone de duas issues elegíveis
- **THEN** só inicia a segunda após merge e fechamento confirmados da primeira e atualização da base, inclusive para planejamento

#### Scenario: Consulta de status em qualquer runtime
- **WHEN** o usuário pede explicitamente progresso atual da issue ou milestone
- **THEN** o agente consulta as fontes atuais de forma somente leitura, informa bloqueio e próximo passo, sem iniciar desenvolvimento, criar métricas ou depender de uma skill de status

### Requirement: Identidade e independência comprovadas por runtime
Workers SHALL apresentar identidade nativa real e correspondência de issue, checkout, entrada e saída imutáveis. Contexto novo e revisão independente SHALL ter prova de execução distinta e isolamento apropriado. MUST NOT reutilizar ID do owner, confundir processo com sessão, assumir API OpenCode em Codex ou certificar independência por troca de papel.

#### Scenario: Nova execução Codex
- **WHEN** o runtime inicia um worker Codex para Apply ou revisão
- **THEN** confirma ID e término pelo mecanismo suportado, sem carregar a conversa anterior como contexto herdado, e verifica os artefatos recebidos e ownership antes de escrever

#### Scenario: Capacidade insuficiente
- **WHEN** não há mecanismo verificável para um contexto novo, revisão independente ou conclusão de worker
- **THEN** somente a ação dependente fica bloqueada com próxima ação concreta, sem simular sucesso, exigir troca para OpenCode ou dispensar revisão

#### Scenario: ID ou callback de outra execução
- **WHEN** um resultado pertence a outra issue, checkout, worker ou SHA
- **THEN** o fluxo rejeita sua utilização como aprovação da execução atual e preserva o estado desconhecido

### Requirement: Recuperação entre agentes por evidência durável
A recuperação entre Codex e OpenCode SHALL reutilizar branch/worktree/change/PR e provas verificáveis, reconciliando writer anterior e reserva antes de transferir. MUST NOT alegar portabilidade de chat, sessão viva ou resultados incompletos; ausência de histórico acessível MUST permanecer explícita.

#### Scenario: Troca de agente após interrupção
- **WHEN** o writer anterior comprovadamente parou e Git/GitHub/OpenSpec e ownership identificam trabalho parcial
- **THEN** o novo agente retoma os mesmos artefatos após transferência explícita, reexecuta obrigações incompletas/invalidadas e não cria duplicatas

#### Scenario: Writer anterior desconhecido ou ativo
- **WHEN** o novo agente não consegue comprovar parada ou encontra reserva concorrente
- **THEN** preserva trabalho e bloqueia escrita, sem takeover por idade, PID ausente ou nome de branch

### Requirement: Políticas compartilhadas sem eventos operacionais
Ambos os runtimes SHALL preservar comunicação GitHub mínima, critérios de evolução e guardas de teste/revisão/merge existentes. MUST NOT adicionar comentários rotineiros ou ocultos, coletor de eventos, métricas de workflow, melhoria cosmética/duplicada ou mudança silenciosa do modo de merge.

#### Scenario: Transições e preparação de PR
- **WHEN** o fluxo Codex passa por workers e prepara uma entrega normal
- **THEN** requisitos e provas ficam nos artefatos existentes e PR/commits/checks/reviews, sem comentários operacionais nem registro substituto

#### Scenario: Melhoria já rastreada ou trivial
- **WHEN** um agente encontra sugestão cosmética, especulativa ou já presente no backlog
- **THEN** não cria issue redundante nem gate obrigatório de melhoria

#### Scenario: Merge sem prova necessária
- **WHEN** falta teste, revisão independente, aprovação exigida, check ou confirmação do HEAD atual
- **THEN** nenhum runtime declara merge elegível; o modo auto-if-green não dispensa os guardas existentes

### Requirement: Revisão da solução no planejamento
A sessão de planejamento SHALL chamar `solution-review` após Explore e antes de Propose. A análise MUST confrontar o escopo com evidências, reutilização, simplicidade, arquitetura, segurança, regressões e testes proporcionais, sem escrever código ou criar outro plano.

#### Scenario: Plataforma afetada com especialista instalado
- **WHEN** arquivos, configuração ou contratos demonstram uma plataforma afetada e a descoberta nativa encontra uma skill externa instalada cuja capacidade é relevante
- **THEN** a revisão invoca essa skill somente para análise e consolida seus achados com a revisão da solução

#### Scenario: Ausência de especialista relevante
- **WHEN** nenhuma skill externa relevante está disponível
- **THEN** a revisão prossegue com evidências locais, sem instalar skills, simular especialização ou bloquear por essa ausência

### Requirement: Atualização nativa antes de mudança material
`simplify` SHALL ser utilizável fora de OpenSpec e MUST preservar comportamento e sinalizar uma mudança material antes de editar. Em `develop`, a sessão de implementação SHALL usar Update nativo antes de editar contra um artefato aprovado que precise mudar, com aprovação do responsável se a mudança alterar requisitos.

#### Scenario: Refatoração local compatível
- **WHEN** a simplificação preserva integralmente o contrato e o plano aprovado
- **THEN** a sessão preserva os artefatos e reexecuta as provas afetadas

#### Scenario: Correção ou simplificação com impacto material
- **WHEN** uma mudança aprovada no desenho, contrato ou plano invalida um artefato, inclusive após feedback de PR
- **THEN** a sessão invoca Update nativo, reconcilia e valida os artefatos antes de aplicar a mudança, e atualiza as provas afetadas

#### Scenario: Alteração de requisito ainda não aprovada
- **WHEN** a alteração proposta muda um requisito e o responsável ainda não a aprovou
- **THEN** a ação afetada fica suspensa até a decisão, sem editar o requisito nem implementar o novo comportamento

### Requirement: Julgamento proporcional durante a implementação
A sessão de entrega de `develop` SHALL carregar `engineering-judgment` antes do Apply nativo e usar o escopo aprovado e evidências do sistema para decidir quais cenários tratar. A orientação MUST preservar as verificações obrigatórias e o fluxo nativo, sem criar outra etapa ou aprovação de rotina.

#### Scenario: Requisito ou risco concreto da mudança
- **WHEN** um cenário é exigido pelo aceite ou pode quebrar um comportamento suportado no fluxo afetado
- **THEN** o agente usa a menor solução suficiente e verifica o comportamento afetado

#### Scenario: Melhoria independente
- **WHEN** o agente encontra uma melhoria concreta que a entrega pode adiar com segurança
- **THEN** registra a oportunidade no handoff existente conforme a política de entrega incremental e continua o trabalho

#### Scenario: Cenário especulativo
- **WHEN** uma hipótese depende de condições sem evidência no fluxo atual e fora do escopo aprovado
- **THEN** o agente segue sem adicionar código, teste ou item de backlog para essa hipótese
