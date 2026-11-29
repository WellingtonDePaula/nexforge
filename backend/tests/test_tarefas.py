from .conftest import nova_tarefa


def mover(m, quem, tarefa_id, coluna, **extra):
    return m["c"][quem].post(f"/api/tarefas/{tarefa_id}/mover", {"coluna_id": m["col"][coluna]["id"], **extra})


def historico(m, tarefa_id):
    return m["c"]["ana"].get(f"/api/tarefas/{tarefa_id}/historico").get_json()


def test_criacao_vai_para_backlog_e_valida_titulo(mundo):
    m = mundo
    t = nova_tarefa(m, "  Implementar pulo  ", responsaveis_ids=[m["ids"]["bia"]])
    assert t["titulo"] == "Implementar pulo"  # RN031 (aparado)
    assert t["coluna_id"] == m["col"]["Backlog"]["id"]  # RN034
    assert m["c"]["ana"].post(f"/api/projetos/{m['pid']}/tarefas", {"titulo": "   ", "area_id": m["area"]}).status_code == 400
    assert m["c"]["ana"].post(f"/api/projetos/{m['pid']}/tarefas", {"area_id": m["area"]}).status_code == 422


def test_rn033_responsavel_nao_pode_ser_observador(mundo):
    m = mundo
    r = m["c"]["ana"].post(f"/api/projetos/{m['pid']}/tarefas",
                           {"titulo": "x", "area_id": m["area"], "responsaveis_ids": [m["ids"]["caio"]]})
    assert r.status_code == 400
    r = m["c"]["ana"].post(f"/api/projetos/{m['pid']}/tarefas",
                           {"titulo": "x", "area_id": m["area"], "responsaveis_ids": [m["ids"]["zeca"]]})
    assert r.status_code == 400


def test_rn022_etiqueta_de_outra_organizacao(mundo):
    m = mundo
    from app.extensions import db
    from app.models import Etiqueta
    e = Etiqueta(nome="Alheia", organizacao_id=m["org_b"])
    db.session.add(e)
    db.session.commit()
    r = m["c"]["ana"].post(f"/api/projetos/{m['pid']}/tarefas",
                           {"titulo": "x", "area_id": m["area"], "etiquetas_ids": [e.id]})
    assert r.status_code == 400


def test_mover_registra_historico_e_data_conclusao(mundo):
    m = mundo
    t = nova_tarefa(m, "T")
    r = mover(m, "bia", t["id"], "Em andamento")
    assert r.status_code == 200 and r.get_json()["data_conclusao"] is None
    r = mover(m, "bia", t["id"], "Concluída")
    assert r.get_json()["data_conclusao"] is not None  # RN035
    r = mover(m, "bia", t["id"], "Em revisão")
    assert r.get_json()["data_conclusao"] is None  # RN035 (volta a nula)
    colunas = [(h["valor_anterior"], h["valor_novo"]) for h in historico(m, t["id"]) if h["campo"] == "coluna"]
    assert colunas == [(None, "Backlog"), ("Backlog", "Em andamento"), ("Em andamento", "Concluída"), ("Concluída", "Em revisão")]
    assert m["c"]["caio"].post(f"/api/tarefas/{t['id']}/mover", {"coluna_id": m["col"]["A fazer"]["id"]}).status_code == 403


def test_rn024_limite_wip(mundo):
    m = mundo
    m["c"]["ana"].patch(f"/api/colunas/{m['col']['Em andamento']['id']}", {"limite_wip": 2})
    ts = [nova_tarefa(m, f"T{i}") for i in range(3)]
    assert mover(m, "bia", ts[0]["id"], "Em andamento").status_code == 200
    assert mover(m, "bia", ts[1]["id"], "Em andamento").status_code == 200
    assert mover(m, "bia", ts[2]["id"], "Em andamento").status_code == 409
    # arquivada não conta para o WIP
    m["c"]["bia"].post(f"/api/tarefas/{ts[0]['id']}/arquivar")
    assert mover(m, "bia", ts[2]["id"], "Em andamento").status_code == 200


