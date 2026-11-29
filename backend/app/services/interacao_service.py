from ..erros import ErroNegocio, nao_encontrado
from ..extensions import db
from ..models import Anexo, Comentario
from ..constants import NIVEL_PAPEL
from .permissoes import exigir_nivel, exigir_projeto_ativo, nivel_no_projeto


class ComentarioService:
    @staticmethod
    def criar(tarefa, usuario, texto):
        exigir_nivel(usuario, tarefa.projeto, "observador")  # RN044: qualquer participante
        exigir_projeto_ativo(tarefa.projeto)
        texto = texto.strip()
        if not texto:
            raise ErroNegocio("O comentário não pode ser vazio.", 400)  # RN043
        comentario = Comentario(tarefa=tarefa, autor_id=usuario.id, texto=texto)
        db.session.add(comentario)
        db.session.commit()
        return comentario

    @staticmethod
    def _obter(comentario_id, usuario):
        comentario = db.session.get(Comentario, comentario_id)
        if comentario is None:
            raise nao_encontrado("Comentário não encontrado.")
        exigir_nivel(usuario, comentario.tarefa.projeto, "observador")
        exigir_projeto_ativo(comentario.tarefa.projeto)
        return comentario

    @staticmethod
    def editar(comentario_id, usuario, texto):
        comentario = ComentarioService._obter(comentario_id, usuario)
        if comentario.autor_id != usuario.id:  # RN044: somente o autor edita
            raise ErroNegocio("Somente o autor pode editar o comentário.", 403)
        texto = texto.strip()
        if not texto:
            raise ErroNegocio("O comentário não pode ser vazio.", 400)
        comentario.texto = texto
        comentario.editado = True
        db.session.commit()
        return comentario

    @staticmethod
    def remover(comentario_id, usuario):
        comentario = ComentarioService._obter(comentario_id, usuario)
        nivel = nivel_no_projeto(usuario, comentario.tarefa.projeto)
        if comentario.autor_id != usuario.id and nivel < NIVEL_PAPEL["gerente"]:  # RN044
            raise ErroNegocio("Somente o autor, um gerente ou o superadmin podem remover o comentário.", 403)
        db.session.delete(comentario)
        db.session.commit()


class AnexoService:
    @staticmethod
    def criar(tarefa, usuario, dados):
        exigir_nivel(usuario, tarefa.projeto, "membro")  # RN046
        exigir_projeto_ativo(tarefa.projeto)
        anexo = Anexo(
            tarefa=tarefa,
            autor_id=usuario.id,
            tipo=dados["tipo"],
            referencia=dados["referencia"].strip(),
            descricao=dados.get("descricao"),
        )
        db.session.add(anexo)
        db.session.commit()
        return anexo

    @staticmethod
    def remover(anexo_id, usuario):
        anexo = db.session.get(Anexo, anexo_id)
        if anexo is None:
            raise nao_encontrado("Anexo não encontrado.")
        projeto = anexo.tarefa.projeto
        nivel = exigir_nivel(usuario, projeto, "membro")
        exigir_projeto_ativo(projeto)
        if anexo.autor_id != usuario.id and nivel < NIVEL_PAPEL["gerente"]:
            raise ErroNegocio("Somente quem adicionou o anexo ou um gerente pode removê-lo.", 403)
        db.session.delete(anexo)
        db.session.commit()
