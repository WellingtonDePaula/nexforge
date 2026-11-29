from flask.views import MethodView
from flask_jwt_extended import jwt_required
from flask_smorest import Blueprint

from ..schemas.auth import OrganizacaoQuerySchema
from ..schemas.projeto import AreaSchema, EtiquetaSchema
from ..schemas.tarefa import (
    AreaAtualizarSchema, AreaCriarSchema, EtiquetaAtualizarSchema, EtiquetaCriarSchema,
)
from ..services.classificacao_service import AreaService, EtiquetaService
from ..services.permissoes import usuario_atual

blp = Blueprint("classificacao", __name__, url_prefix="/api", description="Áreas e etiquetas da organização")


@blp.route("/areas")
class AreaLista(MethodView):
    @jwt_required()
    @blp.arguments(OrganizacaoQuerySchema, location="query")
    @blp.response(200, AreaSchema(many=True))
    def get(self, args):
        return AreaService.listar(usuario_atual(), args["organizacao_id"])

    @jwt_required()
    @blp.arguments(AreaCriarSchema)
    @blp.response(201, AreaSchema)
    def post(self, dados):
        return AreaService.criar(usuario_atual(), dados)


@blp.route("/areas/<int:area_id>")
class AreaDetalhe(MethodView):
    @jwt_required()
    @blp.arguments(AreaAtualizarSchema)
    @blp.response(200, AreaSchema)
    def patch(self, dados, area_id):
        return AreaService.atualizar(area_id, usuario_atual(), dados)

    @jwt_required()
    @blp.response(204)
    def delete(self, area_id):
        """RN020: só exclui se não houver tarefas; senão, desative (PATCH ativa=false)."""
        AreaService.excluir(area_id, usuario_atual())


@blp.route("/etiquetas")
class EtiquetaLista(MethodView):
    @jwt_required()
    @blp.arguments(OrganizacaoQuerySchema, location="query")
    @blp.response(200, EtiquetaSchema(many=True))
    def get(self, args):
        return EtiquetaService.listar(usuario_atual(), args["organizacao_id"])

    @jwt_required()
    @blp.arguments(EtiquetaCriarSchema)
    @blp.response(201, EtiquetaSchema)
    def post(self, dados):
        return EtiquetaService.criar(usuario_atual(), dados)


@blp.route("/etiquetas/<int:etiqueta_id>")
class EtiquetaDetalhe(MethodView):
    @jwt_required()
    @blp.arguments(EtiquetaAtualizarSchema)
    @blp.response(200, EtiquetaSchema)
    def patch(self, dados, etiqueta_id):
        return EtiquetaService.atualizar(etiqueta_id, usuario_atual(), dados)

    @jwt_required()
    @blp.response(204)
    def delete(self, etiqueta_id):
        EtiquetaService.excluir(etiqueta_id, usuario_atual())
