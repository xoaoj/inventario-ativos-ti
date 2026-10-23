-- Consultas de exemplo (S3_19), executadas por: python -m exemplos.demo_banco

-- 1. SELECT com JOIN: vulnerabilidades abertas por ativo, da mais grave para a menos grave
SELECT a.nome, a.tipo, v.descricao, v.severidade
FROM vulnerabilidade v
JOIN ativo a ON a.id = v.ativo_id
WHERE v.status = 'aberta'
ORDER BY CASE v.severidade WHEN 'critica' THEN 1 WHEN 'alta' THEN 2 WHEN 'media' THEN 3 ELSE 4 END,
         a.nome;

-- 2. SELECT com GROUP BY: quantidade de vulnerabilidades por ativo (inclui quem tem zero)
SELECT a.nome, COUNT(v.id) AS total
FROM ativo a
LEFT JOIN vulnerabilidade v ON v.ativo_id = a.id
GROUP BY a.id
ORDER BY total DESC, a.nome;

-- 3. INSERT
INSERT INTO ativo (id, tipo, nome, responsavel, setor, descricao)
VALUES (5, 'APLICACAO_WEB', 'portal-rh', 'Diego', 'RH', 'Portal interno');

-- 4. UPDATE
UPDATE vulnerabilidade SET status = 'em tratamento' WHERE descricao = 'Senha padrão de fábrica';

-- 5. DELETE (as vulnerabilidades do ativo saem junto pelo ON DELETE CASCADE)
DELETE FROM ativo WHERE nome = 'nb-financeiro';

-- 6. Conferência final
SELECT a.nome, v.descricao, v.status
FROM ativo a
LEFT JOIN vulnerabilidade v ON v.ativo_id = a.id
ORDER BY a.id, v.id;
