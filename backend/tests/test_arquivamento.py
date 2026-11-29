import sqlalchemy as sa

from app.extensions import db
from app.models import Tarefa
from .conftest import nova_tarefa


def contar_hist(app, tabela):
    engine = sa.create_engine(app.config["HISTORICO_DATABASE_URL"])
    with engine.connect() as con:
        return con.execute(sa.text(f"select count(*) from {tabela}")).scalar()


def concluir(m, t):
    m["c"]["bia"].post(f"/api/tarefas/{t['id']}/mover", {"coluna_id": m["col"]["Concluída"]["id"]})


def test_arquivamento_anual_move_concluidas_e_preserva_abertas(app, mundo):
    m = mundo
    c = m["c"]
    feita = nova_tarefa(m, "Feita", responsaveis_ids=[m["ids"]["bia"]])
    concluir(m, feita)
    c["bia"].post(f"/api/tarefas/{feita['id']}/comentarios", {"texto": "ok"})
    c["bia"].post(f"/api/tarefas/{feita['id']}/anexos", {"tipo": "commit", "referencia": "abc123"})
    arquivada = nova_tarefa(m, "Arquivada")
    c["bia"].post(f"/api/tarefas/{arquivada['id']}/arquivar")
    aberta = nova_tarefa(m, "Aberta")
    # vínculos: filha concluída de pai aberto e dependente aberta de bloqueadora concluída ficam no principal
    pai_aberto = nova_tarefa(m, "Pai aberto")
    filha = nova_tarefa(m, "Filha concluída", tarefa_pai_id=pai_aberto["id"])
    concluir(m, filha)
    dependente = nova_tarefa(m, "Dependente aberta")
    bloqueadora = nova_tarefa(m, "Bloqueadora concluída")
    c["bia"].post(f"/api/tarefas/{dependente['id']}/dependencias", {"bloqueadora_id": bloqueadora["id"]})
    concluir(m, bloqueadora)

    r = c["admin"].post("/api/admin/arquivamento", {"ano": 2020})
    assert r.status_code == 200 and r.get_json()["tarefas"] == 0
    from datetime import datetime
    ano = datetime.now().year
    r = c["admin"].post("/api/admin/arquivamento", {"ano": ano})
    assert r.status_code == 200, r.get_json()
    resumo = r.get_json()
    assert resumo["tarefas"] == 2 and resumo["comentario"] == 1 and resumo["anexo"] == 1

    restantes = {t.titulo for t in Tarefa.query.all()}
    assert restantes == {"Aberta", "Pai aberto", "Filha concluída", "Dependente aberta", "Bloqueadora concluída"}
    assert contar_hist(app, "tarefa") == 2
    assert contar_hist(app, "comentario") == 1
    assert contar_hist(app, "historico_tarefa") >= 4
    assert contar_hist(app, "usuario") >= 1
    # usuários continuam no principal; o histórico guarda cópia sem credenciais
    engine = sa.create_engine(app.config["HISTORICO_DATABASE_URL"])
    with engine.connect() as con:
        assert con.execute(sa.text("select count(*) from usuario where senha_hash <> ''")).scalar() == 0


def test_arquivamento_so_superadmin_e_reexecucao_segura(app, mundo):
    m = mundo
    from datetime import datetime
    assert m["c"]["ana"].post("/api/admin/arquivamento", {"ano": 2026}).status_code == 403
    assert m["c"]["admin"].post("/api/admin/arquivamento", {"ano": 2026, "organizacao_id": m["org_b"]}).status_code == 404
    t = nova_tarefa(m, "Feita")
    concluir(m, t)
    ano = datetime.now().year
    assert m["c"]["admin"].post("/api/admin/arquivamento", {"ano": ano}).get_json()["tarefas"] == 1
    assert m["c"]["admin"].post("/api/admin/arquivamento", {"ano": ano}).get_json()["tarefas"] == 0
    assert contar_hist(app, "tarefa") == 1


def test_falha_na_copia_nao_remove_do_principal(app, mundo, monkeypatch):
    from datetime import datetime
    from app.services.arquivamento_service import ArquivamentoService
    m = mundo
    t = nova_tarefa(m, "Feita")
    concluir(m, t)

    def conferir_falha(*a, **k):
        raise RuntimeError("falha na conferência")

    monkeypatch.setattr(ArquivamentoService, "_conferir", staticmethod(conferir_falha))
    app.config["PROPAGATE_EXCEPTIONS"] = False
    r = m["c"]["admin"].post("/api/admin/arquivamento", {"ano": datetime.now().year})
    assert r.status_code == 500
    assert Tarefa.query.count() == 1
    assert contar_hist(app, "tarefa") == 0  # transação do histórico foi revertida


def test_exportacao_csv_e_json(mundo):
    from datetime import datetime
    m = mundo
    t = nova_tarefa(m, "Exportável", responsaveis_ids=[m["ids"]["bia"]])
    concluir(m, t)
    ano = datetime.now().year
    r = m["c"]["admin"].get(f"/api/admin/exportacao?ano={ano}&formato=csv")
    assert r.status_code == 200 and r.mimetype == "text/csv"
    texto = r.get_data(as_text=True)
    assert "Exportável" in texto and texto.splitlines()[0].startswith("id,projeto,titulo")
    j = m["c"]["admin"].get(f"/api/admin/exportacao?ano={ano}").get_json()
    assert j[0]["responsaveis"] == "Bia"
    assert m["c"]["ana"].get(f"/api/admin/exportacao?ano={ano}").status_code == 403
