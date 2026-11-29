import secrets

from ..erros import ErroNegocio, nao_encontrado
from ..extensions import db
from ..models import MembroProjeto, Organizacao, Projeto, Tarefa, Usuario
from .permissoes import exigir_organizacao, exigir_superadmin


def _novo_codigo():
    while True:
        codigo = secrets.token_hex(4).upper()
        if not Organizacao.query.filter_by(codigo_convite=codigo).first():
            return codigo


class OrganizacaoService:
    @staticmethod
    def criar(usuario, nome):
        if not usuario.superadmin:
            raise ErroNegocio("Apenas o superadmin pode criar organizações.", 403)
        nome = nome.strip()
        if Organizacao.query.filter_by(nome=nome).first():  # RN001
            raise ErroNegocio("Já existe uma organização com este nome.", 409)
        organizacao = Organizacao(nome=nome, codigo_convite=_novo_codigo())
        organizacao.usuarios.append(usuario)
        db.session.add(organizacao)
        db.session.commit()
        return organizacao

    @staticmethod
    def obter_admin(usuario, organizacao_id):
        exigir_superadmin(usuario, organizacao_id)
        return db.session.get(Organizacao, organizacao_id)

    @staticmethod
    def regenerar_codigo(usuario, organizacao_id):
        """RN003: o código pode ser regenerado por um superadmin."""
        organizacao = OrganizacaoService.obter_admin(usuario, organizacao_id)
        organizacao.codigo_convite = _novo_codigo()
        db.session.commit()
        return organizacao

    @staticmethod
    def listar_usuarios(usuario, organizacao_id):
        exigir_organizacao(usuario, organizacao_id)
        return db.session.get(Organizacao, organizacao_id).usuarios

    @staticmethod
    def vincular_usuario(usuario, organizacao_id, alvo_id):
        """RN006: vincular a outras organizações exige a ação de um superadmin."""
        organizacao = OrganizacaoService.obter_admin(usuario, organizacao_id)
        alvo = db.session.get(Usuario, alvo_id)
        if alvo is None:
            raise nao_encontrado("Usuário não encontrado.")
        if alvo not in organizacao.usuarios:
            organizacao.usuarios.append(alvo)
            db.session.commit()
        return alvo

    @staticmethod
    def remover_usuario(usuario, organizacao_id, alvo_id):
        organizacao = OrganizacaoService.obter_admin(usuario, organizacao_id)
        alvo = db.session.get(Usuario, alvo_id)
        if alvo is None or alvo not in organizacao.usuarios:
            raise nao_encontrado("Usuário não encontrado nesta organização.")
        if len(alvo.organizacoes) <= 1:  # RN005
            raise ErroNegocio("Todo usuário deve pertencer a pelo menos uma organização.", 409)

        # RN009: sem tarefas (abertas) como responsável nem projetos como gerente nesta organização.
        tarefas = (
            Tarefa.query.join(Projeto, Projeto.id == Tarefa.projeto_id)
            .filter(
                Projeto.organizacao_id == organizacao_id,
                Tarefa.arquivada.is_(False),
                Tarefa.responsaveis.any(Usuario.id == alvo_id),
            )
            .count()
        )
        gerencias = (
            MembroProjeto.query.join(Projeto, Projeto.id == MembroProjeto.projeto_id)
            .filter(
                Projeto.organizacao_id == organizacao_id,
                MembroProjeto.usuario_id == alvo_id,
                MembroProjeto.papel == "gerente",
            )
            .count()
        )
        if tarefas or gerencias:
            raise ErroNegocio(
                "O usuário ainda é responsável por tarefas ou gerente de projetos desta organização.", 409
            )

        for membro in (
            MembroProjeto.query.join(Projeto, Projeto.id == MembroProjeto.projeto_id)
            .filter(Projeto.organizacao_id == organizacao_id, MembroProjeto.usuario_id == alvo_id)
            .all()
        ):
            db.session.delete(membro)
        organizacao.usuarios.remove(alvo)
        db.session.commit()

    @staticmethod
    def atualizar_usuario(usuario, alvo_id, dados):
        """Superadmin gerencia (ativar/desativar, nome, observação) usuários das suas organizações."""
        if not usuario.superadmin:
            raise ErroNegocio("Apenas o superadmin pode alterar usuários.", 403)
        alvo = db.session.get(Usuario, alvo_id)
        if alvo is None or not ({o.id for o in alvo.organizacoes} & {o.id for o in usuario.organizacoes}):
            raise nao_encontrado("Usuário não encontrado.")
        if dados.get("ativo") is False and alvo.id == usuario.id:
            raise ErroNegocio("Você não pode desativar a si mesmo.", 409)
        for campo in ("nome", "observacao", "ativo"):
            if campo in dados:
                setattr(alvo, campo, dados[campo])
        db.session.commit()
        return alvo
