# Arquitetura do sistema – GameBoard

*Etapa 7 do trabalho AV6. Complementa o minimundo (etapa 6).*

## 1. Visão geral

O GameBoard é uma aplicação web dividida em duas partes que se comunicam por uma API REST em JSON:

- **Frontend:** aplicação React com Next.js e Tailwind CSS, responsável pelas telas (quadro kanban, listas, formulários, painel de resumo).
- **Backend:** API em Python com Flask, organizada em três camadas (models, services e routes), usando SQLAlchemy como ORM, migrations para o esquema do banco e JWT para autenticação.
- **Banco de dados:** PostgreSQL, com um banco para os dados do ano corrente e outro banco, com o mesmo esquema, para os dados históricos (ver seção 8).
- **Hospedagem:** Vercel para o frontend e para a API Flask (funções serverless em Python), com um PostgreSQL gerenciado compatível com a Vercel.

O código fica em um repositório público do GitHub, com um README.md explicando como baixar, configurar e executar o sistema, e prints da execução local.

## 2. Diretrizes de código

1. **Código legível.** Nomes claros (em português ou inglês, mas sem misturar no mesmo módulo), funções pequenas com uma única responsabilidade e comentários apenas onde a regra de negócio não é óbvia. Legibilidade facilita o entendimento de toda a equipe e a revisão do código gerado com apoio de IA.
2. **Frameworks usados atualmente no mercado.** React com Next.js no frontend e Flask com SQLAlchemy no backend, pela ampla adoção e documentação.
3. **Uma regra de negócio, um lugar.** As regras do minimundo (RN001 a RN048) ficam nos services. As que podem ser garantidas pelo banco (CHECK, UNIQUE, chaves estrangeiras) também são declaradas nos models e nas migrations.

## 3. Tecnologias

| Camada | Tecnologia | Papel |
| --- | --- | --- |
| Frontend | React + Next.js (App Router) | Páginas, rotas, renderização no servidor e hidratação no cliente |
| Frontend | Tailwind CSS | Estilos |
| Backend | Python + Flask | Servidor da API |
| Backend | flask-smorest | Blueprints, validação com schemas (Marshmallow) e documentação OpenAPI/Swagger automática |
| Backend | SQLAlchemy + Flask-SQLAlchemy | ORM |
| Backend | Flask-Migrate (Alembic) | Migrations do esquema, usadas desde o início |
| Backend | flask-jwt-extended | Geração e validação de JWT (token de acesso e de renovação) |
| Backend | bcrypt (ou werkzeug.security) | Hash de senhas |
| Banco | PostgreSQL | Dados do ano corrente e banco histórico |
| Infra | Vercel | Hospedagem do frontend e da API |

## 4. Frontend (Next.js)

O servidor do Next permite renderizar páginas no servidor e depois hidratá-las no cliente, atualizando a interface conforme os dados mudam, e carregar o frontend no navegador de uma só vez. Os estilos são escritos com utilitários do Tailwind.

Organização proposta (App Router):

```
frontend/
  src/
    app/
      login/page.tsx            # tela de login
      cadastro/page.tsx         # cadastro com código de convite
      projetos/page.tsx         # lista de projetos
      projetos/[id]/page.tsx    # quadro kanban do projeto
      projetos/[id]/sprints/    # sprints do projeto
      layout.tsx
    components/                 # Quadro, Coluna, CartaoTarefa, FormularioTarefa...
    services/                   # funções que chamam a API (authService, tarefaService...)
    lib/                        # cliente HTTP, tratamento de erros
    types/                      # tipos TypeScript das entidades
  next.config.js                # rewrites de /api/* para o backend
  tailwind.config.js
```

Princípios do frontend:

- As páginas não chamam `fetch` diretamente: usam a pasta `services/`, que concentra as chamadas à API.
- O navegador sempre chama `/api/...` na mesma origem; o Next encaminha (rewrite) para o backend Flask. Isso evita problemas de CORS e permite guardar o JWT em cookie httpOnly.
- A última categoria/filtro escolhido no quadro pode ser guardada no navegador (localStorage), para reabrir o quadro como o usuário deixou.

