-- =====================================================================
-- Script 03: dados iniciais de teste (DML)
-- Executar depois de 02_regras.sql
-- Os membros são os nomes da equipe (e-mails fictícios) e os registros
-- são resumos de documentos reais de gestão de conhecimento da equipe.
-- A ordem dos comandos respeita as regras de negócio (triggers):
--   1) etapas são criadas como 'Pendente'
--   2) os registros são feitos
--   3) só então as etapas avançam de status
--   4) por último, um membro é desligado
-- =====================================================================

INSERT INTO temporada (ano, prototipo) VALUES
    (2025, 'BJ-07'),
    (2026, 'BJ-08');

INSERT INTO subsistema (nome) VALUES
    ('Suspensão'),
    ('Freio'),
    ('Powertrain'),
    ('Estrutura'),
    ('Direção'),
    ('Elétrica'),
    ('Financeiro');

INSERT INTO membro (nome, email, area, ano_entrada) VALUES
    ('Kenji Mota Asaeda', 'kenji.asaeda@email.com', 'Suspensão', 2021),
    ('Mariana', 'mariana@email.com', 'Powertrain', 2022),
    ('Arthur Ogrizio Leite', 'arthur.leite@email.com', 'Suspensão', 2023),
    ('Júlia Monteiro Vieira Nogueira', 'julia.nogueira@email.com', 'Freio', 2023),
    ('Thiago Rodrigues', 'thiago.rodrigues@email.com', 'Elétrica', 2024),
    ('Giovanni Martinez Gasparetto', 'giovanni.gasparetto@email.com', 'Capitania', 2022),
    ('Kauã Ferreira Pires', 'kaua.pires@email.com', 'Estrutura', 2026),
    ('Karina Megumi Majima', 'karina.majima@email.com', 'Powertrain', 2025),
    ('Bruno Tagliarini', 'bruno.tagliarini@email.com', 'Estrutura', 2023),
    ('José Miguel Alves Silva', 'jose.silva@email.com', 'Direção', 2024),
    ('Ana Luiza', 'ana.luiza@email.com', 'Suspensão', 2024),
    ('Ana Serra', 'ana.serra@email.com', 'Direção', 2026),
    ('Alicia', 'alicia@email.com', 'Elétrica', 2022),
    ('Bruno Zago Rezende', 'bruno.rezende@email.com', 'Freio', 2026),
    ('Caio Alexandre da Silva Souza', 'caio.souza@email.com', 'Direção', 2026),
    ('Cauê', 'caue@email.com', 'Estrutura', 2026),
    ('Davi Pires Pedrinho', 'davi.pedrinho@email.com', 'Direção', 2025),
    ('Diego', 'diego@email.com', 'Direção', 2025),
    ('Everton', 'everton@email.com', 'Freio', 2022),
    ('Gabriel Ripper de Mendonça Furtado', 'gabriel.furtado@email.com', 'Direção', 2022),
    ('Gabriel Del Vechio', 'gabriel.vechio@email.com', 'Suspensão', 2024),
    ('Guilherme Marmirolli', 'guilherme.marmirolli@email.com', 'Suspensão', 2025),
    ('Henrique Craveiro D''Antônio', 'henrique.dantonio@email.com', 'Suspensão', 2025),
    ('Julio Constantino', 'julio.constantino@email.com', 'Elétrica', 2024),
    ('Júlio Luís Bueno Ponte', 'julio.ponte@email.com', 'Freio', 2025),
    ('Kauana', 'kauana@email.com', 'Powertrain', 2024),
    ('Laura', 'laura@email.com', 'Powertrain', 2025),
    ('Leo Gabriel', 'leo.gabriel@email.com', 'Elétrica', 2026),
    ('Lorena', 'lorena@email.com', 'Elétrica', 2022),
    ('Loressa Granço Martins', 'loressa.martins@email.com', 'Elétrica', 2024),
    ('Lucas Espindola de Oliveira', 'lucas.oliveira@email.com', 'Suspensão', 2026),
    ('Luis Felipe', 'luis.felipe@email.com', 'Direção', 2024),
    ('Lucas Henrique Fecchi Senhorini', 'lucas.senhorini@email.com', 'Powertrain', 2025),
    ('Luan', 'luan@email.com', 'Freio', 2026),
    ('Luis Felipe Vicente', 'luis.vicente@email.com', 'Powertrain', 2022),
    ('Luiz Henrique Stenico', 'luiz.stenico@email.com', 'Elétrica', 2024),
    ('Maria Eduarda', 'maria.eduarda@email.com', 'Powertrain', 2025),
    ('Matheus', 'matheus@email.com', 'Estrutura', 2022),
    ('Maria Eduarda', 'maria.eduarda2@email.com', 'Estrutura', 2026),
    ('Michelle', 'michelle@email.com', 'Direção', 2025),
    ('Murilo Alves Barbosa', 'murilo.barbosa@email.com', 'Suspensão', 2025),
    ('Otávio Seghessi Antonio', 'otavio.antonio@email.com', 'Direção', 2026),
    ('Pedro Augusto Lourenço de Oliveira', 'pedro.oliveira@email.com', 'Estrutura', 2025),
    ('Pedro Duarte Morrison', 'pedro.morrison@email.com', 'Direção', 2024),
    ('Pedro Lugli', 'pedro.lugli@email.com', 'Estrutura', 2026),
    ('Pedro Chogi', 'pedro.chogi@email.com', 'Estrutura', 2026),
    ('Theo', 'theo@email.com', 'Direção', 2022);

