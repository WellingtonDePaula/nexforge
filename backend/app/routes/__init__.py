def registrar_blueprints(api):
    from . import admin, auth, classificacao, organizacoes, projetos, tarefas

    for modulo in (auth, organizacoes, classificacao, projetos, tarefas, admin):
        api.register_blueprint(modulo.blp)