def test_rn036_dependencia_bloqueia_e_gerente_contorna_com_justificativa(mundo):
    m = mundo
    sprite = nova_tarefa(m, "Sprite sheet")
    anim = nova_tarefa(m, "Animação")
    r = m["c"]["bia"].post(f"/api/tarefas/{anim['id']}/dependencias", {"bloqueadora_id": sprite["id"]})
    assert r.status_code == 201 and r.get_json()["bloqueadoras_ids"] == [sprite["id"]]
    assert mover(m, "bia", anim["id"], "Em andamento").status_code == 409
    assert mover(m, "ana", anim["id"], "Em andamento").status_code == 400  # gerente precisa justificar
    r = mover(m, "ana", anim["id"], "Em andamento", justificativa="Vamos começar com placeholder")
    assert r.status_code == 200
    h = [x for x in historico(m, anim["id"]) if x["campo"] == "coluna"][-1]
    assert h["justificativa"] == "Vamos começar com placeholder"
    # com a bloqueadora concluída, o membro consegue mover normalmente
    outra = nova_tarefa(m, "Outra")
    m["c"]["bia"].post(f"/api/tarefas/{outra['id']}/dependencias", {"bloqueadora_id": sprite["id"]})
    mover(m, "bia", sprite["id"], "Concluída")
    assert mover(m, "bia", outra["id"], "Em andamento").status_code == 200


def test_rn041_rn042_dependencias_sem_ciclo_e_sem_autodependencia(mundo):
    m = mundo
    a, b, c = (nova_tarefa(m, n) for n in "ABC")
    url = lambda x: f"/api/tarefas/{x['id']}/dependencias"
    assert m["c"]["ana"].post(url(a), {"bloqueadora_id": a["id"]}).status_code == 400
    assert m["c"]["ana"].post(url(a), {"bloqueadora_id": b["id"]}).status_code == 201
    assert m["c"]["ana"].post(url(a), {"bloqueadora_id": b["id"]}).status_code == 409  # par único
    assert m["c"]["ana"].post(url(b), {"bloqueadora_id": c["id"]}).status_code == 201
    assert m["c"]["ana"].post(url(c), {"bloqueadora_id": a["id"]}).status_code == 409  # ciclo A<-B<-C<-A
    assert m["c"]["ana"].delete(f"{url(a)}/{b['id']}").status_code == 204


def test_subtarefas_rn037_rn038(mundo):
    m = mundo
    pai = nova_tarefa(m, "Pai")
    filha = nova_tarefa(m, "Filha", tarefa_pai_id=pai["id"])
    assert m["c"]["ana"].patch(f"/api/tarefas/{pai['id']}", {"tarefa_pai_id": pai["id"]}).status_code == 400
    assert m["c"]["ana"].patch(f"/api/tarefas/{pai['id']}", {"tarefa_pai_id": filha["id"]}).status_code == 400  # ciclo
    assert mover(m, "bia", pai["id"], "Concluída").status_code == 409  # RN038
    mover(m, "bia", filha["id"], "Concluída")
    assert mover(m, "bia", pai["id"], "Concluída").status_code == 200


def test_atualizar_registra_historico_e_nao_edita_coluna(mundo):
    m = mundo
    t = nova_tarefa(m, "T", prioridade="baixa")
    r = m["c"]["bia"].patch(f"/api/tarefas/{t['id']}", {"prioridade": "critica", "data_limite": "2026-12-20",
                                                         "responsaveis_ids": [m["ids"]["bia"]]})
    assert r.status_code == 200
    campos = {h["campo"]: (h["valor_anterior"], h["valor_novo"]) for h in historico(m, t["id"])}
    assert campos["prioridade"] == ("baixa", "critica")
    assert campos["data_limite"] == (None, "2026-12-20")
    assert campos["responsaveis"] == ("", "Bia")
    r = m["c"]["bia"].patch(f"/api/tarefas/{t['id']}", {"coluna_id": 1})
    assert r.status_code == 422  # coluna só muda por /mover


def test_arquivar_nao_exclui_e_historico_imutavel(mundo):
    m = mundo
    t = nova_tarefa(m, "T")
    assert m["c"]["bia"].post(f"/api/tarefas/{t['id']}/arquivar").get_json()["arquivada"] is True
    assert m["c"]["bia"].get(f"/api/tarefas/{t['id']}").status_code == 200
    assert m["c"]["bia"].delete(f"/api/tarefas/{t['id']}").status_code == 405  # RN039
    assert m["c"]["bia"].get(f"/api/projetos/{m['pid']}/tarefas").get_json() == []
    assert len(m["c"]["bia"].get(f"/api/projetos/{m['pid']}/tarefas?arquivada=true").get_json()) == 1
    import pytest
    from app.extensions import db
    from app.models import HistoricoTarefa
    h = HistoricoTarefa.query.first()
    h.campo = "adulterado"
    with pytest.raises(RuntimeError):
        db.session.commit()
    db.session.rollback()