## 5. Backend (Flask) em três camadas

```
backend/
  app/
    __init__.py          # create_app: configuração, extensões, blueprints
    extensions.py        # db, migrate, jwt, api (smorest)
    models/              # camada 1: classes SQLAlchemy
    schemas/             # validação e serialização (Marshmallow)
    services/            # camada 2: regras de negócio e transações
    routes/              # camada 3: endpoints (blueprints do flask-smorest)
    commands/            # comandos de linha (ex.: arquivamento anual)
  migrations/            # gerado pelo Flask-Migrate
  tests/
  requirements.txt
```

**Models.** Uma classe por entidade do minimundo (Organizacao, Usuario, Projeto, MembroProjeto, Area, Etiqueta, Coluna, Sprint, Tarefa, DependenciaTarefa, Comentario, Anexo, HistoricoTarefa), com relacionamentos, chaves estrangeiras e as restrições que podem ficar no banco (por exemplo, CHECK de datas da sprint e UNIQUE de posição de coluna). Models não têm regras de negócio além das restrições declarativas.

**Services.** Recebem dados já validados, aplicam as regras de negócio, controlam as transações e devolvem objetos de domínio ou erros claros. Exemplos: `TarefaService.mover(tarefa_id, coluna_id, usuario)` verifica limite WIP, dependências e subtarefas (RN024, RN036, RN038) e grava o histórico na mesma transação (RN048); `SprintService.encerrar(...)` trata as tarefas pendentes (RN029); `AuthService` cuida de cadastro e login.

**Routes.** Blueprints do flask-smorest, finos: recebem a requisição, validam com um schema, verificam o JWT e o papel do usuário, chamam o service e devolvem a resposta com o código HTTP correto. Nenhuma regra de negócio fica nas rotas.

Fluxo de uma requisição: **rota → schema (validação) → service (regras e transação) → model (ORM) → banco**, e o caminho inverso para a resposta.

## 6. Autenticação, autorização e multi-tenant

- **Cadastro:** o usuário informa nome, email, senha e o código de convite de uma organização (RN006). A senha é guardada apenas como hash.
- **Login:** email e senha geram um token de acesso (curta duração) e um token de renovação (longa duração), ambos JWT. Os tokens são enviados em cookies httpOnly.
- **Autorização:** um decorator das rotas valida o JWT; o service confere se o usuário pertence à organização do projeto e qual é o seu papel no projeto (gerente, membro ou observador, RN018). O superadmin só tem poder nas organizações às quais está vinculado (RN008).
- **Isolamento entre organizações:** toda consulta de projetos, áreas, etiquetas e tarefas é filtrada pela organização do usuário no service, nunca apenas no frontend.
- **Decisão:** como a API é stateless e usa JWT, o flask-login (baseado em sessão) não é necessário. Usamos o flask-jwt-extended, que cumpre o mesmo papel para JWT e funciona melhor em ambiente serverless.

## 7. Banco de dados e migrations

- O esquema é criado e evoluído apenas por migrations (Flask-Migrate), versionadas no repositório.
- Restrições no banco: UNIQUE do email, UNIQUE de (usuário, projeto), UNIQUE de nome por organização, CHECK de datas (projeto e sprint), CHECK de dependência de uma tarefa com ela mesma, e chaves estrangeiras em todas as entidades que se relacionam com a organização (RN002).
- Como a Vercel executa a API em funções serverless, a conexão com o PostgreSQL deve usar pooling (por exemplo, a URL com pooler do provedor) para não esgotar conexões.
- Os dados iniciais (organização, usuários, projeto, áreas, colunas, sprint e tarefas coerentes, como no minimundo) são carregados por um script de seed.

## 8. Exportação e arquivamento anual

Para manter no banco principal apenas os dados do ano corrente, o sistema permite exportar e mover os dados de um ano para o banco histórico.

