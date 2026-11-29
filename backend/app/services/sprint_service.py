from ..erros import ErroNegocio, nao_encontrado
from ..extensions import db
from ..models import Sprint
from .historico_service import HistoricoService
from .permissoes import exigir_nivel, exigir_projeto_ativo


def _validar_datas(projeto, inicio, fim, ignorar_id=None):
    if inicio > fim:  # RN027
        raise ErroNegocio("A data de início deve ser menor ou igual à data de fim.", 400)
    for outra in projeto.sprints:  # RN030
        if outra.id != ignorar_id and not (fim < outra.data_inicio or inicio > outra.data_fim):
            raise ErroNegocio(f"O período se sobrepõe ao da sprint '{outra.nome}'.", 409)


class SprintService:
    @staticmethod
    def listar(projeto, usuario):
        exigir_nivel(usuario, projeto, "observador")
        return projeto.sprints

    @staticmethod
    def obter(sprint_id, usuario, minimo="observador"):
        sprint = db.session.get(Sprint, sprint_id)
        if sprint is None:
            raise nao_encontrado("Sprint não encontrada.")
        exigir_nivel(usuario, sprint.projeto, minimo)
        return sprint

    @staticmethod
    def criar(projeto, usuario, dados):
        exigir_nivel(usuario, projeto, "gerente")
        exigir_projeto_ativo(projeto)
        _validar_datas(projeto, dados["data_inicio"], dados["data_fim"])
        sprint = Sprint(
            projeto_id=projeto.id,
            nome=dados["nome"].strip(),
            objetivo=dados.get("objetivo"),
            data_inicio=dados["data_inicio"],
            data_fim=dados["data_fim"],
            status="planejada",
        )
        db.session.add(sprint)
        db.session.commit()
        return sprint

    @staticmethod
    def atualizar(sprint, usuario, dados):
        exigir_nivel(usuario, sprint.projeto, "gerente")
        exigir_projeto_ativo(sprint.projeto)
        if sprint.status == "encerrada":
            raise ErroNegocio("Sprint encerrada não pode ser alterada.", 409)
        inicio = dados.get("data_inicio", sprint.data_inicio)
        fim = dados.get("data_fim", sprint.data_fim)
        _validar_datas(sprint.projeto, inicio, fim, ignorar_id=sprint.id)
        for campo in ("nome", "objetivo", "data_inicio", "data_fim"):
            if campo in dados:
                setattr(sprint, campo, dados[campo])
        db.session.commit()
        return sprint

    @staticmethod
    def ativar(sprint, usuario):
        exigir_nivel(usuario, sprint.projeto, "gerente")
        exigir_projeto_ativo(sprint.projeto)
        if sprint.status != "planejada":
            raise ErroNegocio("Somente sprints planejadas podem ser ativadas.", 409)
        if any(s.status == "ativa" for s in sprint.projeto.sprints):  # RN028
            raise ErroNegocio("O projeto já possui uma sprint ativa.", 409)
        sprint.status = "ativa"
        db.session.commit()
        return sprint

    @staticmethod
    def encerrar(sprint, usuario, destino):
        """RN029: tarefas não concluídas vão para a próxima sprint ou voltam ao backlog."""
        exigir_nivel(usuario, sprint.projeto, "gerente")
        exigir_projeto_ativo(sprint.projeto)
        if sprint.status != "ativa":
            raise ErroNegocio("Somente a sprint ativa pode ser encerrada.", 409)
        pendentes = [t for t in sprint.tarefas if not t.arquivada and not t.concluida]

        proxima = None
        if pendentes and destino == "proxima":
            candidatas = [
                s for s in sprint.projeto.sprints if s.status == "planejada" and s.data_inicio > sprint.data_fim
            ]
            if not candidatas:
                raise ErroNegocio("Não há uma próxima sprint planejada para receber as tarefas.", 409)
            proxima = min(candidatas, key=lambda s: s.data_inicio)

        for tarefa in pendentes:
            HistoricoService.registrar(tarefa, usuario, "sprint", sprint.nome, proxima.nome if proxima else None)
            tarefa.sprint = proxima
        sprint.status = "encerrada"
        db.session.commit()
        return sprint
