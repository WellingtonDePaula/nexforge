from marshmallow import Schema, fields, validate

from ..constants import ESTADOS_COLUNA, PAPEIS
from .comum import UsuarioResumoSchema


class ProjetoSchema(Schema):
    id = fields.Int()
    nome = fields.Str()
    descricao = fields.Str(allow_none=True)
    organizacao_id = fields.Int()
    criado_em = fields.DateTime()
    data_inicio = fields.Date(allow_none=True)
    data_termino = fields.Date(allow_none=True)
    arquivado = fields.Bool()


class ProjetoQuerySchema(Schema):
    organizacao_id = fields.Int()
    incluir_arquivados = fields.Bool(load_default=False)


class ProjetoCriarSchema(Schema):
    nome = fields.Str(required=True, validate=validate.Length(min=1, max=150))
    descricao = fields.Str(allow_none=True)
    organizacao_id = fields.Int(required=True)
    data_inicio = fields.Date(allow_none=True)
    data_termino = fields.Date(allow_none=True)


class ProjetoAtualizarSchema(Schema):
    nome = fields.Str(validate=validate.Length(min=1, max=150))
    descricao = fields.Str(allow_none=True)
    data_inicio = fields.Date(allow_none=True)
    data_termino = fields.Date(allow_none=True)


class MembroSchema(Schema):
    id = fields.Int()
    projeto_id = fields.Int()
    papel = fields.Str()
    data_entrada = fields.DateTime()
    usuario = fields.Nested(UsuarioResumoSchema)


class MembroCriarSchema(Schema):
    usuario_id = fields.Int(required=True)
    papel = fields.Str(required=True, validate=validate.OneOf(PAPEIS))


class MembroAtualizarSchema(Schema):
    papel = fields.Str(required=True, validate=validate.OneOf(PAPEIS))


class ColunaSchema(Schema):
    id = fields.Int()
    projeto_id = fields.Int()
    nome = fields.Str()
    posicao = fields.Int()
    tipo_estado = fields.Str()
    limite_wip = fields.Int(allow_none=True)


class ColunaCriarSchema(Schema):
    nome = fields.Str(required=True, validate=validate.Length(min=1, max=80))
    posicao = fields.Int(validate=validate.Range(min=1))
    tipo_estado = fields.Str(validate=validate.OneOf(ESTADOS_COLUNA))
    limite_wip = fields.Int(allow_none=True, validate=validate.Range(min=1))


class ColunaAtualizarSchema(ColunaCriarSchema):
    nome = fields.Str(validate=validate.Length(min=1, max=80))


class SprintSchema(Schema):
    id = fields.Int()
    projeto_id = fields.Int()
    nome = fields.Str()
    objetivo = fields.Str(allow_none=True)
    data_inicio = fields.Date()
    data_fim = fields.Date()
    status = fields.Str()
    total_tarefas = fields.Int()
    tarefas_concluidas = fields.Int()


class SprintCriarSchema(Schema):
    nome = fields.Str(required=True, validate=validate.Length(min=1, max=150))
    objetivo = fields.Str(allow_none=True, validate=validate.Length(max=300))
    data_inicio = fields.Date(required=True)
    data_fim = fields.Date(required=True)


class SprintAtualizarSchema(Schema):
    nome = fields.Str(validate=validate.Length(min=1, max=150))
    objetivo = fields.Str(allow_none=True, validate=validate.Length(max=300))
    data_inicio = fields.Date()
    data_fim = fields.Date()


class SprintEncerrarSchema(Schema):
    destino = fields.Str(load_default="backlog", validate=validate.OneOf(("proxima", "backlog")))


class AreaSchema(Schema):
    id = fields.Int()
    nome = fields.Str()
    cor = fields.Str()
    ativa = fields.Bool()
    organizacao_id = fields.Int()


class EtiquetaSchema(Schema):
    id = fields.Int()
    nome = fields.Str()
    cor = fields.Str()
    organizacao_id = fields.Int()
