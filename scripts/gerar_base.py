"""Gera a base bruta fictícia de pedidos (com sujeiras intencionais).

A base simula a exportação de um sistema de vendas: 12 meses de 2026,
com crescimento ao longo do ano, e os problemas típicos de dado bruto:
linhas duplicadas, canal escrito de jeitos diferentes, preços inválidos
e datas fora do período. É essa sujeira que o pipeline limpa.

Uso: python scripts/gerar_base.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
SAIDA = BASE / "dados" / "pedidos_brutos.csv"

PRODUTOS = [
    ("Notebook", "Eletrônicos", 2899.90),
    ("Monitor 24pol", "Eletrônicos", 899.90),
    ("Teclado mecânico", "Eletrônicos", 349.90),
    ("Mouse sem fio", "Eletrônicos", 129.90),
    ("Cadeira de escritório", "Casa e Escritório", 1149.90),
    ("Mesa de escritório", "Casa e Escritório", 899.90),
    ("Luminária LED", "Casa e Escritório", 119.90),
    ("Tênis de corrida", "Esporte", 399.90),
    ("Mochila", "Esporte", 219.90),
    ("Garrafa térmica", "Esporte", 89.90),
    ("Kit skincare", "Beleza", 149.90),
    ("Perfume 100ml", "Beleza", 259.90),
    ("Caderno pautado", "Papelaria", 34.90),
    ("Caneta esferográfica (cx)", "Papelaria", 24.90),
]
PESOS = [10, 9, 6, 7, 7, 6, 5, 8, 6, 6, 6, 5, 5, 4]
REGIOES = {
    "Sudeste": ["São Paulo", "Campinas", "Belo Horizonte"],
    "Nordeste": ["Salvador", "Recife", "Fortaleza"],
    "Sul": ["Curitiba", "Porto Alegre"],
    "Centro-Oeste": ["Brasília", "Goiânia"],
    "Norte": ["Manaus", "Belém"],
}
CANAIS_SUJOS = ["Online", "online", "ONLINE", "Loja física", "loja fisica", "Loja Física"]


def main() -> None:
    rng = np.random.default_rng(7)
    linhas = []
    pedido_id = 1
    regioes = list(REGIOES)
    for mes in range(1, 13):
        qtd_mes = int(68 + mes * 3 + rng.integers(-6, 7))  # tendência de crescimento
        for _ in range(qtd_mes):
            produto, categoria, preco = PRODUTOS[rng.choice(len(PRODUTOS), p=np.array(PESOS) / sum(PESOS))]
            regiao = regioes[rng.integers(len(regioes))]
            cidade = REGIOES[regiao][rng.integers(len(REGIOES[regiao]))]
            dia = int(rng.integers(1, 29))
            linhas.append(
                {
                    "pedido_id": pedido_id,
                    "data": f"2026-{mes:02d}-{dia:02d}",
                    "produto": produto,
                    "categoria": categoria,
                    "quantidade": int(rng.integers(1, 6)),
                    "preco_unitario": preco,
                    "regiao": regiao,
                    "cidade": cidade,
                    "canal": CANAIS_SUJOS[rng.integers(len(CANAIS_SUJOS))],
                }
            )
            pedido_id += 1

    df = pd.DataFrame(linhas)

    # Sujeiras intencionais (o pipeline precisa detectar e tratar)
    df = pd.concat([df, df.sample(6, random_state=1)], ignore_index=True)  # duplicados
    idx_preco = df.sample(4, random_state=2).index
    df.loc[idx_preco, "preco_unitario"] = [0, -10.0, 0, -1.0]  # preços inválidos
    idx_data = df.sample(3, random_state=3).index
    df.loc[idx_data, "data"] = ["2025-11-15", "2027-01-10", "2025-12-31"]  # fora de 2026
    df = df.sample(frac=1, random_state=4).reset_index(drop=True)  # embaralha

    SAIDA.parent.mkdir(exist_ok=True)
    df.to_csv(SAIDA, index=False)
    print(f"Base bruta gerada: {len(df)} linhas em {SAIDA}")


if __name__ == "__main__":
    main()
