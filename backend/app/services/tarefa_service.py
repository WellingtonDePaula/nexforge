from datetime import date

from ..constants import NIVEL_PAPEL
from ..erros import ErroNegocio, nao_encontrado
from ..extensions import db
from ..models import Area, Coluna, DependenciaTarefa, Etiqueta, MembroProjeto, Sprint, Tarefa, Usuario
from ..utils import agora
from .historico_service import HistoricoService
from .permissoes import exigir_nivel, exigir_projeto_ativo

CAMPOS_SIMPLES = (
    "titulo", "descricao", "tipo", "prioridade", "estimativa_horas", "data_limite", "referencia_unity",
)


# --- validações de vínculos (RN022, RN032, RN033, RN037) ---------------------------------------
def _titulo(valor):
    valor = (valor or "").strip()
    if not valor:
        raise ErroNegocio("O título é obrigatório.", 400)  # RN031
    return valor


def _coluna(projeto, coluna_id):
    coluna = db.session.get(Coluna, coluna_id)
    if coluna is None or coluna.projeto_id != projeto.id:
        raise ErroNegocio("A coluna deve pertencer ao projeto da tarefa.", 400)
    return coluna


def _area(projeto, area_id):
    area = db.session.get(Area, area_id)
    if area is None or area.organizacao_id != projeto.organizacao_id:
        raise ErroNegocio("A área deve pertencer à organização do projeto.", 400)
    if not area.ativa:
        raise ErroNegocio("A área está desativada.", 400)
    return area


def _sprint(projeto, sprint_id):
    if sprint_id is None:
        return None
    sprint = db.session.get(Sprint, sprint_id)
    if sprint is None or sprint.projeto_id != projeto.id:
        raise ErroNegocio("A sprint deve pertencer ao projeto da tarefa.", 400)
    if sprint.status == "encerrada":
        raise ErroNegocio("Não é possível associar tarefas a uma sprint encerrada.", 400)
    return sprint


def _etiquetas(projeto, ids):
    ids = set(ids)
    etiquetas = Etiqueta.query.filter(Etiqueta.id.in_(ids)).all() if ids else []
    if len(etiquetas) != len(ids) or any(e.organizacao_id != projeto.organizacao_id for e in etiquetas):
        raise ErroNegocio("As etiquetas devem pertencer à organização do projeto.", 400)  # RN022
    return etiquetas


def _responsaveis(projeto, ids):
    ids = set(ids)
    if not ids:
        return []
    membros = MembroProjeto.query.filter(
        MembroProjeto.projeto_id == projeto.id,
        MembroProjeto.usuario_id.in_(ids),
        MembroProjeto.papel.in_(("gerente", "membro")),  # RN033: observador não pode
    ).all()
    usuarios = [m.usuario for m in membros]
    if len(usuarios) != len(ids):
        raise ErroNegocio("Responsáveis devem ser gerentes ou membros do projeto.", 400)
    if any(not u.ativo for u in usuarios):  # RN007
        raise ErroNegocio("Usuários inativos não podem ser responsáveis.", 400)
    return usuarios


def _pai(projeto, pai_id, tarefa=None):
    if pai_id is None:
        return None
    pai = db.session.get(Tarefa, pai_id)
    if pai is None or pai.projeto_id != projeto.id:
        raise ErroNegocio("A tarefa pai deve pertencer ao mesmo projeto.", 400)  # RN037
    atual = pai
    while atual is not None and tarefa is not None:  # sobe a cadeia procurando a própria tarefa
        if atual.id == tarefa.id:
            raise ErroNegocio("Uma tarefa não pode ser pai de si mesma, direta ou indiretamente.", 400)
        atual = atual.tarefa_pai
    return pai


def _checar_wip(coluna, ignorar_tarefa_id=None):
    """RN024: não pode exceder o limite WIP da coluna (considera tarefas não arquivadas)."""
    if coluna.limite_wip is None:
        return
    q = Tarefa.query.filter_by(coluna_id=coluna.id, arquivada=False)
    if ignorar_tarefa_id is not None:
        q = q.filter(Tarefa.id != ignorar_tarefa_id)
    if q.count() + 1 > coluna.limite_wip:
        raise ErroNegocio(f"A coluna '{coluna.nome}' atingiu o limite WIP de {coluna.limite_wip}.", 409)


