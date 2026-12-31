"""Análise: KPIs do período e gráficos gerados a partir da base limpa."""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
IMAGENS = BASE / "imagens"
COR = "#2f7d4f"


def analisar(df: pd.DataFrame, resumo: pd.DataFrame) -> dict:
    """Calcula os KPIs, salva os gráficos e devolve o resumo do período."""
    kpis = {
        "receita_total": df["receita"].sum(),
        "pedidos": df["pedido_id"].nunique(),
        "ticket_medio": df["receita"].sum() / df["pedido_id"].nunique(),
        "receita_online_pct": df.loc[df["canal"] == "Online", "receita"].sum() / df["receita"].sum() * 100,
        "melhor_mes": resumo.loc[resumo["receita"].idxmax(), "ano_mes"],
        "categoria_lider": df.groupby("categoria")["receita"].sum().idxmax(),
    }

    IMAGENS.mkdir(exist_ok=True)
    resumo.plot(x="ano_mes", y="receita", marker="o", color=COR, legend=False,
                title="Receita por mês (base limpa)")
    plt.ylabel("Receita (R$)")
    plt.tight_layout()
    plt.savefig(IMAGENS / "receita_por_mes.svg")
    plt.close()

    df.groupby("categoria")["receita"].sum().sort_values().plot(
        kind="barh", color=COR, title="Receita por categoria (base limpa)")
    plt.xlabel("Receita (R$)")
    plt.tight_layout()
    plt.savefig(IMAGENS / "receita_por_categoria.svg")
    plt.close()

    return kpis
