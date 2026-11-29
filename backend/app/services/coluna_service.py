from ..erros import ErroNegocio, nao_encontrado
from ..extensions import db
from ..models import Coluna, Tarefa
from .permissoes import exigir_nivel, exigir_projeto_ativo


def _renumerar(projeto_id, ordem):
    """Atribui posições 1..n na ordem dada, em duas fases para não violar o UNIQUE (projeto, posição)."""
    for i, coluna in enumerate(ordem, start=1):
        coluna.posicao = -i
    db.session.flush()
    for i, coluna in enumerate(ordem, start=1):
        coluna.posicao = i
    db.session.flush()


def _ordenadas(projeto_id):
    return Coluna.query.filter_by(projeto_id=projeto_id).order_by(Coluna.posicao).all()


def _tem_outra_concluida(projeto_id, ignorar_id):
    return (
        Coluna.query.filter(
            Coluna.projeto_id == projeto_id, Coluna.tipo_estado == "concluida", Coluna.id != ignorar_id
        ).count()
        > 0
    )


def _nome_livre(projeto_id, nome, ignorar_id=None):
    existente = Coluna.query.filter_by(projeto_id=projeto_id, nome=nome).first()
    if existente and existente.id != ignorar_id:
        raise ErroNegocio("Já existe uma coluna com este nome no projeto.", 409)  # RN023


class ColunaService:
    @staticmethod
    def listar(projeto, usuario):
        exigir_nivel(usuario, projeto, "observador")
        return _ordenadas(projeto.id)

    @staticmethod
    def obter(coluna_id, usuario, minimo="observador"):
        coluna = db.session.get(Coluna, coluna_id)
        if coluna is None:
            raise nao_encontrado("Coluna não encontrada.")
        exigir_nivel(usuario, coluna.projeto, minimo)
        return coluna

    @staticmethod
    def criar(projeto, usuario, dados):
        exigir_nivel(usuario, projeto, "gerente")
        exigir_projeto_ativo(projeto)
        nome = dados["nome"].strip()
        _nome_livre(projeto.id, nome)
        atuais = _ordenadas(projeto.id)
        coluna = Coluna(
            projeto_id=projeto.id,
            nome=nome,
            posicao=len(atuais) + 1,
            tipo_estado=dados.get("tipo_estado", "pendente"),
            limite_wip=dados.get("limite_wip"),
        )
        db.session.add(coluna)
        db.session.flush()
        if dados.get("posicao"):
            ColunaService._mover_posicao(coluna, dados["posicao"])
        db.session.commit()
        return coluna

    @staticmethod
    def _mover_posicao(coluna, nova_posicao):
        outras = [c for c in _ordenadas(coluna.projeto_id) if c.id != coluna.id]
        nova_posicao = max(1, min(nova_posicao, len(outras) + 1))
        outras.insert(nova_posicao - 1, coluna)
        _renumerar(coluna.projeto_id, outras)

    @staticmethod
    def atualizar(coluna, usuario, dados):
        exigir_nivel(usuario, coluna.projeto, "gerente")
        exigir_projeto_ativo(coluna.projeto)
        if "nome" in dados:
            nome = dados["nome"].strip()
            _nome_livre(coluna.projeto_id, nome, coluna.id)
            coluna.nome = nome
        if "tipo_estado" in dados and dados["tipo_estado"] != coluna.tipo_estado:
            if coluna.tipo_estado == "concluida" and not _tem_outra_concluida(coluna.projeto_id, coluna.id):
                raise ErroNegocio("O projeto deve ter pelo menos uma coluna do tipo concluída.", 409)  # RN026
            coluna.tipo_estado = dados["tipo_estado"]
        if "limite_wip" in dados:
            coluna.limite_wip = dados["limite_wip"]
        if "posicao" in dados:
            ColunaService._mover_posicao(coluna, dados["posicao"])
        db.session.commit()
        return coluna

    @staticmethod
    def remover(coluna, usuario):
        exigir_nivel(usuario, coluna.projeto, "gerente")
        exigir_projeto_ativo(coluna.projeto)
        if Tarefa.query.filter_by(coluna_id=coluna.id).count():  # RN025
            raise ErroNegocio("Mova as tarefas para outra coluna antes de remover esta.", 409)
        if coluna.tipo_estado == "concluida" and not _tem_outra_concluida(coluna.projeto_id, coluna.id):
            raise ErroNegocio("O projeto deve ter pelo menos uma coluna do tipo concluída.", 409)  # RN026
        projeto_id = coluna.projeto_id
        db.session.delete(coluna)
        db.session.flush()
        _renumerar(projeto_id, _ordenadas(projeto_id))
        db.session.commit()
