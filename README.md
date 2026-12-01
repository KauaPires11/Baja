SISTEMA DE GESTÃO DE CONHECIMENTO - EQUIPE BAJA SAE

Projeto final de Tópicos em Bancos de Dados e Engenharia de Software (UFSCar).

Grupo: Giovanni Martinez Gasparetto (RA 800136), Kauã Ferreira Pires (RA 823507) e Kenji Assaeda (RA 801092).

O sistema serve para a equipe de Baja registrar o conhecimento de cada etapa do projeto do carro. Uma etapa só pode ser concluída se tiver registro, e um membro só pode ser desligado (e receber o certificado) se tiver registrado as etapas pelas quais foi responsável. Os registros ficam numa biblioteca para consulta.


AMBIENTE USADO

Testado no Windows 11 Home 25H2.

- Docker Desktop 4.101.0 (com WSL 2)
- Docker Engine 29.10.1
- Docker Compose v5.8.1
- PostgreSQL 16 (imagem postgres:16)
- Python 3.12 (imagem python:3.12-slim)
- Flask 3.1.3
- psycopg2-binary 2.9.13


COMO RODAR

Não é preciso instalar PostgreSQL nem Python. Só precisa ter o Docker Desktop instalado e aberto.

1. Baixar o projeto:

```
git clone https://github.com/KauaPires11/Baja.git
cd Baja
```

2. Criar o arquivo de configuração, que guarda usuário e senha do banco:

```
copy .env.example .env
```

3. Subir o banco e o sistema. Na primeira vez, o banco é criado sozinho rodando os scripts da pasta sql nesta ordem: 01_tabelas.sql, 02_regras.sql e 03_dados.sql.

```
docker compose up -d --build
```

4. Abrir no navegador: http://localhost:5000

Outros comandos:

```
docker compose logs -f app     ver os logs do sistema
docker compose logs -f db      ver os logs do banco
docker compose down            parar (os dados ficam salvos)
docker compose down -v         parar e apagar os dados
```


ESTRUTURA DO PROJETO

```
sql/01_tabelas.sql     criação das tabelas (DDL)
sql/02_regras.sql      triggers das regras de negócio e a view da biblioteca
sql/03_dados.sql       dados de teste (DML)
app/                   aplicação em Python (Flask), telas e Dockerfile
docker-compose.yml     sobe o banco e a aplicação juntos
.env.example           modelo das configurações
docs/                  documentação em PDF e fontes dos diagramas
```


REGRAS DE NEGÓCIO (implementadas com triggers no banco)

- RN01: etapa só pode ser concluída se tiver pelo menos um registro.
- RN02: etapa só pode começar se a etapa da qual depende estiver concluída.
- RN03: nova etapa só pode ter como responsável um membro ativo.
- RN04: membro só pode ser desligado se tiver registro em cada etapa iniciada pela qual foi responsável.
- RN05: só membros ativos podem fazer registros.


TESTE RÁPIDO COM OS DADOS DE EXEMPLO

1. Cronograma, temporada 2026: clicar em Concluir em "Ajuste de setup dos amortecedores". O sistema bloqueia (etapa sem registro).
2. Clicar em Iniciar em "Testes de dinamômetro da CVT". O sistema bloqueia (a etapa anterior não terminou).
3. Membros: clicar em Desligar no Arthur Ogrizio Leite. O sistema bloqueia.
4. Voltar ao Cronograma, clicar em Registrar na etapa do Arthur e salvar um registro com ele como autor.
5. Agora Concluir a etapa e Desligar o Arthur funcionam, e o certificado dele fica disponível.

Para voltar aos dados iniciais: `docker compose down -v` e depois `docker compose up -d`.
