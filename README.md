# 📊 Análise de Inadimplência — SQL + Python

Projeto de análise de dados focado na identificação de padrões de inadimplência em dados financeiros fictícios. Utiliza **SQL** para extração e cruzamento de dados e **Python (Pandas + Matplotlib)** para tratamento e visualização dos resultados.

---

## 🎯 Objetivo

Simular um cenário real de análise financeira, identificando:
- Taxa geral de inadimplência
- Padrões por cidade e faixa de renda
- Evolução temporal da inadimplência
- Clientes com maior exposição ao risco

---

## 🗂️ Estrutura do Projeto

```
inadimplencia/
│
├── data/
│   ├── gerar_dataset.py        # Script para geração dos dados fictícios
│   ├── clientes.csv            # 200 clientes
│   ├── contratos.csv           # 350 contratos
│   └── pagamentos.csv          # 800 pagamentos
│
├── sql/
│   └── queries_inadimplencia.sql  # 7 queries comentadas
│
├── outputs/                    # Gráficos gerados
│   ├── 01_distribuicao_status.png
│   ├── 02_inadimplencia_cidade.png
│   ├── 03_inadimplencia_renda.png
│   ├── 04_evolucao_mensal.png
│   └── 05_top10_clientes.png
│
├── analise_inadimplencia.py    # Script principal de análise
└── README.md
```

---

## 🛠️ Tecnologias Utilizadas

| Tecnologia | Uso |
|---|---|
| Python 3.x | Linguagem principal |
| Pandas | Leitura de CSVs, manipulação de dados |
| SQLite3 | Banco relacional em memória |
| Matplotlib | Visualização dos resultados |
| SQL | Queries com JOINs, GROUP BY, CASE WHEN, subqueries |

---

## 📈 Análises Realizadas

### 1. Distribuição de Status de Pagamentos
Visão geral de quantos pagamentos estão pagos, atrasados, inadimplentes ou pendentes.

### 2. Taxa de Inadimplência por Cidade
Cruzamento entre pagamentos, contratos e clientes para identificar as cidades com maior risco.

### 3. Inadimplência por Faixa de Renda
Segmentação por faixa de renda usando `CASE WHEN` para identificar perfis de risco.

### 4. Evolução Mensal da Inadimplência
Análise temporal agrupada por mês de vencimento para detectar tendências.

### 5. Top 10 Clientes com Maior Valor em Atraso
Ranking dos clientes com maior exposição financeira em atraso.

---

## ▶️ Como Executar

**1. Clone o repositório**
```bash
git clone https://github.com/seu-usuario/analise-inadimplencia.git
cd analise-inadimplencia
```

**2. Instale as dependências**
```bash
pip install pandas matplotlib
```

**3. Gere os dados (opcional — CSVs já incluídos)**
```bash
python data/gerar_dataset.py
```

**4. Execute a análise**
```bash
python analise_inadimplencia.py
```

Os gráficos serão salvos automaticamente na pasta `outputs/`.

---

## 🔍 Exemplo de Query

```sql
-- Inadimplência por cidade com JOIN entre 3 tabelas
SELECT
    c.cidade,
    COUNT(p.pagamento_id) AS total_pagamentos,
    ROUND(
        SUM(CASE WHEN p.status IN ('atrasado','inadimplente') THEN 1 ELSE 0 END) * 100.0
        / COUNT(p.pagamento_id), 2
    ) AS taxa_inadimplencia_pct
FROM pagamentos p
JOIN contratos ct ON p.contrato_id = ct.contrato_id
JOIN clientes c ON ct.cliente_id = c.cliente_id
GROUP BY c.cidade
ORDER BY taxa_inadimplencia_pct DESC;
```

---

## 👤 Autor

**Maycon Félix**  
Estudante de Análise e Desenvolvimento de Sistemas | Aspirante a Analista de Dados Jr  
[LinkedIn](https://linkedin.com/in/mayconfelix) • [GitHub](https://github.com/mayconfelixx)

---

> 💡 *Os dados utilizados neste projeto são 100% fictícios, gerados com Python para fins de estudo e portfólio.*
