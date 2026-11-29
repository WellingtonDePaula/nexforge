# Minimundo – GameBoard: Sistema de Organização de Tarefas para Desenvolvimento de Jogos (Unity)

*GameBoard. Trabalho AV6 – IFC.*

## Descrição do minimundo

Equipes de desenvolvimento de jogos na Unity reúnem pessoas de áreas muito diferentes (programação, arte 2D e 3D, animação, game design, level design, áudio e testes) que precisam coordenar o trabalho em um mesmo projeto. O GameBoard permite que essas equipes organizem seu trabalho em tarefas, acompanhadas em um quadro no estilo kanban.

Tarefas são criadas para registrar uma unidade de trabalho do jogo, como "Implementar pulo duplo do jogador", "Modelar o inimigo Golem", "Corrigir bug de colisão na fase 2" ou "Compor trilha do menu principal". Uma tarefa pertence a um projeto, é classificada por um tipo (funcionalidade, bug, asset, melhoria, documentação), por uma prioridade e por uma área (por exemplo, "Programação", "Arte 3D", "Áudio"), e pode receber etiquetas livres (por exemplo, "UI", "Fase 2", "Chefe final"). Uma tarefa possui um criador e um ou mais responsáveis, e pode ser dividida em subtarefas. Uma tarefa também pode depender de outra: uma animação não deve ser iniciada antes de o modelo estar pronto, por exemplo.

Cada projeto possui seu próprio quadro, formado por colunas ordenadas (por exemplo, "Backlog", "A fazer", "Em andamento", "Em revisão", "Concluída"). A coluna em que a tarefa está indica o seu estado atual. Uma coluna pode ter um limite de tarefas em andamento (limite WIP). Projetos podem ainda ser organizados em sprints, que são ciclos de trabalho com data de início, data de fim e um objetivo; as tarefas podem ser associadas a uma sprint.

O sistema funciona com múltiplas organizações, ou seja, é multi-tenant. Uma organização representa um estúdio, uma equipe ou uma turma (por exemplo, "Equipe Fabtec 2026", "Estúdio Pixel Norte"). Um usuário pertence a no mínimo uma organização, escolhida quando ele se cadastra por meio de um código de convite, e pode ser vinculado a outras por um superadmin. Dentro de um projeto, cada usuário participa com um papel: gerente (administra o projeto, o quadro e os membros), membro (cria e edita tarefas) ou observador (apenas visualiza e comenta).

Todo o trabalho realizado em uma tarefa é rastreável: cada mudança de coluna, responsável, prioridade ou prazo fica registrada em um histórico. Usuários podem comentar tarefas e anexar referências, como links de commits, builds, imagens de referência e caminhos de cenas, prefabs ou assets da Unity relacionados.

Todos os dados do sistema são privados à organização: apenas usuários vinculados à organização do projeto podem visualizá-lo, e dentro dele conforme o seu papel.

## Principais recursos

- Cadastro e login com email e senha, com entrada na organização por código de convite
- Sistema multi-tenant (várias organizações isoladas)
- Quadro kanban por projeto, com colunas configuráveis e limite WIP
- Mover tarefas entre colunas (arrastar e soltar) com registro de histórico
- Classificação por tipo, prioridade, área e etiquetas
- Subtarefas e dependências entre tarefas (bloqueios)
- Sprints com visão de progresso (tarefas concluídas / total)
- Comentários e anexos nas tarefas, incluindo referências a assets da Unity
- Filtros por responsável, área, etiqueta, sprint e prioridade
- Painel de resumo por projeto (tarefas por área, por responsável e atrasadas)

## Descrição das entidades

### Uma organização (tenant) possui:

- um identificador único
- um nome (exemplos: "Equipe Fabtec 2026", "Estúdio Pixel Norte")
- um código de convite, usado no cadastro de novos usuários
- uma data de criação
- RELACIONAMENTO: lista de usuários vinculados, projetos, áreas e etiquetas da organização

**RN001:** o nome da organização é único no sistema. **RN002:** todas as entidades relacionadas a uma organização têm integridade referencial com ela (chave estrangeira). **RN003:** o código de convite é único no sistema e pode ser regenerado por um superadmin.

### Um usuário possui:

- um identificador único
- um nome
- um email
- uma senha (armazenada como hash)
- uma data de criação
- uma observação, para registros textuais quaisquer
- um indicador (flag) de superadmin
- um indicador (flag) de ativo ou não
- RELACIONAMENTO: uma lista de organizações às quais o usuário pertence
- RELACIONAMENTO: uma lista de projetos em que participa (com o papel em cada um)
- RELACIONAMENTO: uma lista de tarefas pelas quais é responsável

