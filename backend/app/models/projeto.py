from ..constants import PAPEIS, sql_in
from ..extensions import db
from ..utils import agora


class Projeto(db.Model):
    __tablename__ = "projeto"
    __table_args__ = (
        db.UniqueConstraint("organizacao_id", "nome", name="uq_projeto_organizacao_nome"),  # RN011
        db.CheckConstraint(
            "data_inicio IS NULL OR data_termino IS NULL OR data_termino >= data_inicio",
            name="ck_projeto_datas",  # RN012
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(150), nullable=False)
    descricao = db.Column(db.Text)
    organizacao_id = db.Column(db.Integer, db.ForeignKey("organizacao.id"), nullable=False)  # RN002
    criado_em = db.Column(db.DateTime, nullable=False, default=agora)
    data_inicio = db.Column(db.Date)
    data_termino = db.Column(db.Date)
    arquivado = db.Column(db.Boolean, nullable=False, default=False)

    organizacao = db.relationship("Organizacao", back_populates="projetos")
    membros = db.relationship("MembroProjeto", back_populates="projeto", cascade="all, delete-orphan")
    colunas = db.relationship("Coluna", back_populates="projeto", order_by="Coluna.posicao")
    sprints = db.relationship("Sprint", back_populates="projeto", order_by="Sprint.data_inicio")
    tarefas = db.relationship("Tarefa", back_populates="projeto")


class MembroProjeto(db.Model):
    __tablename__ = "membro_projeto"
    __table_args__ = (
        db.UniqueConstraint("usuario_id", "projeto_id", name="uq_membro_usuario_projeto"),  # RN017
        db.CheckConstraint(f"papel IN ({sql_in(PAPEIS)})", name="ck_membro_papel"),
    )

    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    projeto_id = db.Column(db.Integer, db.ForeignKey("projeto.id"), nullable=False)
    papel = db.Column(db.String(20), nullable=False)
    data_entrada = db.Column(db.DateTime, nullable=False, default=agora)

    usuario = db.relationship("Usuario", back_populates="participacoes")
    projeto = db.relationship("Projeto", back_populates="membros")
