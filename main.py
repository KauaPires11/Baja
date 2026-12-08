"""Sistema de Gestão de Conhecimento - Equipe Baja SAE.

Versão no terminal: um menu em Python conectado ao PostgreSQL.
As regras de negócio ficam no banco (triggers em sql/02_regras.sql);
quando uma regra bloqueia uma operação, a mensagem do banco aparece na tela.
"""
import getpass
import os
import textwrap

if not os.environ.get("DB_PASSWORD"):
    os.environ["DB_PASSWORD"] = getpass.getpass("Senha do PostgreSQL: ")

from db import consultar, executar

TIPOS = ["Decisão de projeto", "Problema", "Aprendizado", "Procedimento"]
STATUS = ["Pendente", "Em andamento", "Concluída"]
AREAS = ["Capitania", "Direção", "Elétrica", "Estrutura", "Freio", "Powertrain", "Suspensão"]


class Cancelado(Exception):
    """Usada quando a pessoa dá Enter sem digitar nada, para voltar ao menu."""


def perguntar(texto):
    """Lê um valor; Enter vazio cancela a operação e volta ao menu."""
    valor = input(texto).strip()
    if not valor:
        raise Cancelado
    return valor


def mostrar_tabela(linhas, colunas, largura_max=40, espacado=False):
    """Imprime uma lista de dicionários como tabela de texto.

    Textos maiores que largura_max quebram em mais de uma linha dentro da
    própria coluna. Com espacado=True, deixa uma linha em branco entre os itens.
    """
    print()
    if not linhas:
        print("(nenhum resultado)")
        return

    # Cada célula vira uma lista de pedaços de texto (um por linha)
    celulas = []
    for l in linhas:
        linha = []
        for c in colunas:
            texto = "" if l[c] is None else str(l[c])
            linha.append(textwrap.wrap(texto, largura_max) or [""])
        celulas.append(linha)

    larguras = [max(len(c), *(len(p) for linha in celulas for p in linha[i]))
                for i, c in enumerate(colunas)]

    print(" | ".join(c.ljust(w) for c, w in zip(colunas, larguras)))
    print("-+-".join("-" * w for w in larguras))
    for n, linha in enumerate(celulas):
        if espacado and n > 0:
            print()
        altura = max(len(pedacos) for pedacos in linha)
        for k in range(altura):
            print(" | ".join((pedacos[k] if k < len(pedacos) else "").ljust(w)
                             for pedacos, w in zip(linha, larguras)))


def avisar(erro, mensagem_ok):
    print("\nERRO: " + erro if erro else "\nOK: " + mensagem_ok)


def escolher(titulo, opcoes):
    """Mostra opções numeradas e devolve a escolhida (Enter vazio cancela)."""
    print(titulo)
    for i, opcao in enumerate(opcoes, 1):
        print(f"  {i} - {opcao}")
    while True:
        valor = perguntar("Número: ")
        if valor.isdigit() and 1 <= int(valor) <= len(opcoes):
            return opcoes[int(valor) - 1]
        print("Opção inválida.")


# ---------------------------------------------------------------------
# Painel
# ---------------------------------------------------------------------
def painel():
    t = consultar("""
        SELECT (SELECT COUNT(*) FROM registro) AS registros,
               (SELECT COUNT(*) FROM membro WHERE situacao = 'Ativo') AS ativos,
               (SELECT COUNT(*) FROM etapa WHERE status = 'Em andamento') AS em_andamento,
               (SELECT COUNT(*) FROM etapa WHERE status = 'Concluída') AS concluidas
    """)[0]
    print(f"Registros: {t['registros']}   Membros ativos: {t['ativos']}   "
          f"Etapas em andamento: {t['em_andamento']}   Etapas concluídas: {t['concluidas']}")

    print("\nEtapas iniciadas sem registro do responsável (risco de perder conhecimento):")
    mostrar_tabela(consultar("""
        SELECT m.nome AS responsavel, e.nome AS etapa, s.nome AS subsistema, e.status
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
    """), ["responsavel", "etapa", "subsistema", "status"])

    print("\nRegistros por subsistema:")
    mostrar_tabela(consultar("""
        SELECT s.nome AS subsistema, COUNT(r.id_registro) AS registros
        FROM subsistema AS s
        LEFT JOIN etapa AS e ON e.id_subsistema = s.id_subsistema
        LEFT JOIN registro AS r ON r.id_etapa = e.id_etapa
        GROUP BY s.nome
        ORDER BY registros DESC, s.nome
    """), ["subsistema", "registros"])


