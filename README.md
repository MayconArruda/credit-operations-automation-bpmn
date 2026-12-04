# Automação de Triagem Documental e Mapeamento BPMN — Formalização de Operações

Projeto de automação de processos, regras de negócio e governança de dados aplicado à rotina de **Formalização de Operações de Crédito e Financiamento** (modalidades como CDC Frota e FINAME/BNDES).

## Objetivo de Negócio

Reduzir o tempo operacional gasto em conferências manuais e repetitivas de documentos (CNH, Nota Fiscal, Chassi e status de garantia/alienação), estruturando filas priorizadas por SLA e gerando dossiês anonimizados em conformidade com a **LGPD** para apoiar o analista nas análises que exigem julgamento crítico.

---

## Mapeamento de Processos (BPMN 2.0)

### 1. Processo Atual (AS-IS) — Triagem Manual

No fluxo tradicional, o analista realiza a conferência campo a campo manualmente e consulta sistemas externos sem pré-triagem, gerando gargalos operacionais, retrabalho na cobrança de pendências e risco de perda de SLA.

![Processo AS-IS](bpmn/01_processo_as_is.png)

### 2. Processo Automatizado (TO-BE) — Motor de Regras & Governança LGPD

Com a automação em Python, o dossiê passa por validação imediata de regras de negócio, classificação automática de prioridades na fila de trabalho e anonimização de dados sensíveis antes da revisão analítica.

![Processo TO-BE](bpmn/02_processo_to_be.png)

---

## Regras de Negócio e Governança Implementadas

- **Validação Documental Automatizada:** Conferência obrigatória de anexos (CNH do representante e Nota Fiscal) e validação estrutural do número de Chassi (padrão de 17 caracteres).
- **Monitoramento de Integrações Externas:** Verificação automática de pendências junto a órgãos e plataformas externas (ex.: status de alienação fiduciária no Detran e enquadramento BNDES).
- **Gestão de Filas e Prazos (SLA):** Priorização dinâmica das operações (`ALTA`, `MÉDIA` e `NORMAL`) considerando dias em aberto na fila e criticidade financeira da operação, exportada em `data/output/fila_trabalho_priorizada.csv`.
- **Proteção de Dados (LGPD) e Sigilo Bancário:** Mascaramento automático de informações pessoalmente identificáveis (CPF e CNPJ) antes da geração de contexto estruturado para assistentes de IA (`data/output/dossie_anonimizado_ia.json`).
- **Rastreabilidade e Auditoria:** Registro cronológico detalhado de cada etapa executada pelo motor de regras no arquivo `data/output/auditoria_execucao.log`.

---

## Estrutura do Repositório

```text
credit-operations-automation-bpmn/
├── bpmn/
│   ├── 01_processo_as_is.png          # Diagrama BPMN do fluxo manual atual
│   └── 02_processo_to_be.png          # Diagrama BPMN do fluxo automatizado proposto
├── data/
│   ├── input_contratos/               # Dossiês fictícios de entrada (.txt)
│   └── output/                        # Saídas geradas automaticamente (CSV, JSON e LOG)
├── src/
│   └── automacao_formalizacao.py      # Motor de regras, gestão de SLA e anonimização LGPD
├── requirements.txt
└── README.md
```

---

## Como Executar Localmente

1. Clone este repositório:
   ```bash
   git clone https://github.com/MayconArruda/credit-operations-automation-bpmn.git
   ```
2. Acesse a pasta do projeto e execute o script principal (requer apenas Python 3.10+):
   ```bash
   python src/automacao_formalizacao.py

   ```
