-- =====================================================================
-- Sistema de Gestão de Conhecimento - Equipe Baja SAE
-- Script 01: criação das tabelas (DDL)
--  Ordem de execução: 01_tabelas.sql -> 02_regras.sql -> 03_dados.sql
-- =====================================================================

-- Apaga tudo antes de criar, para o script poder ser executado de novo
DROP VIEW IF EXISTS vw_biblioteca;
DROP TABLE IF EXISTS registro, etapa, temporada, subsistema, membro CASCADE;
DROP FUNCTION IF EXISTS valida_etapa, valida_responsavel, valida_desligamento, valida_registro CASCADE;

-- Membros da equipe (ativos e ex-membros)
CREATE TABLE membro (
    id_membro SERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    area VARCHAR(50) NOT NULL,
    ano_entrada INTEGER NOT NULL CHECK (ano_entrada >= 2000),
    situacao VARCHAR(20) NOT NULL DEFAULT 'Ativo' CHECK (situacao IN ('Ativo', 'Desligado')),
    data_desligamento DATE
);

-- Subsistemas do carro (suspensão, freio, powertrain...)
CREATE TABLE subsistema (
    id_subsistema SERIAL PRIMARY KEY,
    nome VARCHAR(50) NOT NULL UNIQUE
);

-- Temporadas (um protótipo por ano)
CREATE TABLE temporada (
    id_temporada SERIAL PRIMARY KEY,
    ano INTEGER NOT NULL UNIQUE,
    prototipo VARCHAR(50) NOT NULL
);

-- Etapas do cronograma do projeto (estilo Gantt)
-- id_etapa_anterior: etapa que precisa estar concluída antes desta começar
CREATE TABLE etapa (
    id_etapa SERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    id_subsistema INTEGER NOT NULL,
    id_temporada INTEGER NOT NULL,
    id_responsavel INTEGER NOT NULL,
    id_etapa_anterior INTEGER,
    data_inicio DATE NOT NULL,
    data_fim DATE NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'Pendente' CHECK (status IN ('Pendente', 'Em andamento', 'Concluída')),
    CHECK (data_fim >= data_inicio),
    FOREIGN KEY (id_subsistema) REFERENCES subsistema (id_subsistema),
    FOREIGN KEY (id_temporada) REFERENCES temporada (id_temporada),
    FOREIGN KEY (id_responsavel) REFERENCES membro (id_membro),
    FOREIGN KEY (id_etapa_anterior) REFERENCES etapa (id_etapa)
);

-- Registros de conhecimento (a "biblioteca" da equipe)
CREATE TABLE registro (
    id_registro SERIAL PRIMARY KEY,
    titulo VARCHAR(150) NOT NULL,
    tipo VARCHAR(30) NOT NULL CHECK (tipo IN ('Decisão de projeto', 'Problema', 'Aprendizado', 'Procedimento')),
    descricao TEXT NOT NULL,
    data_registro DATE NOT NULL DEFAULT CURRENT_DATE,
    id_autor INTEGER NOT NULL,
    id_etapa INTEGER NOT NULL,
    FOREIGN KEY (id_autor) REFERENCES membro (id_membro),
    FOREIGN KEY (id_etapa) REFERENCES etapa (id_etapa)
);
