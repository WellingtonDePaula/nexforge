from .conftest import nova_tarefa


def test_projeto_cria_colunas_padrao_e_gerente(mundo):
    c, pid = mundo["c"], mundo["pid"]
    nomes = [x["nome"] for x in c["ana"].get(f"/api/projetos/{pid}/colunas").get_json()]
    assert nomes == ["Backlog", "A fazer", "Em andamento", "Em revisão", "Concluída"]  # RN014
    papeis = {m["usuario"]["nome"]: m["papel"] for m in c["ana"].get(f"/api/projetos/{pid}/membros").get_json()}
    assert papeis["Ana"] == "gerente"


def test_nome_de_projeto_unico_e_datas(mundo):
    c, org = mundo["c"], mundo["org"]
    assert c["ana"].post("/api/projetos", {"nome": "Jogo", "organizacao_id": org}).status_code == 409  # RN011
    r = c["ana"].post("/api/projetos", {"nome": "P2", "organizacao_id": org, "data_inicio": "2026-12-10", "data_termino": "2026-12-01"})
    assert r.status_code == 400  # RN012


def test_papeis_e_permissoes(mundo):
    c, pid, ids = mundo["c"], mundo["pid"], mundo["ids"]
    # RN018: observador só visualiza/comenta; membro não administra
    assert c["caio"].post(f"/api/projetos/{pid}/tarefas", {"titulo": "x", "area_id": mundo["area"]}).status_code == 403
    assert c["bia"].post(f"/api/projetos/{pid}/colunas", {"nome": "Teste"}).status_code == 403
    assert c["caio"].get(f"/api/projetos/{pid}/quadro").status_code == 200
    # quem não é membro do projeto (mesmo da organização) não acessa
    assert c["admin"].get(f"/api/projetos/{pid}").status_code == 200  # superadmin pode tudo
    # RN015: último gerente não sai nem é rebaixado
    membros = {m["usuario"]["nome"]: m["id"] for m in c["ana"].get(f"/api/projetos/{pid}/membros").get_json()}
    assert c["ana"].patch(f"/api/projetos/{pid}/membros/{membros['Ana']}", {"papel": "membro"}).status_code == 409
    assert c["ana"].delete(f"/api/projetos/{pid}/membros/{membros['Ana']}").status_code == 409


def test_rn016_membro_precisa_ser_da_organizacao(mundo):
    c, pid, ids = mundo["c"], mundo["pid"], mundo["ids"]
    assert c["ana"].post(f"/api/projetos/{pid}/membros", {"usuario_id": ids["zeca"], "papel": "membro"}).status_code == 400


def test_colunas_posicao_remocao_e_rn026(mundo):
    c, pid, col = mundo["c"], mundo["pid"], mundo["col"]
    nova = c["ana"].post(f"/api/projetos/{pid}/colunas", {"nome": "QA", "posicao": 2, "tipo_estado": "em_andamento"}).get_json()
    ordem = [x["nome"] for x in c["ana"].get(f"/api/projetos/{pid}/colunas").get_json()]
    assert ordem == ["Backlog", "QA", "A fazer", "Em andamento", "Em revisão", "Concluída"]
    c["ana"].patch(f"/api/colunas/{nova['id']}", {"posicao": 6})
    ordem = [x["nome"] for x in c["ana"].get(f"/api/projetos/{pid}/colunas").get_json()]
    assert ordem[-1] == "QA"
    assert c["ana"].delete(f"/api/colunas/{nova['id']}").status_code == 204
    assert [x["posicao"] for x in c["ana"].get(f"/api/projetos/{pid}/colunas").get_json()] == [1, 2, 3, 4, 5]
    assert c["ana"].patch(f"/api/colunas/{col['Concluída']['id']}", {"tipo_estado": "pendente"}).status_code == 409  # RN026
    assert c["ana"].delete(f"/api/colunas/{col['Concluída']['id']}").status_code == 409
    assert c["ana"].post(f"/api/projetos/{pid}/colunas", {"nome": "Backlog"}).status_code == 409  # RN023
    # RN025: coluna com tarefa não pode ser removida
    nova_tarefa(mundo, "T")
    assert c["ana"].delete(f"/api/colunas/{col['Backlog']['id']}").status_code == 409


def test_projeto_arquivado_somente_consulta(mundo):
    c, pid = mundo["c"], mundo["pid"]
    t = nova_tarefa(mundo, "T")
    assert c["ana"].post(f"/api/projetos/{pid}/arquivar").status_code == 200
    assert c["ana"].post(f"/api/projetos/{pid}/tarefas", {"titulo": "x", "area_id": mundo["area"]}).status_code == 409  # RN013
    assert c["ana"].patch(f"/api/tarefas/{t['id']}", {"titulo": "novo"}).status_code == 409
    assert c["ana"].get(f"/api/tarefas/{t['id']}").status_code == 200
    assert c["ana"].get("/api/projetos").get_json() == []
    assert len(c["ana"].get("/api/projetos?incluir_arquivados=true").get_json()) == 1


def test_areas_e_etiquetas(mundo):
    c, org = mundo["c"], mundo["org"]
    assert c["admin"].post("/api/areas", {"organizacao_id": org, "nome": "Programação"}).status_code == 409  # RN019
    assert c["bia"].post("/api/areas", {"organizacao_id": org, "nome": "Áudio"}).status_code == 403
    assert c["ana"].post("/api/areas", {"organizacao_id": org, "nome": "Áudio", "cor": "#123456"}).status_code == 201
    assert c["ana"].post("/api/areas", {"organizacao_id": org, "nome": "Cor", "cor": "azul"}).status_code == 422
    nova_tarefa(mundo, "T")
    assert c["ana"].delete(f"/api/areas/{mundo['area']}").status_code == 409  # RN020
    assert c["ana"].patch(f"/api/areas/{mundo['area']}", {"ativa": False}).status_code == 200
    r = c["ana"].post(f"/api/projetos/{mundo['pid']}/tarefas", {"titulo": "x", "area_id": mundo["area"]})
    assert r.status_code == 400  # área desativada
    assert c["bia"].post("/api/etiquetas", {"organizacao_id": org, "nome": "UI"}).status_code == 201
    assert c["bia"].post("/api/etiquetas", {"organizacao_id": org, "nome": "UI"}).status_code == 409  # RN021
    assert c["caio"].post("/api/etiquetas", {"organizacao_id": org, "nome": "X"}).status_code == 403
