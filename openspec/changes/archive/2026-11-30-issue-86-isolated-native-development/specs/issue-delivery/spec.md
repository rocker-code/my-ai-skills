# Spec Delta

## ADDED Requirements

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

## MODIFIED Requirements

### Requirement: Ciclo nativo sem gates duplicados
`develop` SHALL selecionar e supervisionar o trabalho; a sessão principal MUST NOT explorar ou implementar. Duas sessões nativas distintas e sequenciais SHALL planejar e entregar no mesmo checkout isolado, com transferência de posse, artefatos OpenSpec e contexto mínimo. O primeiro worker termina antes do segundo; o fluxo MUST reexplorar somente mudanças materiais e validar o pin exato antes de Apply, sem aprovação humana rotineira.

#### Scenario: Issue completa ou planejamento recuperado
- **WHEN** uma issue tem requisitos completos ou proposta existente validada compatível
- **THEN** a primeira sessão executa Explore, `solution-review` e Propose onde necessários, ou recupera o planejamento comprovado; entrega o pin validado e termina, sem audit/ready separado, segunda exploração obrigatória ou plano duplicado
- **AND** a segunda sessão inicia em contexto novo, verifica o checkout, a posse e o mesmo pin, executa Apply, checks, Verify conforme política e Archive, chama `update-changelog` e conduz o PR, feedback, CI e merge autorizado

#### Scenario: Mudança material
- **WHEN** nova evidência altera comportamento, autorização, dados ou contrato validado
- **THEN** somente a ação afetada para, a proposta é revista e validada novamente e decisões materiais não resolvidas são escaladas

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