-- Etapas (todas começam como 'Pendente')
-- Temporada 2025 (BJ-07)
INSERT INTO etapa (nome, id_subsistema, id_temporada, id_responsavel, id_etapa_anterior, data_inicio, data_fim) VALUES
    ('Dimensionamento da manga dianteira', 1, 1, 1, NULL, '2025-03-03', '2025-04-25'),
    ('Dimensionamento dos cubos de roda', 1, 1, 3, 1, '2025-04-28', '2025-06-06');

-- Temporada 2026 (BJ-08)
INSERT INTO etapa (nome, id_subsistema, id_temporada, id_responsavel, id_etapa_anterior, data_inicio, data_fim) VALUES
    ('Planejamento financeiro da temporada', 7, 2, 6, NULL, '2026-02-02', '2026-03-27'),
    ('Geometria de direção Ackermann', 5, 2, 10, NULL, '2026-08-17', '2026-09-25'),
    ('Teste de temperatura do disco de freio', 2, 2, 4, NULL, '2026-09-21', '2026-10-30'),
    ('Fabricação da gaiola BJ-08', 4, 2, 7, NULL, '2026-09-01', '2026-12-18'),
    ('Ajuste de setup dos amortecedores', 1, 2, 3, NULL, '2026-09-14', '2026-12-11'),
    ('Redução de massa da CVT', 3, 2, 8, NULL, '2026-08-17', '2026-12-11'),
    ('Testes de dinamômetro da CVT', 3, 2, 2, 8, '2027-01-11', '2027-02-05'),
    ('Testes de frenagem BJ-08', 2, 2, 4, 5, '2027-01-18', '2027-02-12');

-- Registros de conhecimento (resumos dos documentos da equipe)
INSERT INTO registro (titulo, tipo, descricao, data_registro, id_autor, id_etapa) VALUES
    ('Dimensionamento da manga dianteira', 'Decisão de projeto',
     'A força veio de uma simulação no Simulink (modelo de 7 graus de liberdade) passando por uma lombada de 30 cm de raio, simplificada para uma carga alternada de 2.000 N. A manga é de alumínio 7075-T6, dimensionada para 40.000 ciclos com coeficiente de segurança desejado de 5. A análise foi feita no Ansys com contato rough entre manga e ponta de eixo e refinamento de malha até convergir (menos de 2%). Resultado: Nf = 6,3.',
     '2025-04-20', 1, 1),
    ('Dimensionamento dos cubos de roda', 'Decisão de projeto',
     'O caso crítico é a força centrípeta em curva, limitada pelo atrito do pneu. Foi considerado 65% do peso em um lado e distribuição 50/50, o que dá cerca de 600 N no contato do pneu. A análise estática foi feita no Ansys com a roda junto ao cubo (contato rough), comparando com Sn para 40.000 ciclos. Resultado: Nf = 5,1. No cubo traseiro, dividido em duas partes, o torque passa por um perfil K (Niemann, 1974) com diâmetro maior para compensar o furo.',
     '2025-06-02', 3, 2),
    ('Rotina do financeiro da equipe', 'Procedimento',
     'Tarefas do financeiro: divulgar e manter o programa Sócio Baja (PagSeguro, planilha de associados e brindes), verificar a conta bancária, levantar com os líderes o orçamento da próxima competição com 10% de margem, planejar eventos e patrocínios para arrecadar o que falta, manter atualizado o fluxo de caixa com as notas do grupo de compras e priorizar o pagamento de dívidas com ex-membros.',
     '2026-03-20', 6, 3),
    ('Geometria de direção Ackermann', 'Decisão de projeto',
     'A geometria Ackermann faz a roda interna esterçar mais na curva, melhorando a manobrabilidade, que era um problema do Meraki (carro de 2024). Foi escolhido front steer porque o diferencial ocupa o espaço atrás do eixo. A linha Ackermann sai do meio da bitola traseira e passa pelo pino mestre; o ponto do braço na manga segue os quadrantes de Milliken (3º quadrante para front steer). Também é preciso verificar a posição da cremalheira e o bumpsteer.',
     '2026-09-16', 10, 4),
    ('Teste de temperatura do disco de freio', 'Procedimento',
     'O teste levanta a curva de temperatura do disco para analisar o fading. Materiais: sensor infravermelho MLX90615, Arduino, protoboard, jumpers e notebook. O sensor é fixado na manga, paralelo ao disco, para reduzir erros de leitura. Em um percurso que simula a pista, com número de voltas e frenagens definido, os dados são coletados e depois tratados em tabelas e gráficos.',
     '2026-10-23', 4, 5);

-- Andamento das etapas (só funciona porque os registros já existem)
UPDATE etapa SET status = 'Concluída' WHERE id_etapa IN (1, 3, 4, 5);
UPDATE etapa SET status = 'Concluída' WHERE id_etapa = 2;
UPDATE etapa SET status = 'Em andamento' WHERE id_etapa IN (6, 7, 8);

-- Kenji registrou a etapa pela qual foi responsável, então pode ser desligado
UPDATE membro
SET situacao = 'Desligado', data_desligamento = '2026-05-15'
WHERE id_membro = 1;
