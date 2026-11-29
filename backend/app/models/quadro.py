from ..constants import ESTADOS_COLUNA, STATUS_SPRINT, sql_in
from ..extensions import db


class Coluna(db.Model):
    __tablename__ = "coluna"
    __table_args__ = (
        db.UniqueConstraint("projeto_id", "nome", name="uq_coluna_projeto_nome"),  # RN023
        db.UniqueConstraint("projeto_id", "posicao", name="uq_coluna_projeto_posicao"),  # RN023
        db.CheckConstraint(f"tipo_estado IN ({sql_in(ESTADOS_COLUNA)})", name="ck_coluna_tipo_estado"),
        db.CheckConstraint("limite_wip IS NULL OR limite_wip >= 1", name="ck_coluna_wip"),
    )

    id = db.Column(db.Integer, primary_key=True)
    projeto_id = db.Column(db.Integer, db.ForeignKey("projeto.id"), nullable=False)
    nome = db.Column(db.String(80), nullable=False)
    posicao = db.Column(db.Integer, nullable=False)
    tipo_estado = db.Column(db.String(20), nullable=False, default="pendente")
    limite_wip = db.Column(db.Integer)

    projeto = db.relationship("Projeto", back_populates="colunas")
    tarefas = db.relationship("Tarefa", back_populates="coluna")


class Sprint(db.Model):
    __tablename__ = "sprint"
    __table_args__ = (
        db.CheckConstraint("data_inicio <= data_fim", name="ck_sprint_datas"),  # RN027
        db.CheckConstraint(f"status IN ({sql_in(STATUS_SPRINT)})", name="ck_sprint_status"),
    )

    id = db.Column(db.Integer, primary_key=True)
    projeto_id = db.Column(db.Integer, db.ForeignKey("projeto.id"), nullable=False)
    nome = db.Column(db.String(150), nullable=False)
    objetivo = db.Column(db.String(300))
    data_inicio = db.Column(db.Date, nullable=False)
    data_fim = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="planejada")

    projeto = db.relationship("Projeto", back_populates="sprints")
    tarefas = db.relationship("Tarefa", back_populates="sprint")

    @property
    def total_tarefas(self):
        return sum(1 for t in self.tarefas if not t.arquivada)

    @property
    def tarefas_concluidas(self):
        return sum(1 for t in self.tarefas if not t.arquivada and t.concluida)
