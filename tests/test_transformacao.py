"""Testes da limpeza: duplicados, canal, preços e datas."""
import pandas as pd

from pipeline.transformacao import limpar


def _base_suja() -> pd.DataFrame:
    linhas = [
        [1, "2026-03-10", "Notebook", "Eletrônicos", 1, 2899.90, "Sudeste", "São Paulo", "online"],
        [1, "2026-03-10", "Notebook", "Eletrônicos", 1, 2899.90, "Sudeste", "São Paulo", "online"],
        [2, "2026-03-11", "Mouse sem fio", "Eletrônicos", 2, 129.90, "Sul", "Curitiba", "loja fisica"],
        [3, "2026-03-12", "Mochila", "Esporte", 1, -5.0, "Norte", "Manaus", "Online"],
        [4, "2025-12-01", "Mochila", "Esporte", 1, 219.90, "Norte", "Manaus", "Online"],
    ]
    colunas = ["pedido_id", "data", "produto", "categoria", "quantidade",
               "preco_unitario", "regiao", "cidade", "canal"]
    return pd.DataFrame(linhas, columns=colunas)


def test_limpeza_remove_sujeira():
    limpo, relatorio = limpar(_base_suja())
    assert relatorio["duplicados_removidos"] == 1
    assert relatorio["precos_invalidos_removidos"] == 1
    assert relatorio["datas_invalidas_removidas"] == 1
    assert len(limpo) == 2


def test_canal_padronizado_e_receita():
    limpo, _ = limpar(_base_suja())
    assert sorted(limpo["canal"].unique()) == ["Loja física", "Online"]
    notebook = limpo[limpo["produto"] == "Notebook"].iloc[0]
    assert notebook["receita"] == 2899.90
