-- =====================================================================
-- Script 02: regras de negócio (triggers) e visão da biblioteca
-- Executar depois de 01_tabelas.sql
-- =====================================================================

-- ---------------------------------------------------------------------
-- RN01 e RN02: regras de andamento das etapas do cronograma
--   RN01: uma etapa só pode ser concluída se tiver pelo menos um registro
--   RN02: uma etapa só pode começar (ou ser concluída) se a etapa
--         anterior já estiver concluída
-- ---------------------------------------------------------------------
CREATE FUNCTION valida_etapa() RETURNS TRIGGER AS $$
BEGIN
    IF NEW.status = 'Concluída' AND NOT EXISTS (
        SELECT 1 FROM registro r WHERE r.id_etapa = NEW.id_etapa
    ) THEN
        RAISE EXCEPTION 'A etapa só pode ser concluída depois que alguém fizer pelo menos um registro de conhecimento nela.';
    END IF;

    IF NEW.status IN ('Em andamento', 'Concluída') AND EXISTS (
        SELECT 1 FROM etapa e
        WHERE e.id_etapa = NEW.id_etapa_anterior AND e.status <> 'Concluída'
    ) THEN
        RAISE EXCEPTION 'A etapa anterior precisa estar concluída antes de começar esta etapa.';
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_etapa_insert
BEFORE INSERT ON etapa
FOR EACH ROW
EXECUTE FUNCTION valida_etapa();

CREATE TRIGGER trg_etapa_update
BEFORE UPDATE ON etapa
FOR EACH ROW
EXECUTE FUNCTION valida_etapa();

-- ---------------------------------------------------------------------
-- RN03: uma nova etapa só pode ter como responsável um membro ativo
-- (verificada só na criação, para que etapas antigas de quem já saiu
-- continuem podendo avançar)
-- ---------------------------------------------------------------------
CREATE FUNCTION valida_responsavel() RETURNS TRIGGER AS $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM membro m
        WHERE m.id_membro = NEW.id_responsavel AND m.situacao = 'Desligado'
    ) THEN
        RAISE EXCEPTION 'O responsável pela etapa precisa ser um membro ativo.';
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_etapa_responsavel
BEFORE INSERT ON etapa
FOR EACH ROW
EXECUTE FUNCTION valida_responsavel();

-- ---------------------------------------------------------------------
-- RN04: um membro só pode ser desligado (e receber o certificado) se
--       tiver feito pelo menos um registro em cada etapa iniciada
--       (em andamento ou concluída) pela qual foi responsável
-- ---------------------------------------------------------------------
CREATE FUNCTION valida_desligamento() RETURNS TRIGGER AS $$
BEGIN
    IF NEW.situacao = 'Desligado' AND OLD.situacao = 'Ativo' AND EXISTS (
        SELECT 1 FROM etapa e
        WHERE e.id_responsavel = NEW.id_membro
          AND e.status <> 'Pendente'
          AND NOT EXISTS (
              SELECT 1 FROM registro r
              WHERE r.id_etapa = e.id_etapa AND r.id_autor = NEW.id_membro
          )
    ) THEN
        RAISE EXCEPTION 'Desligamento bloqueado: o membro ainda tem etapas sob sua responsabilidade sem registro de conhecimento.';
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_membro_desligamento
BEFORE UPDATE ON membro
FOR EACH ROW
EXECUTE FUNCTION valida_desligamento();

-- ---------------------------------------------------------------------
-- RN05: só membros ativos podem fazer registros
-- ---------------------------------------------------------------------
CREATE FUNCTION valida_registro() RETURNS TRIGGER AS $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM membro m
        WHERE m.id_membro = NEW.id_autor AND m.situacao = 'Desligado'
    ) THEN
        RAISE EXCEPTION 'Apenas membros ativos podem fazer registros.';
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_registro_insert
BEFORE INSERT ON registro
FOR EACH ROW
EXECUTE FUNCTION valida_registro();

-- ---------------------------------------------------------------------
-- Visão da biblioteca: junta o registro com autor, etapa, subsistema
-- e temporada, para facilitar as consultas da aplicação
-- ---------------------------------------------------------------------
CREATE VIEW vw_biblioteca AS
SELECT r.id_registro,
       r.titulo,
       r.tipo,
       r.descricao,
       r.data_registro,
       m.nome AS autor,
       e.nome AS etapa,
       s.nome AS subsistema,
       t.ano,
       t.prototipo
FROM registro AS r
INNER JOIN membro AS m ON r.id_autor = m.id_membro
INNER JOIN etapa AS e ON r.id_etapa = e.id_etapa
INNER JOIN subsistema AS s ON e.id_subsistema = s.id_subsistema
INNER JOIN temporada AS t ON e.id_temporada = t.id_temporada;