# ---------------------------------------------------------------------
# Biblioteca
# ---------------------------------------------------------------------
def biblioteca():
    texto = input("Buscar no título ou descrição (Enter para ver todos): ").strip()
    sql = "SELECT * FROM vw_biblioteca"
    parametros = []
    if texto:
        sql += " WHERE titulo ILIKE %s OR descricao ILIKE %s"
        parametros = [f"%{texto}%", f"%{texto}%"]
    sql += " ORDER BY data_registro DESC, id_registro DESC"
    mostrar_tabela(consultar(sql, parametros),
                   ["id_registro", "titulo", "tipo", "autor", "subsistema", "prototipo"])


def ver_registro():
    id_registro = perguntar("Id do registro: ")
    r = consultar("SELECT * FROM vw_biblioteca WHERE id_registro = %s", (id_registro,))
    if not r:
        print("Registro não encontrado.")
        return
    r = r[0]
    print(f"\n{r['titulo']} ({r['tipo']})")
    print(f"Autor: {r['autor']} | Etapa: {r['etapa']} | {r['subsistema']} | {r['prototipo']} | {r['data_registro']}")
    print()
    print(textwrap.fill(r["descricao"], 90))


def novo_registro():
    print("Autores (membros ativos):")
    mostrar_tabela(consultar("SELECT id_membro, nome FROM membro WHERE situacao = 'Ativo' ORDER BY id_membro"),
                   ["id_membro", "nome"])
    id_autor = perguntar("\nId do autor: ")
    listar_etapas()
    id_etapa = perguntar("\nId da etapa: ")
    titulo = perguntar("Título: ")
    tipo = escolher("Tipo:", TIPOS)
    descricao = perguntar("Descrição: ")
    erro = executar("""
        INSERT INTO registro (titulo, tipo, descricao, id_autor, id_etapa)
        VALUES (%s, %s, %s, %s, %s)
    """, (titulo, tipo, descricao, id_autor, id_etapa))
    avisar(erro, "Registro salvo na biblioteca.")


# ---------------------------------------------------------------------
# Cronograma e etapas
# ---------------------------------------------------------------------
def listar_etapas():
    print("Etapas:")
    mostrar_tabela(consultar("""
        SELECT e.id_etapa, e.nome AS etapa, s.nome AS subsistema, t.prototipo,
               m.nome AS responsavel, e.status, ant.nome AS depende_de,
               e.data_inicio, e.data_fim,
               (SELECT COUNT(*) FROM registro AS r WHERE r.id_etapa = e.id_etapa) AS registros
        FROM etapa AS e
        INNER JOIN subsistema AS s ON e.id_subsistema = s.id_subsistema
        INNER JOIN temporada AS t ON e.id_temporada = t.id_temporada
        INNER JOIN membro AS m ON e.id_responsavel = m.id_membro
        LEFT JOIN etapa AS ant ON e.id_etapa_anterior = ant.id_etapa
        ORDER BY e.id_etapa
    """), ["id_etapa", "etapa", "subsistema", "prototipo", "responsavel", "status",
           "depende_de", "data_inicio", "data_fim", "registros"],
        largura_max=22, espacado=True)


def mudar_status():
    listar_etapas()
    id_etapa = perguntar("\nId da etapa: ")
    novo_status = escolher("Novo status:", STATUS)
    erro = executar("UPDATE etapa SET status = %s WHERE id_etapa = %s", (novo_status, id_etapa))
    avisar(erro, f"Etapa atualizada para '{novo_status}'.")


