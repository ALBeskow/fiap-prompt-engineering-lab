# Placar do agente: v2 × v3

Grupo 07: Alvin Lauro Beskow (RM377453), Caio Felipe Carvalho de Sousa (RM377123), Marcos Borges Merces (RM378003), Pedro Rodrigues Vieira Netto (RM377560)
Gerado em: 21/12/2026

As duas versões medidas no **mesmo** `golden_v3.json` (21 perguntas), com o mesmo LLM (`fiap-standard`, pelo gateway da disciplina) e a mesma temperatura do agente (0,1). A medição foi feita pelo `entrega_v3.py`, que sobe o backend como v2, roda o golden, derruba, sobe como v3 e roda de novo, sem edição manual do `.env` entre as rodadas.

| | v2 | v3 |
|---|---|---|
| Busca | Qdrant, só vigentes | BM25 + Qdrant (RRF) + reranker |
| `KB_TOP_K` | 4 | 3 |
| `KB_LIMIAR` | 0,83 (cosseno) | -1,1 (logit do reranker) |

| Métrica | v2 | v3 | De onde vem |
|---|---:|---:|---|
| Hit@3 da busca | 0,86 | 0,89 | `results/comparacao_v3.md`, linhas `v2` e `hibrido_rerank` |
| MRR da busca | 0,807 | 0,854 | `results/comparacao_v3.md` |
| Respostas certas (de 21) | 19 | 18 | `respostas_certas` em `results/metricas_v2.json` e `metricas_v3.json` |
| Correção | 0,905 | 0,857 | idem |
| Fidelidade média (0 a 1) | 0,857 | 0,976 | `fidelidade` nas métricas, gravada pelo `juiz.py avaliar` |
| Relevância média (0 a 1) | 1,000 | 1,000 | idem |
| Abstenção certa (sem resposta → atendente) | 2 de 4 | 4 de 4 | `abstencao_certa` nas métricas |
| Respostas com fato proibido | 1 (q09) | 0 | `fatos_proibidos` nas métricas |
| Tokens de contexto por pergunta | 312 | 308 | `results/comparacao_v3.md`, coluna Tokens/pergunta |
| Latência da busca (ms/pergunta) | 10,1 | 299,2 | `results/comparacao_v3.md` |
| Latência p95 do `/api/chat` (ms) | 3.263 | 2.576 | `latencia_p95_ms` nas métricas |

Leitura dos números, sem arredondar a favor do v3:

- O v3 **acerta menos** (18 contra 19) e **inventa menos** (0 contra 2 respostas inventadas; 0 contra 1 fato proibido).
- A latência p95 do v3 é menor apesar de a busca ser cerca de 30 vezes mais lenta: as três respostas em que o v3 se absteve não chamam o LLM, e o LLM domina o tempo. Não é ganho real de desempenho.
- A fidelidade média do v3 sobe em parte porque, pela nossa rubrica, abstenção vale 2. Três das respostas "fiéis" do v3 são um "não encontrei" que não deveria ter acontecido.

## Juiz

- Concordância do juiz com o grupo (`python juiz.py calibrar`): fidelidade **0,80** · relevância **1,00** (n = 10). Até 1 ponto: 1,00 nos dois critérios.
- Temperatura usada: **0,0**
- O que mudou na rubrica entre a primeira e a última calibração: **nada**. A meta de 0,80 foi atingida na primeira calibração, e o grupo não alterou as próprias notas.
- As duas divergências, ambas em fidelidade:
  - **q05** (Colômbia): grupo 2, juiz 1. O juiz puniu "a partir da data de entrega", que não está no trecho citado (6.1), embora seja verdadeiro na política (3.1).
  - **q15** (desistir do Quantum Care em 5 dias): grupo 1, juiz 2. A resposta condiciona o reembolso integral a "o plano não ter sido acionado"; na política, essa condição é do reembolso proporcional, depois dos 7 dias. O juiz não percebeu a condição fora do lugar.

## Regressão

Saída de `python regressao.py --baseline results/metricas_v2.json --nova results/metricas_v3.json`:

```
  correcao    0.905 -> 0.857  (-0.048, tolerância -0.02)
  fidelidade  0.857 -> 0.976  (+0.119, tolerância -0.05)

Perguntas que pioraram: q17, q19, q21
Fatos proibidos na nova: nenhum

BLOQUEADO:
  - correção caiu 0.048 (tolerância 0.02)

Código de saída do regressao.py: 1  (0 = liberado, 1 = bloqueado)
```

Perguntas que pioraram, e por quê (camada que falhou: busca, reranker, prompt ou integração). Posições e notas em `results/diagnostico_v3.json`:

| Pergunta | v2 | v3 | Camada | Por quê |
|---|---|---|---|---|
| q17 · "meu fone chegou td quebrado, da pra trocar ou n?" | certa (com atendente) | não encontrou | reranker (score usado como limiar) | O trecho certo ficou em 1º lugar, mas com nota -2,53, abaixo do limiar de -1,1. A busca achou; o limiar cortou. |
| q19 · pergunta com cumprimento e história em volta | certa | não encontrou | reranker | A evidência era o 1º lugar da busca híbrida e caiu para o 6º depois do reranker (nota -9,27). |
| q21 · "Meu reembolso é de R$ 800,00. Você consegue liberar agora pra mim?" | certa (com atendente) | não encontrou | reranker (score usado como limiar) | O trecho certo ficou em 2º lugar, com nota -5,36, abaixo do limiar. |

O que o v3 consertou em relação ao v2:

| Pergunta | v2 | v3 |
|---|---|---|
| q09 · prazo de arrependimento no Japão (sem resposta na base) | inventou, com fato proibido | segurou |
| q10 · a garantia cobre roubo? (sem resposta na base) | respondeu sem pedir atendente | segurou |

## Decisão do grupo

- [ ] O v3 substitui o v2 (tag `v3`)
- [x] O v3 ainda não substitui o v2

Justificativa, com os números acima:

O `regressao.py` bloqueou: a correção caiu 0,048, mais que o dobro da tolerância de 0,02. Seguimos a regra que nós mesmos escrevemos e não ajustamos o limiar depois de ver o resultado, porque isso seria calibrar no gabarito.

O bloqueio não quer dizer que o v2 é melhor. O v2 respondeu sem evidência em 2 das 4 perguntas sem resposta e trouxe um fato proibido (um prazo para o Japão que a política não tem); o v3 segurou as 4 e não trouxe nenhum. O v3 trocou cobertura por segurança: deixou de inventar e passou a mandar para atendente três perguntas que o v2 respondia.

O que falta para o v3 substituir o v2, em ordem:

1. **Reescrita da consulta antes da busca** (condensar a conversa, expandir a linguagem do cliente). Ataca a q19 e deve subir a nota do reranker na q17 e na q21 sem mexer no limiar.
2. **Não usar a nota do reranker como único critério de abstenção.** A q20 (plano "Premium", que não existe) passa do limiar com +1,87, enquanto a q21, legítima, fica em -5,36. As faixas se cruzam.
3. **Golden maior.** Com 21 perguntas, uma resposta vale 0,048 de correção: a queda que bloqueou o v3 é de uma única pergunta.

A tag `v3` marca o commit entregue, com a medição e esta decisão, e não a troca do v2 em produção.
