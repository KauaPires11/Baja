"""Sistema de Gestão de Conhecimento - Equipe Baja SAE.

Aplicação web simples (Flask) conectada ao PostgreSQL.
Todas as regras de negócio ficam no banco (triggers em sql/02_regras.sql);
quando uma regra bloqueia uma operação, a mensagem do banco é mostrada na tela.
"""
import os
from datetime import date

from flask import Flask, flash, redirect, render_template, request, url_for

from db import consultar, executar

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "chave-local-de-desenvolvimento")

TIPOS = ["Decisão de projeto", "Problema", "Aprendizado", "Procedimento"]


def avisar(erro, mensagem_ok):
    """Mostra a mensagem de sucesso ou o erro devolvido pelo banco."""
    if erro:
        flash(erro, "erro")
    else:
        flash(mensagem_ok, "ok")


# ---------------------------------------------------------------------
# Painel inicial
# ---------------------------------------------------------------------
@app.route("/")
def painel():
    totais = consultar("""
        SELECT (SELECT COUNT(*) FROM registro) AS registros,
               (SELECT COUNT(*) FROM membro WHERE situacao = 'Ativo') AS ativos,
               (SELECT COUNT(*) FROM etapa WHERE status = 'Em andamento') AS em_andamento,
               (SELECT COUNT(*) FROM etapa WHERE status = 'Concluída') AS concluidas
    """)[0]

    # Membros ativos com etapas sem registro próprio = risco de perder conhecimento
    pendencias = consultar("""
        SELECT m.nome, e.nome AS etapa, s.nome AS subsistema, e.status
        FROM etapa AS e
        INNER JOIN membro AS m ON e.id_responsavel = m.id_membro
        INNER JOIN subsistema AS s ON e.id_subsistema = s.id_subsistema
        WHERE m.situacao = 'Ativo'
          AND e.status <> 'Pendente'
          AND NOT EXISTS (
              SELECT 1 FROM registro AS r
              WHERE r.id_etapa = e.id_etapa AND r.id_autor = m.id_membro
          )
        ORDER BY m.nome
    """)

    por_subsistema = consultar("""
        SELECT s.nome, COUNT(r.id_registro) AS quantidade
        FROM subsistema AS s
        LEFT JOIN etapa AS e ON e.id_subsistema = s.id_subsistema
        LEFT JOIN registro AS r ON r.id_etapa = e.id_etapa
        GROUP BY s.nome
        ORDER BY quantidade DESC, s.nome
    """)
    maior = max([s["quantidade"] for s in por_subsistema] + [1])

    recentes = consultar("""
        SELECT titulo, tipo, autor, subsistema, prototipo, data_registro
        FROM vw_biblioteca
        ORDER BY data_registro DESC, id_registro DESC
        LIMIT 5
    """)
    return render_template("painel.html", totais=totais, pendencias=pendencias,
                           por_subsistema=por_subsistema, maior=maior, recentes=recentes)


# ---------------------------------------------------------------------
# Biblioteca (consulta dos registros)
# ---------------------------------------------------------------------
@app.route("/biblioteca")
def biblioteca():
    texto = request.args.get("texto", "").strip()
    subsistema = request.args.get("subsistema", "")
    ano = request.args.get("ano", "")
    tipo = request.args.get("tipo", "")

    # Monta o WHERE de acordo com os filtros preenchidos
    condicoes = []
    parametros = []
    if texto:
        condicoes.append("(titulo ILIKE %s OR descricao ILIKE %s)")
        parametros += [f"%{texto}%", f"%{texto}%"]
    if subsistema:
        condicoes.append("subsistema = %s")
        parametros.append(subsistema)
    if ano:
        condicoes.append("ano = %s")
        parametros.append(int(ano))
    if tipo:
        condicoes.append("tipo = %s")
        parametros.append(tipo)

    sql = "SELECT * FROM vw_biblioteca"
    if condicoes:
        sql += " WHERE " + " AND ".join(condicoes)
    sql += " ORDER BY data_registro DESC, id_registro DESC"

    registros = consultar(sql, parametros)
    subsistemas = consultar("SELECT nome FROM subsistema ORDER BY nome")
    temporadas = consultar("SELECT ano, prototipo FROM temporada ORDER BY ano DESC")
    return render_template("biblioteca.html", registros=registros, subsistemas=subsistemas,
                           temporadas=temporadas, tipos=TIPOS,
                           filtro={"texto": texto, "subsistema": subsistema, "ano": ano, "tipo": tipo})


