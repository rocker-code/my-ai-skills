# Spec Delta

## MODIFIED Requirements

### Requirement: Armazenamento acessível entre sessões
Registros e artefatos SHALL ser armazenados fora da árvore de trabalho, em `<git-common-dir>/ai-workflow/evidence/<evidence_id>/`, de modo que qualquer worktree ou sessão do mesmo clone os encontre pelo `evidence_id`; um caminho absoluto de outro ambiente MUST NOT ser a única referência.

#### Scenario: Outra worktree verifica a prova (T1)
- **WHEN** Apply registra a prova numa worktree e a entrega em `develop` ou o revisor independente verifica o mesmo `evidence_id` em outra worktree do mesmo clone com código idêntico
- **THEN** a verificação retorna `verified` sem reexecutar o teste

### Requirement: Precedência dos gates do repositório
Gates obrigatórios SHALL ser tipados `local` ou `hosted`. O gate local exige registro local `verified`/`passed` no HEAD e fingerprint finais. O hosted exige candidato limpo no SHA exato, execução confirmada na origem e vínculo da obrigação ao check obrigatório definido pela política efetiva do ramo-base. Projeção pública e manifesto importado MUST NOT definir esse vínculo. Resultado hosted nunca satisfaz gate local; `unaffected` não aprova gate.

#### Scenario: CI antigo para gate local (AC5)
- **WHEN** existe apenas um resultado hospedado aprovado e a obrigação é um gate `local` obrigatório
- **THEN** a verificação retorna `not_applicable` para essa obrigação e ela permanece pendente

#### Scenario: CI do candidato exato para gate hospedado
- **WHEN** a obrigação é um gate `hosted`, a política efetiva do ramo-base a vincula a um workflow/check obrigatório e a API confirma que o job/check desse run passou no SHA do candidato limpo
- **THEN** a verificação retorna `verified` para essa obrigação

#### Scenario: Run não relacionado no mesmo SHA
- **WHEN** um manifesto importado atribui a obrigação a um run bem-sucedido no SHA correto, mas o workflow/check do run não é o mapeado pela política efetiva do ramo-base
- **THEN** a execução pode estar confirmada, mas a obrigação permanece pendente; o manifesto não cria nem altera o vínculo do gate

#### Scenario: Execução hospedada confirmada sem vínculo à obrigação
- **WHEN** a execução hosted publicada é confirmada pela API mas não há política/mapeamento confiável ou job/check específico confirmado que a associe ao gate
- **THEN** a execução é `verified`, mas a obrigação permanece pendente

#### Scenario: Resultado hospedado não confirmável
- **WHEN** apenas metadados de um resultado hospedado estão disponíveis e sua origem/status não podem ser conferidos
- **THEN** o estado permanece `metadata_only` e o gate `hosted` continua pendente

#### Scenario: CI de outro SHA para gate hospedado
- **WHEN** a obrigação é um gate `hosted` e o registro hospedado tem `head` diferente do candidato
- **THEN** a verificação retorna `stale` e a obrigação permanece pendente

#### Scenario: Gate obrigatório após mudança fora do escopo
- **WHEN** um gate obrigatório foi registrado e o candidato altera um caminho fora dos caminhos relevantes declarados
- **THEN** a obrigação continua exigindo nova execução

#### Scenario: Archive e prepare-pr alteram HEAD após uma suíte anterior
- **WHEN** archive/sync ou alterações da preparação do PR em `develop` são commitados após um teste anterior, mesmo sem mudança do código de produção
- **THEN** o gate local final anterior é `stale`; a entrega em `develop` SHALL executar, registrar e verificar novamente a suíte final no HEAD limpo após o último commit, antes de enviar o candidato e abrir ou atualizar o PR; o revisor independente confirma a mesma revisão antes de aprovar

#### Scenario: Commit posterior ao gate final
- **WHEN** qualquer commit muda HEAD depois da suíte final, inclusive correção de PR ou alteração de template/artefato OpenSpec
- **THEN** o gate final não é reutilizado e SHALL ser reexecutado e registrado no novo HEAD; o `evidence_id` fica fora do commit para evitar ciclo

### Requirement: Handoff de prova no workflow
Apply SHALL encerrar com os `evidence_id` na matriz e no handoff. A entrega em `develop` e, quando exigido, o revisor independente SHALL verificar cada registro no candidato e relatar estado e resultado por obrigação. A entrega SHALL recuperar ou reexecutar prova não verificada e confirmar a suíte obrigatória no HEAD final limpo antes do push e da abertura ou atualização do PR. Qualquer mudança de HEAD exige reexecução do gate final.

#### Scenario: prepare-pr com prova reaproveitável
- **WHEN** as provas reaproveitáveis do handoff estão `verified` para o candidato e o gate final obrigatório foi executado e verificado no próprio HEAD
- **THEN** a entrega em `develop` reaproveita essas provas sem repetir rodadas válidas e a seção Validation do PR traz uma linha por obrigação no formato `PASS|FAIL|NOT RUN: <obrigação> — evidence:<id> (<estado>)`

#### Scenario: prepare-pr com prova inacessível
- **WHEN** um registro do handoff não é encontrado nem importável
- **THEN** a entrega e o revisor reportam a obrigação como não verificada e o escopo de recuperação; falta de prova obrigatória impede aprovação

#### Scenario: Recuperação seletiva sem enfraquecer gates
- **WHEN** a prova está `stale/affected`, `incomplete`, `ambiguous`, `not_applicable` ou local `metadata_only`
- **THEN** a entrega recupera/importa pacote quando aplicável ou reexecuta a obrigação afetada; o gate final após mudança do HEAD é sempre reexecutado e hosted confirmado exige vínculo verificável à obrigação. O revisor confere o vínculo e o resultado no candidato, sem alterar provas nem dispensar gates
