-- ============================================================
-- ANÁLISE DE INADIMPLÊNCIA — QUERIES SQL
-- Projeto: Análise de Inadimplência com SQL + Python
-- Autor: Maycon Félix
-- Banco: SQLite (compatível com MySQL/PostgreSQL com ajustes mínimos)
-- ============================================================


-- ============================================================
-- 1. VISÃO GERAL DOS PAGAMENTOS
-- Conta quantos pagamentos existem por status
-- ============================================================
SELECT
    status,
    COUNT(*) AS total_pagamentos,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM pagamentos), 2) AS percentual
FROM pagamentos
GROUP BY status
ORDER BY total_pagamentos DESC;


-- ============================================================
-- 2. TAXA DE INADIMPLÊNCIA GERAL
-- Considera inadimplentes: status 'atrasado' ou 'inadimplente'
-- ============================================================
SELECT
    COUNT(*) AS total_pagamentos,
    SUM(CASE WHEN status IN ('atrasado', 'inadimplente') THEN 1 ELSE 0 END) AS total_inadimplentes,
    ROUND(
        SUM(CASE WHEN status IN ('atrasado', 'inadimplente') THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        2
    ) AS taxa_inadimplencia_pct
FROM pagamentos;


-- ============================================================
-- 3. INADIMPLÊNCIA POR CIDADE
-- JOIN entre pagamentos → contratos → clientes
-- Agrupa por cidade e calcula taxa local
-- ============================================================
SELECT
    c.cidade,
    COUNT(p.pagamento_id) AS total_pagamentos,
    SUM(CASE WHEN p.status IN ('atrasado', 'inadimplente') THEN 1 ELSE 0 END) AS inadimplentes,
    ROUND(
        SUM(CASE WHEN p.status IN ('atrasado', 'inadimplente') THEN 1 ELSE 0 END) * 100.0 / COUNT(p.pagamento_id),
        2
    ) AS taxa_inadimplencia_pct
FROM pagamentos p
JOIN contratos ct ON p.contrato_id = ct.contrato_id
JOIN clientes c ON ct.cliente_id = c.cliente_id
GROUP BY c.cidade
ORDER BY taxa_inadimplencia_pct DESC;


-- ============================================================
-- 4. INADIMPLÊNCIA POR FAIXA DE RENDA
-- Classifica clientes em faixas e cruza com status de pagamento
-- ============================================================
SELECT
    CASE
        WHEN c.renda_mensal <= 2000 THEN 'Até R$2.000'
        WHEN c.renda_mensal <= 4000 THEN 'R$2.001 - R$4.000'
        WHEN c.renda_mensal <= 7000 THEN 'R$4.001 - R$7.000'
        ELSE 'Acima de R$7.000'
    END AS faixa_renda,
    COUNT(p.pagamento_id) AS total_pagamentos,
    SUM(CASE WHEN p.status IN ('atrasado', 'inadimplente') THEN 1 ELSE 0 END) AS inadimplentes,
    ROUND(
        SUM(CASE WHEN p.status IN ('atrasado', 'inadimplente') THEN 1 ELSE 0 END) * 100.0 / COUNT(p.pagamento_id),
        2
    ) AS taxa_inadimplencia_pct
FROM pagamentos p
JOIN contratos ct ON p.contrato_id = ct.contrato_id
JOIN clientes c ON ct.cliente_id = c.cliente_id
GROUP BY faixa_renda
ORDER BY taxa_inadimplencia_pct DESC;


-- ============================================================
-- 5. MÉDIA DE DIAS DE ATRASO POR CIDADE
-- Apenas pagamentos com atraso > 0
-- ============================================================
SELECT
    c.cidade,
    ROUND(AVG(p.dias_atraso), 1) AS media_dias_atraso,
    MAX(p.dias_atraso) AS maior_atraso
FROM pagamentos p
JOIN contratos ct ON p.contrato_id = ct.contrato_id
JOIN clientes c ON ct.cliente_id = c.cliente_id
WHERE p.dias_atraso > 0
GROUP BY c.cidade
ORDER BY media_dias_atraso DESC;


-- ============================================================
-- 6. EVOLUÇÃO MENSAL DA INADIMPLÊNCIA
-- Agrupa por mês de vencimento para ver tendência temporal
-- ============================================================
SELECT
    SUBSTR(data_vencimento, 1, 7) AS mes_vencimento,
    COUNT(*) AS total_pagamentos,
    SUM(CASE WHEN status IN ('atrasado', 'inadimplente') THEN 1 ELSE 0 END) AS inadimplentes,
    ROUND(
        SUM(CASE WHEN status IN ('atrasado', 'inadimplente') THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        2
    ) AS taxa_inadimplencia_pct
FROM pagamentos
GROUP BY mes_vencimento
ORDER BY mes_vencimento;


-- ============================================================
-- 7. TOP 10 CLIENTES COM MAIOR VALOR EM ATRASO
-- Soma o valor das parcelas inadimplentes por cliente
-- ============================================================
SELECT
    c.cliente_id,
    c.nome,
    c.cidade,
    COUNT(p.pagamento_id) AS parcelas_em_atraso,
    SUM(p.valor_parcela) AS valor_total_em_atraso
FROM pagamentos p
JOIN contratos ct ON p.contrato_id = ct.contrato_id
JOIN clientes c ON ct.cliente_id = c.cliente_id
WHERE p.status IN ('atrasado', 'inadimplente')
GROUP BY c.cliente_id, c.nome, c.cidade
ORDER BY valor_total_em_atraso DESC
LIMIT 10;
