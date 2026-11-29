from datetime import datetime, timezone


def agora():
    """Data/hora atual em UTC, sem fuso (padrão das colunas DateTime do projeto)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)
