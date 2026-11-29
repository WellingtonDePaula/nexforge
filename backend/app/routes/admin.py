import json

from flask import Response
from flask.views import MethodView
from flask_jwt_extended import jwt_required
from flask_smorest import Blueprint

from ..schemas.tarefa import ArquivarAnoSchema, ExportarQuerySchema
from ..services.arquivamento_service import ArquivamentoService, organizacoes_alvo
from ..services.permissoes import usuario_atual

blp = Blueprint("admin", __name__, url_prefix="/api/admin", description="Arquivamento anual e exportação (superadmin)")


@blp.route("/arquivamento")
class Arquivamento(MethodView):
    @jwt_required()
    @blp.arguments(ArquivarAnoSchema)
    @blp.response(200)
    def post(self, dados):
        """Move para o banco histórico as tarefas concluídas/arquivadas do ano. Tarefas abertas ficam."""
        organizacoes = organizacoes_alvo(usuario_atual(), dados.get("organizacao_id"))
        return ArquivamentoService.arquivar_ano(dados["ano"], organizacoes)


@blp.route("/exportacao")
class Exportacao(MethodView):
    @jwt_required()
    @blp.arguments(ExportarQuerySchema, location="query")
    @blp.response(200)
    def get(self, args):
        """Baixa as tarefas de um ano em CSV ou JSON."""
        organizacoes = organizacoes_alvo(usuario_atual(), args.get("organizacao_id"))
        linhas = ArquivamentoService.exportar(args["ano"], organizacoes)
        if args["formato"] == "csv":
            corpo, tipo = ArquivamentoService.exportar_csv(linhas), "text/csv"
        else:
            corpo, tipo = json.dumps(linhas, ensure_ascii=False), "application/json"
        return Response(
            corpo, mimetype=tipo,
            headers={"Content-Disposition": f"attachment; filename=tarefas-{args['ano']}.{args['formato']}"},
        )