@app.route("/registros/novo", methods=["GET", "POST"])
def novo_registro():
    if request.method == "POST":
        f = request.form
        erro = executar("""
            INSERT INTO registro (titulo, tipo, descricao, id_autor, id_etapa)
            VALUES (%s, %s, %s, %s, %s)
        """, (f["titulo"].strip(), f["tipo"], f["descricao"].strip(), f["id_autor"], f["id_etapa"]))
        avisar(erro, "Registro salvo na biblioteca.")
        if not erro:
            return redirect(url_for("biblioteca"))

    autores = consultar("SELECT id_membro, nome FROM membro WHERE situacao = 'Ativo' ORDER BY nome")
    etapas = consultar("""
        SELECT e.id_etapa, e.nome, s.nome AS subsistema, t.prototipo, e.status
        FROM etapa AS e
        INNER JOIN subsistema AS s ON e.id_subsistema = s.id_subsistema
        INNER JOIN temporada AS t ON e.id_temporada = t.id_temporada
        ORDER BY t.ano DESC, s.nome, e.data_inicio
    """)
    return render_template("registro_form.html", autores=autores, etapas=etapas, tipos=TIPOS,
                           etapa_escolhida=request.args.get("etapa", type=int),
                           form=request.form)


# ---------------------------------------------------------------------
# Cronograma (etapas estilo Gantt)
# ---------------------------------------------------------------------
@app.route("/cronograma")
def cronograma():
    temporadas = consultar("SELECT id_temporada, ano, prototipo FROM temporada ORDER BY ano DESC")
    id_temporada = request.args.get("temporada", type=int) or temporadas[0]["id_temporada"]

    etapas = consultar("""
        SELECT e.id_etapa, e.nome, e.data_inicio, e.data_fim, e.status,
               s.nome AS subsistema, m.nome AS responsavel,
               ant.nome AS anterior,
               (SELECT COUNT(*) FROM registro AS r WHERE r.id_etapa = e.id_etapa) AS registros
        FROM etapa AS e
        INNER JOIN subsistema AS s ON e.id_subsistema = s.id_subsistema
        INNER JOIN membro AS m ON e.id_responsavel = m.id_membro
        LEFT JOIN etapa AS ant ON e.id_etapa_anterior = ant.id_etapa
        WHERE e.id_temporada = %s
        ORDER BY s.nome, e.data_inicio
    """, (id_temporada,))

    # Posição e largura de cada barra do Gantt, em % do período da temporada
    if etapas:
        inicio = min(e["data_inicio"] for e in etapas)
        fim = max(e["data_fim"] for e in etapas)
        total = max((fim - inicio).days, 1)
        for e in etapas:
            e["esquerda"] = (e["data_inicio"] - inicio).days / total * 100
            e["largura"] = max((e["data_fim"] - e["data_inicio"]).days / total * 100, 2)
        hoje = date.today()
        marca_hoje = (hoje - inicio).days / total * 100 if inicio <= hoje <= fim else None
    else:
        inicio = fim = marca_hoje = None

    return render_template("cronograma.html", temporadas=temporadas, id_temporada=id_temporada,
                           etapas=etapas, inicio=inicio, fim=fim, marca_hoje=marca_hoje)


