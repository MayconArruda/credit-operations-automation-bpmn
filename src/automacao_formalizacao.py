import csv
import json
import logging
import re
from datetime import datetime
from pathlib import Path

# Configuração de Rastreabilidade e Auditoria (Requisitos de Governança)
BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_DIR = BASE_DIR / "data" / "input_contratos"
OUTPUT_DIR = BASE_DIR / "data" / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=OUTPUT_DIR / "auditoria_execucao.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    encoding="utf-8",
)


def mascarar_dados_sensiveis(texto: str) -> str:
    """Aplica anonimização de PII (CPF/CNPJ) em conformidade com a LGPD e sigilo bancário."""
    texto = re.sub(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b", "***.***.***-XX", texto)
    texto = re.sub(r"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b", "**.***.***/****-XX", texto)
    return texto


def extrair_campos(conteudo: str) -> dict:
    """Extrai pares chave-valor do documento de formalização."""
    dados = {}
    for linha in conteudo.strip().splitlines():
        if ":" in linha:
            chave, valor = linha.split(":", 1)
            dados[chave.strip()] = valor.strip()
    return dados


def validar_regras_negocio(dados: dict) -> tuple[str, list[str], str]:
    """
    Aplica regras de formalização, integrações (BNDES/Detran) e define prioridade de fila/SLA.
    Retorna: (status_triagem, lista_pendencias, prioridade_fila)
    """
    pendencias = []

    # Regra 1: Documentação obrigatória
    if dados.get("DOC_CNH_REPRESENTANTE") != "ANEXADO":
        pendencias.append("CNH do representante pendente ou ilegível")
    if dados.get("DOC_NOTA_FISCAL") != "ANEXADO":
        pendencias.append("Nota Fiscal do bem não anexada")

    # Regra 2: Validação de Chassi (17 caracteres padrão)
    chassi = dados.get("CHASSI_VEICULO", "")
    if len(chassi) != 17:
        pendencias.append("Chassi ausente ou fora do padrão de 17 dígitos")

    # Regra 3: Integração externa (Detran / Alienação Fiduciária)
    if dados.get("GARANTIA_DETRAN_ALIENACAO") != "VALIDADA":
        pendencias.append(f"Pendência integração Detran: {dados.get('GARANTIA_DETRAN_ALIENACAO')}")

    # Regra 4: Cálculo de SLA (dias em aberto) e criticidade financeira
    data_entrada = datetime.strptime(dados["DATA_ENTRADA"], "%Y-%m-%d")
    dias_fila = (datetime.now() - data_entrada).days

    if dias_fila >= 3 or float(dados.get("VALOR_FINANCIADO", 0)) >= 1000000:
        prioridade = "ALTA (SLA Crítico / Alto Valor)"
    elif pendencias:
        prioridade = "MÉDIA (Ação Corretiva)"
    else:
        prioridade = "NORMAL (Pronto para Formalização)"

    status = "COM_PENDENCIA" if pendencias else "APTO_ANALISE_HUMANA"
    return status, pendencias, prioridade


def processar_lote():
    arquivos = sorted(INPUT_DIR.glob("*.txt"))
    fila_trabalho = []
    dossies_ia = []

    logging.info(f"Iniciando lote de formalização. Arquivos encontrados: {len(arquivos)}")

    for arquivo in arquivos:
        conteudo_bruto = arquivo.read_text(encoding="utf-8")
        dados = extrair_campos(conteudo_bruto)
        op_id = dados.get("ID_OPERACAO", arquivo.name)

        status, pendencias, prioridade = validar_regras_negocio(dados)

        # Registro para Fila de Trabalho (Acompanhamento de Prazos e Pendências)
        fila_trabalho.append({
            "id_operacao": op_id,
            "modalidade": dados.get("MODALIDADE"),
            "data_entrada": dados.get("DATA_ENTRADA"),
            "status_triagem": status,
            "prioridade_fila": prioridade,
            "qtd_pendencias": len(pendencias),
            "detalhe_pendencias": " | ".join(pendencias) if pendencias else "Nenhuma",
        })

        # Dossiê seguro e anonimizado para Assistente de IA / Revisão Analítica
        conteudo_seguro = mascarar_dados_sensiveis(conteudo_bruto)
        dossies_ia.append({
            "id_operacao": op_id,
            "status": status,
            "prioridade": prioridade,
            "pendencias_detectadas": pendencias,
            "contexto_anonimizado_lgpd": conteudo_seguro,
            "prompt_sugerido_assistente": (
                f"Analise a operação {op_id} ({dados.get('MODALIDADE')}). "
                f"Pendências identificadas pelo motor de regras: {pendencias or 'Nenhuma'}. "
                "Gere um parecer objetivo para o analista de formalização sem expor dados pessoais."
            ),
        })

        logging.info(f"Operação {op_id} processada | Status: {status} | Prioridade: {prioridade}")

    # Exporta CSV da Fila de Trabalho
    csv_path = OUTPUT_DIR / "fila_trabalho_priorizada.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fila_trabalho[0].keys(), delimiter=";")
        writer.writeheader()
        writer.writerows(fila_trabalho)

    # Exporta JSON preparado para Assistente de IA com Governança
    json_path = OUTPUT_DIR / "dossie_anonimizado_ia.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(dossies_ia, f, indent=2, ensure_ascii=False)

    print(f"Processamento concluído: {len(arquivos)} operações avaliadas.")
    print(f"- Fila priorizada: {csv_path}")
    print(f"- Dossiê seguro (LGPD): {json_path}")


if __name__ == "__main__":
    processar_lote()