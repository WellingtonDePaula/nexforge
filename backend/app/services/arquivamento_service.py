"""Arquivamento anual: move tarefas concluídas/arquivadas de um ano para o banco histórico."""
import csv
import io

from flask import current_app
from sqlalchemy import create_engine, delete, func, or_, select, update

from ..erros import ErroNegocio
from ..extensions import db
from ..models import (
    Anexo, Area, Coluna, Comentario, DependenciaTarefa, Etiqueta, HistoricoTarefa, Organizacao,
    Projeto, Sprint, Tarefa, Usuario, tarefa_etiqueta, tarefa_responsavel,
)
from .permissoes import exigir_superadmin, ids_organizacoes

BLOCO = 500

# Tabelas que dependem da tarefa e a coluna que as liga a ela.
TABELAS_DA_TAREFA = (
    ("dependencia_tarefa", DependenciaTarefa.__table__, "tarefa_id"),
    ("tarefa_etiqueta", tarefa_etiqueta, "tarefa_id"),
    ("tarefa_responsavel", tarefa_responsavel, "tarefa_id"),
    ("comentario", Comentario.__table__, "tarefa_id"),
    ("anexo", Anexo.__table__, "tarefa_id"),
    ("historico_tarefa", HistoricoTarefa.__table__, "tarefa_id"),
)


def _blocos(valores, tamanho=BLOCO):
    valores = list(valores)
    for i in range(0, len(valores), tamanho):
        yield valores[i : i + tamanho]


def _ler(tabela, coluna, ids):
    linhas = []
    for bloco in _blocos(ids):
        resultado = db.session.execute(select(tabela).where(tabela.c[coluna].in_(bloco))).mappings().all()
        linhas.extend(dict(r) for r in resultado)
    return linhas


def organizacoes_alvo(usuario, organizacao_id):
    if organizacao_id is not None:
        exigir_superadmin(usuario, organizacao_id)
        return {organizacao_id}
    if not usuario.superadmin:
        raise ErroNegocio("Apenas o superadmin pode executar o arquivamento.", 403)
    return ids_organizacoes(usuario)


