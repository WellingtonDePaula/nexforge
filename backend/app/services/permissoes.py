"""Autorização: organização (multi-tenant) e papel dentro do projeto (RN008, RN018)."""
from flask_jwt_extended import get_jwt_identity

from ..constants import NIVEL_PAPEL, NIVEL_SUPERADMIN
from ..erros import ErroNegocio, nao_encontrado
from ..extensions import db
from ..models import MembroProjeto, Projeto, Usuario


def usuario_atual():
    uid = get_jwt_identity()
    usuario = db.session.get(Usuario, int(uid)) if uid else None
    if usuario is None or not usuario.ativo:
        raise ErroNegocio("Usuário inválido ou inativo.", 401)
    return usuario


def ids_organizacoes(usuario):
    return {o.id for o in usuario.organizacoes}


def exigir_organizacao(usuario, organizacao_id):
    """Isolamento entre organizações: quem não pertence a ela nem sabe que existe."""
    if organizacao_id not in ids_organizacoes(usuario):
        raise nao_encontrado("Organização não encontrada.")


def exigir_superadmin(usuario, organizacao_id):
    """RN008: o superadmin só tem poder nas organizações às quais está vinculado."""
    exigir_organizacao(usuario, organizacao_id)
    if not usuario.superadmin:
        raise ErroNegocio("Apenas o superadmin pode realizar esta ação.", 403)


def nivel_no_projeto(usuario, projeto):
    if projeto.organizacao_id not in ids_organizacoes(usuario):
        return 0
    if usuario.superadmin:
        return NIVEL_SUPERADMIN
    membro = MembroProjeto.query.filter_by(usuario_id=usuario.id, projeto_id=projeto.id).first()
    return NIVEL_PAPEL[membro.papel] if membro else 0


def exigir_nivel(usuario, projeto, minimo="observador"):
    if projeto.organizacao_id not in ids_organizacoes(usuario):
        raise nao_encontrado("Projeto não encontrado.")
    nivel = nivel_no_projeto(usuario, projeto)
    if nivel < NIVEL_PAPEL[minimo]:
        raise ErroNegocio("Você não tem permissão para esta ação neste projeto.", 403)
    return nivel


def nivel_maximo_na_organizacao(usuario, organizacao_id):
    """Maior papel do usuário em qualquer projeto da organização (usado em áreas e etiquetas)."""
    if organizacao_id not in ids_organizacoes(usuario):
        return 0
    if usuario.superadmin:
        return NIVEL_SUPERADMIN
    papeis = (
        db.session.query(MembroProjeto.papel)
        .join(Projeto, Projeto.id == MembroProjeto.projeto_id)
        .filter(MembroProjeto.usuario_id == usuario.id, Projeto.organizacao_id == organizacao_id)
        .all()
    )
    return max((NIVEL_PAPEL[p[0]] for p in papeis), default=1)


def obter_projeto(projeto_id, usuario, minimo="observador"):
    projeto = db.session.get(Projeto, projeto_id)
    if projeto is None:
        raise nao_encontrado("Projeto não encontrado.")
    exigir_nivel(usuario, projeto, minimo)
    return projeto


def exigir_projeto_ativo(projeto):
    """RN013: projeto arquivado é somente consulta."""
    if projeto.arquivado:
        raise ErroNegocio("Projeto arquivado: somente consulta.", 409)