- **O que é movido:** tarefas arquivadas ou concluídas no ano informado (pela data de conclusão), junto com seus comentários, anexos, histórico, dependências, responsáveis e etiquetas. Tarefas ainda abertas permanecem no banco principal, independentemente do ano.
- **Como:** o comando `flask arquivar-ano --ano 2026` (e o endpoint equivalente, restrito ao superadmin) executa o `ArquivamentoService`, que copia os registros para o banco histórico (uma segunda conexão SQLAlchemy com o mesmo esquema), confere as contagens e só então remove os registros do banco principal.
- **Transação:** a cópia e a remoção são feitas em etapas verificáveis; se qualquer etapa falhar, nada é removido do banco principal (mesma ideia da RN048).
- **Dados de apoio:** usuários, projetos, áreas, colunas e etiquetas continuam no banco principal; o banco histórico guarda cópias mínimas delas, para que os registros movidos continuem legíveis.
- **Exportação:** além de mover, o superadmin pode baixar as tarefas de um ano em CSV ou JSON.

## 9. Diagramas (PlantUML)

Cada diagrama abaixo deve ser copiado para um arquivo separado e aberto no PlantText.

### 9.1 Visão geral da arquitetura (arquivo: visao-geral.puml)

```
@startuml
title GameBoard - Visão geral da arquitetura
skinparam componentStyle rectangle

actor "Usuário" as Usuario

node "Navegador" {
  [Páginas React hidratadas] as UI
}

node "Vercel" {
  package "Frontend Next.js" {
    [Páginas e componentes\n(Tailwind)] as Paginas
    [Services de API\n(fetch)] as ApiCliente
    [Rewrite /api/*] as Rewrite
  }
  package "Backend Flask" {
    [Routes\n(flask-smorest)] as Routes
    [Schemas\n(validação)] as Schemas
    [Services\n(regras de negócio)] as Services
    [Models\n(SQLAlchemy)] as Models
    [Autenticação\n(JWT)] as Jwt
  }
}

database "PostgreSQL\n(ano corrente)" as Db
database "PostgreSQL\n(histórico)" as DbHist

Usuario --> UI
UI --> Paginas
Paginas --> ApiCliente
ApiCliente --> Rewrite : /api/...
Rewrite --> Routes : HTTP + JSON
Routes --> Jwt : valida token
Routes --> Schemas : valida entrada
Routes --> Services
Services --> Models
Models --> Db : SQL
Services ..> DbHist : arquivamento anual
@enduml
```

### 9.2 Fluxo isolado de login (arquivo: fluxo-login.puml)

```
@startuml
title GameBoard - Fluxo de login

actor "Usuário" as Usuario
participant "Tela de login\n(Next.js)" as Front
participant "AuthRoutes" as Routes
participant "AuthService" as Service
participant "Usuario\n(Model)" as Model
database "PostgreSQL" as Db

Usuario -> Front : informa email e senha
Front -> Routes : POST /api/auth/login
Routes -> Routes : valida corpo (schema)
Routes -> Service : autenticar(email, senha)
Service -> Model : buscar por email
Model -> Db : SELECT
Db --> Model : registro do usuário
Model --> Service : usuário

alt usuário inexistente, senha incorreta ou usuário inativo
  Service --> Routes : erro de autenticação
  Routes --> Front : 401 Não autorizado
  Front --> Usuario : exibe mensagem de erro
else credenciais válidas
  Service -> Service : confere hash da senha
  Service -> Service : gera token de acesso e de renovação (JWT)
  Service --> Routes : tokens e organizações do usuário
  Routes --> Front : 200 OK + cookies httpOnly
  Front --> Usuario : redireciona para a lista de projetos
end
@enduml
```

## 10. Execução e entrega

- **Local:** backend com ambiente virtual, utilizando `uv`; frontend com `npm install` e `npm run dev`. Os passos detalhados ficam no README.md.
- **Variáveis de ambiente:** URL dos bancos, chave secreta do JWT e URL do backend, descritas em um arquivo `.env.example` (o `.env` real não é versionado).
- **Hospedagem:** frontend e API na Vercel, com variáveis configuradas no painel do projeto.
- **Repositório:** código público no GitHub, pasta `docs/` com os diagramas `.puml` e os prints da execução local.