@app.route("/etapas/nova", methods=["GET", "POST"])
def nova_etapa():
    if request.method == "POST":
        f = request.form
        erro = executar("""
            INSERT INTO etapa (nome, id_subsistema, id_temporada, id_responsavel,
                               id_etapa_anterior, data_inicio, data_fim)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (f["nome"].strip(), f["id_subsistema"], f["id_temporada"], f["id_responsavel"],
              f["id_etapa_anterior"] or None, f["data_inicio"], f["data_fim"]))
        avisar(erro, "Etapa adicionada ao cronograma.")
        if not erro:
            return redirect(url_for("cronograma", temporada=f["id_temporada"]))

    return render_template(
        "etapa_form.html",
        subsistemas=consultar("SELECT id_subsistema, nome FROM subsistema ORDER BY nome"),
        temporadas=consultar("SELECT id_temporada, ano, prototipo FROM temporada ORDER BY ano DESC"),
        membros=consultar("SELECT id_membro, nome FROM membro WHERE situacao = 'Ativo' ORDER BY nome"),
        etapas=consultar("""
            SELECT e.id_etapa, e.nome, t.prototipo
            FROM etapa AS e INNER JOIN temporada AS t ON e.id_temporada = t.id_temporada
            ORDER BY t.ano DESC, e.nome
        """),
        form=request.form)


@app.route("/etapas/<int:id_etapa>/status", methods=["POST"])
def mudar_status(id_etapa):
    novo_status = request.form["status"]
    erro = executar("UPDATE etapa SET status = %s WHERE id_etapa = %s", (novo_status, id_etapa))
    avisar(erro, f"Etapa atualizada para '{novo_status}'.")
    return redirect(url_for("cronograma", temporada=request.form.get("temporada")))


# ---------------------------------------------------------------------
# Membros, desligamento e certificado
# ---------------------------------------------------------------------
@app.route("/membros", methods=["GET", "POST"])
def membros():
    if request.method == "POST":
        f = request.form
        erro = executar("""
            INSERT INTO membro (nome, email, area, ano_entrada)
            VALUES (%s, %s, %s, %s)
        """, (f["nome"].strip(), f["email"].strip(), f["area"].strip(), f["ano_entrada"]))
        avisar(erro, "Membro cadastrado.")
        if not erro:
            return redirect(url_for("membros"))

    lista = consultar("""
        SELECT m.id_membro, m.nome, m.email, m.area, m.ano_entrada, m.situacao, m.data_desligamento,
               (SELECT COUNT(*) FROM etapa AS e WHERE e.id_responsavel = m.id_membro) AS etapas,
               (SELECT COUNT(*) FROM registro AS r WHERE r.id_autor = m.id_membro) AS registros,
               (SELECT COUNT(*) FROM etapa AS e
                WHERE e.id_responsavel = m.id_membro
                  AND e.status <> 'Pendente'
                  AND NOT EXISTS (SELECT 1 FROM registro AS r
                                  WHERE r.id_etapa = e.id_etapa AND r.id_autor = m.id_membro)
               ) AS pendentes
        FROM membro AS m
        ORDER BY m.situacao, m.nome
    """)
    return render_template("membros.html", membros=lista, form=request.form)


@app.route("/membros/<int:id_membro>/desligar", methods=["POST"])
def desligar(id_membro):
    erro = executar("""
        UPDATE membro SET situacao = 'Desligado', data_desligamento = CURRENT_DATE
        WHERE id_membro = %s
    """, (id_membro,))
    avisar(erro, "Membro desligado. O certificado de participação já está disponível.")
    return redirect(url_for("membros"))


@app.route("/membros/<int:id_membro>/certificado")
def certificado(id_membro):
    membro = consultar("SELECT * FROM membro WHERE id_membro = %s", (id_membro,))
    if not membro or membro[0]["situacao"] != "Desligado":
        flash("O certificado só é emitido depois que o desligamento for aceito pelo sistema.", "erro")
        return redirect(url_for("membros"))

    etapas = consultar("""
        SELECT e.nome, s.nome AS subsistema, t.prototipo, t.ano
        FROM etapa AS e
        INNER JOIN subsistema AS s ON e.id_subsistema = s.id_subsistema
        INNER JOIN temporada AS t ON e.id_temporada = t.id_temporada
        WHERE e.id_responsavel = %s
        ORDER BY t.ano, e.data_inicio
    """, (id_membro,))
    registros = consultar("SELECT COUNT(*) AS total FROM registro WHERE id_autor = %s", (id_membro,))[0]["total"]
    return render_template("certificado.html", membro=membro[0], etapas=etapas, registros=registros)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("APP_PORT", "5000")))