def nova_etapa():
    nome = perguntar("Nome da etapa: ")
    mostrar_tabela(consultar("SELECT id_subsistema, nome FROM subsistema ORDER BY id_subsistema"),
                   ["id_subsistema", "nome"])
    id_subsistema = perguntar("\nId do subsistema: ")
    mostrar_tabela(consultar("SELECT id_temporada, ano, prototipo FROM temporada ORDER BY ano"),
                   ["id_temporada", "ano", "prototipo"])
    id_temporada = perguntar("\nId da temporada: ")
    mostrar_tabela(consultar("SELECT id_membro, nome FROM membro WHERE situacao = 'Ativo' ORDER BY id_membro"),
                   ["id_membro", "nome"])
    id_responsavel = perguntar("\nId do responsável: ")
    id_anterior = perguntar("Id da etapa anterior (0 se não tiver): ")
    if id_anterior == "0":
        id_anterior = None
    data_inicio = perguntar("Data de início (AAAA-MM-DD): ")
    data_fim = perguntar("Data de fim (AAAA-MM-DD): ")
    erro = executar("""
        INSERT INTO etapa (nome, id_subsistema, id_temporada, id_responsavel,
                           id_etapa_anterior, data_inicio, data_fim)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (nome, id_subsistema, id_temporada, id_responsavel, id_anterior, data_inicio, data_fim))
    avisar(erro, "Etapa adicionada ao cronograma.")


# ---------------------------------------------------------------------
# Membros, desligamento e certificado
# ---------------------------------------------------------------------
def listar_membros():
    # pendencias = etapas iniciadas pelas quais o membro é responsável e que
    # ainda não têm registro dele (são as que bloqueiam o desligamento, RN04)
    mostrar_tabela(consultar("""
        SELECT m.id_membro, m.nome, m.area, m.ano_entrada, m.situacao,
               (SELECT COUNT(*) FROM etapa AS e WHERE e.id_responsavel = m.id_membro) AS etapas,
               (SELECT COUNT(*) FROM registro AS r WHERE r.id_autor = m.id_membro) AS registros,
               (SELECT COUNT(*) FROM etapa AS e
                WHERE e.id_responsavel = m.id_membro
                  AND e.status <> 'Pendente'
                  AND NOT EXISTS (SELECT 1 FROM registro AS r
                                  WHERE r.id_etapa = e.id_etapa AND r.id_autor = m.id_membro)
               ) AS pendencias
        FROM membro AS m
        ORDER BY m.id_membro
    """), ["id_membro", "nome", "area", "ano_entrada", "situacao", "etapas", "registros", "pendencias"])


def novo_membro():
    nome = perguntar("Nome: ")
    email = perguntar("E-mail: ")
    area = escolher("Área:", AREAS)
    ano = perguntar("Ano de entrada: ")
    erro = executar("""
        INSERT INTO membro (nome, email, area, ano_entrada)
        VALUES (%s, %s, %s, %s)
    """, (nome, email, area, ano))
    avisar(erro, "Membro cadastrado.")


def desligar():
    id_membro = perguntar("Id do membro a desligar: ")
    erro = executar("""
        UPDATE membro SET situacao = 'Desligado', data_desligamento = CURRENT_DATE
        WHERE id_membro = %s
    """, (id_membro,))
    avisar(erro, "Membro desligado. O certificado já pode ser emitido.")


def certificado():
    id_membro = perguntar("Id do membro: ")
    membro = consultar("SELECT * FROM membro WHERE id_membro = %s", (id_membro,))
    if not membro or membro[0]["situacao"] != "Desligado":
        print("\nO certificado só é emitido depois que o desligamento for aceito pelo sistema.")
        return
    m = membro[0]
    etapas = consultar("""
        SELECT e.nome, s.nome AS subsistema, t.prototipo, t.ano
        FROM etapa AS e
        INNER JOIN subsistema AS s ON e.id_subsistema = s.id_subsistema
        INNER JOIN temporada AS t ON e.id_temporada = t.id_temporada
        WHERE e.id_responsavel = %s
        ORDER BY t.ano, e.data_inicio
    """, (id_membro,))
    total = consultar("SELECT COUNT(*) AS total FROM registro WHERE id_autor = %s", (id_membro,))[0]["total"]

    print("\n========== CERTIFICADO DE PARTICIPAÇÃO ==========")
    print(f"Certificamos que {m['nome']} participou da Equipe Baja SAE")
    print(f"de {m['ano_entrada']} até {m['data_desligamento']}, na área de {m['area']}.")
    print(f"Fez {total} registro(s) na biblioteca de conhecimento.")
    if etapas:
        print("Foi responsável pelas etapas:")
        for e in etapas:
            print(f"  - {e['nome']} ({e['subsistema']}, {e['prototipo']} {e['ano']})")
    print("=================================================")


# ---------------------------------------------------------------------
# Menu
# ---------------------------------------------------------------------
MENU = [
    ("Painel", painel),
    ("Biblioteca: ver todos os registros", biblioteca),
    ("Biblioteca: ver um registro completo", ver_registro),
    ("Novo registro", novo_registro),
    ("Ver etapas (cronograma)", listar_etapas),
    ("Mudar status de etapa", mudar_status),
    ("Nova etapa", nova_etapa),
    ("Ver membros", listar_membros),
    ("Cadastrar membro", novo_membro),
    ("Desligar membro", desligar),
    ("Emitir certificado", certificado),
]


def main():
    while True:
        print("\n===== GESTÃO DE CONHECIMENTO - BAJA SAE =====")
        for i, (nome, _) in enumerate(MENU, 1):
            print(f"{i:2} - {nome}")
        print(" 0 - Sair")
        print("(Em qualquer pergunta, Enter sem digitar nada volta ao menu.)")
        opcao = input("Escolha: ").strip()
        if opcao == "0":
            break
        if opcao.isdigit() and 1 <= int(opcao) <= len(MENU):
            print()
            try:
                MENU[int(opcao) - 1][1]()
            except Cancelado:
                print("\nCancelado. Nada foi alterado.")
                continue
            input("\nEnter para voltar ao menu...")
        else:
            print("Opção inválida.")


if __name__ == "__main__":
    main()
