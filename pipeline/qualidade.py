"""Qualidade de dados: checagens automáticas sobre a base limpa.

Cada checagem devolve nome, status (OK/FALHA) e um detalhe. Se qualquer
uma falhar, o pipeline para antes da análise: número errado não vai
para o relatório.
"""
import numpy as np
import pandas as pd

COLUNAS_CHAVE = ["pedido_id", "data", "produto", "categoria", "canal", "receita"]


def checar(df: pd.DataFrame) -> pd.DataFrame:
    """Roda todas as checagens e devolve um relatório em DataFrame."""
    checagens = []

    nulos = int(df[COLUNAS_CHAVE].isna().sum().sum())
    checagens.append(("Sem nulos nas colunas-chave", nulos == 0, f"{nulos} nulos"))

    duplicados = int(df.duplicated().sum())
    checagens.append(("Sem linhas duplicadas", duplicados == 0, f"{duplicados} duplicadas"))

    receita_ok = bool(np.allclose(df["receita"], df["quantidade"] * df["preco_unitario"]))
    checagens.append(("Receita = quantidade x preço", receita_ok, "confere em todas as linhas"
                      if receita_ok else "há divergências"))

    meses = df["ano_mes"].nunique()
    checagens.append(("Os 12 meses de 2026 presentes", meses == 12, f"{meses} meses"))

    canais = sorted(df["canal"].unique())
    canais_ok = canais == ["Loja física", "Online"]
    checagens.append(("Canais padronizados", canais_ok, f"canais: {canais}"))

    return pd.DataFrame(checagens, columns=["checagem", "ok", "detalhe"])
