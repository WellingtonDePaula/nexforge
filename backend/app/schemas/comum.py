from marshmallow import Schema, fields, validate

COR = validate.Regexp(r"^#[0-9A-Fa-f]{6}$", error="Use uma cor hexadecimal no formato #RRGGBB.")


class OrganizacaoSchema(Schema):
    id = fields.Int()
    nome = fields.Str()


class OrganizacaoAdminSchema(OrganizacaoSchema):
    codigo_convite = fields.Str()
    criado_em = fields.DateTime()


class UsuarioResumoSchema(Schema):
    id = fields.Int()
    nome = fields.Str()


class UsuarioSchema(Schema):
    """RN010: o hash da senha nunca é exposto."""

    id = fields.Int()
    nome = fields.Str()
    email = fields.Str()
    criado_em = fields.DateTime()
    observacao = fields.Str(allow_none=True)
    superadmin = fields.Bool()
    ativo = fields.Bool()
    organizacoes = fields.Nested(OrganizacaoSchema, many=True)
