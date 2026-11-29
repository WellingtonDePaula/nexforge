from ..extensions import db
from ..utils import agora
from .organizacao import usuario_organizacao


class Usuario(db.Model):
    __tablename__ = "usuario"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)  # RN004
    senha_hash = db.Column(db.String(255), nullable=False)  # RN010: nunca sai pela API
    criado_em = db.Column(db.DateTime, nullable=False, default=agora)
    observacao = db.Column(db.Text)
    superadmin = db.Column(db.Boolean, nullable=False, default=False)
    ativo = db.Column(db.Boolean, nullable=False, default=True)

    organizacoes = db.relationship("Organizacao", secondary=usuario_organizacao, back_populates="usuarios")
    participacoes = db.relationship("MembroProjeto", back_populates="usuario")
    tarefas_responsavel = db.relationship(
        "Tarefa", secondary="tarefa_responsavel", back_populates="responsaveis"
    )
