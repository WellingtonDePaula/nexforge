from http import HTTPStatus

from flask import Flask, jsonify
from sqlalchemy.exc import IntegrityError

from .config import Config
from .erros import ErroNegocio
from .extensions import api, db, jwt, migrate


def create_app(config_object=None):
    app = Flask(__name__)
    app.config.from_object(config_object or Config)
    app.url_map.strict_slashes = False

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    api.init_app(app)

    from . import models  # noqa: F401  (registra os models para as migrations)

    _registrar_erros(app)
    from .routes import registrar_blueprints

    registrar_blueprints(api)
    api.spec.components.security_scheme(
        "cookieAuth", {"type": "apiKey", "in": "cookie", "name": "access_token_cookie"}
    )

    from .commands import registrar_comandos

    registrar_comandos(app)
    return app


def _resposta(status, mensagem):
    return jsonify(code=status, status=HTTPStatus(status).phrase, message=mensagem), status


def _registrar_erros(app):
    @app.errorhandler(ErroNegocio)
    def _erro_negocio(erro):
        db.session.rollback()
        return _resposta(erro.status, erro.mensagem)

    @app.errorhandler(IntegrityError)
    def _integridade(_erro):
        db.session.rollback()
        return _resposta(409, "A operação viola uma restrição de integridade dos dados.")

    @jwt.unauthorized_loader
    def _sem_token(_motivo):
        return _resposta(401, "Autenticação necessária.")

    @jwt.invalid_token_loader
    def _token_invalido(_motivo):
        return _resposta(401, "Token inválido.")

    @jwt.expired_token_loader
    def _token_expirado(_cabecalho, _dados):
        return _resposta(401, "Token expirado.")
