from sqlalchemy import event

from ..constants import TIPOS_ANEXO, sql_in
from ..extensions import db
from ..utils import agora


class Comentario(db.Model):
    __tablename__ = "comentario"
    __table_args__ = (db.CheckConstraint("texto <> ''", name="ck_comentario_texto"),)  # RN043

    id = db.Column(db.Integer, primary_key=True)
    tarefa_id = db.Column(db.Integer, db.ForeignKey("tarefa.id"), nullable=False)
    autor_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    texto = db.Column(db.Text, nullable=False)
    criado_em = db.Column(db.DateTime, nullable=False, default=agora)
    editado = db.Column(db.Boolean, nullable=False, default=False)

    tarefa = db.relationship("Tarefa", back_populates="comentarios")
    autor = db.relationship("Usuario")


class Anexo(db.Model):
    __tablename__ = "anexo"
    __table_args__ = (db.CheckConstraint(f"tipo IN ({sql_in(TIPOS_ANEXO)})", name="ck_anexo_tipo"),)

    id = db.Column(db.Integer, primary_key=True)
    tarefa_id = db.Column(db.Integer, db.ForeignKey("tarefa.id"), nullable=False)
    autor_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    tipo = db.Column(db.String(30), nullable=False)
    referencia = db.Column(db.String(500), nullable=False)  # RN045: só URL/caminho, nunca binário
    descricao = db.Column(db.String(300))
    criado_em = db.Column(db.DateTime, nullable=False, default=agora)

    tarefa = db.relationship("Tarefa", back_populates="anexos")
    autor = db.relationship("Usuario")


class HistoricoTarefa(db.Model):
    __tablename__ = "historico_tarefa"

    id = db.Column(db.Integer, primary_key=True)
    tarefa_id = db.Column(db.Integer, db.ForeignKey("tarefa.id"), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    campo = db.Column(db.String(60), nullable=False)
    valor_anterior = db.Column(db.Text)
    valor_novo = db.Column(db.Text)
    criado_em = db.Column(db.DateTime, nullable=False, default=agora)
    justificativa = db.Column(db.Text)

    tarefa = db.relationship("Tarefa", back_populates="historico")
    usuario = db.relationship("Usuario")


@event.listens_for(HistoricoTarefa, "before_update")
@event.listens_for(HistoricoTarefa, "before_delete")
def _historico_imutavel(*_args):
    """RN047: registros de histórico não podem ser editados nem removidos pelo ORM.
    (O arquivamento anual move os registros com SQL direto, junto com a tarefa.)"""
    raise RuntimeError("Registros de histórico são imutáveis.")
