"""Conexão com o PostgreSQL.

Os dados de acesso vêm de variáveis de ambiente, para não deixar senha
escrita no código. Os valores padrão servem para rodar localmente.
"""
import os

import psycopg2


def conectar():
    return psycopg2.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        port=os.environ.get("DB_PORT", "5432"),
        dbname=os.environ.get("DB_NAME", "baja"),
        user=os.environ.get("DB_USER", "postgres"),
        password=os.environ.get("DB_PASSWORD", ""),
    )


def consultar(sql, parametros=None):
    """Executa um SELECT e devolve as linhas como dicionários."""
    conexao = conectar()
    try:
        with conexao.cursor() as cursor:
            cursor.execute(sql, parametros)
            colunas = [c[0] for c in cursor.description]
            return [dict(zip(colunas, linha)) for linha in cursor.fetchall()]
    finally:
        conexao.close()


def traduzir_erro(erro):
    """Transforma os erros de restrição do PostgreSQL em mensagens claras."""
    codigo = erro.pgcode
    restricao = erro.diag.constraint_name or ""
    if codigo == "23505":  # UNIQUE
        if "email" in restricao:
            return "Já existe um membro cadastrado com esse e-mail."
        return "Já existe um cadastro com esse valor."
    if codigo == "23514":  # CHECK
        if restricao == "etapa_check":
            return "A data de fim precisa ser igual ou depois da data de início."
        return "Algum valor informado não é permitido (" + restricao + ")."
    if codigo == "23503":  # FOREIGN KEY
        return "O item escolhido não existe mais no banco."
    if codigo == "23502":  # NOT NULL
        return "Preencha todos os campos obrigatórios."
    # Erros das regras de negócio (triggers) já vêm com a mensagem em português
    return erro.diag.message_primary or str(erro)


def executar(sql, parametros=None):
    """Executa um INSERT, UPDATE ou DELETE.

    Devolve None se deu certo, ou a mensagem de erro do banco
    (por exemplo, a mensagem de uma regra de negócio bloqueada por trigger).
    """
    conexao = conectar()
    try:
        with conexao:
            with conexao.cursor() as cursor:
                cursor.execute(sql, parametros)
        return None
    except psycopg2.Error as erro:
        return traduzir_erro(erro)
    finally:
        conexao.close()
