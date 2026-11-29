# GameBoard – Frontend

Interface do GameBoard (Trabalho AV6 – IFC): quadro kanban para equipes de desenvolvimento de jogos Unity.
Next.js (App Router) + TypeScript + Tailwind CSS, consumindo a API Flask do backend.

## Telas

| Rota | O que faz |
| --- | --- |
| `/login`, `/cadastro` | Login e cadastro com código de convite da organização |
| `/projetos` | Lista de projetos da organização e criação de projeto |
| `/projetos/[id]` | Quadro kanban: arrastar e soltar, filtros, WIP, criar/editar tarefa e detalhe (subtarefas, dependências, anexos, comentários, histórico) |
| `/projetos/[id]/sprints` | Sprints com progresso, ativar, encerrar (destino das pendentes) |
| `/projetos/[id]/resumo` | Painel: por área, responsável, coluna e atrasadas |
| `/projetos/[id]/configuracoes` | Dados do projeto, membros e papéis, colunas e limite WIP (gerente) |
| `/admin` | Superadmin: código de convite, usuários, áreas, etiquetas, exportação e arquivamento anual |

## Como executar

Pré-requisitos: Node 18+ e o backend rodando (veja o README do backend).

```bash
cd frontend
cp .env.example .env.local   # ajuste BACKEND_URL se necessário
npm install
npm run dev                  # http://localhost:3000
```

O navegador sempre chama `/api/...` na própria origem; o `next.config.js` encaminha (rewrite) para `BACKEND_URL`.
Isso evita CORS e permite que o JWT fique em cookies httpOnly.

> No backend, para desenvolvimento local use `JWT_COOKIE_SECURE=false` (HTTP). Em produção, HTTPS e `true`.

## Estrutura

```
src/
  app/            páginas (App Router); (app)/ = telas autenticadas
  components/     Quadro, ColunaQuadro, CartaoTarefa, FormularioTarefa, DetalheTarefa, FiltrosQuadro, ui...
  contexts/       AuthContext, ProjetoContext (papel do usuário), ToastContext
  services/       chamadas à API (as páginas não usam fetch diretamente)
  lib/            http.ts (CSRF + renovação de token), constantes, formatação
  types/          tipos TypeScript das entidades
  middleware.ts   redireciona ao /login se não houver cookie de sessão
```

## Decisões

- **Autenticação:** cookies httpOnly + CSRF. O `lib/http.ts` envia `X-CSRF-TOKEN` nas escritas e renova o token de acesso
  automaticamente (uma tentativa) ao receber 401; se falhar, volta ao login.
- **Permissões na interface:** o papel vem da lista de membros (superadmin = gerente). Observador só vê e comenta;
  membro edita tarefas; gerente administra colunas, sprints e membros. A API continua sendo a autoridade (RN018).
- **Kanban:** `@dnd-kit` com atualização otimista; se a API recusar (WIP, dependência, subtarefas), o cartão volta e
  a mensagem aparece. Gerente movendo tarefa bloqueada informa a justificativa (RN036).
- **Filtros** ficam salvos no `localStorage` por projeto.
- **Deploy (Vercel):** defina `BACKEND_URL` com a URL da API publicada.

## Visual e temas

- **Claro/escuro:** automático, segue o tema do sistema (`prefers-color-scheme`).
- **Paletas:** *Neutro* (cinzas quentes e azul-petróleo) e *Terroso* (areia e terracota). A troca é feita no seletor da barra
  superior e fica salva no navegador.
- **Onde editar as cores:** todas as cores estão como variáveis no início de `src/app/globals.css`. Os componentes usam
  apenas nomes semânticos (`bg-painel`, `text-suave`, `bg-destaque`...), então nada precisa ser mexido nos componentes.
- **Ícones:** sem emojis. Os ícones são SVGs de traço em `src/components/Icone.tsx`.
- **Imagens (opcionais):** logo em `src/components/Logo.tsx` e arte da tela de login em `public/imagens/login.jpg`
  (veja `public/imagens/LEIA-ME.txt`). Sem a imagem, nada quebra.
