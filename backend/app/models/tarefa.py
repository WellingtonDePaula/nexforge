from ..constants import PRIORIDADES, TIPOS_TAREFA, sql_in
from ..extensions import db
from ..utils import agora

tarefa_responsavel = db.Table(
    "tarefa_responsavel",
    db.Column("tarefa_id", db.Integer, db.ForeignKey("tarefa.id"), primary_key=True),
    db.Column("usuario_id", db.Integer, db.ForeignKey("usuario.id"), primary_key=True),
)

tarefa_etiqueta = db.Table(
    "tarefa_etiqueta",
    db.Column("tarefa_id", db.Integer, db.ForeignKey("tarefa.id"), primary_key=True),
    db.Column("etiqueta_id", db.Integer, db.ForeignKey("etiqueta.id"), primary_key=True),
)


class Tarefa(db.Model):
    __tablename__ = "tarefa"
    __table_args__ = (
        db.CheckConstraint("titulo <> ''", name="ck_tarefa_titulo"),  # RN031
        db.CheckConstraint(f"tipo IN ({sql_in(TIPOS_TAREFA)})", name="ck_tarefa_tipo"),
        db.CheckConstraint(f"prioridade IN ({sql_in(PRIORIDADES)})", name="ck_tarefa_prioridade"),
    )

    id = db.Column(db.Integer, primary_key=True)
    projeto_id = db.Column(db.Integer, db.ForeignKey("projeto.id"), nullable=False)
    titulo = db.Column(db.String(200), nullable=False)
    descricao = db.Column(db.Text)
    tipo = db.Column(db.String(20), nullable=False, default="funcionalidade")
    prioridade = db.Column(db.String(20), nullable=False, default="media")
    coluna_id = db.Column(db.Integer, db.ForeignKey("coluna.id"), nullable=False)
    area_id = db.Column(db.Integer, db.ForeignKey("area.id"), nullable=False)
    sprint_id = db.Column(db.Integer, db.ForeignKey("sprint.id"))
    criador_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    estimativa_horas = db.Column(db.Float)
    data_criacao = db.Column(db.DateTime, nullable=False, default=agora)
    data_limite = db.Column(db.Date)
    data_conclusao = db.Column(db.DateTime)  # RN035
    referencia_unity = db.Column(db.String(300))
    arquivada = db.Column(db.Boolean, nullable=False, default=False)  # RN039
    tarefa_pai_id = db.Column(db.Integer, db.ForeignKey("tarefa.id"))

    projeto = db.relationship("Projeto", back_populates="tarefas")
    coluna = db.relationship("Coluna", back_populates="tarefas")
    area = db.relationship("Area", back_populates="tarefas")
    sprint = db.relationship("Sprint", back_populates="tarefas")
    criador = db.relationship("Usuario", foreign_keys=[criador_id])
    tarefa_pai = db.relationship("Tarefa", remote_side=[id], back_populates="subtarefas")
    subtarefas = db.relationship("Tarefa", back_populates="tarefa_pai")
    responsaveis = db.relationship("Usuario", secondary=tarefa_responsavel, back_populates="tarefas_responsavel")
    etiquetas = db.relationship("Etiqueta", secondary=tarefa_etiqueta, back_populates="tarefas")
    dependencias = db.relationship(
        "DependenciaTarefa",
        foreign_keys="DependenciaTarefa.tarefa_id",
        back_populates="tarefa",
        cascade="all, delete-orphan",
    )
    comentarios = db.relationship("Comentario", back_populates="tarefa", order_by="Comentario.criado_em")
    anexos = db.relationship("Anexo", back_populates="tarefa", order_by="Anexo.criado_em")
    historico = db.relationship("HistoricoTarefa", back_populates="tarefa", order_by="HistoricoTarefa.id")

    @property
    def concluida(self):
        return self.coluna.tipo_estado == "concluida"

    @property
    def bloqueadoras_ids(self):
        return [d.bloqueadora_id for d in self.dependencias]


class DependenciaTarefa(db.Model):
    __tablename__ = "dependencia_tarefa"
    __table_args__ = (
        db.CheckConstraint("tarefa_id <> bloqueadora_id", name="ck_dependencia_propria"),  # RN041
    )

    # A chave primária composta garante o UNIQUE do par (dependente, bloqueadora) - RN041
    tarefa_id = db.Column(db.Integer, db.ForeignKey("tarefa.id"), primary_key=True)
    bloqueadora_id = db.Column(db.Integer, db.ForeignKey("tarefa.id"), primary_key=True)
    criado_em = db.Column(db.DateTime, nullable=False, default=agora)

    tarefa = db.relationship("Tarefa", foreign_keys=[tarefa_id], back_populates="dependencias")
    bloqueadora = db.relationship("Tarefa", foreign_keys=[bloqueadora_id])
