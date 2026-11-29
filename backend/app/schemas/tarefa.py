from marshmallow import Schema, fields, validate

from ..constants import PRIORIDADES, TIPOS_ANEXO, TIPOS_TAREFA
from .comum import COR, UsuarioResumoSchema
from .projeto import EtiquetaSchema


class TarefaSchema(Schema):
    id = fields.Int()
    projeto_id = fields.Int()
    titulo = fields.Str()
    descricao = fields.Str(allow_none=True)
    tipo = fields.Str()
    prioridade = fields.Str()
    coluna_id = fields.Int()
    area_id = fields.Int()
    sprint_id = fields.Int(allow_none=True)
    criador_id = fields.Int()
    estimativa_horas = fields.Float(allow_none=True)
    data_criacao = fields.DateTime()
    data_limite = fields.Date(allow_none=True)
    data_conclusao = fields.DateTime(allow_none=True)
    referencia_unity = fields.Str(allow_none=True)
    arquivada = fields.Bool()
    tarefa_pai_id = fields.Int(allow_none=True)
    concluida = fields.Bool()
    responsaveis = fields.Nested(UsuarioResumoSchema, many=True)
    etiquetas = fields.Nested(EtiquetaSchema, many=True)
    bloqueadoras_ids = fields.List(fields.Int())


class TarefaCriarSchema(Schema):
    titulo = fields.Str(required=True, validate=validate.Length(min=1, max=200))
    descricao = fields.Str(allow_none=True)
    tipo = fields.Str(validate=validate.OneOf(TIPOS_TAREFA))
    prioridade = fields.Str(validate=validate.OneOf(PRIORIDADES))
    coluna_id = fields.Int(allow_none=True)
    area_id = fields.Int(required=True)
    sprint_id = fields.Int(allow_none=True)
    estimativa_horas = fields.Float(allow_none=True, validate=validate.Range(min=0))
    data_limite = fields.Date(allow_none=True)
    referencia_unity = fields.Str(allow_none=True, validate=validate.Length(max=300))
    tarefa_pai_id = fields.Int(allow_none=True)
    responsaveis_ids = fields.List(fields.Int(), load_default=list)
    etiquetas_ids = fields.List(fields.Int(), load_default=list)


class TarefaAtualizarSchema(Schema):
    """Atualização parcial. A coluna muda apenas por /mover (regras e histórico)."""

    titulo = fields.Str(validate=validate.Length(min=1, max=200))
    descricao = fields.Str(allow_none=True)
    tipo = fields.Str(validate=validate.OneOf(TIPOS_TAREFA))
    prioridade = fields.Str(validate=validate.OneOf(PRIORIDADES))
    area_id = fields.Int()
    sprint_id = fields.Int(allow_none=True)
    estimativa_horas = fields.Float(allow_none=True, validate=validate.Range(min=0))
    data_limite = fields.Date(allow_none=True)
    referencia_unity = fields.Str(allow_none=True, validate=validate.Length(max=300))
    tarefa_pai_id = fields.Int(allow_none=True)
    responsaveis_ids = fields.List(fields.Int())
    etiquetas_ids = fields.List(fields.Int())


class TarefaFiltroSchema(Schema):
    responsavel_id = fields.Int()
    area_id = fields.Int()
    etiqueta_id = fields.Int()
    sprint_id = fields.Int()
    sem_sprint = fields.Bool()
    prioridade = fields.Str(validate=validate.OneOf(PRIORIDADES))
    tipo = fields.Str(validate=validate.OneOf(TIPOS_TAREFA))
    coluna_id = fields.Int()
    busca = fields.Str()
    atrasadas = fields.Bool()
    arquivada = fields.Bool(load_default=False)


class MoverSchema(Schema):
    coluna_id = fields.Int(required=True)
    justificativa = fields.Str(allow_none=True)


class DependenciaCriarSchema(Schema):
    bloqueadora_id = fields.Int(required=True)


class ComentarioSchema(Schema):
    id = fields.Int()
    tarefa_id = fields.Int()
    texto = fields.Str()
    criado_em = fields.DateTime()
    editado = fields.Bool()
    autor = fields.Nested(UsuarioResumoSchema)


class ComentarioCriarSchema(Schema):
    texto = fields.Str(required=True, validate=validate.Length(min=1, max=5000))


class AnexoSchema(Schema):
    id = fields.Int()
    tarefa_id = fields.Int()
    tipo = fields.Str()
    referencia = fields.Str()
    descricao = fields.Str(allow_none=True)
    criado_em = fields.DateTime()
    autor = fields.Nested(UsuarioResumoSchema)


class AnexoCriarSchema(Schema):
    tipo = fields.Str(required=True, validate=validate.OneOf(TIPOS_ANEXO))
    referencia = fields.Str(required=True, validate=validate.Length(min=1, max=500))
    descricao = fields.Str(allow_none=True, validate=validate.Length(max=300))


class HistoricoSchema(Schema):
    id = fields.Int()
    tarefa_id = fields.Int()
    campo = fields.Str()
    valor_anterior = fields.Str(allow_none=True)
    valor_novo = fields.Str(allow_none=True)
    criado_em = fields.DateTime()
    justificativa = fields.Str(allow_none=True)
    usuario = fields.Nested(UsuarioResumoSchema)


class QuadroColunaSchema(Schema):
    id = fields.Int()
    projeto_id = fields.Int()
    nome = fields.Str()
    posicao = fields.Int()
    tipo_estado = fields.Str()
    limite_wip = fields.Int(allow_none=True)
    tarefas = fields.Nested(TarefaSchema, many=True)


class ResumoSchema(Schema):
    total = fields.Int()
    concluidas = fields.Int()
    por_area = fields.List(fields.Dict())
    por_responsavel = fields.List(fields.Dict())
    por_coluna = fields.List(fields.Dict())
    atrasadas = fields.List(fields.Dict())


class AreaCriarSchema(Schema):
    organizacao_id = fields.Int(required=True)
    nome = fields.Str(required=True, validate=validate.Length(min=1, max=80))
    cor = fields.Str(validate=COR)


class AreaAtualizarSchema(Schema):
    nome = fields.Str(validate=validate.Length(min=1, max=80))
    cor = fields.Str(validate=COR)
    ativa = fields.Bool()


class EtiquetaCriarSchema(Schema):
    organizacao_id = fields.Int(required=True)
    nome = fields.Str(required=True, validate=validate.Length(min=1, max=80))
    cor = fields.Str(validate=COR)


class EtiquetaAtualizarSchema(Schema):
    nome = fields.Str(validate=validate.Length(min=1, max=80))
    cor = fields.Str(validate=COR)


class ArquivarAnoSchema(Schema):
    ano = fields.Int(required=True, validate=validate.Range(min=2000, max=2100))
    organizacao_id = fields.Int()


class ExportarQuerySchema(Schema):
    ano = fields.Int(required=True, validate=validate.Range(min=2000, max=2100))
    formato = fields.Str(load_default="json", validate=validate.OneOf(("json", "csv")))
    organizacao_id = fields.Int()
