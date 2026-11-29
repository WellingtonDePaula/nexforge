from ..constants import COLUNAS_PADRAO
from ..erros import ErroNegocio, nao_encontrado
from ..extensions import db
from ..models import Coluna, MembroProjeto, Projeto, Tarefa, Usuario
from .permissoes import (
    exigir_nivel,
    exigir_organizacao,
    exigir_projeto_ativo,
    ids_organizacoes,
    obter_projeto,
)


def _validar_datas(inicio, termino):
    if inicio and termino and termino < inicio:  # RN012
        raise ErroNegocio("A data prevista de término não pode ser anterior à data de início.", 400)


class ProjetoService:
    @staticmethod
    def listar(usuario, organizacao_id=None, incluir_arquivados=False):
        if organizacao_id is not None:
            exigir_organizacao(usuario, organizacao_id)
        q = Projeto.query.filter(Projeto.organizacao_id.in_(ids_organizacoes(usuario)))
        if organizacao_id is not None:
            q = q.filter(Projeto.organizacao_id == organizacao_id)
        if not usuario.superadmin:
            q = q.join(MembroProjeto, MembroProjeto.projeto_id == Projeto.id).filter(
                MembroProjeto.usuario_id == usuario.id
            )
        if not incluir_arquivados:
            q = q.filter(Projeto.arquivado.is_(False))
        return q.order_by(Projeto.nome).all()

    @staticmethod
    def criar(usuario, dados):
        exigir_organizacao(usuario, dados["organizacao_id"])
        nome = dados["nome"].strip()
        if Projeto.query.filter_by(organizacao_id=dados["organizacao_id"], nome=nome).first():  # RN011
            raise ErroNegocio("Já existe um projeto com este nome na organização.", 409)
        _validar_datas(dados.get("data_inicio"), dados.get("data_termino"))

        projeto = Projeto(
            nome=nome,
            descricao=dados.get("descricao"),
            organizacao_id=dados["organizacao_id"],
            data_inicio=dados.get("data_inicio"),
            data_termino=dados.get("data_termino"),
        )
        # RN014: colunas padrão e criador como gerente
        for posicao, (nome_coluna, estado) in enumerate(COLUNAS_PADRAO, start=1):
            projeto.colunas.append(Coluna(nome=nome_coluna, posicao=posicao, tipo_estado=estado))
        projeto.membros.append(MembroProjeto(usuario_id=usuario.id, papel="gerente"))
        db.session.add(projeto)
        db.session.commit()
        return projeto

    @staticmethod
    def atualizar(projeto, usuario, dados):
        exigir_nivel(usuario, projeto, "gerente")
        exigir_projeto_ativo(projeto)
        if "nome" in dados:
            nome = dados["nome"].strip()
            existente = Projeto.query.filter_by(organizacao_id=projeto.organizacao_id, nome=nome).first()
            if existente and existente.id != projeto.id:
                raise ErroNegocio("Já existe um projeto com este nome na organização.", 409)
            projeto.nome = nome
        inicio = dados.get("data_inicio", projeto.data_inicio)
        termino = dados.get("data_termino", projeto.data_termino)
        _validar_datas(inicio, termino)
        for campo in ("descricao", "data_inicio", "data_termino"):
            if campo in dados:
                setattr(projeto, campo, dados[campo])
        db.session.commit()
        return projeto

    @staticmethod
    def definir_arquivado(projeto, usuario, arquivado):
        """RN013: arquivar não remove nenhum dado."""
        exigir_nivel(usuario, projeto, "gerente")
        projeto.arquivado = arquivado
        db.session.commit()
        return projeto

    # --- membros -----------------------------------------------------------------------------
    @staticmethod
    def listar_membros(projeto, usuario):
        exigir_nivel(usuario, projeto, "observador")
        return projeto.membros

    @staticmethod
    def adicionar_membro(projeto, usuario, usuario_id, papel):
        exigir_nivel(usuario, projeto, "gerente")
        exigir_projeto_ativo(projeto)
        alvo = db.session.get(Usuario, usuario_id)
        if alvo is None or projeto.organizacao_id not in {o.id for o in alvo.organizacoes}:  # RN016
            raise ErroNegocio("O usuário deve pertencer à organização do projeto.", 400)
        if not alvo.ativo:
            raise ErroNegocio("Usuário inativo não pode ser adicionado.", 400)
        if MembroProjeto.query.filter_by(usuario_id=usuario_id, projeto_id=projeto.id).first():  # RN017
            raise ErroNegocio("O usuário já participa deste projeto.", 409)
        membro = MembroProjeto(usuario_id=usuario_id, projeto_id=projeto.id, papel=papel)
        db.session.add(membro)
        db.session.commit()
        return membro

    @staticmethod
    def _membro(projeto, membro_id):
        membro = db.session.get(MembroProjeto, membro_id)
        if membro is None or membro.projeto_id != projeto.id:
            raise nao_encontrado("Membro não encontrado.")
        return membro

    @staticmethod
    def _ultimo_gerente(projeto, membro):
        gerentes = [m for m in projeto.membros if m.papel == "gerente"]
        return membro.papel == "gerente" and len(gerentes) <= 1  # RN015

    @staticmethod
    def alterar_papel(projeto, usuario, membro_id, papel):
        exigir_nivel(usuario, projeto, "gerente")
        exigir_projeto_ativo(projeto)
        membro = ProjetoService._membro(projeto, membro_id)
        if papel != "gerente" and ProjetoService._ultimo_gerente(projeto, membro):
            raise ErroNegocio("O projeto deve ter ao menos um gerente.", 409)
        if papel == "observador":
            # RN033: observador não pode ser responsável por tarefas
            if _tarefas_abertas_do_membro(projeto, membro.usuario_id):
                raise ErroNegocio("Reatribua as tarefas deste usuário antes de torná-lo observador.", 409)
        membro.papel = papel
        db.session.commit()
        return membro

    @staticmethod
    def remover_membro(projeto, usuario, membro_id):
        exigir_nivel(usuario, projeto, "gerente")
        exigir_projeto_ativo(projeto)
        membro = ProjetoService._membro(projeto, membro_id)
        if ProjetoService._ultimo_gerente(projeto, membro):
            raise ErroNegocio("O projeto deve ter ao menos um gerente.", 409)
        if _tarefas_abertas_do_membro(projeto, membro.usuario_id):
            raise ErroNegocio("Reatribua as tarefas deste usuário antes de removê-lo do projeto.", 409)
        db.session.delete(membro)
        db.session.commit()


def _tarefas_abertas_do_membro(projeto, usuario_id):
    return (
        Tarefa.query.filter(
            Tarefa.projeto_id == projeto.id,
            Tarefa.arquivada.is_(False),
            Tarefa.responsaveis.any(Usuario.id == usuario_id),
        ).count()
        > 0
    )
