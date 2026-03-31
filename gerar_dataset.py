import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

np.random.seed(42)
random.seed(42)

n_clientes = 200

nomes = [
    "Ana Silva", "Bruno Costa", "Carlos Lima", "Diana Souza", "Eduardo Pereira",
    "Fernanda Rocha", "Gabriel Martins", "Helena Alves", "Igor Ferreira", "Julia Santos",
    "Leonardo Nunes", "Mariana Oliveira", "Nicolas Carvalho", "Olivia Mendes", "Paulo Ribeiro",
    "Queila Barbosa", "Rafael Gomes", "Sabrina Torres", "Thiago Araújo", "Vanessa Pinto"
]

clientes = pd.DataFrame({
    "cliente_id": range(1, n_clientes + 1),
    "nome": [random.choice(nomes) + f" {i}" for i in range(1, n_clientes + 1)],
    "cpf": [f"{random.randint(100,999)}.{random.randint(100,999)}.{random.randint(100,999)}-{random.randint(10,99)}" for _ in range(n_clientes)],
    "cidade": np.random.choice(["Belo Horizonte", "São Paulo", "Rio de Janeiro", "Curitiba", "Brasília"], n_clientes),
    "renda_mensal": np.random.choice([1500, 2000, 2500, 3000, 4000, 5000, 7000, 10000], n_clientes),
    "data_cadastro": [
        (datetime(2020, 1, 1) + timedelta(days=random.randint(0, 1000))).strftime("%Y-%m-%d")
        for _ in range(n_clientes)
    ]
})

n_contratos = 350
contratos = pd.DataFrame({
    "contrato_id": range(1, n_contratos + 1),
    "cliente_id": np.random.randint(1, n_clientes + 1, n_contratos),
    "valor_contrato": np.random.choice([500, 1000, 1500, 2000, 3000, 5000, 8000], n_contratos),
    "parcelas": np.random.choice([6, 12, 18, 24, 36], n_contratos),
    "data_inicio": [
        (datetime(2021, 1, 1) + timedelta(days=random.randint(0, 900))).strftime("%Y-%m-%d")
        for _ in range(n_contratos)
    ],
    "status": np.random.choice(["ativo", "quitado", "cancelado"], n_contratos, p=[0.5, 0.35, 0.15])
})

n_pagamentos = 800
status_pag = np.random.choice(["pago", "atrasado", "inadimplente", "pendente"], n_pagamentos, p=[0.55, 0.20, 0.15, 0.10])
pagamentos = pd.DataFrame({
    "pagamento_id": range(1, n_pagamentos + 1),
    "contrato_id": np.random.randint(1, n_contratos + 1, n_pagamentos),
    "valor_parcela": np.random.choice([100, 150, 200, 300, 400, 500], n_pagamentos),
    "data_vencimento": [
        (datetime(2022, 1, 1) + timedelta(days=random.randint(0, 730))).strftime("%Y-%m-%d")
        for _ in range(n_pagamentos)
    ],
    "data_pagamento": [
        (datetime(2022, 1, 1) + timedelta(days=random.randint(0, 760))).strftime("%Y-%m-%d")
        if s in ["pago", "atrasado"] else None
        for s in status_pag
    ],
    "status": status_pag,
    "dias_atraso": [
        random.randint(1, 90) if s in ["atrasado", "inadimplente"] else 0
        for s in status_pag
    ]
})

clientes.to_csv("/home/claude/inadimplencia/data/clientes.csv", index=False)
contratos.to_csv("/home/claude/inadimplencia/data/contratos.csv", index=False)
pagamentos.to_csv("/home/claude/inadimplencia/data/pagamentos.csv", index=False)

print("✅ Datasets gerados com sucesso!")
print(f"   clientes.csv     → {len(clientes)} registros")
print(f"   contratos.csv    → {len(contratos)} registros")
print(f"   pagamentos.csv   → {len(pagamentos)} registros")
