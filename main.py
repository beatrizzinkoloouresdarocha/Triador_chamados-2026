import datetime
import json
import os
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from pydantic import BaseModel, Field

# Nome do arquivo Excel onde os dados serão salvos (Opção B)
NOME_EXCEL = "Relatorio_Chamados.xlsx"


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
            resumo="Cliente insatisfeito solicitando cancelamento e contestando cobrança.",
        )
    elif "erro" in texto or "não estou conseguindo" in texto:
        return AnáliseChamado(
            categoria="Suporte Técnico",
            urgencia="Médio",
            resumo="Problema técnico de acesso à conta reportado pelo usuário.",
        )
    elif "desconto" in texto or "licenças" in texto:
        return AnáliseChamado(
            categoria="Vendas",
            urgencia="Médio",
            resumo="Interesse em planos corporativos e negociação de desconto.",
        )
    else:
        return AnáliseChamado(
            categoria="Suporte Técnico",
            urgencia="Baixo",
            resumo="Agradecimento e feedback positivo sobre o atendimento.",
        )


def processar_alerta_urgencia(
    chamado_id: str, analise: AnáliseChamado, mensagem_original: str
):
    print("\n🚨 [ALERTA DE URGÊNCIA ALTA DETECTADO] 🚨")
    print(f"ID do Chamado: {chamado_id}")
    print(f"Categoria: {analise.categoria}")
    print(f"Resumo: {analise.resumo}")
    print(f'Mensagem Original: "{mensagem_original}"')
    print("--------------------------------------------------")


def salvar_em_excel(resultados):
    """Cria ou atualiza a planilha Excel com os chamados processados."""
    headers = ["ID", "Data/Hora", "Remetente", "Categoria", "Urgência", "Resumo"]

    # Se o arquivo não existir, cria e coloca cabeçalho
    if not os.path.exists(NOME_EXCEL):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Chamados"
        ws.append(headers)

        # Estilo do cabeçalho
        header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        header_fill = PatternFill(
            start_color="1F4E79", end_color="1F4E79", fill_type="solid"
        )

        for col_idx in range(1, len(headers) + 1):
            cell = ws.cell(row=1, column=col_idx)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center", vertical="center")
        wb.save(NOME_EXCEL)

    # Abre e adiciona os dados
    wb = openpyxl.load_workbook(NOME_EXCEL)
    ws = wb["Chamados"]

    data_hora = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    thin_border = Border(
        left=Side(style="thin", color="D9D9D9"),
        right=Side(style="thin", color="D9D9D9"),
        top=Side(style="thin", color="D9D9D9"),
        bottom=Side(style="thin", color="D9D9D9"),
    )

    for item in resultados:
        nova_linha = [
            item["id"],
            data_hora,
            item["remetente"],
            item["categoria"],
            item["urgencia"],
            item["resumo"],
        ]
        ws.append(nova_linha)

        # Formata a última linha inserida
        row_idx = ws.max_row
        for col_idx in range(1, len(nova_linha) + 1):
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.border = thin_border
            cell.alignment = Alignment(vertical="center")
            if col_idx in [1, 2, 5]:  # Centraliza ID, Data e Urgência
                cell.alignment = Alignment(
                    horizontal="center", vertical="center"
                )

    # Ajusta largura das colunas
    for col in ws.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        col_letter = get_column_letter(col[0].column)
        ws.column_dimensions[col_letter].width = max(max_len + 3, 12)

    ws.column_dimensions["F"].width = 40  # Resumo mais largo
    wb.save(NOME_EXCEL)


def main():
    if not os.path.exists("mock_emails.json"):
        print("❌ Arquivo 'mock_emails.json' não encontrado na pasta atual!")
        return

    # Usando utf-8-sig para ignorar a assinatura BOM no arquivo JSON
    with open("mock_emails.json", "r", encoding="utf-8-sig") as f:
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

    # 1. Salva em arquivo JSON
    with open("relatorio_triagem.json", "w", encoding="utf-8") as f:
        json.dump(resultados, f, ensure_ascii=False, indent=2)

    # 2. Salva na Planilha Excel (Opção B)
    salvar_em_excel(resultados)

    print(
        "\n✅ Triagem concluída com sucesso!"
    )
    print("📄 Relatório JSON salvo em: 'relatorio_triagem.json'")
    print(f"📊 Relatório Excel salvo em: '{NOME_EXCEL}'")


if __name__ == "__main__":
    main()