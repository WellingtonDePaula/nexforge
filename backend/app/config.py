import os
from datetime import timedelta

from dotenv import load_dotenv
from sqlalchemy.pool import NullPool

load_dotenv()


def _url(nome, padrao=None):
    url = os.environ.get(nome, padrao)
    if url and url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql+psycopg://", 1)
    elif url and url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg://", 1)
    return url


def _bool(nome, padrao):
    return os.environ.get(nome, padrao).lower() in ("1", "true", "sim", "yes")


def _opcoes_engine():
    opcoes = {"pool_pre_ping": True}
    if _bool("DB_NULLPOOL", "false"):
        # Serverless: o pooler do provedor gerencia as conexões.
        opcoes["poolclass"] = NullPool
    return opcoes


class Config:
    SQLALCHEMY_DATABASE_URI = _url("DATABASE_URL", "sqlite:///nexforge.db")
    HISTORICO_DATABASE_URL = _url("HISTORICO_DATABASE_URL")
    SQLALCHEMY_ENGINE_OPTIONS = _opcoes_engine()

    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "dev-troque-em-producao-chave-com-32-bytes-ou-mais")
    JWT_TOKEN_LOCATION = ["cookies"]
    JWT_COOKIE_SECURE = _bool("JWT_COOKIE_SECURE", "false")
    JWT_COOKIE_SAMESITE = "Lax"
    JWT_COOKIE_CSRF_PROTECT = _bool("JWT_COOKIE_CSRF_PROTECT", "true")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=15)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=7)

    API_TITLE = "nexforge API"
    API_VERSION = "v1"
    OPENAPI_VERSION = "3.0.3"
    OPENAPI_URL_PREFIX = "/api"
    OPENAPI_JSON_PATH = "openapi.json"
    OPENAPI_SWAGGER_UI_PATH = "/docs"
    OPENAPI_SWAGGER_UI_URL = "https://cdn.jsdelivr.net/npm/swagger-ui-dist/"
    PROPAGATE_EXCEPTIONS = True


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite://"
    SQLALCHEMY_ENGINE_OPTIONS = {}
    HISTORICO_DATABASE_URL = None
    JWT_COOKIE_CSRF_PROTECT = False
    JWT_COOKIE_SECURE = False
