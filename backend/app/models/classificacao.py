from ..extensions import db


class Area(db.Model):
    __tablename__ = "area"
    __table_args__ = (db.UniqueConstraint("organizacao_id", "nome", name="uq_area_organizacao_nome"),)  # RN019

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(80), nullable=False)
    cor = db.Column(db.String(7), nullable=False, default="#888888")
    ativa = db.Column(db.Boolean, nullable=False, default=True)  # RN020: desativar em vez de excluir
    organizacao_id = db.Column(db.Integer, db.ForeignKey("organizacao.id"), nullable=False)

    organizacao = db.relationship("Organizacao", back_populates="areas")
    tarefas = db.relationship("Tarefa", back_populates="area")


class Etiqueta(db.Model):
    __tablename__ = "etiqueta"
    __table_args__ = (db.UniqueConstraint("organizacao_id", "nome", name="uq_etiqueta_organizacao_nome"),)  # RN021

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(80), nullable=False)
    cor = db.Column(db.String(7), nullable=False, default="#888888")
    organizacao_id = db.Column(db.Integer, db.ForeignKey("organizacao.id"), nullable=False)

    organizacao = db.relationship("Organizacao", back_populates="etiquetas")
    tarefas = db.relationship("Tarefa", secondary="tarefa_etiqueta", back_populates="etiquetas")
