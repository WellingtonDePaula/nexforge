"""Dados iniciais coerentes com o exemplo do minimundo (equipe de um jogo de plataforma 2D)."""
from datetime import date

import click
from werkzeug.security import generate_password_hash

from ..extensions import db
from ..models import Organizacao, Usuario
from ..services.classificacao_service import AreaService, EtiquetaService
from ..services.coluna_service import ColunaService
from ..services.projeto_service import ProjetoService
from ..services.sprint_service import SprintService
from ..services.tarefa_service import TarefaService

SENHA_PADRAO = "senha12345"


def executar_seed():
    if Organizacao.query.filter_by(nome="Equipe Fabtec 2026").first():
        raise click.ClickException("Os dados iniciais já foram carregados.")

    org = Organizacao(nome="Equipe Fabtec 2026", codigo_convite="FABTEC26")
    org2 = Organizacao(nome="Estúdio Pixel Norte", codigo_convite="PIXELNORTE")
    db.session.add_all([org, org2])
    db.session.flush()

    def novo_usuario(nome, email, superadmin=False):
        u = Usuario(nome=nome, email=email, senha_hash=generate_password_hash(SENHA_PADRAO), superadmin=superadmin)
        u.organizacoes.append(org)
        db.session.add(u)
        return u

    admin = novo_usuario("Admin Fabtec", "admin@fabtec.dev", superadmin=True)
    admin.organizacoes.append(org2)
    ana = novo_usuario("Ana (Programação)", "ana@fabtec.dev")
    bruno = novo_usuario("Bruno (Arte 2D)", "bruno@fabtec.dev")
    carla = novo_usuario("Carla (Animação)", "carla@fabtec.dev")
    diego = novo_usuario("Diego (Level Design)", "diego@fabtec.dev")
    elisa = novo_usuario("Elisa (Observadora)", "elisa@fabtec.dev")
    db.session.commit()

    # Áreas e etiquetas (superadmin)
    areas = {
        nome: AreaService.criar(admin, {"organizacao_id": org.id, "nome": nome, "cor": cor})
        for nome, cor in [
            ("Programação", "#3B82F6"), ("Arte 2D", "#EC4899"), ("Animação", "#F59E0B"),
            ("Level Design", "#10B981"), ("Áudio", "#8B5CF6"),
        ]
    }
    etiquetas = {
        nome: EtiquetaService.criar(admin, {"organizacao_id": org.id, "nome": nome, "cor": cor})
        for nome, cor in [("Jogador", "#0EA5E9"), ("Fase 1", "#22C55E"), ("Bug", "#EF4444"), ("UI", "#A855F7")]
    }

    # Projeto (Ana é gerente: quem cria vira gerente) e demais membros
    projeto = ProjetoService.criar(
        ana,
        {
            "organizacao_id": org.id, "nome": "Cavernas – jogo de plataforma 2D",
            "descricao": "Plataforma 2D em Unity com exploração de cavernas e chefe final.",
            "data_inicio": date(2026, 12, 1), "data_termino": date(2027, 3, 31),
        },
    )
    for usuario, papel in [(bruno, "membro"), (carla, "membro"), (diego, "membro"), (elisa, "observador")]:
        ProjetoService.adicionar_membro(projeto, ana, usuario.id, papel)

    colunas = {c.nome: c for c in ColunaService.listar(projeto, ana)}
    ColunaService.atualizar(colunas["Em andamento"], ana, {"limite_wip": 3})

    sprint = SprintService.criar(
        projeto, ana,
        {"nome": "Sprint 1 – Protótipo jogável", "objetivo": "Jogador se movendo na Fase 1",
         "data_inicio": date(2026, 12, 1), "data_fim": date(2026, 12, 14)},
    )
    SprintService.ativar(sprint, ana)

    def tarefa(autor, **d):
        d.setdefault("sprint_id", sprint.id)
        return TarefaService.criar(projeto, autor, d)

    movimento = tarefa(
        ana, titulo="Implementar movimentação e pulo do jogador", tipo="funcionalidade", prioridade="alta",
        area_id=areas["Programação"].id, responsaveis_ids=[ana.id], etiquetas_ids=[etiquetas["Jogador"].id],
        estimativa_horas=12, data_limite=date(2026, 12, 8), referencia_unity="Assets/Scripts/PlayerController.cs",
    )
    sprite = tarefa(
        bruno, titulo="Desenhar sprite sheet do jogador", tipo="asset", prioridade="alta",
        area_id=areas["Arte 2D"].id, responsaveis_ids=[bruno.id], etiquetas_ids=[etiquetas["Jogador"].id],
        estimativa_horas=10, data_limite=date(2026, 12, 5),
    )
    correr = tarefa(
        carla, titulo="Animar corrida do jogador", tipo="asset", prioridade="media",
        area_id=areas["Animação"].id, responsaveis_ids=[carla.id], etiquetas_ids=[etiquetas["Jogador"].id],
        estimativa_horas=6, referencia_unity="Assets/Animations/PlayerRun.anim",
    )
    TarefaService.adicionar_dependencia(correr, sprite.id, carla)  # a animação depende do sprite sheet
    tarefa(
        ana, titulo="Corrigir colisão com plataformas móveis", tipo="bug", prioridade="critica",
        area_id=areas["Programação"].id, responsaveis_ids=[ana.id],
        etiquetas_ids=[etiquetas["Bug"].id, etiquetas["Fase 1"].id], data_limite=date(2026, 12, 10),
    )
    tarefa(
        diego, titulo="Montar layout da Fase 1", tipo="funcionalidade", prioridade="media",
        area_id=areas["Level Design"].id, responsaveis_ids=[diego.id], etiquetas_ids=[etiquetas["Fase 1"].id],
        referencia_unity="Assets/Scenes/Fase1.unity",
    )
    tarefa(
        bruno, titulo="Criar tela do menu principal", tipo="funcionalidade", prioridade="baixa",
        area_id=areas["Arte 2D"].id, etiquetas_ids=[etiquetas["UI"].id], sprint_id=None,
    )

    # Movimentos coerentes com o fluxo do quadro
    TarefaService.mover(movimento, colunas["A fazer"].id, ana)
    TarefaService.mover(movimento, colunas["Em andamento"].id, ana)
    TarefaService.mover(sprite, colunas["Em andamento"].id, bruno)
    click.echo("Dados iniciais carregados.")
    click.echo(f"Organização: {org.nome} (código de convite: {org.codigo_convite})")
    click.echo(f"Usuários (senha '{SENHA_PADRAO}'): admin@fabtec.dev (superadmin), ana@, bruno@, carla@, diego@, elisa@fabtec.dev")


def registrar_seed(app):
    @app.cli.command("seed")
    def seed():
        """Carrega organização, usuários, projeto, áreas, colunas, sprint e tarefas de exemplo."""
        executar_seed()
