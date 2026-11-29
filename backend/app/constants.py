PAPEIS = ("observador", "membro", "gerente")
NIVEL_PAPEL = {"observador": 1, "membro": 2, "gerente": 3}
NIVEL_SUPERADMIN = 4

TIPOS_TAREFA = ("funcionalidade", "bug", "asset", "melhoria", "documentacao")
PRIORIDADES = ("baixa", "media", "alta", "critica")
ESTADOS_COLUNA = ("pendente", "em_andamento", "concluida")
STATUS_SPRINT = ("planejada", "ativa", "encerrada")
TIPOS_ANEXO = ("link", "imagem_referencia", "commit", "build", "asset_unity")

COLUNAS_PADRAO = (
    ("Backlog", "pendente"),
    ("A fazer", "pendente"),
    ("Em andamento", "em_andamento"),
    ("Em revisão", "em_andamento"),
    ("Concluída", "concluida"),
)


def sql_in(valores):
    """Monta a lista para CHECK ... IN (...) a partir de uma tupla de constantes."""
    return ", ".join(f"'{v}'" for v in valores)