**RN004:** o email é único no sistema. **RN005:** todo usuário pertence a pelo menos uma organização. **RN006:** ao se cadastrar, o usuário informa o código de convite de uma organização e passa a pertencer a ela. Para vincular outras organizações, é necessária a ação de um superadmin. **RN007:** usuários inativos não podem fazer login nem ser definidos como responsáveis de tarefas. **RN008:** o superadmin tem acesso completo, mas apenas às organizações às quais está vinculado. **RN009:** um usuário só pode ser removido de uma organização se não houver tarefas ou projetos dessa organização associados a ele como responsável ou gerente. **RN010:** o hash da senha nunca é exibido nem retornado pela API.

### Um projeto possui:

- um identificador único
- um nome (exemplo: "Jogo de plataforma Cavernas")
- uma descrição
- a organização à qual pertence
- uma data de criação
- uma data de início e uma data prevista de término (opcionais)
- um indicador (flag) de arquivado ou não
- RELACIONAMENTO: uma lista de membros, de colunas, de sprints e de tarefas

**RN011:** o nome do projeto é único dentro da mesma organização. **RN012:** a data prevista de término, se informada, não pode ser anterior à data de início (CHECK no banco de dados). **RN013:** projetos arquivados ficam apenas para consulta: não é possível criar ou alterar tarefas neles, mas nenhum dado é removido. **RN014:** ao criar um projeto, o sistema cria automaticamente as colunas padrão "Backlog", "A fazer", "Em andamento", "Em revisão" e "Concluída", e o usuário que o criou passa a ser gerente. **RN015:** todo projeto deve ter ao menos um gerente.

### Um membro de projeto (vínculo usuário–projeto) possui:

- um identificador único
- o usuário
- o projeto
- um papel: gerente, membro ou observador
- uma data de entrada

**RN016:** um usuário só pode ser adicionado a projetos da organização à qual pertence. **RN017:** o par (usuário, projeto) é único: um usuário tem um único papel em cada projeto. **RN018:** observadores apenas visualizam e comentam; membros criam e editam tarefas; gerentes também administram colunas, sprints e membros do projeto. O superadmin da organização pode tudo.

### Uma área possui:

- um identificador único
- um nome (exemplos: Programação, Arte 2D, Arte 3D, Animação, Game Design, Level Design, Áudio, QA)
- uma cor, para auxiliar a apresentação das tarefas
- a organização à qual pertence
- RELACIONAMENTO: uma lista reversa das tarefas da área

**RN019:** o nome da área é único dentro da organização. **RN020:** uma área só pode ser excluída se não houver tarefas associadas a ela; caso contrário, deve ser apenas desativada.

### Uma etiqueta possui:

- um identificador único
- um nome (exemplos: "UI", "Fase 2", "Chefe final", "Otimização")
- uma cor
- a organização à qual pertence
- RELACIONAMENTO: uma lista reversa das tarefas que a utilizam (uma tarefa pode ter várias etiquetas, e uma etiqueta pode estar em várias tarefas)

**RN021:** o nome da etiqueta é único dentro da organização. **RN022:** uma tarefa só pode receber etiquetas da mesma organização do seu projeto.

### Uma coluna (do quadro) possui:

- um identificador único
- o projeto ao qual pertence
- um nome (exemplo: "Em revisão")
- uma posição (ordem de exibição no quadro)
- um tipo de estado: pendente, em andamento ou concluída (usado para saber se a tarefa está finalizada, independentemente do nome da coluna)
- um limite de tarefas simultâneas (WIP), opcional

**RN023:** o nome da coluna é único dentro do projeto, e a posição também (UNIQUE no banco de dados). **RN024:** se a coluna tem limite WIP, não é permitido mover para ela uma tarefa que faça o número de tarefas ativas exceder o limite. **RN025:** uma coluna só pode ser removida se estiver vazia; caso contrário, as tarefas devem antes ser movidas para outra coluna. **RN026:** todo projeto deve ter pelo menos uma coluna do tipo "concluída".

### Uma sprint possui:

- um identificador único
- o projeto ao qual pertence
- um nome (exemplo: "Sprint 3 – Protótipo jogável")
- um objetivo (descrição curta)
- uma data de início e uma data de fim
- um status: planejada, ativa ou encerrada

**RN027:** a data de início deve ser menor ou igual à data de fim (CHECK no banco de dados). **RN028:** um projeto pode ter no máximo uma sprint ativa por vez. **RN029:** ao encerrar uma sprint, as tarefas não concluídas podem ser movidas para a próxima sprint ou voltar ao backlog (sem sprint). **RN030:** o intervalo de datas de sprints do mesmo projeto não pode se sobrepor.

### Uma tarefa possui:

- um identificador único
- o projeto ao qual pertence
- um título
- uma descrição
- um tipo: funcionalidade, bug, asset, melhoria ou documentação
- uma prioridade: baixa, média, alta ou crítica
- a coluna em que se encontra (estado atual)
- a área à qual pertence
- a sprint associada (opcional)
- o usuário que a criou (criador)
- uma estimativa de esforço em horas (opcional)
- uma data de criação
- uma data limite (opcional)
- uma data de conclusão (preenchida quando a tarefa entra em coluna do tipo "concluída")
- uma referência Unity (opcional): caminho de cena, prefab ou asset relacionado (exemplo: Assets/Scenes/Fase2.unity)
- um indicador (flag) de arquivada ou não
- a tarefa pai, caso seja uma subtarefa (opcional)
- RELACIONAMENTO: uma lista de responsáveis (um ou mais usuários)
- RELACIONAMENTO: uma lista de etiquetas
- RELACIONAMENTO: uma lista de tarefas das quais depende (bloqueadoras)
- RELACIONAMENTO: uma lista de comentários, anexos e registros de histórico

**RN031:** o título é obrigatório e não pode ser vazio. **RN032:** a coluna, a área, a sprint e as etiquetas da tarefa devem pertencer ao mesmo projeto (ou à mesma organização, no caso de área e etiqueta) da tarefa. **RN033:** os responsáveis devem ser membros do projeto da tarefa, com papel de gerente ou membro (observadores não podem ser responsáveis). **RN034:** uma tarefa criada sem coluna informada vai para a primeira coluna do projeto ("Backlog"). **RN035:** a data de conclusão só pode estar preenchida se a tarefa estiver em coluna do tipo "concluída"; ao sair dessa coluna, ela volta a ser nula. **RN036:** uma tarefa não pode ser movida para uma coluna do tipo "em andamento" ou "concluída" enquanto houver tarefa bloqueadora não concluída, exceto por um gerente, que deve registrar o motivo. **RN037:** a subtarefa pertence ao mesmo projeto da tarefa pai, e não é permitido criar ciclos (uma tarefa não pode ser pai de si mesma, direta ou indiretamente). **RN038:** a tarefa pai só pode ser movida para coluna "concluída" se todas as suas subtarefas estiverem concluídas. **RN039:** tarefas não são excluídas fisicamente; são arquivadas, para preservar o histórico. **RN040:** a criação, edição e movimentação de tarefas pode ser feita por membros e gerentes do projeto e pelo superadmin da organização.

### Uma dependência entre tarefas possui:

- a tarefa dependente
- a tarefa bloqueadora
- a data de registro

**RN041:** uma tarefa não pode depender de si mesma, e o par (dependente, bloqueadora) é único (CHECK e UNIQUE no banco de dados). **RN042:** as duas tarefas devem pertencer ao mesmo projeto, e a dependência não pode formar ciclo.

### Um comentário possui:

- um identificador único
- a tarefa comentada
- o usuário autor
- um texto
- uma data de criação
- um indicador de editado ou não

**RN043:** o texto não pode ser vazio. **RN044:** qualquer participante do projeto (inclusive observador) pode comentar; somente o autor pode editar seu comentário, e somente o autor, um gerente ou o superadmin podem removê-lo.

### Um anexo possui:

- um identificador único
- a tarefa à qual pertence
- o usuário que o adicionou
- um tipo: link, imagem de referência, commit, build ou asset Unity
- uma URL ou caminho
- uma descrição curta
- uma data de registro

**RN045:** o anexo é sempre uma referência (URL ou caminho); o sistema não armazena arquivos binários. **RN046:** apenas membros, gerentes e o superadmin podem adicionar anexos.

### Um registro de histórico possui:

- um identificador único
- a tarefa afetada
- o usuário que realizou a ação
- o campo alterado (exemplos: coluna, responsável, prioridade, data limite)
- o valor anterior e o novo valor
- a data e hora da alteração
- uma justificativa (opcional; obrigatória quando a regra RN036 é contornada por um gerente)

**RN047:** registros de histórico são criados automaticamente pelo sistema a cada alteração relevante e não podem ser editados nem removidos. **RN048:** a alteração da tarefa e a criação do seu registro de histórico ocorrem de forma transacional: se uma falhar, a outra não é efetivada.

## Exemplos de dados

- Organização: "Equipe Fabtec 2026" (código de convite: FABTEC26)
- Projeto: "Cavernas – jogo de plataforma 2D"
- Áreas: Programação, Arte 2D, Animação, Level Design, Áudio
- Colunas: Backlog, A fazer, Em andamento, Em revisão, Concluída (limite WIP de 3 em "Em andamento")
- Sprint: "Sprint 1 – Protótipo jogável" (01/12 a 14/12)
- Tarefas: "Implementar movimentação e pulo do jogador" (funcionalidade, alta, Programação); "Desenhar sprite sheet do jogador" (asset, alta, Arte 2D); "Animar corrida do jogador" (asset, média, Animação, depende do sprite sheet); "Corrigir colisão com plataformas móveis" (bug, crítica, Programação)
- Etiquetas: "Jogador", "Fase 1", "Bug", "UI"
