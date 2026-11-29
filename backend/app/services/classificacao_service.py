from ..constants import NIVEL_PAPEL
from ..erros import ErroNegocio, nao_encontrado
from ..extensions import db
from ..models import Area, Etiqueta, Tarefa
from .permissoes import exigir_organizacao, ids_organizacoes, nivel_maximo_na_organizacao


def _exigir_nivel_org(usuario, organizacao_id, minimo):
    exigir_organizacao(usuario, organizacao_id)
    if nivel_maximo_na_organizacao(usuario, organizacao_id) < NIVEL_PAPEL[minimo]:
        raise ErroNegocio("Você não tem permissão para esta ação na organização.", 403)


class AreaService:
    """Áreas: gerente de algum projeto da organização ou superadmin gerenciam."""

    @staticmethod
    def listar(usuario, organizacao_id, apenas_ativas=False):
        exigir_organizacao(usuario, organizacao_id)
        q = Area.query.filter_by(organizacao_id=organizacao_id)
        if apenas_ativas:
            q = q.filter_by(ativa=True)
        return q.order_by(Area.nome).all()

    @staticmethod
    def criar(usuario, dados):
        _exigir_nivel_org(usuario, dados["organizacao_id"], "gerente")
        nome = dados["nome"].strip()
        if Area.query.filter_by(organizacao_id=dados["organizacao_id"], nome=nome).first():  # RN019
            raise ErroNegocio("Já existe uma área com este nome na organização.", 409)
        area = Area(nome=nome, cor=dados.get("cor", "#888888"), organizacao_id=dados["organizacao_id"])
        db.session.add(area)
        db.session.commit()
        return area

    @staticmethod
    def _obter(area_id, usuario):
        area = db.session.get(Area, area_id)
        if area is None or area.organizacao_id not in ids_organizacoes(usuario):
            raise nao_encontrado("Área não encontrada.")
        _exigir_nivel_org(usuario, area.organizacao_id, "gerente")
        return area

    @staticmethod
    def atualizar(area_id, usuario, dados):
        area = AreaService._obter(area_id, usuario)
        if "nome" in dados:
            nome = dados["nome"].strip()
            outra = Area.query.filter_by(organizacao_id=area.organizacao_id, nome=nome).first()
            if outra and outra.id != area.id:
                raise ErroNegocio("Já existe uma área com este nome na organização.", 409)
            area.nome = nome
        for campo in ("cor", "ativa"):
            if campo in dados:
                setattr(area, campo, dados[campo])
        db.session.commit()
        return area

    @staticmethod
    def excluir(area_id, usuario):
        area = AreaService._obter(area_id, usuario)
        if Tarefa.query.filter_by(area_id=area.id).count():  # RN020
            raise ErroNegocio("A área possui tarefas: desative-a em vez de excluir.", 409)
        db.session.delete(area)
        db.session.commit()


class EtiquetaService:
    """Etiquetas: membros e gerentes de algum projeto da organização (e superadmin) gerenciam."""

    @staticmethod
    def listar(usuario, organizacao_id):
        exigir_organizacao(usuario, organizacao_id)
        return Etiqueta.query.filter_by(organizacao_id=organizacao_id).order_by(Etiqueta.nome).all()

    @staticmethod
    def criar(usuario, dados):
        _exigir_nivel_org(usuario, dados["organizacao_id"], "membro")
        nome = dados["nome"].strip()
        if Etiqueta.query.filter_by(organizacao_id=dados["organizacao_id"], nome=nome).first():  # RN021
            raise ErroNegocio("Já existe uma etiqueta com este nome na organização.", 409)
        etiqueta = Etiqueta(nome=nome, cor=dados.get("cor", "#888888"), organizacao_id=dados["organizacao_id"])
        db.session.add(etiqueta)
        db.session.commit()
        return etiqueta

    @staticmethod
    def _obter(etiqueta_id, usuario):
        etiqueta = db.session.get(Etiqueta, etiqueta_id)
        if etiqueta is None or etiqueta.organizacao_id not in ids_organizacoes(usuario):
            raise nao_encontrado("Etiqueta não encontrada.")
        _exigir_nivel_org(usuario, etiqueta.organizacao_id, "membro")
        return etiqueta

    @staticmethod
    def atualizar(etiqueta_id, usuario, dados):
        etiqueta = EtiquetaService._obter(etiqueta_id, usuario)
        if "nome" in dados:
            nome = dados["nome"].strip()
            outra = Etiqueta.query.filter_by(organizacao_id=etiqueta.organizacao_id, nome=nome).first()
            if outra and outra.id != etiqueta.id:
                raise ErroNegocio("Já existe uma etiqueta com este nome na organização.", 409)
            etiqueta.nome = nome
        if "cor" in dados:
            etiqueta.cor = dados["cor"]
        db.session.commit()
        return etiqueta

    @staticmethod
    def excluir(etiqueta_id, usuario):
        etiqueta = EtiquetaService._obter(etiqueta_id, usuario)
        etiqueta.tarefas.clear()
        db.session.delete(etiqueta)
        db.session.commit()
