from flask.views import MethodView
from flask_jwt_extended import jwt_required
from flask_smorest import Blueprint

from ..schemas.tarefa import (
    AnexoCriarSchema, AnexoSchema, ComentarioCriarSchema, ComentarioSchema, DependenciaCriarSchema,
    HistoricoSchema, MoverSchema, TarefaAtualizarSchema, TarefaCriarSchema, TarefaFiltroSchema, TarefaSchema,
)
from ..services.interacao_service import AnexoService, ComentarioService
from ..services.permissoes import obter_projeto, usuario_atual
from ..services.tarefa_service import TarefaService

blp = Blueprint("tarefas", __name__, url_prefix="/api", description="Tarefas, dependências, comentários, anexos e histórico")


@blp.route("/projetos/<int:projeto_id>/tarefas")
class TarefaLista(MethodView):
    @jwt_required()
    @blp.arguments(TarefaFiltroSchema, location="query")
    @blp.response(200, TarefaSchema(many=True))
    def get(self, filtros, projeto_id):
        usuario = usuario_atual()
        return TarefaService.listar(obter_projeto(projeto_id, usuario), usuario, filtros)

    @jwt_required()
    @blp.arguments(TarefaCriarSchema)
    @blp.response(201, TarefaSchema)
    def post(self, dados, projeto_id):
        usuario = usuario_atual()
        return TarefaService.criar(obter_projeto(projeto_id, usuario), usuario, dados)


@blp.route("/tarefas/<int:tarefa_id>")
class TarefaDetalhe(MethodView):
    @jwt_required()
    @blp.response(200, TarefaSchema)
    def get(self, tarefa_id):
        return TarefaService.obter(tarefa_id, usuario_atual())

    @jwt_required()
    @blp.arguments(TarefaAtualizarSchema)
    @blp.response(200, TarefaSchema)
    def patch(self, dados, tarefa_id):
        usuario = usuario_atual()
        return TarefaService.atualizar(TarefaService.obter(tarefa_id, usuario), usuario, dados)


@blp.route("/tarefas/<int:tarefa_id>/mover")
class TarefaMover(MethodView):
    @jwt_required()
    @blp.arguments(MoverSchema)
    @blp.response(200, TarefaSchema)
    def post(self, dados, tarefa_id):
        """Move a tarefa de coluna (arrastar e soltar): WIP, bloqueios, subtarefas e histórico."""
        usuario = usuario_atual()
        tarefa = TarefaService.obter(tarefa_id, usuario)
        return TarefaService.mover(tarefa, dados["coluna_id"], usuario, dados.get("justificativa"))


@blp.route("/tarefas/<int:tarefa_id>/arquivar")
class TarefaArquivar(MethodView):
    @jwt_required()
    @blp.response(200, TarefaSchema)
    def post(self, tarefa_id):
        """Tarefas não são excluídas fisicamente (RN039)."""
        usuario = usuario_atual()
        return TarefaService.arquivar(TarefaService.obter(tarefa_id, usuario), usuario)


@blp.route("/tarefas/<int:tarefa_id>/dependencias")
class DependenciaLista(MethodView):
    @jwt_required()
    @blp.arguments(DependenciaCriarSchema)
    @blp.response(201, TarefaSchema)
    def post(self, dados, tarefa_id):
        usuario = usuario_atual()
        tarefa = TarefaService.obter(tarefa_id, usuario)
        return TarefaService.adicionar_dependencia(tarefa, dados["bloqueadora_id"], usuario)


@blp.route("/tarefas/<int:tarefa_id>/dependencias/<int:bloqueadora_id>")
class DependenciaDetalhe(MethodView):
    @jwt_required()
    @blp.response(204)
    def delete(self, tarefa_id, bloqueadora_id):
        usuario = usuario_atual()
        TarefaService.remover_dependencia(TarefaService.obter(tarefa_id, usuario), bloqueadora_id, usuario)


@blp.route("/tarefas/<int:tarefa_id>/comentarios")
class ComentarioLista(MethodView):
    @jwt_required()
    @blp.response(200, ComentarioSchema(many=True))
    def get(self, tarefa_id):
        return TarefaService.obter(tarefa_id, usuario_atual()).comentarios

    @jwt_required()
    @blp.arguments(ComentarioCriarSchema)
    @blp.response(201, ComentarioSchema)
    def post(self, dados, tarefa_id):
        usuario = usuario_atual()
        return ComentarioService.criar(TarefaService.obter(tarefa_id, usuario), usuario, dados["texto"])


@blp.route("/comentarios/<int:comentario_id>")
class ComentarioDetalhe(MethodView):
    @jwt_required()
    @blp.arguments(ComentarioCriarSchema)
    @blp.response(200, ComentarioSchema)
    def patch(self, dados, comentario_id):
        return ComentarioService.editar(comentario_id, usuario_atual(), dados["texto"])

    @jwt_required()
    @blp.response(204)
    def delete(self, comentario_id):
        ComentarioService.remover(comentario_id, usuario_atual())


@blp.route("/tarefas/<int:tarefa_id>/anexos")
class AnexoLista(MethodView):
    @jwt_required()
    @blp.response(200, AnexoSchema(many=True))
    def get(self, tarefa_id):
        return TarefaService.obter(tarefa_id, usuario_atual()).anexos

    @jwt_required()
    @blp.arguments(AnexoCriarSchema)
    @blp.response(201, AnexoSchema)
    def post(self, dados, tarefa_id):
        usuario = usuario_atual()
        return AnexoService.criar(TarefaService.obter(tarefa_id, usuario), usuario, dados)


@blp.route("/anexos/<int:anexo_id>")
class AnexoDetalhe(MethodView):
    @jwt_required()
    @blp.response(204)
    def delete(self, anexo_id):
        AnexoService.remover(anexo_id, usuario_atual())


@blp.route("/tarefas/<int:tarefa_id>/historico")
class HistoricoLista(MethodView):
    @jwt_required()
    @blp.response(200, HistoricoSchema(many=True))
    def get(self, tarefa_id):
        return TarefaService.obter(tarefa_id, usuario_atual()).historico