class ArquivamentoService:
    # --- seleção ---------------------------------------------------------------------------
    @staticmethod
    def _candidatas(ano, organizacao_ids):
        """Tarefas arquivadas ou concluídas cujo ano de conclusão é o informado.
        Tarefas abertas (e não arquivadas) nunca entram, em nenhum ano."""
        consulta = (
            db.session.query(Tarefa)
            .join(Projeto, Projeto.id == Tarefa.projeto_id)
            .join(Coluna, Coluna.id == Tarefa.coluna_id)
            .filter(Projeto.organizacao_id.in_(organizacao_ids))
            .filter(or_(Tarefa.arquivada.is_(True), Coluna.tipo_estado == "concluida"))
        )
        # Sem data de conclusão (arquivada ainda aberta), vale a data de criação.
        return [t for t in consulta if (t.data_conclusao or t.data_criacao).year == ano]

    @staticmethod
    def _fechar_vinculos(ids, organizacao_ids):
        """Mantém no banco principal toda tarefa ligada (pai/filha, bloqueadora/dependente) a uma
        tarefa que não será movida. Assim nenhuma referência fica pendurada em nenhum dos bancos."""
        pais = (
            db.session.query(Tarefa.id, Tarefa.tarefa_pai_id)
            .join(Projeto, Projeto.id == Tarefa.projeto_id)
            .filter(Projeto.organizacao_id.in_(organizacao_ids), Tarefa.tarefa_pai_id.isnot(None))
            .all()
        )
        deps = (
            db.session.query(DependenciaTarefa.tarefa_id, DependenciaTarefa.bloqueadora_id)
            .join(Tarefa, Tarefa.id == DependenciaTarefa.tarefa_id)
            .join(Projeto, Projeto.id == Tarefa.projeto_id)
            .filter(Projeto.organizacao_id.in_(organizacao_ids))
            .all()
        )
        arestas = [tuple(a) for a in pais] + [tuple(a) for a in deps]
        mudou = True
        while mudou:
            mudou = False
            for a, b in arestas:
                if (a in ids) != (b in ids):
                    ids.discard(a)
                    ids.discard(b)
                    mudou = True
        return ids

    # --- execução --------------------------------------------------------------------------
    @staticmethod
    def _engine_historico():
        url = current_app.config.get("HISTORICO_DATABASE_URL")
        if not url:
            raise ErroNegocio("Banco histórico não configurado (HISTORICO_DATABASE_URL).", 503)
        return create_engine(url)

    @staticmethod
    def arquivar_ano(ano, organizacao_ids):
        ids = {t.id for t in ArquivamentoService._candidatas(ano, organizacao_ids)}
        ids = ArquivamentoService._fechar_vinculos(ids, organizacao_ids)
        resumo = {"ano": ano, "tarefas": len(ids)}
        if not ids:
            return resumo

        # 1) Lê tudo do banco principal.
        tarefas = _ler(Tarefa.__table__, "id", ids)
        filhas = {nome: _ler(tabela, col, ids) for nome, tabela, col in TABELAS_DA_TAREFA}
        apoio = ArquivamentoService._ler_apoio(tarefas, filhas)

        # 2) Copia para o histórico numa transação própria e confere as contagens.
        engine = ArquivamentoService._engine_historico()
        try:
            db.metadata.create_all(engine)  # mesmo esquema do banco principal
            with engine.begin() as destino:
                ArquivamentoService._copiar(destino, tarefas, filhas, apoio, ids)
                ArquivamentoService._conferir(destino, tarefas, filhas, ids)
        finally:
            engine.dispose()

        # 3) Só agora remove do banco principal (se algo falhar aqui, nada foi perdido).
        try:
            for bloco in _blocos(ids):
                db.session.execute(update(Tarefa).where(Tarefa.id.in_(bloco)).values(tarefa_pai_id=None))
                for _nome, tabela, col in TABELAS_DA_TAREFA:
                    db.session.execute(delete(tabela).where(tabela.c[col].in_(bloco)))
                db.session.execute(delete(Tarefa).where(Tarefa.id.in_(bloco)))
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise

        resumo.update({nome: len(linhas) for nome, linhas in filhas.items()})
        return resumo

    @staticmethod
    def _ler_apoio(tarefas, filhas):
        """Cópias mínimas dos dados de apoio, para os registros movidos continuarem legíveis."""
        def ids_de(chave):
            return {t[chave] for t in tarefas if t[chave] is not None}

        usuarios = ids_de("criador_id")
        usuarios |= {r["usuario_id"] for r in filhas["tarefa_responsavel"]}
        usuarios |= {r["autor_id"] for r in filhas["comentario"]}
        usuarios |= {r["autor_id"] for r in filhas["anexo"]}
        usuarios |= {r["usuario_id"] for r in filhas["historico_tarefa"]}

        projetos = _ler(Projeto.__table__, "id", ids_de("projeto_id"))
        organizacoes = _ler(Organizacao.__table__, "id", {p["organizacao_id"] for p in projetos})
        etiquetas_ids = {r["etiqueta_id"] for r in filhas["tarefa_etiqueta"]}
        etiquetas = _ler(Etiqueta.__table__, "id", etiquetas_ids)
        areas = _ler(Area.__table__, "id", ids_de("area_id"))
        org_extra = {x["organizacao_id"] for x in etiquetas + areas}
        organizacoes += _ler(Organizacao.__table__, "id", org_extra - {o["id"] for o in organizacoes})

        usuarios_linhas = _ler(Usuario.__table__, "id", usuarios)
        for u in usuarios_linhas:
            u["senha_hash"] = ""  # o histórico não precisa de credenciais
        return [
            (Organizacao.__table__, organizacoes),
            (Usuario.__table__, usuarios_linhas),
            (Projeto.__table__, projetos),
            (Area.__table__, areas),
            (Etiqueta.__table__, etiquetas),
            (Coluna.__table__, _ler(Coluna.__table__, "id", ids_de("coluna_id"))),
            (Sprint.__table__, _ler(Sprint.__table__, "id", ids_de("sprint_id"))),
        ]

    @staticmethod
    def _copiar(destino, tarefas, filhas, apoio, ids):
        for tabela, linhas in apoio:
            existentes = set()
            for bloco in _blocos([l["id"] for l in linhas]):
                existentes |= {r[0] for r in destino.execute(select(tabela.c.id).where(tabela.c.id.in_(bloco)))}
            novas = [l for l in linhas if l["id"] not in existentes]
            if novas:
                destino.execute(tabela.insert(), novas)

        # Reexecução segura: limpa o que já tenha sido copiado numa tentativa anterior.
        for bloco in _blocos(ids):
            for _nome, tabela, col in reversed(TABELAS_DA_TAREFA):
                destino.execute(delete(tabela).where(tabela.c[col].in_(bloco)))
            destino.execute(delete(Tarefa).where(Tarefa.id.in_(bloco)))

        # Pais antes dos filhos (a tabela tem chave estrangeira para si mesma).
        pendentes = {t["id"]: t for t in tarefas}
        inseridas = set()
        while pendentes:
            pronta = [t for t in pendentes.values() if t["tarefa_pai_id"] in (None, *inseridas)]
            if not pronta:  # não deve ocorrer (a seleção é fechada), mas evita laço infinito
                raise ErroNegocio("Hierarquia de tarefas inconsistente no arquivamento.", 500)
            destino.execute(Tarefa.__table__.insert(), pronta)
            for t in pronta:
                inseridas.add(t["id"])
                del pendentes[t["id"]]

        for _nome, tabela, _col in TABELAS_DA_TAREFA:
            linhas = filhas[_nome]
            if linhas:
                destino.execute(tabela.insert(), linhas)

    @staticmethod
    def _conferir(destino, tarefas, filhas, ids):
        total = sum(
            destino.execute(select(func.count()).select_from(Tarefa).where(Tarefa.id.in_(b))).scalar()
            for b in _blocos(ids)
        )
        if total != len(tarefas):
            raise ErroNegocio("Conferência do arquivamento falhou nas tarefas; nada foi removido.", 500)
        for nome, tabela, col in TABELAS_DA_TAREFA:
            contagem = sum(
                destino.execute(select(func.count()).select_from(tabela).where(tabela.c[col].in_(b))).scalar()
                for b in _blocos(ids)
            )
            if contagem != len(filhas[nome]):
                raise ErroNegocio(f"Conferência do arquivamento falhou em '{nome}'; nada foi removido.", 500)

    # --- exportação ------------------------------------------------------------------------
    @staticmethod
    def exportar(ano, organizacao_ids):
        linhas = []
        for t in ArquivamentoService._candidatas(ano, organizacao_ids):
            linhas.append(
                {
                    "id": t.id,
                    "projeto": t.projeto.nome,
                    "titulo": t.titulo,
                    "tipo": t.tipo,
                    "prioridade": t.prioridade,
                    "coluna": t.coluna.nome,
                    "area": t.area.nome,
                    "sprint": t.sprint.nome if t.sprint else "",
                    "criador": t.criador.nome,
                    "responsaveis": "; ".join(sorted(u.nome for u in t.responsaveis)),
                    "etiquetas": "; ".join(sorted(e.nome for e in t.etiquetas)),
                    "data_criacao": t.data_criacao.isoformat(),
                    "data_limite": t.data_limite.isoformat() if t.data_limite else "",
                    "data_conclusao": t.data_conclusao.isoformat() if t.data_conclusao else "",
                    "arquivada": t.arquivada,
                }
            )
        return sorted(linhas, key=lambda l: l["id"])

    @staticmethod
    def exportar_csv(linhas):
        saida = io.StringIO()
        campos = list(linhas[0].keys()) if linhas else ["id"]
        escritor = csv.DictWriter(saida, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(linhas)
        return saida.getvalue()
