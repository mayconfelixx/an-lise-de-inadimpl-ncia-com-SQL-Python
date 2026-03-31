"""
========================================================
ANÁLISE DE INADIMPLÊNCIA — SQL + Python
Autor: Maycon Félix
Descrição: Executa queries SQL em banco SQLite gerado
           a partir dos CSVs e visualiza os resultados
           com Pandas e Matplotlib.
========================================================
"""

import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import os

# ── Configurações visuais ──────────────────────────────
plt.rcParams.update({
    "figure.facecolor": "#f9f9f9",
    "axes.facecolor": "#f9f9f9",
    "axes.grid": True,
    "grid.color": "#dddddd",
    "font.family": "DejaVu Sans",
    "axes.spines.top": False,
    "axes.spines.right": False,
})

AZUL   = "#2563EB"
VERDE  = "#16A34A"
LARANJA= "#EA580C"
CINZA  = "#6B7280"
CORES_STATUS = {
    "pago":        "#16A34A",
    "pendente":    "#CA8A04",
    "atrasado":    "#EA580C",
    "inadimplente":"#DC2626",
}

os.makedirs("outputs", exist_ok=True)

# ── 1. Carregar CSVs e criar banco SQLite em memória ───
print("📂 Carregando dados...")
clientes  = pd.read_csv("data/clientes.csv")
contratos = pd.read_csv("data/contratos.csv")
pagamentos= pd.read_csv("data/pagamentos.csv")

conn = sqlite3.connect(":memory:")
clientes.to_sql("clientes",   conn, index=False, if_exists="replace")
contratos.to_sql("contratos", conn, index=False, if_exists="replace")
pagamentos.to_sql("pagamentos",conn,index=False, if_exists="replace")
print("✅ Banco SQLite criado em memória.\n")


# ══════════════════════════════════════════════════════
# ANÁLISE 1 — Distribuição geral de status de pagamentos
# ══════════════════════════════════════════════════════
print("📊 Análise 1: Distribuição de status de pagamentos")

query1 = """
SELECT
    status,
    COUNT(*) AS total,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM pagamentos), 2) AS percentual
FROM pagamentos
GROUP BY status
ORDER BY total DESC
"""
df1 = pd.read_sql(query1, conn)
print(df1.to_string(index=False))

fig, ax = plt.subplots(figsize=(8, 5))
cores = [CORES_STATUS.get(s, CINZA) for s in df1["status"]]
bars = ax.bar(df1["status"], df1["total"], color=cores, width=0.55, zorder=3)
ax.bar_label(bars, labels=[f"{v}\n({p}%)" for v, p in zip(df1["total"], df1["percentual"])],
             padding=4, fontsize=10, fontweight="bold")
ax.set_title("Distribuição de Pagamentos por Status", fontsize=14, fontweight="bold", pad=15)
ax.set_xlabel("Status")
ax.set_ylabel("Quantidade de Pagamentos")
ax.set_ylim(0, df1["total"].max() * 1.2)
plt.tight_layout()
plt.savefig("outputs/01_distribuicao_status.png", dpi=150)
plt.close()
print("   → Salvo: outputs/01_distribuicao_status.png\n")


# ══════════════════════════════════════════════════════
# ANÁLISE 2 — Taxa de inadimplência por cidade
# ══════════════════════════════════════════════════════
print("📊 Análise 2: Inadimplência por cidade")

query2 = """
SELECT
    c.cidade,
    COUNT(p.pagamento_id) AS total_pagamentos,
    SUM(CASE WHEN p.status IN ('atrasado','inadimplente') THEN 1 ELSE 0 END) AS inadimplentes,
    ROUND(
        SUM(CASE WHEN p.status IN ('atrasado','inadimplente') THEN 1 ELSE 0 END) * 100.0 / COUNT(p.pagamento_id),
        2
    ) AS taxa_pct
FROM pagamentos p
JOIN contratos ct ON p.contrato_id = ct.contrato_id
JOIN clientes c ON ct.cliente_id = c.cliente_id
GROUP BY c.cidade
ORDER BY taxa_pct DESC
"""
df2 = pd.read_sql(query2, conn)
print(df2.to_string(index=False))

fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.barh(df2["cidade"], df2["taxa_pct"], color=LARANJA, height=0.55, zorder=3)
ax.bar_label(bars, labels=[f"{v}%" for v in df2["taxa_pct"]], padding=4, fontsize=10, fontweight="bold")
ax.set_title("Taxa de Inadimplência por Cidade (%)", fontsize=14, fontweight="bold", pad=15)
ax.set_xlabel("Taxa de Inadimplência (%)")
ax.set_xlim(0, df2["taxa_pct"].max() * 1.25)
ax.invert_yaxis()
plt.tight_layout()
plt.savefig("outputs/02_inadimplencia_cidade.png", dpi=150)
plt.close()
print("   → Salvo: outputs/02_inadimplencia_cidade.png\n")


# ══════════════════════════════════════════════════════
# ANÁLISE 3 — Inadimplência por faixa de renda
# ══════════════════════════════════════════════════════
print("📊 Análise 3: Inadimplência por faixa de renda")

