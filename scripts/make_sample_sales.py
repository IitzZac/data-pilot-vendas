from pathlib import Path
import pandas as pd

Path("data").mkdir(exist_ok=True)
rows = [
    {"pedido_id": 101, "cliente_id": 1, "data": "2026-01-12", "categoria": "Eletronicos", "status": "concluido", "quantidade": 1, "preco_unitario": 1200.0},
    {"pedido_id": 102, "cliente_id": 2, "data": "2026-01-18", "categoria": "Livros", "status": "concluido", "quantidade": 2, "preco_unitario": 80.0},
    {"pedido_id": 103, "cliente_id": 1, "data": "2026-02-03", "categoria": "Eletronicos", "status": "cancelado", "quantidade": 1, "preco_unitario": 900.0},
    {"pedido_id": 104, "cliente_id": 3, "data": "2026-02-21", "categoria": "Casa", "status": "concluido", "quantidade": 4, "preco_unitario": 150.0},
    {"pedido_id": 104, "cliente_id": 3, "data": "2026-02-21", "categoria": "Casa", "status": "concluido", "quantidade": 4, "preco_unitario": 150.0},
]
pd.DataFrame(rows).to_csv("data/sales.csv", index=False)
print("data/sales.csv gerado.")