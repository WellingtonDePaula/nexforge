from ..extensions import db
from ..utils import agora

usuario_organizacao = db.Table(
    "usuario_organizacao",
    db.Column("usuario_id", db.Integer, db.ForeignKey("usuario.id"), primary_key=True),
    db.Column("organizacao_id", db.Integer, db.ForeignKey("organizacao.id"), primary_key=True),
)


class Organizacao(db.Model):
    __tablename__ = "organizacao"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), unique=True, nullable=False)  # RN001
    codigo_convite = db.Column(db.String(32), unique=True, nullable=False)  # RN003
    criado_em = db.Column(db.DateTime, nullable=False, default=agora)

    usuarios = db.relationship("Usuario", secondary=usuario_organizacao, back_populates="organizacoes")
    projetos = db.relationship("Projeto", back_populates="organizacao")
    areas = db.relationship("Area", back_populates="organizacao")
    etiquetas = db.relationship("Etiqueta", back_populates="organizacao")
