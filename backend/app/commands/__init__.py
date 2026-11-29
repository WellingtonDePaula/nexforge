import click
from flask import Flask

from ..erros import ErroNegocio
from ..extensions import db
from ..models import Organizacao, Usuario
from ..services.arquivamento_service import ArquivamentoService
from ..services.auth_service import AuthService


def registrar_comandos(app: Flask):
    @app.cli.command("arquivar-ano")
    @click.option("--ano", required=True, type=int, help="Ano de conclusão das tarefas a arquivar.")
    def arquivar_ano(ano):
        """Move as tarefas concluídas/arquivadas do ano para o banco histórico."""
        organizacoes = {o.id for o in Organizacao.query.all()}
        try:
            resumo = ArquivamentoService.arquivar_ano(ano, organizacoes)
        except ErroNegocio as erro:
            raise click.ClickException(erro.mensagem)
        click.echo(f"Arquivamento de {ano} concluído: {resumo}")

    @app.cli.command("criar-superadmin")
    @click.option("--nome", prompt=True)
    @click.option("--email", prompt=True)
    @click.option("--organizacao", prompt="Nome da organização (será criada se não existir)")
    @click.password_option()
    def criar_superadmin(nome, email, organizacao, password):
        """Cria um superadmin vinculado a uma organização."""
        org = Organizacao.query.filter_by(nome=organizacao).first()
        if org is None:
            from ..services.organizacao_service import _novo_codigo

            org = Organizacao(nome=organizacao, codigo_convite=_novo_codigo())
            db.session.add(org)
            db.session.flush()
        if Usuario.query.filter_by(email=email.lower()).first():
            raise click.ClickException("Já existe um usuário com este email.")
        AuthService.criar_superadmin(nome, email, password, org)
        click.echo(f"Superadmin criado. Código de convite da organização: {org.codigo_convite}")

    from .seed import registrar_seed

    registrar_seed(app)
