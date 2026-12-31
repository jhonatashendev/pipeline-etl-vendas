"""Carga: grava a base limpa em um banco SQLite consultável em SQL."""
import sqlite3
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
BANCO = BASE / "dados" / "vendas.db"


def resumo_mensal(df: pd.DataFrame) -> pd.DataFrame:
    """Agrega receita, pedidos e ticket por mês."""
    resumo = (
        df.groupby("ano_mes")
        .agg(receita=("receita", "sum"), pedidos=("pedido_id", "count"))
        .reset_index()
    )
    resumo["ticket_medio"] = resumo["receita"] / resumo["pedidos"]
    return resumo.round(2)


def carregar(df: pd.DataFrame, banco: Path = BANCO) -> pd.DataFrame:
    """Grava as tabelas `pedidos` e `resumo_mensal` no SQLite."""
    banco.parent.mkdir(exist_ok=True)
    resumo = resumo_mensal(df)
    with sqlite3.connect(banco) as conexao:
        df.to_sql("pedidos", conexao, if_exists="replace", index=False)
        resumo.to_sql("resumo_mensal", conexao, if_exists="replace", index=False)
    return resumo
