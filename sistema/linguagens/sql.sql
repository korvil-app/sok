-- S.O.K. em SQL — memória e registros do foco: sistema operacional que controla todas as IAs
CREATE TABLE IF NOT EXISTS registros (
  id INTEGER PRIMARY KEY,
  ia TEXT DEFAULT 'S.O.K.',
  descricao TEXT,
  criado_em TEXT DEFAULT CURRENT_TIMESTAMP
);
INSERT INTO registros (descricao) VALUES ('primeiro registro do S.O.K.');
SELECT * FROM registros WHERE ia = 'S.O.K.';
