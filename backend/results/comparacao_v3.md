# Agente v2 × buscas do v3

Gerado por `python comparar.py --v3` em 2026-12-21 20:59 · coleção `quantum_kb` · 31 perguntas (28 com resposta) · top-3 · 20 candidatos para o reranker.

| Estratégia | Hit@3 | MRR | ms/pergunta | Tokens/pergunta | Desatualizados no top-3 |
|---|---:|---:|---:|---:|---:|
| v2 | 0.79 | 0.705 | 17.5 | 405 | 0 |
| bm25 | 0.79 | 0.701 | 0.2 | 321 | 0 |
| hibrido | 0.79 | 0.724 | 18.0 | 353 | 0 |
| hibrido_rerank | 0.89 | 0.870 | 855.9 | 378 | 0 |

## Posição do trecho certo por pergunta

`—` = fora do top-10.

| Pergunta | Armadilha | v2 | bm25 | hibrido | hibrido_rerank |
|---|---|---|---|---|---|
| q01 | versao | 1 | 1 | 1 | 1 |
| q02 | versao | 3 | 7 | 6 | 1 |
| q03 | excecao | 1 | 1 | 1 | 1 |
| q04 | excecao | 1 | 1 | 1 | 1 |
| q05 | tabela | 2 | 2 | 3 | 1 |
| q06 | prazos_parecidos | 1 | 1 | 1 | 1 |
| q07 | regra_curta | 1 | 1 | 1 | 1 |
| q11 | tabela | 1 | 1 | 1 | 1 |
| q12 | excecao | 1 | 1 | 1 | 1 |
| q13 | prazos_parecidos | 1 | 1 | 1 | 1 |
| q14 | excecao | 2 | 1 | 1 | 1 |
| q15 | prazos_parecidos | 1 | 3 | 2 | 1 |
| g01 | do_grupo | 1 | 1 | 1 | 1 |
| g02 | do_grupo | 6 | 1 | 1 | 1 |
| g03 | do_grupo | 1 | 3 | 2 | 1 |
| g04 | do_grupo | 2 | 3 | 4 | 1 |
| g05 | do_grupo | 2 | — | 4 | 3 |
| g06 | do_grupo | 2 | — | 4 | 1 |
| g07 | do_grupo | 6 | 1 | 1 | 5 |
| g08 | do_grupo | 1 | 1 | 1 | 1 |
| g09 | do_grupo | 1 | 1 | 1 | 1 |
| g10 | do_grupo | 1 | 1 | 1 | 1 |
| r01 | nome_exato | 9 | 2 | 3 | 14 |
| r02 | nome_exato | 1 | 1 | 1 | 1 |
| r03 | giria | 4 | 1 | 1 | 4 |
| r04 | giria | 1 | 6 | 2 | 1 |
| r05 | giria | 5 | 7 | 10 | 1 |
| r06 | conversa | — | 6 | 11 | 2 |

## Decisão do grupo

- Estratégia escolhida para o agente v3 e por quê (com os números acima):
