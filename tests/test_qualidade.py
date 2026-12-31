"""Testes das checagens de qualidade."""
import pandas as pd

from pipeline.qualidade import checar


def _base_limpa() -> pd.DataFrame:
    linhas = []
    for mes in range(1, 13):
        canal = "Online" if mes % 2 == 1 else "Loja física"
        linhas.append([mes, f"2026-{mes:02d}-10", "Notebook", "Eletrônicos", 1,
                       100.0, canal, 100.0, f"2026-{mes:02d}"])
    return pd.DataFrame(linhas, columns=["pedido_id", "data", "produto", "categoria",
                                         "quantidade", "preco_unitario", "canal",
                                         "receita", "ano_mes"])


def test_base_limpa_passa_em_tudo():
    relatorio = checar(_base_limpa())
    assert relatorio["ok"].all()


def test_nulo_reprova():
    df = _base_limpa()
    df.loc[0, "produto"] = None
    relatorio = checar(df)
    assert not relatorio.loc[relatorio["checagem"] == "Sem nulos nas colunas-chave", "ok"].iloc[0]
