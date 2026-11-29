import pytest

from app import create_app
from app.config import TestConfig
from app.extensions import db
from app.models import Organizacao
from app.services.auth_service import AuthService


class Cliente:
    """Cliente HTTP com cookie de sessão próprio (um por usuário)."""

    def __init__(self, app):
        self.http = app.test_client()

    def _chamar(self, metodo, url, **kw):
        return getattr(self.http, metodo)(url, **kw)

    def get(self, url, **kw): return self._chamar("get", url, **kw)
    def post(self, url, json=None, **kw): return self._chamar("post", url, json=json, **kw)
    def patch(self, url, json=None, **kw): return self._chamar("patch", url, json=json, **kw)
    def put(self, url, json=None, **kw): return self._chamar("put", url, json=json, **kw)
    def delete(self, url, **kw): return self._chamar("delete", url, **kw)

    def login(self, email, senha="senha12345"):
        r = self.post("/api/auth/login", {"email": email, "senha": senha})
        assert r.status_code == 200, r.get_json()
        return r


@pytest.fixture()
def app(tmp_path):
    import os

    class Config(TestConfig):
        # TEST_DATABASE_URL/TEST_HISTORICO_URL permitem rodar a suíte em PostgreSQL.
        SQLALCHEMY_DATABASE_URI = os.environ.get("TEST_DATABASE_URL", "sqlite://")
        HISTORICO_DATABASE_URL = os.environ.get("TEST_HISTORICO_URL", f"sqlite:///{tmp_path / 'historico.db'}")

    app = create_app(Config)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()
        if os.environ.get("TEST_HISTORICO_URL"):
            import sqlalchemy as sa

            engine = sa.create_engine(os.environ["TEST_HISTORICO_URL"])
            db.metadata.drop_all(engine)
            engine.dispose()


@pytest.fixture()
def mundo(app):
    """Duas organizações; superadmin na A; usuários ana (gerente), bia (membro), caio (observador)."""
    org_a = Organizacao(nome="Org A", codigo_convite="CODA")
    org_b = Organizacao(nome="Org B", codigo_convite="CODB")
    db.session.add_all([org_a, org_b])
    db.session.commit()
    AuthService.criar_superadmin("Admin", "admin@a.dev", "senha12345", org_a)
    for nome, email, cod in [("Ana", "ana@a.dev", "CODA"), ("Bia", "bia@a.dev", "CODA"),
                             ("Caio", "caio@a.dev", "CODA"), ("Zeca", "zeca@b.dev", "CODB")]:
        AuthService.cadastrar(nome, email, "senha12345", cod)

    def cliente(email):
        c = Cliente(app)
        c.login(email)
        return c

    c = {k: cliente(f"{k}@{d}.dev") for k, d in [("admin", "a"), ("ana", "a"), ("bia", "a"), ("caio", "a"), ("zeca", "b")]}
    org = org_a.id
    projeto = c["ana"].post("/api/projetos", {"nome": "Jogo", "organizacao_id": org}).get_json()
    pid = projeto["id"]
    ids = {nome: c[nome].get("/api/auth/eu").get_json()["id"] for nome in c}
    assert c["ana"].post(f"/api/projetos/{pid}/membros", {"usuario_id": ids["bia"], "papel": "membro"}).status_code == 201
    assert c["ana"].post(f"/api/projetos/{pid}/membros", {"usuario_id": ids["caio"], "papel": "observador"}).status_code == 201
    area = c["admin"].post("/api/areas", {"organizacao_id": org, "nome": "Programação"}).get_json()
    colunas = {x["nome"]: x for x in c["ana"].get(f"/api/projetos/{pid}/colunas").get_json()}
    return {"c": c, "org": org, "org_b": org_b.id, "pid": pid, "ids": ids, "area": area["id"], "col": colunas}


def nova_tarefa(m, titulo="Tarefa", quem="ana", **extra):
    corpo = {"titulo": titulo, "area_id": m["area"], **extra}
    r = m["c"][quem].post(f"/api/projetos/{m['pid']}/tarefas", corpo)
    assert r.status_code == 201, r.get_json()
    return r.get_json()
