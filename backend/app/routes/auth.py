from flask import jsonify
from flask.views import MethodView
from flask_jwt_extended import (
    create_access_token, get_jwt_identity, jwt_required, set_access_cookies, set_refresh_cookies,
    unset_jwt_cookies,
)
from flask_smorest import Blueprint

from ..erros import ErroNegocio
from ..extensions import db
from ..models import Usuario
from ..schemas.auth import CadastroSchema, LoginSchema
from ..schemas.comum import UsuarioSchema
from ..services.auth_service import AuthService
from ..services.permissoes import usuario_atual

blp = Blueprint("auth", __name__, url_prefix="/api/auth", description="Cadastro, login e sessão (JWT em cookies httpOnly)")


@blp.route("/cadastro")
class Cadastro(MethodView):
    @blp.arguments(CadastroSchema)
    @blp.response(201, UsuarioSchema)
    def post(self, dados):
        return AuthService.cadastrar(**dados)


@blp.route("/login")
class Login(MethodView):
    @blp.arguments(LoginSchema)
    @blp.response(200, UsuarioSchema)
    def post(self, dados):
        usuario = AuthService.autenticar(dados["email"], dados["senha"])
        acesso, renovacao = AuthService.gerar_tokens(usuario)
        resposta = jsonify(UsuarioSchema().dump(usuario))
        set_access_cookies(resposta, acesso)
        set_refresh_cookies(resposta, renovacao)
        return resposta


@blp.route("/refresh")
class Refresh(MethodView):
    @jwt_required(refresh=True)
    @blp.response(200)
    def post(self):
        usuario = db.session.get(Usuario, int(get_jwt_identity()))
        if usuario is None or not usuario.ativo:
            raise ErroNegocio("Usuário inválido ou inativo.", 401)
        resposta = jsonify({"message": "Token renovado."})
        set_access_cookies(resposta, create_access_token(identity=str(usuario.id)))
        return resposta


@blp.route("/logout")
class Logout(MethodView):
    @blp.response(200)
    def post(self):
        resposta = jsonify({"message": "Sessão encerrada."})
        unset_jwt_cookies(resposta)
        return resposta


@blp.route("/eu")
class Eu(MethodView):
    @jwt_required()
    @blp.response(200, UsuarioSchema)
    def get(self):
        return usuario_atual()
