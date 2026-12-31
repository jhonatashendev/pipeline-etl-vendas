# Pipeline ETL de Vendas com Python e SQLite 🔄

Projeto de **engenharia de dados aplicada à análise**: um pipeline ETL completo que pega uma base bruta de pedidos (com os problemas típicos de exportação de sistema), limpa e padroniza os dados com relatório de cada descarte, carrega tudo em um **banco SQLite** consultável em SQL, roda **checagens automáticas de qualidade** e só então gera os KPIs e gráficos. Com **testes automatizados (pytest)** e **CI no GitHub Actions** a cada push.

> Base fictícia gerada pelo próprio projeto (`scripts/gerar_base.py`): 1.047 pedidos brutos de 2026, com duplicados, canal escrito de 6 jeitos diferentes, preços inválidos e datas fora do período, de propósito.

## O problema que o pipeline resolve

Dado bruto de sistema não serve direto para análise: vem duplicado, com o mesmo canal escrito "online", "ONLINE" e "Online", preço zerado e data de outro ano. Quem analisa sem limpar publica número errado sem perceber. Este pipeline trata a limpeza como etapa formal: **toda linha descartada é contada e reportada**, e a análise só roda depois que a base passa nas checagens de qualidade.

## Como o pipeline funciona

```
dados/pedidos_brutos.csv (1.047 linhas)
        |
        v
1. Extração        lê o CSV bruto, sem tratar nada
2. Transformação   padroniza canal, remove duplicados, datas fora de 2026
                   e preços/quantidades inválidos -> relatório de descartes
3. Carga           grava no SQLite: tabelas `pedidos` e `resumo_mensal`
4. Qualidade       5 checagens automáticas; se uma falhar, o pipeline para
5. Análise         KPIs do período e gráficos a partir da base limpa
```

### Relatório da limpeza (execução atual)

| Etapa | Linhas |
|---|---|
| Lidas da base bruta | 1.047 |
| Duplicados removidos | 6 |
| Datas inválidas/fora de 2026 removidas | 3 |
| Preços inválidos removidos | 4 |
| **Linhas finais na base limpa** | **1.034** |

### Checagens de qualidade (todas aprovadas)

- Sem nulos nas colunas-chave
- Sem linhas duplicadas
- Receita = quantidade x preço em todas as linhas
- Os 12 meses de 2026 presentes
- Canais padronizados (só "Online" e "Loja física")

Relatório completo em `saidas/relatorio_qualidade.csv`.

## Resultados da base limpa

| Indicador | Valor |
|---|---|
| Receita total | R$ 2.096.771,20 |
| Pedidos | 1.034 |
| Ticket médio | R$ 2.027,83 |
| Online | 53,7% da receita (R$ 1.125.298,90 em 552 pedidos) |
| Categoria líder | Eletrônicos (R$ 1.317.474,50) |
| Melhor mês | 2026-06 (R$ 231.672,00) |

![Receita por mês](imagens/receita_por_mes.svg)

![Receita por categoria](imagens/receita_por_categoria.svg)

Depois da carga, qualquer pergunta vira uma consulta SQL no banco `dados/vendas.db`. Exemplo, receita por categoria:

```sql
SELECT categoria, SUM(receita) AS receita
FROM pedidos
GROUP BY categoria
ORDER BY receita DESC;
```

## Como rodar

```bash
pip install -r requirements.txt
python scripts/gerar_base.py   # gera a base bruta fictícia (opcional, já vai no repo)
python main.py                 # roda o pipeline completo
python -m pytest               # roda os testes
```

## Testes e CI

- `tests/test_transformacao.py`: a limpeza remove exatamente a sujeira plantada (duplicado, preço negativo, data de 2025) e padroniza o canal.
- `tests/test_qualidade.py`: base limpa passa em tudo; base com nulo reprova na checagem certa.
- `tests/test_carga.py`: o que foi gravado no SQLite volta igual na consulta.
- **GitHub Actions** (`.github/workflows/ci.yml`): a cada push, instala as dependências, roda os testes e executa o pipeline como smoke test.

## Estrutura

```
dados/          Base bruta (CSV) e banco SQLite gerado (o .db não vai pro repo)
pipeline/       Pacote com os módulos do ETL: extracao, transformacao,
                carga, qualidade e analise, um arquivo por etapa
scripts/        Gerador da base bruta fictícia
tests/          Testes automatizados com pytest
imagens/        Gráficos gerados pela etapa de análise
saidas/         Relatório de qualidade e resumo mensal em CSV
main.py         Orquestra o pipeline inteiro, com logs por etapa
```

## Tecnologias

- Python (pandas, matplotlib)
- SQLite (biblioteca padrão `sqlite3`) e SQL
- pytest para testes automatizados
- GitHub Actions para CI
- Git e GitHub

---
Projeto de Jhonatas Henrique, Analista de Dados & BI — [github.com/jhonatashendev](https://github.com/jhonatashendev) · [LinkedIn](https://www.linkedin.com/in/jhonatas-henrique-437763315/)
