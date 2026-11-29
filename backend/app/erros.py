class ErroNegocio(Exception):
    """Violação de regra de negócio ou de permissão, com o código HTTP adequado."""

    def __init__(self, mensagem, status=409):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.status = status


def nao_encontrado(mensagem="Recurso não encontrado."):
    return ErroNegocio(mensagem, 404)
