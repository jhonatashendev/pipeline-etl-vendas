"""Pipeline ETL de vendas: da base bruta ao banco limpo e aos KPIs.

Uso: python main.py

Etapas: extração -> transformação (limpeza com relatório de descartes)
-> carga em SQLite -> checagens de qualidade -> análise e gráficos.
Se alguma checagem de qualidade falhar, o pipeline para com erro antes
da análise.
"""
import logging
from pathlib import Path

from pipeline.analise import analisar
from pipeline.carga import carregar
from pipeline.extracao import extrair
from pipeline.qualidade import checar
from pipeline.transformacao import limpar

BASE = Path(__file__).resolve().parent
SAIDAS = BASE / "saidas"

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s",
                    datefmt="%H:%M:%S")
log = logging.getLogger("pipeline")


def main() -> None:
    log.info("Extraindo a base bruta...")
    bruto = extrair()
    log.info("%d linhas lidas", len(bruto))

    log.info("Limpando e transformando...")
    limpo, relatorio = limpar(bruto)
    for chave, valor in relatorio.items():
        log.info("  %s: %s", chave, valor)

    log.info("Carregando no SQLite...")
    resumo = carregar(limpo)
    log.info("Tabelas pedidos (%d linhas) e resumo_mensal (%d linhas) gravadas",
             len(limpo), len(resumo))

    log.info("Rodando as checagens de qualidade...")
    relatorio_q = checar(limpo)
    SAIDAS.mkdir(exist_ok=True)
    relatorio_q.to_csv(SAIDAS / "relatorio_qualidade.csv", index=False)
    resumo.to_csv(SAIDAS / "resumo_mensal.csv", index=False)
    for _, linha in relatorio_q.iterrows():
        log.info("  [%s] %s (%s)", "OK" if linha["ok"] else "FALHA",
                 linha["checagem"], linha["detalhe"])
    if not relatorio_q["ok"].all():
        raise SystemExit("Pipeline interrompido: checagem de qualidade falhou.")

    kpis = analisar(limpo, resumo)
    log.info("=== Resumo do período ===")
    log.info("Receita total : R$ {:,.2f}".format(kpis["receita_total"]))
    log.info("Pedidos       : %d", kpis["pedidos"])
    log.info("Ticket médio  : R$ {:,.2f}".format(kpis["ticket_medio"]))
    log.info("Online        : %.1f%% da receita", kpis["receita_online_pct"])
    log.info("Melhor mês    : %s", kpis["melhor_mes"])
    log.info("Categoria líder: %s", kpis["categoria_lider"])
    log.info("Pipeline concluído. Banco em dados/vendas.db, gráficos em imagens/")


if __name__ == "__main__":
    main()