def test_rn048_historico_e_alteracao_na_mesma_transacao(mundo, monkeypatch):
    m = mundo
    t = nova_tarefa(m, "T")
    from app.services import tarefa_service

    def falha(*a, **k):
        raise RuntimeError("falha ao gravar histórico")

    monkeypatch.setattr(tarefa_service.HistoricoService, "registrar", falha)
    m["c"]["bia"].http.application.config["PROPAGATE_EXCEPTIONS"] = False
    r = mover(m, "bia", t["id"], "Em andamento")
    assert r.status_code == 500
    from app.extensions import db
    from app.models import Tarefa
    db.session.expire_all()
    assert db.session.get(Tarefa, t["id"]).coluna_id == m["col"]["Backlog"]["id"]  # nada foi efetivado


def test_filtros_quadro_e_resumo(mundo):
    m = mundo
    c, ids = m["c"], m["ids"]
    et = c["bia"].post("/api/etiquetas", {"organizacao_id": m["org"], "nome": "UI"}).get_json()
    a = nova_tarefa(m, "Menu inicial", prioridade="alta", responsaveis_ids=[ids["bia"]], etiquetas_ids=[et["id"]], data_limite="2020-01-01")
    nova_tarefa(m, "Bug de colisão", tipo="bug", prioridade="critica")
    mover(m, "bia", a["id"], "Em andamento")
    pid = m["pid"]
    assert len(c["ana"].get(f"/api/projetos/{pid}/tarefas?responsavel_id={ids['bia']}").get_json()) == 1
    assert len(c["ana"].get(f"/api/projetos/{pid}/tarefas?etiqueta_id={et['id']}").get_json()) == 1
    assert len(c["ana"].get(f"/api/projetos/{pid}/tarefas?prioridade=critica").get_json()) == 1
    assert len(c["ana"].get(f"/api/projetos/{pid}/tarefas?busca=colis").get_json()) == 1
    assert len(c["ana"].get(f"/api/projetos/{pid}/tarefas?atrasadas=true").get_json()) == 1
    quadro = c["ana"].get(f"/api/projetos/{pid}/quadro").get_json()
    assert [x["nome"] for x in quadro][:3] == ["Backlog", "A fazer", "Em andamento"]
    assert len(quadro[2]["tarefas"]) == 1 and len(quadro[0]["tarefas"]) == 1
    resumo = c["ana"].get(f"/api/projetos/{pid}/resumo").get_json()
    assert resumo["total"] == 2 and resumo["concluidas"] == 0
    assert {x["nome"] for x in resumo["por_responsavel"]} == {"Bia", "Sem responsável"}
    assert resumo["atrasadas"][0]["titulo"] == "Menu inicial"


def test_comentarios_e_anexos(mundo):
    m = mundo
    c = m["c"]
    t = nova_tarefa(m, "T")
    cm = c["caio"].post(f"/api/tarefas/{t['id']}/comentarios", {"texto": "Observação"})  # observador comenta (RN044)
    assert cm.status_code == 201
    cid = cm.get_json()["id"]
    assert c["caio"].post(f"/api/tarefas/{t['id']}/comentarios", {"texto": "   "}).status_code in (400, 422)
    assert c["bia"].patch(f"/api/comentarios/{cid}", {"texto": "x"}).status_code == 403  # só o autor edita
    r = c["caio"].patch(f"/api/comentarios/{cid}", {"texto": "Editado"})
    assert r.get_json()["editado"] is True
    assert c["bia"].delete(f"/api/comentarios/{cid}").status_code == 403
    assert c["ana"].delete(f"/api/comentarios/{cid}").status_code == 204  # gerente remove
    # anexos: observador não adiciona (RN046), membro sim
    corpo = {"tipo": "asset_unity", "referencia": "Assets/Prefabs/Player.prefab"}
    assert c["caio"].post(f"/api/tarefas/{t['id']}/anexos", corpo).status_code == 403
    assert c["bia"].post(f"/api/tarefas/{t['id']}/anexos", corpo).status_code == 201
    assert c["bia"].post(f"/api/tarefas/{t['id']}/anexos", {"tipo": "arquivo", "referencia": "x"}).status_code == 422
    assert len(c["caio"].get(f"/api/tarefas/{t['id']}/anexos").get_json()) == 1
