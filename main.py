import json
import os
from pydantic import BaseModel, Field


class AnáliseChamado(BaseModel):
    categoria: str = Field(description="Categoria da mensagem")
    urgencia: str = Field(description="Nível de urgência: Baixo, Médio ou Alto")
    resumo: str = Field(description="Resumo claro da mensagem")


def classificar_chamado_mock(mensagem: str) -> AnáliseChamado:
    texto = mensagem.lower()

    if "cancelamento" in texto or "cobraram" in texto:
        return AnáliseChamado(
            categoria="Cancelamento",
            urgencia="Alto",
            resumo="Cliente insatisfeito solicitando cancelamento e contestando cobrança."
        )
    elif "erro" in texto or "não estou conseguindo" in texto:
        return AnáliseChamado(
            categoria="Suporte Técnico",
            urgencia="Médio",
            resumo="Problema técnico de acesso à conta reportado pelo usuário."
        )
    elif "desconto" in texto or "licenças" in texto:
        return AnáliseChamado(
            categoria="Vendas",
            urgencia="Médio",
            resumo="Interesse em planos corporativos e negociação de desconto."
        )
    else:
        return AnáliseChamado(
            categoria="Suporte Técnico",
            urgencia="Baixo",
            resumo="Agradecimento e feedback positivo sobre o atendimento."
        )


def processar_alerta_urgencia(chamado_id: str, analise: AnáliseChamado, mensagem_original: str):
    print("\n🚨 [ALERTA DE URGÊNCIA ALTA DETECTADO] 🚨")
    print(f"ID do Chamado: {chamado_id}")
    print(f"Categoria: {analise.categoria}")
    print(f"Resumo: {analise.resumo}")
    print(f"Mensagem Original: \"{mensagem_original}\"")
    print("--------------------------------------------------")


def main():
    if not os.path.exists("mock_emails.json"):
        print("❌ Arquivo 'mock_emails.json' não encontrado na pasta atual!")
        return

    with open("mock_emails.json", "r", encoding="utf-8") as f:
        chamados = json.load(f)

    resultados = []

    print("=== INICIANDO TRIAGEM DE CHAMADOS (MODO SIMULADO) ===\n")

    for chamado in chamados:
        id_ticket = chamado["id"]
        remetente = chamado["remetente"]
        mensagem = chamado["mensagem"]

        print(f"Analisando chamado {id_ticket} de {remetente}...")

        analise = classificar_chamado_mock(mensagem)

        registro = {
            "id": id_ticket,
            "remetente": remetente,
            "categoria": analise.categoria,
            "urgencia": analise.urgencia,
            "resumo": analise.resumo,
        }
        resultados.append(registro)

        if analise.urgencia == "Alto":
            processar_alerta_urgencia(id_ticket, analise, mensagem)

    with open("relatorio_triagem.json", "w", encoding="utf-8") as f:
        json.dump(resultados, f, ensure_ascii=False, indent=2)

    print("\n✅ Triagem concluída com sucesso! Relatório gerado em 'relatorio_triagem.json'.")


if __name__ == "__main__":
    main()
