# dataset

Esta pasta guarda a base de conhecimento do agente: as políticas da Quantum Commerce.

**Copie para cá os arquivos `quantum_*.md` do dataset da Aula 01** (devolução, garantia, avaria, FAQ etc.).
O starter não traz conteúdo de políticas.

```
dataset/
├── README.md
├── quantum_returns.md
├── quantum_....md
└── ...
```

O `kb.py` lê esta pasta pelo `DATASET_DIR` do `.env` do backend (padrão: `../dataset`)
e divide cada arquivo pelas seções `## `. Por isso:

- mantenha o nome no padrão `quantum_*.md`;
- não renomeie as seções: o agente cita `doc` e `secao` exatamente como estão aqui;
- mudou algum arquivo? rode `python kb.py indexar` de novo.
