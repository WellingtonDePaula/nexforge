from flask.views import MethodView
from flask_jwt_extended import jwt_required
from flask_smorest import Blueprint

from ..schemas.auth import OrganizacaoCriarSchema, OrganizacaoQuerySchema, UsuarioAtualizarSchema
from ..schemas.comum import OrganizacaoAdminSchema, OrganizacaoSchema, UsuarioSchema
from ..services.organizacao_service import OrganizacaoService
from ..services.permissoes import usuario_atual

blp = Blueprint("organizacoes", __name__, url_prefix="/api", description="Organizações (tenants) e usuários")


@blp.route("/organizacoes")
class OrganizacaoLista(MethodView):
    @jwt_required()
    @blp.response(200, OrganizacaoSchema(many=True))
    def get(self):
        """Organizações às quais o usuário pertence."""
        return usuario_atual().organizacoes

    @jwt_required()
    @blp.arguments(OrganizacaoCriarSchema)
    @blp.response(201, OrganizacaoAdminSchema)
    def post(self, dados):
        """Superadmin cria uma organização (e fica vinculado a ela)."""
        return OrganizacaoService.criar(usuario_atual(), dados["nome"])


@blp.route("/organizacoes/<int:organizacao_id>")
class OrganizacaoDetalhe(MethodView):
    @jwt_required()
    @blp.response(200, OrganizacaoAdminSchema)
    def get(self, organizacao_id):
        """Detalhes (com código de convite): apenas superadmin da organização."""
        return OrganizacaoService.obter_admin(usuario_atual(), organizacao_id)


@blp.route("/organizacoes/<int:organizacao_id>/codigo-convite")
class CodigoConvite(MethodView):
    @jwt_required()
    @blp.response(200, OrganizacaoAdminSchema)
    def post(self, organizacao_id):
        """Regenera o código de convite (RN003)."""
        return OrganizacaoService.regenerar_codigo(usuario_atual(), organizacao_id)


@blp.route("/organizacoes/<int:organizacao_id>/usuarios")
class OrganizacaoUsuarios(MethodView):
    @jwt_required()
    @blp.response(200, UsuarioSchema(many=True))
    def get(self, organizacao_id):
        return OrganizacaoService.listar_usuarios(usuario_atual(), organizacao_id)


@blp.route("/organizacoes/<int:organizacao_id>/usuarios/<int:usuario_id>")
class OrganizacaoUsuario(MethodView):
    @jwt_required()
    @blp.response(200, UsuarioSchema)
    def put(self, organizacao_id, usuario_id):
        """Superadmin vincula um usuário à organização (RN006)."""
        return OrganizacaoService.vincular_usuario(usuario_atual(), organizacao_id, usuario_id)

    @jwt_required()
    @blp.response(204)
    def delete(self, organizacao_id, usuario_id):
        """Superadmin remove um usuário da organização (RN005, RN009)."""
        OrganizacaoService.remover_usuario(usuario_atual(), organizacao_id, usuario_id)


@blp.route("/usuarios/<int:usuario_id>")
class UsuarioDetalhe(MethodView):
    @jwt_required()
    @blp.arguments(UsuarioAtualizarSchema)
    @blp.response(200, UsuarioSchema)
    def patch(self, dados, usuario_id):
        """Superadmin ativa/desativa e edita usuários das suas organizações."""
        return OrganizacaoService.atualizar_usuario(usuario_atual(), usuario_id, dados)
