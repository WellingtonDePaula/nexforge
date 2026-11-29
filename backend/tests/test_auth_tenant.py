from .conftest import Cliente


def test_cadastro_login_e_hash_nunca_exposto(app, mundo):
    c = Cliente(app)
    r = c.post("/api/auth/cadastro", {"nome": "Novo", "email": "novo@a.dev", "senha": "senha12345", "codigo_convite": "CODA"})
    assert r.status_code == 201
    assert "senha" not in r.get_json() and "senha_hash" not in r.get_json()
    assert r.get_json()["organizacoes"][0]["nome"] == "Org A"
    assert c.post("/api/auth/cadastro", {"nome": "Novo", "email": "NOVO@a.dev", "senha": "senha12345", "codigo_convite": "CODA"}).status_code == 409
    assert c.post("/api/auth/cadastro", {"nome": "Xis", "email": "x@a.dev", "senha": "senha12345", "codigo_convite": "ERRADO"}).status_code == 400
    assert c.post("/api/auth/login", {"email": "novo@a.dev", "senha": "errada!!"}).status_code == 401
    r = c.login("novo@a.dev")
    assert "httponly" in r.headers.get("Set-Cookie", "").lower()
    assert c.get("/api/auth/eu").get_json()["email"] == "novo@a.dev"


def test_sem_login_retorna_401(app, mundo):
    assert Cliente(app).get("/api/projetos").status_code == 401


def test_usuario_inativo_nao_loga(app, mundo):
    c, ids = mundo["c"], mundo["ids"]
    assert c["admin"].patch(f"/api/usuarios/{ids['caio']}", {"ativo": False}).status_code == 200
    assert Cliente(app).post("/api/auth/login", {"email": "caio@a.dev", "senha": "senha12345"}).status_code == 401
    assert c["caio"].get("/api/projetos").status_code == 401  # sessão antiga também deixa de valer


def test_isolamento_entre_organizacoes(mundo):
    c, pid = mundo["c"], mundo["pid"]
    assert c["zeca"].get(f"/api/projetos/{pid}").status_code == 404
    assert c["zeca"].get(f"/api/projetos/{pid}/tarefas").status_code == 404
    assert c["zeca"].get("/api/projetos").get_json() == []
    assert c["zeca"].get(f"/api/areas?organizacao_id={mundo['org']}").status_code == 404
    assert c["zeca"].post(f"/api/projetos", {"nome": "Invasão", "organizacao_id": mundo["org"]}).status_code == 404


def test_superadmin_so_na_sua_organizacao(mundo):
    c = mundo["c"]
    assert c["admin"].get(f"/api/organizacoes/{mundo['org']}").get_json()["codigo_convite"] == "CODA"
    assert c["admin"].get(f"/api/organizacoes/{mundo['org_b']}").status_code == 404  # RN008
    assert c["ana"].get(f"/api/organizacoes/{mundo['org']}").status_code == 403
    novo = c["admin"].post(f"/api/organizacoes/{mundo['org']}/codigo-convite").get_json()["codigo_convite"]
    assert novo != "CODA"


def test_vincular_e_remover_usuario_da_organizacao(mundo):
    c, org, ids = mundo["c"], mundo["org"], mundo["ids"]
    assert c["admin"].put(f"/api/organizacoes/{org}/usuarios/{ids['zeca']}").status_code == 200  # RN006
    assert len(c["zeca"].get("/api/organizacoes").get_json()) == 2
    assert c["admin"].delete(f"/api/organizacoes/{org}/usuarios/{ids['zeca']}").status_code == 204
    # RN005: não pode remover da única organização
    assert c["admin"].delete(f"/api/organizacoes/{org}/usuarios/{ids['bia']}").status_code == 409


def test_rn009_nao_remove_gerente_ou_responsavel(mundo):
    c, org, ids = mundo["c"], mundo["org"], mundo["ids"]
    c["admin"].put(f"/api/organizacoes/{org}/usuarios/{ids['ana']}")  # no-op
    # Ana só pertence à Org A; vincula à B para testar RN009 e não a RN005
    from app.extensions import db
    from app.models import Organizacao, Usuario
    ana = db.session.get(Usuario, ids["ana"])
    ana.organizacoes.append(db.session.get(Organizacao, mundo["org_b"]))
    db.session.commit()
    assert c["admin"].delete(f"/api/organizacoes/{org}/usuarios/{ids['ana']}").status_code == 409  # é gerente
