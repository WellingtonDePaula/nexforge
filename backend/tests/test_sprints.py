from .conftest import nova_tarefa


def criar(m, nome, ini, fim):
    return m["c"]["ana"].post(f"/api/projetos/{m['pid']}/sprints",
                              {"nome": nome, "data_inicio": ini, "data_fim": fim, "objetivo": "obj"})


def test_regras_de_datas_e_sobreposicao(mundo):
    m = mundo
    assert criar(m, "S0", "2026-12-14", "2026-12-01").status_code == 400  # RN027
    assert criar(m, "S1", "2026-12-01", "2026-12-14").status_code == 201
    assert criar(m, "S2", "2026-12-10", "2026-12-20").status_code == 409  # RN030
    assert criar(m, "S2", "2026-12-15", "2026-12-28").status_code == 201
    assert m["c"]["bia"].post(f"/api/projetos/{m['pid']}/sprints", {"nome": "x", "data_inicio": "2027-01-01", "data_fim": "2027-01-02"}).status_code == 403


def test_uma_sprint_ativa_e_encerramento_com_proxima_ou_backlog(mundo):
    m = mundo
    c = m["c"]
    s1 = criar(m, "S1", "2026-12-01", "2026-12-14").get_json()
    s2 = criar(m, "S2", "2026-12-15", "2026-12-28").get_json()
    assert c["ana"].post(f"/api/sprints/{s1['id']}/ativar").status_code == 200
    assert c["ana"].post(f"/api/sprints/{s2['id']}/ativar").status_code == 409  # RN028
    feita = nova_tarefa(m, "Feita", sprint_id=s1["id"])
    aberta = nova_tarefa(m, "Aberta", sprint_id=s1["id"])
    c["bia"].post(f"/api/tarefas/{feita['id']}/mover", {"coluna_id": m["col"]["Concluída"]["id"]})
    prog = c["ana"].get(f"/api/sprints/{s1['id']}").get_json()
    assert (prog["tarefas_concluidas"], prog["total_tarefas"]) == (1, 2)
    r = c["ana"].post(f"/api/sprints/{s1['id']}/encerrar", {"destino": "proxima"})
    assert r.status_code == 200 and r.get_json()["status"] == "encerrada"
    assert c["ana"].get(f"/api/tarefas/{aberta['id']}").get_json()["sprint_id"] == s2["id"]  # RN029
    assert c["ana"].get(f"/api/tarefas/{feita['id']}").get_json()["sprint_id"] == s1["id"]
    assert c["ana"].patch(f"/api/tarefas/{aberta['id']}", {"sprint_id": s1["id"]}).status_code == 400  # encerrada
    c["ana"].post(f"/api/sprints/{s2['id']}/ativar")
    c["ana"].post(f"/api/sprints/{s2['id']}/encerrar", {"destino": "backlog"})
    assert c["ana"].get(f"/api/tarefas/{aberta['id']}").get_json()["sprint_id"] is None


def test_encerrar_com_proxima_sem_proxima_falha(mundo):
    m = mundo
    s1 = criar(m, "S1", "2026-12-01", "2026-12-14").get_json()
    m["c"]["ana"].post(f"/api/sprints/{s1['id']}/ativar")
    nova_tarefa(m, "Aberta", sprint_id=s1["id"])
    assert m["c"]["ana"].post(f"/api/sprints/{s1['id']}/encerrar", {"destino": "proxima"}).status_code == 409
