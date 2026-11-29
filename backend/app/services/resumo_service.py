from datetime import date

from ..models import Tarefa
from .permissoes import exigir_nivel


class ResumoService:
    @staticmethod
    def projeto(projeto, usuario):
        """Painel de resumo: tarefas por área, por responsável e atrasadas."""
        exigir_nivel(usuario, projeto, "observador")
        tarefas = Tarefa.query.filter_by(projeto_id=projeto.id, arquivada=False).all()
        hoje = date.today()

        por_area, por_responsavel, por_coluna = {}, {}, {}

        def somar(mapa, chave, nome, tarefa):
            item = mapa.setdefault(chave, {"id": chave, "nome": nome, "total": 0, "concluidas": 0})
            item["total"] += 1
            item["concluidas"] += 1 if tarefa.concluida else 0

        for t in tarefas:
            somar(por_area, t.area_id, t.area.nome, t)
            somar(por_coluna, t.coluna_id, t.coluna.nome, t)
            if not t.responsaveis:
                somar(por_responsavel, 0, "Sem responsável", t)
            for u in t.responsaveis:
                somar(por_responsavel, u.id, u.nome, t)

        atrasadas = [t for t in tarefas if t.data_limite and t.data_limite < hoje and not t.concluida]
        return {
            "total": len(tarefas),
            "concluidas": sum(1 for t in tarefas if t.concluida),
            "por_area": list(por_area.values()),
            "por_responsavel": list(por_responsavel.values()),
            "por_coluna": list(por_coluna.values()),
            "atrasadas": [
                {"id": t.id, "titulo": t.titulo, "data_limite": t.data_limite.isoformat(), "prioridade": t.prioridade}
                for t in atrasadas
            ],
        }
