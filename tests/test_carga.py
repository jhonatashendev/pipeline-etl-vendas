"""Teste da carga: o que foi pro banco volta igual na consulta."""
import sqlite3

import pandas as pd

from pipeline.carga import carregar


def test_carga_sqlite(tmp_path):
    df = pd.DataFrame(
        [
            [1, "2026-01-05", 300.0, "2026-01"],
            [2, "2026-01-20", 100.0, "2026-01"],
            [3, "2026-02-02", 200.0, "2026-02"],
        ],
        columns=["pedido_id", "data", "receita", "ano_mes"],
    )
    df["quantidade"] = 1
    banco = tmp_path / "teste.db"
    carregar(df, banco)
    with sqlite3.connect(banco) as conexao:
        total = conexao.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0]
        receita = conexao.execute("SELECT SUM(receita) FROM pedidos").fetchone()[0]
    assert total == 3
    assert receita == 600.0
