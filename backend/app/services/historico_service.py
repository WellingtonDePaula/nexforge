from datetime import date, datetime

from ..extensions import db
from ..models import HistoricoTarefa


def _texto(valor):
    if valor is None:
        return None
    if isinstance(valor, (date, datetime)):
        return valor.isoformat()
    return str(valor)


class HistoricoService:
    @staticmethod
    def registrar(tarefa, usuario, campo, anterior, novo, justificativa=None):
        """RN047/RN048: só adiciona à sessão; quem chama faz o commit junto com a alteração da tarefa."""
        db.session.add(
            HistoricoTarefa(
                tarefa=tarefa,
                usuario_id=usuario.id,
                campo=campo,
                valor_anterior=_texto(anterior),
                valor_novo=_texto(novo),
                justificativa=justificativa,
            )
        )
