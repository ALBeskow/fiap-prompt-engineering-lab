# Agente v2 × buscas do v3

Gerado por `python comparar.py --v3` em 2026-12-15 20:42 · coleção `quantum_kb` · 31 perguntas (28 com resposta) · top-3 · 20 candidatos para o reranker.

| Estratégia | Hit@3 | MRR | ms/pergunta | Tokens/pergunta | Desatualizados no top-3 |
|---|---:|---:|---:|---:|---:|
| v2 | 0.86 | 0.807 | 10.1 | 312 | 0 |
| bm25 | 0.79 | 0.701 | 0.1 | 321 | 0 |
| hibrido | 0.93 | 0.821 | 10.7 | 336 | 0 |
| hibrido_rerank | 0.89 | 0.854 | 299.2 | 308 | 0 |

## Posição do trecho certo por pergunta

`—` = fora do top-10.

| Pergunta | Armadilha | v2 | bm25 | hibrido | hibrido_rerank |
|---|---|---|---|---|---|
| q01 | versao | 1 | 1 | 1 | 1 |
| q02 | versao | 1 | 7 | 3 | 1 |
| q03 | excecao | 1 | 1 | 1 | 1 |
| q04 | excecao | 1 | 1 | 1 | 1 |
| q05 | tabela | 1 | 2 | 1 | 1 |
| q06 | prazos_parecidos | 1 | 1 | 1 | 1 |
| q07 | regra_curta | 1 | 1 | 1 | 1 |
| q11 | tabela | 1 | 1 | 1 | 1 |
| q12 | excecao | 1 | 1 | 1 | 1 |
| q13 | prazos_parecidos | 1 | 1 | 1 | 1 |
| q14 | excecao | 1 | 1 | 1 | 1 |
| q15 | prazos_parecidos | 1 | 3 | 2 | 1 |
| g01 | do_grupo | 1 | 1 | 1 | 1 |
| g02 | do_grupo | 2 | 1 | 1 | 1 |
| g03 | do_grupo | 1 | 3 | 1 | 2 |
| g04 | do_grupo | 1 | 3 | 1 | 1 |
| g05 | do_grupo | 1 | — | 4 | 1 |
| g06 | do_grupo | 4 | — | 12 | 2 |
| g07 | do_grupo | 2 | 1 | 1 | 13 |
| g08 | do_grupo | 1 | 1 | 1 | 1 |
| g09 | do_grupo | 1 | 1 | 1 | 1 |
| g10 | do_grupo | 1 | 1 | 1 | 1 |
| r01 | nome_exato | 5 | 2 | 2 | 13 |
| r02 | nome_exato | 1 | 1 | 1 | 1 |
| r03 | giria | 5 | 1 | 1 | 4 |
| r04 | giria | 2 | 6 | 2 | 1 |
| r05 | giria | 3 | 7 | 3 | 1 |
| r06 | conversa | 8 | 6 | 2 | 2 |

## Decisão do grupo

- Estratégia escolhida para o agente v3 e por quê (com os números acima):