def _nomes(objetos):
    return ", ".join(sorted(o.nome for o in objetos))


class TarefaService:
    @staticmethod
    def obter(tarefa_id, usuario, minimo="observador"):
        tarefa = db.session.get(Tarefa, tarefa_id)
        if tarefa is None:
            raise nao_encontrado("Tarefa não encontrada.")
        exigir_nivel(usuario, tarefa.projeto, minimo)
        return tarefa

    # --- consulta --------------------------------------------------------------------------
    @staticmethod
    def listar(projeto, usuario, filtros=None):
        exigir_nivel(usuario, projeto, "observador")
        f = filtros or {}
        q = Tarefa.query.filter(Tarefa.projeto_id == projeto.id)
        q = q.filter(Tarefa.arquivada.is_(f.get("arquivada", False)))
        if f.get("responsavel_id"):
            q = q.filter(Tarefa.responsaveis.any(Usuario.id == f["responsavel_id"]))
        if f.get("etiqueta_id"):
            q = q.filter(Tarefa.etiquetas.any(Etiqueta.id == f["etiqueta_id"]))
        if f.get("area_id"):
            q = q.filter(Tarefa.area_id == f["area_id"])
        if f.get("sprint_id"):
            q = q.filter(Tarefa.sprint_id == f["sprint_id"])
        if f.get("sem_sprint"):
            q = q.filter(Tarefa.sprint_id.is_(None))
        if f.get("prioridade"):
            q = q.filter(Tarefa.prioridade == f["prioridade"])
        if f.get("tipo"):
            q = q.filter(Tarefa.tipo == f["tipo"])
        if f.get("coluna_id"):
            q = q.filter(Tarefa.coluna_id == f["coluna_id"])
        if f.get("busca"):
            q = q.filter(Tarefa.titulo.ilike(f"%{f['busca']}%"))
        tarefas = q.order_by(Tarefa.id).all()
        if f.get("atrasadas"):
            hoje = date.today()
            tarefas = [t for t in tarefas if t.data_limite and t.data_limite < hoje and not t.concluida]
        return tarefas

    @staticmethod
    def quadro(projeto, usuario, filtros=None):
        tarefas = TarefaService.listar(projeto, usuario, filtros)
        por_coluna = {}
        for t in tarefas:
            por_coluna.setdefault(t.coluna_id, []).append(t)
        return [
            {
                "id": c.id, "nome": c.nome, "posicao": c.posicao, "tipo_estado": c.tipo_estado,
                "limite_wip": c.limite_wip, "projeto_id": c.projeto_id,
                "tarefas": por_coluna.get(c.id, []),
            }
            for c in projeto.colunas
        ]

    # --- escrita ---------------------------------------------------------------------------
    @staticmethod
    def criar(projeto, usuario, d):
        exigir_nivel(usuario, projeto, "membro")  # RN040
        exigir_projeto_ativo(projeto)
        titulo = _titulo(d.get("titulo"))
        if d.get("coluna_id"):
            coluna = _coluna(projeto, d["coluna_id"])
        else:  # RN034: primeira coluna do projeto
            coluna = Coluna.query.filter_by(projeto_id=projeto.id).order_by(Coluna.posicao).first()
        _checar_wip(coluna)
        area = _area(projeto, d["area_id"])
        sprint = _sprint(projeto, d.get("sprint_id"))
        pai = _pai(projeto, d.get("tarefa_pai_id"))
        responsaveis = _responsaveis(projeto, d.get("responsaveis_ids", []))
        etiquetas = _etiquetas(projeto, d.get("etiquetas_ids", []))

        # Só instancia depois de todas as consultas (evita autoflush de objeto incompleto).
        tarefa = Tarefa(
            projeto=projeto, titulo=titulo, descricao=d.get("descricao"),
            tipo=d.get("tipo", "funcionalidade"), prioridade=d.get("prioridade", "media"),
            coluna=coluna, area=area, sprint=sprint, criador=usuario, tarefa_pai=pai,
            estimativa_horas=d.get("estimativa_horas"), data_limite=d.get("data_limite"),
            referencia_unity=d.get("referencia_unity"),
            responsaveis=responsaveis, etiquetas=etiquetas,
        )
        if coluna.tipo_estado == "concluida":
            tarefa.data_conclusao = agora()
        db.session.add(tarefa)
        db.session.flush()
        HistoricoService.registrar(tarefa, usuario, "criacao", None, titulo)
        HistoricoService.registrar(tarefa, usuario, "coluna", None, coluna.nome)
        db.session.commit()
        return tarefa

    @staticmethod
    def atualizar(tarefa, usuario, d):
        projeto = tarefa.projeto
        exigir_nivel(usuario, projeto, "membro")
        exigir_projeto_ativo(projeto)
        if tarefa.arquivada:
            raise ErroNegocio("Tarefa arquivada não pode ser alterada.", 409)
        if "titulo" in d:
            d["titulo"] = _titulo(d["titulo"])

        for campo in CAMPOS_SIMPLES:
            if campo in d and d[campo] != getattr(tarefa, campo):
                HistoricoService.registrar(tarefa, usuario, campo, getattr(tarefa, campo), d[campo])
                setattr(tarefa, campo, d[campo])

        if "area_id" in d and d["area_id"] != tarefa.area_id:
            nova = _area(projeto, d["area_id"])
            HistoricoService.registrar(tarefa, usuario, "area", tarefa.area.nome, nova.nome)
            tarefa.area = nova
        if "sprint_id" in d and d["sprint_id"] != tarefa.sprint_id:
            nova = _sprint(projeto, d["sprint_id"])
            HistoricoService.registrar(
                tarefa, usuario, "sprint", tarefa.sprint.nome if tarefa.sprint else None, nova.nome if nova else None
            )
            tarefa.sprint = nova
        if "tarefa_pai_id" in d and d["tarefa_pai_id"] != tarefa.tarefa_pai_id:
            novo_pai = _pai(projeto, d["tarefa_pai_id"], tarefa)
            HistoricoService.registrar(
                tarefa, usuario, "tarefa_pai", tarefa.tarefa_pai_id, novo_pai.id if novo_pai else None
            )
            tarefa.tarefa_pai = novo_pai
        if "responsaveis_ids" in d:
            novos = _responsaveis(projeto, d["responsaveis_ids"])
            if {u.id for u in novos} != {u.id for u in tarefa.responsaveis}:
                HistoricoService.registrar(tarefa, usuario, "responsaveis", _nomes(tarefa.responsaveis), _nomes(novos))
                tarefa.responsaveis = novos
        if "etiquetas_ids" in d:
            novas = _etiquetas(projeto, d["etiquetas_ids"])
            if {e.id for e in novas} != {e.id for e in tarefa.etiquetas}:
                HistoricoService.registrar(tarefa, usuario, "etiquetas", _nomes(tarefa.etiquetas), _nomes(novas))
                tarefa.etiquetas = novas
        db.session.commit()
        return tarefa

    @staticmethod
    def mover(tarefa, coluna_id, usuario, justificativa=None):
        projeto = tarefa.projeto
        nivel = exigir_nivel(usuario, projeto, "membro")  # RN040
        exigir_projeto_ativo(projeto)
        if tarefa.arquivada:
            raise ErroNegocio("Tarefa arquivada não pode ser movida.", 409)
        destino = _coluna(projeto, coluna_id)
        if destino.id == tarefa.coluna_id:
            return tarefa

        justificativa = (justificativa or "").strip() or None
        contornou = False
        if destino.tipo_estado in ("em_andamento", "concluida"):
            pendentes = [d.bloqueadora for d in tarefa.dependencias if not d.bloqueadora.concluida]
            if pendentes:  # RN036
                titulos = ", ".join(f"#{t.id} {t.titulo}" for t in pendentes)
                if nivel < NIVEL_PAPEL["gerente"]:
                    raise ErroNegocio(f"A tarefa está bloqueada por tarefas não concluídas: {titulos}.", 409)
                if not justificativa:
                    raise ErroNegocio("Informe a justificativa para mover uma tarefa bloqueada.", 400)
                contornou = True
        if destino.tipo_estado == "concluida":  # RN038
            abertas = [s for s in tarefa.subtarefas if not s.arquivada and not s.concluida]
            if abertas:
                raise ErroNegocio("Todas as subtarefas devem estar concluídas antes de concluir a tarefa pai.", 409)
        _checar_wip(destino, ignorar_tarefa_id=tarefa.id)

        anterior = tarefa.coluna
        tarefa.coluna = destino
        if destino.tipo_estado == "concluida":  # RN035
            tarefa.data_conclusao = tarefa.data_conclusao or agora()
        else:
            tarefa.data_conclusao = None
        HistoricoService.registrar(
            tarefa, usuario, "coluna", anterior.nome, destino.nome, justificativa if (contornou or justificativa) else None
        )
        db.session.commit()  # RN048: tarefa e histórico na mesma transação
        return tarefa

    @staticmethod
    def arquivar(tarefa, usuario):
        """RN039: tarefas não são excluídas; são arquivadas."""
        exigir_nivel(usuario, tarefa.projeto, "membro")
        exigir_projeto_ativo(tarefa.projeto)
        if not tarefa.arquivada:
            tarefa.arquivada = True
            HistoricoService.registrar(tarefa, usuario, "arquivada", False, True)
            db.session.commit()
        return tarefa

    # --- dependências (RN041, RN042) -------------------------------------------------------
    @staticmethod
    def adicionar_dependencia(tarefa, bloqueadora_id, usuario):
        exigir_nivel(usuario, tarefa.projeto, "membro")
        exigir_projeto_ativo(tarefa.projeto)
        if bloqueadora_id == tarefa.id:
            raise ErroNegocio("Uma tarefa não pode depender de si mesma.", 400)
        bloqueadora = db.session.get(Tarefa, bloqueadora_id)
        if bloqueadora is None or bloqueadora.projeto_id != tarefa.projeto_id:
            raise ErroNegocio("As duas tarefas devem pertencer ao mesmo projeto.", 400)
        if bloqueadora_id in tarefa.bloqueadoras_ids:
            raise ErroNegocio("Esta dependência já existe.", 409)
        if _alcanca(bloqueadora, tarefa.id):
            raise ErroNegocio("A dependência formaria um ciclo.", 409)
        tarefa.dependencias.append(DependenciaTarefa(bloqueadora_id=bloqueadora_id))
        HistoricoService.registrar(tarefa, usuario, "dependencia", None, f"#{bloqueadora.id} {bloqueadora.titulo}")
        db.session.commit()
        return tarefa

    @staticmethod
    def remover_dependencia(tarefa, bloqueadora_id, usuario):
        exigir_nivel(usuario, tarefa.projeto, "membro")
        exigir_projeto_ativo(tarefa.projeto)
        dependencia = next((d for d in tarefa.dependencias if d.bloqueadora_id == bloqueadora_id), None)
        if dependencia is None:
            raise nao_encontrado("Dependência não encontrada.")
        HistoricoService.registrar(
            tarefa, usuario, "dependencia", f"#{dependencia.bloqueadora.id} {dependencia.bloqueadora.titulo}", None
        )
        tarefa.dependencias.remove(dependencia)
        db.session.commit()


def _alcanca(origem, alvo_id):
    """True se, seguindo as bloqueadoras a partir de 'origem', chega-se a 'alvo_id'."""
    visitadas, pilha = set(), [origem]
    while pilha:
        atual = pilha.pop()
        if atual.id == alvo_id:
            return True
        if atual.id in visitadas:
            continue
        visitadas.add(atual.id)
        pilha.extend(d.bloqueadora for d in atual.dependencias)
    return False