query3 = """
SELECT
    CASE
        WHEN c.renda_mensal <= 2000 THEN 'Até R$2.000'
        WHEN c.renda_mensal <= 4000 THEN 'R$2.001–R$4.000'
        WHEN c.renda_mensal <= 7000 THEN 'R$4.001–R$7.000'
        ELSE 'Acima de R$7.000'
    END AS faixa_renda,
    COUNT(p.pagamento_id) AS total,
    SUM(CASE WHEN p.status IN ('atrasado','inadimplente') THEN 1 ELSE 0 END) AS inadimplentes,
    ROUND(
        SUM(CASE WHEN p.status IN ('atrasado','inadimplente') THEN 1 ELSE 0 END) * 100.0 / COUNT(p.pagamento_id),
        2
    ) AS taxa_pct
FROM pagamentos p
JOIN contratos ct ON p.contrato_id = ct.contrato_id
JOIN clientes c ON ct.cliente_id = c.cliente_id
GROUP BY faixa_renda
ORDER BY taxa_pct DESC
"""
df3 = pd.read_sql(query3, conn)
print(df3.to_string(index=False))

fig, ax = plt.subplots(figsize=(9, 5))
cores3 = [AZUL if i > 0 else LARANJA for i in range(len(df3))]
bars = ax.bar(df3["faixa_renda"], df3["taxa_pct"], color=cores3, width=0.55, zorder=3)
ax.bar_label(bars, labels=[f"{v}%" for v in df3["taxa_pct"]], padding=4, fontsize=10, fontweight="bold")
ax.set_title("Taxa de Inadimplência por Faixa de Renda", fontsize=14, fontweight="bold", pad=15)
ax.set_ylabel("Taxa de Inadimplência (%)")
ax.set_ylim(0, df3["taxa_pct"].max() * 1.25)
plt.xticks(rotation=10)
plt.tight_layout()
plt.savefig("outputs/03_inadimplencia_renda.png", dpi=150)
plt.close()
print("   → Salvo: outputs/03_inadimplencia_renda.png\n")


# ══════════════════════════════════════════════════════
# ANÁLISE 4 — Evolução mensal da inadimplência
# ══════════════════════════════════════════════════════
print("📊 Análise 4: Evolução mensal da inadimplência")

query4 = """
SELECT
    SUBSTR(data_vencimento, 1, 7) AS mes,
    COUNT(*) AS total,
    SUM(CASE WHEN status IN ('atrasado','inadimplente') THEN 1 ELSE 0 END) AS inadimplentes,
    ROUND(
        SUM(CASE WHEN status IN ('atrasado','inadimplente') THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        2
    ) AS taxa_pct
FROM pagamentos
GROUP BY mes
ORDER BY mes
"""
df4 = pd.read_sql(query4, conn)

fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(df4["mes"], df4["taxa_pct"], color=LARANJA, linewidth=2.5, marker="o", markersize=5, zorder=3)
ax.fill_between(df4["mes"], df4["taxa_pct"], alpha=0.15, color=LARANJA)
ax.set_title("Evolução Mensal da Taxa de Inadimplência", fontsize=14, fontweight="bold", pad=15)
ax.set_ylabel("Taxa de Inadimplência (%)")
ax.set_xlabel("Mês")
plt.xticks(rotation=45, ha="right", fontsize=8)
plt.tight_layout()
plt.savefig("outputs/04_evolucao_mensal.png", dpi=150)
plt.close()
print("   → Salvo: outputs/04_evolucao_mensal.png\n")


# ══════════════════════════════════════════════════════
# ANÁLISE 5 — Top 10 clientes com maior valor em atraso
# ══════════════════════════════════════════════════════
print("📊 Análise 5: Top 10 clientes por valor em atraso")

query5 = """
SELECT
    c.nome,
    c.cidade,
    COUNT(p.pagamento_id) AS parcelas_atraso,
    SUM(p.valor_parcela) AS valor_total
FROM pagamentos p
JOIN contratos ct ON p.contrato_id = ct.contrato_id
JOIN clientes c ON ct.cliente_id = c.cliente_id
WHERE p.status IN ('atrasado','inadimplente')
GROUP BY c.cliente_id, c.nome, c.cidade
ORDER BY valor_total DESC
LIMIT 10
"""
df5 = pd.read_sql(query5, conn)
print(df5.to_string(index=False))

fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.barh(df5["nome"], df5["valor_total"], color=AZUL, height=0.6, zorder=3)
ax.bar_label(bars, labels=[f"R${v:,.0f}" for v in df5["valor_total"]], padding=4, fontsize=9, fontweight="bold")
ax.set_title("Top 10 Clientes — Maior Valor em Atraso", fontsize=14, fontweight="bold", pad=15)
ax.set_xlabel("Valor Total em Atraso (R$)")
ax.set_xlim(0, df5["valor_total"].max() * 1.3)
ax.invert_yaxis()
plt.tight_layout()
plt.savefig("outputs/05_top10_clientes.png", dpi=150)
plt.close()
print("   → Salvo: outputs/05_top10_clientes.png\n")

conn.close()
print("=" * 50)
print("✅ Análise concluída! Gráficos salvos em /outputs")
print("=" * 50)
