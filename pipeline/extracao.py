"""Extração: lê a base bruta de pedidos do CSV."""
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
ARQUIVO_BRUTO = BASE / "dados" / "pedidos_brutos.csv"


def extrair(caminho: Path = ARQUIVO_BRUTO) -> pd.DataFrame:
    """Lê o CSV bruto sem tratar nada: a limpeza é da transformação."""
    df = pd.read_csv(caminho, dtype={"pedido_id": int})
    return df
