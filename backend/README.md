# nexforge – Backend (Flask)

API REST em JSON do nexforge (organização de tarefas para equipes de jogos Unity), em **três camadas**:
`models` (SQLAlchemy) → `services` (regras de negócio e transações) → `routes` (flask-smorest, finas).
Validação com schemas Marshmallow; autenticação JWT em **cookies httpOnly**; migrations com Flask-Migrate.

## Estrutura

```
backend/
  app/
    models/      # 13 entidades do minimundo + tabelas de associação
    schemas/     # validação/serialização (Marshmallow)
    services/    # regras RN001–RN048, permissões, arquivamento anual
    routes/      # blueprints (auth, organizacoes, classificacao, projetos, tarefas, admin)
    commands/    # flask seed | criar-superadmin | arquivar-ano
  migrations/    # gerado pelo Flask-Migrate
  tests/         # 34 testes (pytest)
  api/index.py + vercel.json   # entrada serverless na Vercel
```

## Executar localmente

```bash
cd backend
uv sync                                        # cria/atualiza .venv a partir do pyproject.toml e uv.lock
cp .env.example .env                           # ajuste as URLs e a JWT_SECRET_KEY
createdb nexforge && createdb nexforge_historico # para servidores postgres
uv run flask db upgrade                        # cria o esquema
uv run flask seed                              # dados de exemplo (opcional)
uv run flask run                               # [http://127.0.0.1:5000](http://127.0.0.1:5000)
```

- Swagger/OpenAPI: `http://127.0.0.1:5000/api/docs`
- Para testar pelo Swagger em desenvolvimento, use `JWT_COOKIE_CSRF_PROTECT=false` no `.env`.
- Usuários do seed (senha `senha12345`): `admin@fabtec.dev` (superadmin), `ana@`, `bruno@`, `carla@`, `diego@`, `elisa@fabtec.dev`. Código de convite: `FABTEC26`.
- Sem `DATABASE_URL`, o sistema usa SQLite local (`nexforge.db`) só para um teste rápido.
- Primeiro superadmin em um banco vazio: `uv run flask criar-superadmin`.

### Testes

```bash
pytest                                   # SQLite em memória
TEST_DATABASE_URL=postgresql+psycopg://... TEST_HISTORICO_URL=postgresql+psycopg://... pytest   # PostgreSQL
```

## Autenticação e CSRF

`POST /api/auth/login` grava os cookies `access_token_cookie` (15 min) e `refresh_token_cookie` (7 dias),
ambos httpOnly. Em produção o CSRF está ligado: o frontend deve enviar o valor do cookie
`csrf_access_token` no cabeçalho `X-CSRF-TOKEN` em requisições que alteram dados (POST/PATCH/PUT/DELETE).
Renovação: `POST /api/auth/refresh` (com `X-CSRF-TOKEN` = `csrf_refresh_token`). Logout: `POST /api/auth/logout`.
No Next.js, faça `rewrites` de `/api/:path*` para a URL do backend (mesma origem, sem CORS).

## Endpoints principais (todos sob `/api`)

| Recurso | Rotas |
| --- | --- |
| Auth | `POST /auth/cadastro`, `/auth/login`, `/auth/refresh`, `/auth/logout`, `GET /auth/eu` |
| Organizações | `GET/POST /organizacoes`, `GET /organizacoes/{id}`, `POST …/codigo-convite`, `GET …/usuarios`, `PUT/DELETE …/usuarios/{uid}`, `PATCH /usuarios/{id}` |
| Áreas / etiquetas | `GET/POST /areas`, `PATCH/DELETE /areas/{id}`; idem `/etiquetas` (`?organizacao_id=`) |
| Projetos | `GET/POST /projetos`, `GET/PATCH /projetos/{id}`, `POST …/arquivar`, `…/desarquivar` |
| Membros | `GET/POST /projetos/{id}/membros`, `PATCH/DELETE …/membros/{mid}` |
| Quadro | `GET /projetos/{id}/quadro` (colunas + tarefas, com filtros), `GET …/resumo` |
| Colunas | `GET/POST /projetos/{id}/colunas`, `PATCH/DELETE /colunas/{id}` |
| Sprints | `GET/POST /projetos/{id}/sprints`, `GET/PATCH /sprints/{id}`, `POST …/ativar`, `…/encerrar` |
| Tarefas | `GET/POST /projetos/{id}/tarefas`, `GET/PATCH /tarefas/{id}`, `POST …/mover`, `…/arquivar` |
| Dependências | `POST /tarefas/{id}/dependencias`, `DELETE …/dependencias/{bloqueadora_id}` |
| Comentários / anexos / histórico | `…/tarefas/{id}/comentarios`, `/anexos`, `/historico`; `PATCH/DELETE /comentarios/{id}`, `DELETE /anexos/{id}` |
| Admin | `POST /admin/arquivamento`, `GET /admin/exportacao?ano=&formato=csv\|json` |

