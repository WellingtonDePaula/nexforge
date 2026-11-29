from flask_jwt_extended import create_access_token, create_refresh_token
from werkzeug.security import check_password_hash, generate_password_hash

from ..erros import ErroNegocio
from ..extensions import db
from ..models import Organizacao, Usuario


class AuthService:
    @staticmethod
    def cadastrar(nome, email, senha, codigo_convite):
        """RN006: o cadastro exige o código de convite de uma organização."""
        organizacao = Organizacao.query.filter_by(codigo_convite=codigo_convite.strip()).first()
        if organizacao is None:
            raise ErroNegocio("Código de convite inválido.", 400)
        email = email.strip().lower()
        if Usuario.query.filter_by(email=email).first():  # RN004
            raise ErroNegocio("Este email já está cadastrado.", 409)
        usuario = Usuario(nome=nome.strip(), email=email, senha_hash=generate_password_hash(senha))
        usuario.organizacoes.append(organizacao)
        db.session.add(usuario)
        db.session.commit()
        return usuario

    @staticmethod
    def autenticar(email, senha):
        usuario = Usuario.query.filter_by(email=email.strip().lower()).first()
        # Mesma mensagem para qualquer falha (não revela se o email existe). RN007: inativo não loga.
        if usuario is None or not usuario.ativo or not check_password_hash(usuario.senha_hash, senha):
            raise ErroNegocio("Email ou senha inválidos.", 401)
        return usuario

    @staticmethod
    def gerar_tokens(usuario):
        return create_access_token(identity=str(usuario.id)), create_refresh_token(identity=str(usuario.id))

    @staticmethod
    def criar_superadmin(nome, email, senha, organizacao):
        usuario = Usuario(
            nome=nome, email=email.strip().lower(), senha_hash=generate_password_hash(senha), superadmin=True
        )
        usuario.organizacoes.append(organizacao)
        db.session.add(usuario)
        db.session.commit()
        return usuario
