from marshmallow import Schema, fields, validate


class CadastroSchema(Schema):
    nome = fields.Str(required=True, validate=validate.Length(min=2, max=120))
    email = fields.Email(required=True)
    senha = fields.Str(required=True, validate=validate.Length(min=8, max=128))
    codigo_convite = fields.Str(required=True, validate=validate.Length(min=1, max=32))


class LoginSchema(Schema):
    email = fields.Str(required=True)
    senha = fields.Str(required=True)


class OrganizacaoCriarSchema(Schema):
    nome = fields.Str(required=True, validate=validate.Length(min=2, max=120))


class UsuarioAtualizarSchema(Schema):
    nome = fields.Str(validate=validate.Length(min=2, max=120))
    observacao = fields.Str(allow_none=True)
    ativo = fields.Bool()


class OrganizacaoQuerySchema(Schema):
    organizacao_id = fields.Int(required=True)