Filtros de tarefas (`/tarefas` e `/quadro`): `responsavel_id`, `area_id`, `etiqueta_id`, `sprint_id`, `sem_sprint`,
`prioridade`, `tipo`, `coluna_id`, `busca`, `atrasadas`, `arquivada`.

## Decisões onde o minimundo deixa em aberto

- **Visibilidade:** o usuário vê um projeto se for membro dele ou superadmin da organização. Quem é da organização mas não do projeto recebe 403; quem é de outra organização recebe 404.
- **Quem cria o quê:** qualquer usuário da organização cria projetos. Áreas: gerente de algum projeto da organização ou superadmin. Etiquetas: membro/gerente ou superadmin.
- **Projeto arquivado (RN013):** bloqueia qualquer escrita no projeto (tarefas, colunas, sprints, membros, comentários).
- **RN009:** conta apenas tarefas não arquivadas das quais o usuário é responsável e projetos em que é gerente.
- **Remover/rebaixar membro:** bloqueado se ele ainda é responsável por tarefas abertas (preserva a RN033).
- **WIP (RN024):** vale para qualquer coluna com limite; tarefas arquivadas não contam.
- **Coluna** só muda por `POST /tarefas/{id}/mover` (aplica RN024, RN035, RN036, RN038 e grava histórico); `PATCH` não aceita `coluna_id`.
- **RN048:** alteração e histórico são gravados no mesmo `commit`; qualquer erro faz rollback de ambos.
- **RN047:** o ORM recusa editar/remover histórico (só o arquivamento anual move registros, com SQL direto).

## Arquivamento anual

`flask arquivar-ano --ano 2026` (ou `POST /api/admin/arquivamento`, só superadmin). Move para o banco histórico as
tarefas arquivadas ou concluídas cujo ano de conclusão (ou de criação, se não houver) é o informado, com comentários,
anexos, histórico, dependências, responsáveis e etiquetas. Etapas: (1) lê do principal; (2) copia para o histórico em
transação própria e **confere as contagens**; (3) só então remove do principal. Falhou antes do passo 3, nada é perdido,
e reexecutar é seguro. Tarefas abertas ficam. Para manter integridade nos dois bancos, tarefas ligadas
(pai/filha, bloqueadora/dependente) a uma tarefa que **não** será movida também permanecem no principal.
Usuários, projetos, áreas, colunas, sprints e etiquetas ficam no principal e são copiados ao histórico
(usuários sem hash de senha). O esquema do histórico é criado automaticamente na primeira execução.
Em serverless prefira o comando de linha (funções têm tempo limite).

## Deploy na Vercel

Crie um projeto apontando para `backend/` (usa `api/index.py` e `vercel.json`). Variáveis: `DATABASE_URL` (URL com
pooler), `HISTORICO_DATABASE_URL`, `JWT_SECRET_KEY`, `JWT_COOKIE_SECURE=true`, `DB_NULLPOOL=1`. Rode
`flask db upgrade` apontando para o banco de produção a partir da sua máquina. O frontend faz o rewrite de `/api/*`
para a URL desse projeto.
