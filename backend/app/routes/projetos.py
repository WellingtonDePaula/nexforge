from flask.views import MethodView
from flask_jwt_extended import jwt_required
from flask_smorest import Blueprint

from ..schemas.projeto import (
    ColunaAtualizarSchema, ColunaCriarSchema, ColunaSchema, MembroAtualizarSchema, MembroCriarSchema,
    MembroSchema, ProjetoAtualizarSchema, ProjetoCriarSchema, ProjetoQuerySchema, ProjetoSchema,
    SprintAtualizarSchema, SprintCriarSchema, SprintEncerrarSchema, SprintSchema,
)
from ..schemas.tarefa import QuadroColunaSchema, ResumoSchema, TarefaFiltroSchema
from ..services.coluna_service import ColunaService
from ..services.permissoes import obter_projeto, usuario_atual
from ..services.projeto_service import ProjetoService
from ..services.resumo_service import ResumoService
from ..services.sprint_service import SprintService
from ..services.tarefa_service import TarefaService

blp = Blueprint("projetos", __name__, url_prefix="/api", description="Projetos, membros, quadro, colunas e sprints")


# --- projetos -----------------------------------------------------------------------------
@blp.route("/projetos")
class ProjetoLista(MethodView):
    @jwt_required()
    @blp.arguments(ProjetoQuerySchema, location="query")
    @blp.response(200, ProjetoSchema(many=True))
    def get(self, args):
        return ProjetoService.listar(usuario_atual(), args.get("organizacao_id"), args["incluir_arquivados"])

    @jwt_required()
    @blp.arguments(ProjetoCriarSchema)
    @blp.response(201, ProjetoSchema)
    def post(self, dados):
        """Cria o projeto com as colunas padrão; quem cria vira gerente (RN014)."""
        return ProjetoService.criar(usuario_atual(), dados)


@blp.route("/projetos/<int:projeto_id>")
class ProjetoDetalhe(MethodView):
    @jwt_required()
    @blp.response(200, ProjetoSchema)
    def get(self, projeto_id):
        return obter_projeto(projeto_id, usuario_atual())

    @jwt_required()
    @blp.arguments(ProjetoAtualizarSchema)
    @blp.response(200, ProjetoSchema)
    def patch(self, dados, projeto_id):
        usuario = usuario_atual()
        return ProjetoService.atualizar(obter_projeto(projeto_id, usuario), usuario, dados)


@blp.route("/projetos/<int:projeto_id>/arquivar")
class ProjetoArquivar(MethodView):
    @jwt_required()
    @blp.response(200, ProjetoSchema)
    def post(self, projeto_id):
        usuario = usuario_atual()
        return ProjetoService.definir_arquivado(obter_projeto(projeto_id, usuario), usuario, True)


@blp.route("/projetos/<int:projeto_id>/desarquivar")
class ProjetoDesarquivar(MethodView):
    @jwt_required()
    @blp.response(200, ProjetoSchema)
    def post(self, projeto_id):
        usuario = usuario_atual()
        return ProjetoService.definir_arquivado(obter_projeto(projeto_id, usuario), usuario, False)


# --- membros ------------------------------------------------------------------------------
@blp.route("/projetos/<int:projeto_id>/membros")
class MembroLista(MethodView):
    @jwt_required()
    @blp.response(200, MembroSchema(many=True))
    def get(self, projeto_id):
        usuario = usuario_atual()
        return ProjetoService.listar_membros(obter_projeto(projeto_id, usuario), usuario)

    @jwt_required()
    @blp.arguments(MembroCriarSchema)
    @blp.response(201, MembroSchema)
    def post(self, dados, projeto_id):
        usuario = usuario_atual()
        projeto = obter_projeto(projeto_id, usuario)
        return ProjetoService.adicionar_membro(projeto, usuario, dados["usuario_id"], dados["papel"])


@blp.route("/projetos/<int:projeto_id>/membros/<int:membro_id>")
class MembroDetalhe(MethodView):
    @jwt_required()
    @blp.arguments(MembroAtualizarSchema)
    @blp.response(200, MembroSchema)
    def patch(self, dados, projeto_id, membro_id):
        usuario = usuario_atual()
        projeto = obter_projeto(projeto_id, usuario)
        return ProjetoService.alterar_papel(projeto, usuario, membro_id, dados["papel"])

    @jwt_required()
    @blp.response(204)
    def delete(self, projeto_id, membro_id):
        usuario = usuario_atual()
        ProjetoService.remover_membro(obter_projeto(projeto_id, usuario), usuario, membro_id)


