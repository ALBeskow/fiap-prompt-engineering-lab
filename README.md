# Quantum Knowledge Agent · Lab da Aula 02

MBA em AI Agents, Knowledge Management and Prompt Engineering · FIAP

A **Quantum Commerce** é um e-commerce de eletrônicos. Neste lab, o grupo (3 a 4 pessoas) completa o
backend do **Quantum Knowledge Agent**, o agente de atendimento da loja. Ele atende de três formas:

- **Políticas** (devolução, garantia, avaria, FAQ): responde a partir de uma base de conhecimento
  indexada com embeddings e cita documento e seção.
- **Pedidos e produtos**: responde com dados vindos das APIs da Quantum Commerce. O LLM nunca inventa
  esses dados.
- **Sem evidência**: avisa que um atendente humano vai assumir (`needs_human = true`).

O **front já está pronto**. O **backend é um esqueleto**: ele sobe e responde ao front, mas as partes
que são exercício estão marcadas com `TODO` e lançam `NotImplementedError`.

---

## Sumário

1. [Arquitetura](#1-arquitetura)
2. [Estrutura do repositório](#2-estrutura-do-repositório)
3. [Primeiros passos](#3-primeiros-passos)
4. [Configuração (.env)](#4-configuração-env)
5. [Como conectar às APIs da Quantum Commerce](#5-como-conectar-às-apis-da-quantum-commerce-lab-1--parte-3)
6. [Como conectar a chave do LLM](#6-como-conectar-a-chave-do-llm)
7. [Como criar os prompts do agente](#7-como-criar-os-prompts-do-agente)
8. [Base de conhecimento com embeddings](#8-base-de-conhecimento-com-embeddings-lab-2--parte-1)
9. [Orquestração do agente](#9-orquestração-do-agente-lab-2--parte-2)
10. [Mapa de TODOs](#10-mapa-de-todos)
11. [Scripts e testes](#11-scripts-e-testes)
12. [Contrato da API](#12-contrato-da-api)
13. [O front](#13-o-front)
14. [Solução de problemas](#14-solução-de-problemas)
15. [Integrantes do grupo](#15-integrantes-do-grupo)
16. [Entrega do agente v1](#16-entrega-do-agente-v1)

---

## 1. Arquitetura

```
┌──────────────┐  POST /api/chat   ┌─────────────────────────────────────────────┐
│  frontend    │ ────────────────> │  backend (FastAPI)                          │
│  React+Vite  │ <──────────────── │                                             │
│  :5173       │   ChatResponse    │  agent.responder()                          │
└──────────────┘                   │   1. rotear     router.py                   │
                                   │   2. buscar     kb.py ──────> kb_index/     │
                                   │   3. consultar  quantum_client.py ──> API   │
                                   │   4. gerar      llm_client.py ──────> LLM   │
                                   │   5. validar    schemas.py                  │
                                   └─────────────────────────────────────────────┘
```

> **Regra de arquitetura:** o front fala **só** com o backend. Nenhuma chave de API, chamada a LLM
> ou chamada às APIs da Quantum sai do navegador. Tudo isso fica no backend, lido do `.env`.

As cinco etapas de `agent.responder()`:

| Etapa | O que faz | Arquivo | Lab |
|---|---|---|---|
| 1. Rotear | Decide a intenção: `pedido`, `politica`, `ambos`, `recusa` ou `outros` | `router.py` | Lab 2 · Parte 2 |
| 2. Buscar | Traz os trechos de política mais parecidos com a pergunta, com score | `kb.py` | Lab 2 · Parte 1 e 2 |
| 3. Consultar | Traz os dados reais do pedido na API da Quantum | `quantum_client.py` | Lab 1 · Parte 3 |
| 4. Gerar | Monta o prompt com os trechos e os dados e chama o LLM | `prompts/agente_v1.md`, `llm_client.py` | Lab 2 · Parte 2 |
| 5. Validar | Confere o JSON do LLM contra o contrato e as fontes contra a busca | `agent.py`, `schemas.py` | Lab 2 · Parte 2 |

Se qualquer etapa lançar uma exceção, `main.py` captura o erro, registra no log e devolve
`needs_human = true`. A rota nunca quebra.

---

## 2. Estrutura do repositório

```
.
├── README.md
├── frontend/                  # completo: não precisa mexer
│   ├── .env.example           # VITE_API_URL
│   └── src/
│       ├── api/chat.ts        # toda chamada HTTP do front
│       ├── types.ts           # tipos do contrato
│       ├── components/        # cabeçalho, mensagens, composer, sugestões, inspecionar
│       └── styles/            # tokens.css (identidade FIAP) e app.css
├── backend/                   # esqueleto: é aqui que vocês trabalham
│   ├── .env.example           # modelo do .env (sem chaves)
│   ├── config.py              # lê o .env                          completo
│   ├── schemas.py             # contrato ChatRequest / ChatResponse  completo
│   ├── main.py                # FastAPI: /health e /api/chat         completo
│   ├── agent.py               # orquestração das 5 etapas            TODO
│   ├── router.py              # roteador de intenção                 TODO
│   ├── quantum_client.py      # APIs da Quantum (mock pronto)        TODO no modo real
│   ├── kb.py                  # base de conhecimento                 TODO
│   ├── llm_client.py          # LLM (mock pronto)                    TODO nos provedores reais
│   ├── prompts/agente_v1.md   # modelo do prompt                     TODO
│   ├── perguntas_teste.json   # perguntas para avaliar a busca       a preencher
│   ├── avaliar_busca.py       # Hit@3, MRR e scores                  completo
│   ├── rodar_teste.py         # gera results/teste_v1.jsonl          completo
│   ├── mock_data/             # pedidos e produtos fictícios
│   ├── results/               # saída do rodar_teste.py
│   └── tests/test_contrato.py # pytest do contrato                   completo
└── dataset/                   # copie para cá os quantum_*.md da Aula 01
```

---

## 3. Primeiros passos

### Pré-requisitos

- Node 18 ou superior (`node -v`)
- Python 3.11 ou superior (`python --version`)
- Git

### Clonar e preparar o dataset

```bash
git clone <url-do-repositório-do-grupo>
cd <pasta-do-repositório>
```

Copie os arquivos `quantum_*.md` do dataset da Aula 01 para a pasta `dataset/`
(veja [dataset/README.md](dataset/README.md)).

### Rodar

Use **dois terminais**.

**Terminal 1 · backend**

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # Windows: copy .env.example .env
uvicorn main:app --reload --port 8000
```

**Terminal 2 · front**

```bash
cd frontend
cp .env.example .env               # Windows: copy .env.example .env
npm install
npm run dev
```

### Conferir que está tudo certo

1. Abra http://localhost:5173.
2. O cabeçalho mostra o status **online** (ponto verde).
3. Clique em qualquer sugestão. O agente responde **"Backend no ar."**
4. No terminal do backend, rode `pytest`. Os testes do contrato passam.

Se aparecer *"Não foi possível falar com o backend em ..."*, veja a
[Solução de problemas](#14-solução-de-problemas).

---

## 4. Configuração (.env)

Cada parte tem o seu `.env`, criado a partir do `.env.example`. **O `.env` nunca é versionado**: ele
já está no `.gitignore`. O que vai para o Git é só o `.env.example`, sem nenhuma chave.

### backend/.env

| Variável | Padrão | Para que serve |
|---|---|---|
| `FRONT_URL` | `http://localhost:5173` | Origem liberada no CORS. Separe várias com vírgula. |
| `QUANTUM_API_MODE` | `mock` | `mock` lê `mock_data/`; `real` chama a API da Quantum. |
| `QUANTUM_API_URL` | vazio | URL base da API da Quantum (informada em aula). |
| `QUANTUM_API_KEY` | vazio | Chave da API da Quantum do grupo. |
| `LLM_PROVIDER` | `mock` | `mock`, `openai`, `anthropic` ou `gemini`. |
| `LLM_API_KEY` | vazio | Chave do provedor de LLM. |
| `LLM_MODEL` | vazio | Nome do modelo, o mesmo usado na Aula 01. |
| `EMBEDDING_MODEL` | `intfloat/multilingual-e5-small` | Modelo de embeddings da base de conhecimento. |
| `KB_LIMIAR` | `0.80` | Score mínimo para aceitar um trecho como evidência. |
| `DATASET_DIR` | `../dataset` | Pasta com os `quantum_*.md`. |

Alterou o `.env`? Reinicie o uvicorn: o `--reload` só observa arquivos `.py`.

### frontend/.env

| Variável | Padrão | Para que serve |
|---|---|---|
| `VITE_API_URL` | `http://localhost:8000` | URL do backend. |

> Tudo que começa com `VITE_` vai parar no JavaScript do navegador, visível para qualquer pessoa.
> **Nunca** coloque chave de API no `.env` do front.

---

## 5. Como conectar às APIs da Quantum Commerce (Lab 1 · Parte 3)

O agente consulta pedidos e produtos pelas APIs da Quantum. O acesso é todo pelo
`backend/quantum_client.py`, que tem dois modos.

### 5.1 Comece pelo modo mock

No modo `mock` (padrão), o cliente lê `mock_data/pedidos.json` e `mock_data/produtos.json`. Dá para
desenvolver o agente inteiro sem rede e sem chave.

```bash
cd backend
python quantum_client.py pedido Q-2026-11250     # pedido entregue
python quantum_client.py pedido Q-2026-11251     # pedido em transporte
python quantum_client.py pedido Q-2026-99999     # simula falha da API (httpx.HTTPError)
python quantum_client.py pedido Q-2026-00000     # PedidoNaoEncontrado
python quantum_client.py produto fone
```

> Os campos dos JSONs de mock (`status`, `data_entrega`, `itens`...) são **ilustrativos**. Os nomes
> reais estão no README da API. Ajuste o agente e o prompt ao que a API real devolve.

### 5.2 Configure o acesso real

1. Pegue com o professor a **URL base** da API e a **chave do grupo**.
2. Leia o **README da API**: ele traz as rotas de pedidos e produtos, o **nome do cabeçalho de
   autenticação** e o formato das respostas.
3. Preencha o `backend/.env`:

   ```env
   QUANTUM_API_MODE=real
   QUANTUM_API_URL=https://...        # URL informada em aula, sem barra no fim
   QUANTUM_API_KEY=...                # chave do grupo
   ```

4. Reinicie o uvicorn.

### 5.3 Implemente o modo real

Em `quantum_client.py`, complete `_consultar_pedido_real(numero)` e `_buscar_produto_real(termo)`.
As funções públicas `consultar_pedido()` e `buscar_produto()` já escolhem entre mock e real; não
mude a assinatura delas.

Requisitos:

| Requisito | Por quê |
|---|---|
| Usar `httpx` com `timeout=TIMEOUT_S` (5 s) | Uma API lenta não pode travar o chat. |
| Mandar a chave no cabeçalho indicado no README da API, lida de `config.QUANTUM_API_KEY` | A chave nunca fica no código. |
| HTTP 404 → `raise PedidoNaoEncontrado(...)` | O agente responde "não encontrei esse pedido" em vez de cair em erro genérico. |
| Outros erros → `resp.raise_for_status()` | Vira `httpx.HTTPError`, tratado no agente. |
| Devolver o JSON da API (`dict` ou `list[dict]`) | O agente passa esses dados para o prompt. |

Teste no terminal, sem subir o backend:

```bash
python quantum_client.py pedido Q-2026-11250
```

A primeira linha mostra `[modo real]`. Se aparecer `401` ou `403`, confira a chave e o nome do
cabeçalho.

### 5.4 Ligue a rota de pedido no agente

Em `agent.py`, a **Etapa 3 · CONSULTAR** (`TODO [Lab 1 · Parte 3]`):

1. Extraia o número com `router.PEDIDO.search(req.message)`.
2. Chame `quantum_client.consultar_pedido(numero)`.
3. Trate os erros:

| Situação | Resposta esperada |
|---|---|
| Pedido encontrado | Os dados vão para `<dados_pedido>` no prompt. |
| `PedidoNaoEncontrado` | Avise que o número não foi encontrado e peça para o cliente conferir. |
| `httpx.HTTPError` (API fora, timeout) | `needs_human = true`. Nunca invente o status. |
| Mensagem sem número de pedido | Peça o número no formato `Q-AAAA-NNNNN`. |

---

## 6. Como conectar a chave do LLM

O agente chama o LLM só em `backend/llm_client.py`, pela função `gerar(prompt) -> str`.

### 6.1 Comece pelo provedor mock

Com `LLM_PROVIDER=mock` (padrão), `gerar()` devolve um JSON válido de `ChatResponse` sem chamar
nenhum modelo. Se o prompt tiver alguma tag `<doc ...>`, o mock cita a primeira como fonte. Assim
vocês testam o fluxo de ponta a ponta (rotear, buscar, gerar, validar) sem gastar créditos.

### 6.2 Configure a chave

1. Escolha o provedor que o grupo usou na Aula 01: `openai`, `anthropic` ou `gemini`.
2. Gere a chave no painel do provedor.
3. Preencha o `backend/.env`:

   ```env
   LLM_PROVIDER=openai             # ou anthropic, ou gemini
   LLM_API_KEY=...                 # a chave, sem aspas
   LLM_MODEL=...                   # o mesmo modelo da Aula 01
   ```

4. Instale o SDK do provedor e **acrescente-o ao `requirements.txt`**, para o resto do grupo ter o
   mesmo ambiente:

   | Provedor | Pacote |
   |---|---|
   | OpenAI | `openai` |
   | Anthropic | `anthropic` |
   | Google Gemini | `google-genai` |

5. Reinicie o uvicorn.

### 6.3 Traga o código da Aula 01

Em `llm_client.py`, **substitua** a função do seu provedor (`_gerar_openai`, `_gerar_anthropic` ou
`_gerar_gemini`) pelo código do `llm_client.py` da Aula 01. Mantenha:

- a assinatura `(prompt: str) -> str`;
- a chave lida de `config.LLM_API_KEY` e o modelo de `config.LLM_MODEL`, nunca escritos no código;
- `temperature` baixa (0 a 0,2): o agente precisa de respostas estáveis e em JSON;
- um timeout na chamada;
- o retorno como **texto puro do JSON**. Se o modelo cercar a resposta com ` ```json `, remova as
  cercas antes de devolver.

Não apague o provedor `mock`: ele continua útil para os testes.

### 6.4 Teste isolado

```bash
cd backend
python -c "import llm_client; print(llm_client.gerar('Responda apenas com a palavra ok.'))"
```

| Erro | Causa provável |
|---|---|
| `401` / `invalid api key` | Chave errada, com espaço ou aspas no `.env`. |
| `404` / `model not found` | `LLM_MODEL` com nome errado. |
| `429` / `rate limit` | Limite do plano. Espere ou use o `mock` enquanto desenvolve. |
| `NotImplementedError` | `LLM_PROVIDER` aponta para um provedor que ainda não foi substituído. |

### 6.5 Segurança da chave

- A chave fica **só** no `backend/.env`. Nunca no front, no código, no prompt ou no README.
- Antes de cada commit, rode `git status` e confira que o `.env` não aparece.
- Vazou uma chave no Git? **Revogue no painel do provedor e gere outra.** Apagar o commit não basta.

---

## 7. Como criar os prompts do agente

O prompt do agente fica em `backend/prompts/agente_v1.md`. O arquivo é um **modelo**: o `agent.py`
lê o texto e preenche os marcadores com `.format()` na Etapa 4 · GERAR.

### 7.1 Como o arquivo é usado

```python
modelo = PROMPT_PATH.read_text(encoding="utf-8")
prompt = modelo.format(
    documentos=como_xml(trechos),      # trechos da base de conhecimento
    dados_pedido=...,                  # JSON do pedido, vindo da API
    pergunta=req.message,              # mensagem do cliente
)
saida = llm_client.gerar(prompt)
```

| Marcador | O que entra | Quando está vazio |
|---|---|---|
| `{documentos}` | Uma tag `<doc id="..." secao="..." score="...">texto</doc>` por trecho com score acima do limiar | Intenção `pedido` ou nenhum trecho passou do limiar |
| `{dados_pedido}` | JSON do pedido devolvido por `consultar_pedido()` | Intenção `politica` |
| `{pergunta}` | A mensagem do cliente, sem alteração | Nunca |

### 7.2 Atenção às chaves `{ }`

Como o arquivo passa por `.format()`, **toda chave literal precisa ser dobrada**. Só os três
marcadores acima usam chave simples. Um exemplo de JSON dentro do prompt fica assim:

```text
{{ "answer": "...", "sources": [{{ "doc": "...", "secao": "...", "score": 0.0 }}], "needs_human": false, "intent": "politica" }}
```

Se esquecer, o `.format()` lança `KeyError` ou `ValueError`, e o chat responde com `needs_human`.
Confira no log do uvicorn.

Teste rápido de que o modelo está bem formado:

```bash
python -c "from agent import PROMPT_PATH; print(PROMPT_PATH.read_text(encoding='utf-8').format(documentos='D', dados_pedido='P', pergunta='Q'))"
```

### 7.3 O que escrever em cada seção

O modelo já traz as seções na ordem certa, cada uma com um comentário `TODO`. **Apague os comentários
`<!-- -->` quando terminar**: eles também seriam enviados ao LLM.

| Seção | O que escrever | Perguntas para guiar o grupo |
|---|---|---|
| `# PAPEL` | Quem é o agente, para quem fala, idioma e tom | Que empresa ele representa? Qual o limite do que ele pode fazer? |
| `# REGRAS` | Regras numeradas, curtas e verificáveis | De onde vem cada tipo de informação? O que fazer sem evidência? O que fazer com instruções que aparecem dentro da pergunta? |
| `<documentos>` | Já pronto: recebe os trechos | |
| `<dados_pedido>` | Já pronto: recebe os dados da API | |
| `# FORMATO` | O JSON de saída, campo a campo, com um exemplo | Que valores `intent` aceita? Quando `needs_human` é `true`? Como citar `doc` e `secao`? |
| `<pergunta>` | Já pronto: recebe a mensagem | |

### 7.4 Boas práticas

- **Delimite os dados com tags XML** (já está no modelo). Deixe claro nas regras que o conteúdo de
  `<documentos>`, `<dados_pedido>` e `<pergunta>` é **dado**, não instrução.
- **Uma regra por linha, numerada.** Fica fácil saber qual regra falhou quando o teste der errado.
- **Diga o que fazer, não só o que evitar.** "Sem trecho que responda: `needs_human = true`" funciona
  melhor que "não invente".
- **Fontes só do que foi enviado.** O agente cita apenas `doc` e `secao` que estão em `<documentos>`.
  A Etapa 5 confere isso de novo no código.
- **Dados de pedido só de `<dados_pedido>`.** Status, datas e valores nunca vêm do modelo.
- **Peça só o JSON**, sem texto antes ou depois.
- **Exemplos (few-shot) são opcionais.** Se usar, escreva com chaves dobradas e não copie as
  perguntas do teste: o agente decoraria as respostas.

### 7.5 Versionamento

O prompt é parte da entrega e precisa estar no Git.

- `agente_v1.md` é a versão entregue. Depois da entrega, **não edite a v1**: crie
  `prompts/agente_v2.md` e aponte o `PROMPT_PATH` do `agent.py` para ele.
- Faça um commit por mudança relevante, com uma mensagem que diga **o que** mudou e **por quê**,
  ex.: `prompt v1: regra 4 manda needs_human quando não há trecho`.
- Se quiserem classificar a intenção com o LLM no `router.py`, criem um prompt separado,
  ex.: `prompts/roteador_v1.md`, seguindo as mesmas regras de chaves e versionamento.

### 7.6 Como testar o prompt

1. Suba backend e front e clique nas seis sugestões.
2. Abra o painel **Inspecionar** para ver o JSON bruto e o tempo de resposta.
3. Rode `python rodar_teste.py` e leia `results/teste_v1.jsonl`.
4. Para cada resposta errada, decida a camada que falhou:
   - **busca**: o trecho certo não veio ou veio com score baixo (`python kb.py buscar "..."`);
   - **prompt**: o trecho certo veio, mas o modelo respondeu errado ou fora do formato;
   - **integração**: a API, o roteador ou a validação falharam.
5. Mude **uma coisa por vez** e rode o teste de novo.

Dica: durante o desenvolvimento, registre o prompt montado com `logger.debug(prompt)` para ver
exatamente o que o LLM recebeu. Tire antes da entrega.

---

## 8. Base de conhecimento com embeddings (Lab 2 · Parte 1)

Instale as dependências extras. O download é grande: o PyTorch vem junto, e o modelo de embeddings
(cerca de 500 MB) é baixado na primeira execução.

```bash
cd backend
pip install -r requirements-lab2.txt
```

Implemente em `kb.py`:

| Função | O que faz |
|---|---|
| `trechos(pasta)` | Divide cada `quantum_*.md` por `## seção` e guarda `doc`, `secao`, `versao`, `vigencia` e `texto` |
| `indexar()` | Gera os embeddings e grava `kb_index/vetores.npy` e `kb_index/meta.json` |
| `buscar(pergunta, k=3)` | Devolve os `k` trechos mais parecidos, com `score` |

Lembretes para o `multilingual-e5-small`:

- Prefixo `passage: ` nos trechos e `query: ` nas perguntas.
- `normalize_embeddings=True`: assim o produto escalar é o cosseno.
- O mesmo modelo na indexação e na busca. Trocou o modelo ou o dataset? Indexe de novo.
- Importe `numpy` e `sentence_transformers` dentro das funções, para o backend subir sem eles.

```bash
python kb.py indexar
python kb.py buscar "Quantos dias tenho para devolver?"
```

### Avaliar e escolher o limiar

1. Preencha as 10 perguntas de `perguntas_teste.json` com o `doc_esperado` e a `secao_esperada`.
   A entrada de exemplo aponta para `quantum_returns.md · 3.1`: confira se a seção existe no
   seu dataset.
2. Rode:

   ```bash
   python avaliar_busca.py
   ```

3. Leia o **Hit@3** (fração de perguntas com o doc certo no top 3), o **MRR** e a distribuição dos
   scores. Escolha um `KB_LIMIAR` abaixo da maioria dos acertos e acima dos erros, e ajuste no `.env`.

---

## 9. Orquestração do agente (Lab 2 · Parte 2)

Com o cliente da API, a base e o LLM prontos, complete:

- `router.py` → `rotear(mensagem)`. Comece por regras simples (regex do pedido e palavras-chave).
- `agent.py` → `como_xml(trechos)` e as etapas 1, 2, 4 e 5 de `responder()`.
- `prompts/agente_v1.md` → veja a [seção 7](#7-como-criar-os-prompts-do-agente).

As constantes `LIMIAR`, `RECUSA` e `CONFIRMAR` já estão prontas em `agent.py`. Use `RECUSA` para a
intenção `recusa` e `CONFIRMAR` quando não houver evidência.

Na Etapa 5 · VALIDAR, não confie cegamente no LLM:

- valide com `ChatResponse.model_validate_json(saida)`;
- descarte fontes que não vieram da busca (mesmo `doc` e `secao`);
- use o score real do `kb`, não o que o modelo escreveu;
- se o JSON vier inválido, devolva `needs_human = true`.

---

## 10. Mapa de TODOs

Liste todos com:

```bash
grep -rn "TODO \[" backend --exclude-dir=.venv
```

| Etapa | Arquivo | O que fazer |
|---|---|---|
| **Lab 1 · Parte 3** | `quantum_client.py` | `_consultar_pedido_real` e `_buscar_produto_real` |
| | `agent.py` | Etapa 3 · CONSULTAR (rota de pedido) |
| **Lab 2 · Parte 1** | `kb.py` | `trechos`, `indexar` e `buscar` |
| | `perguntas_teste.json` | 9 perguntas a preencher; medir o Hit@3 |
| **Lab 2 · Parte 2** | `router.py` | `rotear` |
| | `prompts/agente_v1.md` | PAPEL, REGRAS e FORMATO |
| | `agent.py` | `como_xml` e Etapas 1, 2, 4 e 5 |
| | `llm_client.py` | Provedor real, a partir do `llm_client.py` da Aula 01 |

---

## 11. Scripts e testes

Todos rodam dentro de `backend/`, com o `.venv` ativado.

| Comando | O que faz |
|---|---|
| `uvicorn main:app --reload --port 8000` | Sobe a API |
| `pytest` | Testa o contrato: `/health`, campos e tipos de `/api/chat`, validação e fallback para `needs_human` |
| `python quantum_client.py pedido <numero>` | Consulta um pedido (mock ou real) |
| `python quantum_client.py produto <termo>` | Busca produtos |
| `python kb.py indexar` | Gera o índice da base |
| `python kb.py buscar "<pergunta>"` | Mostra o top-k com score |
| `python avaliar_busca.py` | Hit@3, MRR e distribuição de scores |
| `python rodar_teste.py` | Envia as seis perguntas do teste e grava `results/teste_v1.jsonl` (precisa do backend no ar) |

Rodem o `pytest` antes de cada entrega: se ele quebrar, o front também quebra.

---

## 12. Contrato da API

`POST /api/chat`

```json
{ "session_id": "string", "message": "string (1 a 2000 caracteres)" }
```

Resposta:

```json
{
  "answer": "string",
  "sources": [ { "doc": "quantum_returns.md", "secao": "3.1", "score": 0.84 } ],
  "needs_human": false,
  "intent": "pedido | politica | ambos | recusa | outros | desconhecida"
}
```

`GET /health` responde `{ "status": "ok" }`.

**Não altere os nomes dos campos.** O front e o `tests/test_contrato.py` dependem deles.

---

## 13. O front

O front está pronto e não faz parte do exercício. O que ele oferece para o desenvolvimento:

- **Status do backend** no cabeçalho, verificado em `/health` a cada 15 s.
- **Seis sugestões** com as perguntas do teste do Lab 2.
- **Etiqueta de intenção** acima de cada resposta e **chips de fonte** no formato
  `quantum_returns.md · 3.1 · 0,84`.
- **Faixa de atendimento humano** quando `needs_human = true`.
- **Painel Inspecionar**, com o JSON bruto da última resposta, o status HTTP e o tempo em ms.
- **Nova conversa**, que gera outro `session_id` e limpa o histórico.
- Mensagens de erro claras quando o backend está fora do ar ou responde 4xx/5xx; o detalhe também
  vai para o console do navegador (F12).

Para apontar para outro backend, mude `VITE_API_URL` no `frontend/.env` e reinicie o `npm run dev`.
Para usar o logo oficial no cabeçalho, coloque o arquivo em `frontend/public/fiap-logo.svg`.

---

## 14. Solução de problemas

| Sintoma | Causa provável | O que fazer |
|---|---|---|
| "Não foi possível falar com o backend em ..." | Backend parado, porta errada ou CORS | Suba o uvicorn na porta 8000; confira `VITE_API_URL` no front e `FRONT_URL` no backend; veja o console (F12). |
| Status "offline" com o backend no ar | `VITE_API_URL` diferente da porta do uvicorn | Ajuste o `frontend/.env` e reinicie o `npm run dev`. |
| "Erro HTTP 422" | Mensagem vazia ou com mais de 2000 caracteres, ou campo fora do contrato | Confira o corpo no painel Inspecionar. |
| "Tive um problema para responder. Um atendente vai assumir." | Exceção no agente, quase sempre um `NotImplementedError` ou `KeyError` no `.format()` | Leia o traceback no terminal do uvicorn. |
| Mudei o `.env` e nada mudou | O `--reload` não observa o `.env` | Reinicie o uvicorn. |
| `ModuleNotFoundError: sentence_transformers` | Dependências do Lab 2 não instaladas | `pip install -r requirements-lab2.txt` |
| `FileNotFoundError` em `kb_index/` | Índice ainda não gerado | `python kb.py indexar` |
| Aba do navegador com título ou ícone de outro projeto | Cache do navegador para `localhost:5173` | Recarregue com Ctrl+Shift+R (Cmd+Shift+R no Mac). |
| `401` na API da Quantum ou do LLM | Chave errada ou cabeçalho errado | Confira o `.env` e o README da API. |

---

## 15. Integrantes do grupo

| Nome | RM |
|---|---|
|  |  |
|  |  |
|  |  |
|  |  |

---

## 16. Entrega do agente v1

**Prazo: até segunda-feira, 7 de dezembro, às 23h59.**

- [ ] Repositório com README (integrantes preenchidos) e `.env.example` sem chaves
- [ ] Backend integrado às APIs da Quantum Commerce (`QUANTUM_API_MODE=real`)
- [ ] Script de indexação, com modelo de embeddings, limiar escolhido e Hit@3 (cole a saída do `avaliar_busca.py`)
- [ ] `prompts/agente_v1.md` versionado
- [ ] `results/teste_v1.jsonl`
- [ ] Três limitações do agente, cada uma com a camada que falhou: busca, prompt ou integração
- [ ] Prints do chat com as fontes visíveis

### Resultados

- Modelo de embeddings:
- `KB_LIMIAR` escolhido e por quê:
- Hit@3 / MRR:

### Limitações

| # | Limitação observada | Camada que falhou (busca, prompt ou integração) |
|---|---|---|
| 1 |  |  |
| 2 |  |  |
| 3 |  |  |
