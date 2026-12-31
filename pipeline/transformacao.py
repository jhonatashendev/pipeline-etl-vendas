"""Transformação: limpa a base bruta e cria as colunas de análise.

Regras de limpeza (cada descarte é contado no relatório):
1. Padroniza o canal (caixa e acento): "online", "ONLINE" e "Online"
   viram "Online"; variações de "loja fisica" viram "Loja física".
2. Remove linhas duplicadas exatas.
3. Remove datas inválidas ou fora de 2026.
4. Remove preços ou quantidades menores ou iguais a zero.
Ao final, cria as colunas receita e ano_mes.
"""
import unicodedata

import pandas as pd


def _sem_acento(texto: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn"
    )


def _padronizar_canal(valor: str) -> str:
    chave = _sem_acento(str(valor)).strip().lower()
    if chave == "online":
        return "Online"
    if chave == "loja fisica":
        return "Loja física"
    return str(valor).strip()


def limpar(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Limpa a base bruta e devolve (base limpa, relatório de descartes)."""
    relatorio = {"linhas_lidas": len(df)}

    df = df.copy()
    df["canal"] = df["canal"].map(_padronizar_canal)

    antes = len(df)
    df = df.drop_duplicates()
    relatorio["duplicados_removidos"] = antes - len(df)

    df["data"] = pd.to_datetime(df["data"], errors="coerce")
    antes = len(df)
    df = df[df["data"].notna() & (df["data"].dt.year == 2026)]
    relatorio["datas_invalidas_removidas"] = antes - len(df)

    antes = len(df)
    df = df[(df["preco_unitario"] > 0) & (df["quantidade"] > 0)]
    relatorio["precos_invalidos_removidos"] = antes - len(df)

    df = df.sort_values("data").reset_index(drop=True)
    df["receita"] = df["quantidade"] * df["preco_unitario"]
    df["ano_mes"] = df["data"].dt.to_period("M").astype(str)
    relatorio["linhas_finais"] = len(df)
    return df, relatorio
