SISTEMA DE GESTÃO DE CONHECIMENTO - EQUIPE BAJA SAE

Projeto final de Tópicos em Bancos de Dados e Engenharia de Software (UFSCar).

Grupo: Giovanni Martinez Gasparetto (RA 800136), Kauã Ferreira Pires (RA 823507) e Kenji Assaeda (RA 801092).

O sistema serve para a equipe de Baja registrar o conhecimento de cada etapa do projeto do carro. Uma etapa só pode ser concluída se tiver registro, e um membro só pode ser desligado (e receber o certificado) se tiver registrado as etapas pelas quais foi responsável. Os registros ficam numa biblioteca para consulta.

Esta versão roda no terminal: um menu em Python conectado ao PostgreSQL.


AMBIENTE USADO

Testado no Windows 11 Home 25H2.

- PostgreSQL 16
- Python 3.12
- psycopg2-binary 2.9.13


COMO RODAR

Precisa ter o PostgreSQL e o Python instalados. Os comandos abaixo são no PowerShell.

1. Baixar o projeto. Escolha uma das duas opções.

Opção A, com o Git instalado:

```
git clone https://github.com/KauaPires11/Baja.git
cd Baja
```

Opção B, pelo navegador (sem Git):

- Abrir https://github.com/KauaPires11/Baja
- Clicar no botão verde Code e depois em Download ZIP
- Extrair o arquivo Baja-main.zip (botão direito, Extrair tudo)
- No PowerShell, entrar na pasta extraída, que é a que tem o README.md e as pastas app e sql. Se extraiu em Downloads, por exemplo:

```
cd Downloads\Baja-main\Baja-main
```

O Windows costuma criar uma pasta Baja-main dentro de outra com o mesmo nome. Se o comando acima der erro, tente cd Downloads\Baja-main.

Os próximos passos são iguais nas duas opções.

Se o PowerShell disser que o termo 'psql' não é reconhecido, rode antes o comando abaixo (troque 16 pela versão instalada, que é o nome da pasta em C:\Program Files\PostgreSQL). Ele vale só para a janela aberta.

```
$env:Path += ";C:\Program Files\PostgreSQL\16\bin"
```

2. Criar o banco (o psql pede a senha do usuário postgres, definida na instalação do PostgreSQL):

```
psql -U postgres -c "CREATE DATABASE baja;"
```

3. Rodar os scripts da pasta sql, nesta ordem:

```
$env:PGCLIENTENCODING="UTF8"
psql -U postgres -d baja -f sql\01_tabelas.sql
psql -U postgres -d baja -f sql\02_regras.sql
psql -U postgres -d baja -f sql\03_dados.sql
```

4. Instalar a biblioteca que conecta o Python ao PostgreSQL:

```
pip install -r app\requirements.txt
```

5. Abrir o sistema (ele pede a senha do PostgreSQL ao iniciar):

```
python app\main.py
```

No menu, digite o número da opção. Em qualquer pergunta, Enter sem digitar nada cancela e volta ao menu.


ESTRUTURA DO PROJETO

```
sql/01_tabelas.sql     criação das tabelas (DDL)
sql/02_regras.sql      triggers das regras de negócio e a view da biblioteca
sql/03_dados.sql       dados de teste (DML)
app/main.py            menu do sistema no terminal
app/db.py              conexão com o PostgreSQL
app/requirements.txt   biblioteca usada (psycopg2)
```


REGRAS DE NEGÓCIO (implementadas com triggers no banco)

- RN01: etapa só pode ser concluída se tiver pelo menos um registro.
- RN02: etapa só pode começar se a etapa da qual depende estiver concluída.
- RN03: nova etapa só pode ter como responsável um membro ativo.
- RN04: membro só pode ser desligado se tiver registro em cada etapa iniciada pela qual foi responsável.
- RN05: só membros ativos podem fazer registros.


TESTE RÁPIDO COM OS DADOS DE EXEMPLO

1. Opção 6 (Mudar status de etapa): etapa 7, Concluída. O sistema bloqueia (etapa sem registro).
2. Opção 6: etapa 9, Em andamento. O sistema bloqueia (a etapa anterior não terminou).
3. Opção 10 (Desligar membro): membro 3, Arthur. O sistema bloqueia.
4. Opção 4 (Novo registro): autor 3, etapa 7, preencher título, tipo e descrição.
5. Agora concluir a etapa 7 e desligar o Arthur funcionam, e a opção 11 emite o certificado dele.

Para voltar aos dados iniciais, rodar de novo os 3 scripts do passo 3.