# --- quadro e resumo ----------------------------------------------------------------------
@blp.route("/projetos/<int:projeto_id>/quadro")
class Quadro(MethodView):
    @jwt_required()
    @blp.arguments(TarefaFiltroSchema, location="query")
    @blp.response(200, QuadroColunaSchema(many=True))
    def get(self, filtros, projeto_id):
        """Colunas ordenadas com suas tarefas; aceita os filtros de tarefas."""
        usuario = usuario_atual()
        return TarefaService.quadro(obter_projeto(projeto_id, usuario), usuario, filtros)


@blp.route("/projetos/<int:projeto_id>/resumo")
class Resumo(MethodView):
    @jwt_required()
    @blp.response(200, ResumoSchema)
    def get(self, projeto_id):
        usuario = usuario_atual()
        return ResumoService.projeto(obter_projeto(projeto_id, usuario), usuario)


# --- colunas ------------------------------------------------------------------------------
@blp.route("/projetos/<int:projeto_id>/colunas")
class ColunaLista(MethodView):
    @jwt_required()
    @blp.response(200, ColunaSchema(many=True))
    def get(self, projeto_id):
        usuario = usuario_atual()
        return ColunaService.listar(obter_projeto(projeto_id, usuario), usuario)

    @jwt_required()
    @blp.arguments(ColunaCriarSchema)
    @blp.response(201, ColunaSchema)
    def post(self, dados, projeto_id):
        usuario = usuario_atual()
        return ColunaService.criar(obter_projeto(projeto_id, usuario), usuario, dados)


@blp.route("/colunas/<int:coluna_id>")
class ColunaDetalhe(MethodView):
    @jwt_required()
    @blp.arguments(ColunaAtualizarSchema)
    @blp.response(200, ColunaSchema)
    def patch(self, dados, coluna_id):
        usuario = usuario_atual()
        return ColunaService.atualizar(ColunaService.obter(coluna_id, usuario), usuario, dados)

    @jwt_required()
    @blp.response(204)
    def delete(self, coluna_id):
        usuario = usuario_atual()
        ColunaService.remover(ColunaService.obter(coluna_id, usuario), usuario)


# --- sprints ------------------------------------------------------------------------------
@blp.route("/projetos/<int:projeto_id>/sprints")
class SprintLista(MethodView):
    @jwt_required()
    @blp.response(200, SprintSchema(many=True))
    def get(self, projeto_id):
        usuario = usuario_atual()
        return SprintService.listar(obter_projeto(projeto_id, usuario), usuario)

    @jwt_required()
    @blp.arguments(SprintCriarSchema)
    @blp.response(201, SprintSchema)
    def post(self, dados, projeto_id):
        usuario = usuario_atual()
        return SprintService.criar(obter_projeto(projeto_id, usuario), usuario, dados)


@blp.route("/sprints/<int:sprint_id>")
class SprintDetalhe(MethodView):
    @jwt_required()
    @blp.response(200, SprintSchema)
    def get(self, sprint_id):
        return SprintService.obter(sprint_id, usuario_atual())

    @jwt_required()
    @blp.arguments(SprintAtualizarSchema)
    @blp.response(200, SprintSchema)
    def patch(self, dados, sprint_id):
        usuario = usuario_atual()
        return SprintService.atualizar(SprintService.obter(sprint_id, usuario), usuario, dados)


@blp.route("/sprints/<int:sprint_id>/ativar")
class SprintAtivar(MethodView):
    @jwt_required()
    @blp.response(200, SprintSchema)
    def post(self, sprint_id):
        usuario = usuario_atual()
        return SprintService.ativar(SprintService.obter(sprint_id, usuario), usuario)


@blp.route("/sprints/<int:sprint_id>/encerrar")
class SprintEncerrar(MethodView):
    @jwt_required()
    @blp.arguments(SprintEncerrarSchema)
    @blp.response(200, SprintSchema)
    def post(self, dados, sprint_id):
        """Encerra a sprint; tarefas pendentes vão para a próxima sprint ou para o backlog (RN029)."""
        usuario = usuario_atual()
        return SprintService.encerrar(SprintService.obter(sprint_id, usuario), usuario, dados["destino"])
