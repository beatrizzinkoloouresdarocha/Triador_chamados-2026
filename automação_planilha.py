import datetime
import os
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

NOME_ARQUIVO = "Relatorio_Emails_Classificados.xlsx"


def inicializar_ou_carregar_planilha():
    """Garante que a planilha exista com os cabeçalhos e estilos adequados."""
    headers = [
        "Data/Hora",
        "Remetente",
        "Assunto",
        "Categoria",
        "Urgência",
        "Resumo",
        "Ação Necessária",
    ]

    if not os.path.exists(NOME_ARQUIVO):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Emails_Processados"

        # Escreve o cabeçalho
        ws.append(headers)

        # Estilização do Cabeçalho
        header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        header_fill = PatternFill(
            start_color="1F4E79", end_color="1F4E79", fill_type="solid"
        )  # Azul Escuro

        for col_idx in range(1, len(headers) + 1):
            cell = ws.cell(row=1, column=col_idx)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center", vertical="center")

        wb.save(NOME_ARQUIVO)
        print(f"✅ Arquivo '{NOME_ARQUIVO}' criado com sucesso!")

    return NOME_ARQUIVO


def salvar_email_na_planilha(dados_email):
    """Adiciona uma nova linha com os dados da classificação no final da planilha."""
    inicializar_ou_carregar_planilha()

    wb = openpyxl.load_workbook(NOME_ARQUIVO)
    ws = wb["Emails_Processados"]

    # Monta a linha com a data/hora atual
    data_hora_atual = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    nova_linha = [
        data_hora_atual,
        dados_email.get("remetente", "Desconhecido"),
        dados_email.get("assunto", "Sem Assunto"),
        dados_email.get("categoria", "Geral"),
        dados_email.get("urgencia", "Média"),
        dados_email.get("resumo", "Sem resumo disponível"),
        dados_email.get("acao", "Verificar manualmente"),
    ]

    ws.append(nova_linha)

    # Aplica formatação simples na linha recém-adicionada
    row_idx = ws.max_row
    thin_border = Border(
        left=Side(style="thin", color="D9D9D9"),
        right=Side(style="thin", color="D9D9D9"),
        top=Side(style="thin", color="D9D9D9"),
        bottom=Side(style="thin", color="D9D9D9"),
    )

    for col_idx in range(1, len(nova_linha) + 1):
        cell = ws.cell(row=row_idx, column=col_idx)
        cell.border = thin_border
        cell.alignment = Alignment(vertical="center")
        if col_idx in [1, 5]:  # Centralizar Data/Hora e Urgência
            cell.alignment = Alignment(horizontal="center", vertical="center")

    # Ajusta a largura das colunas automaticamente
    for col in ws.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        col_letter = get_column_letter(col[0].column)
        ws.column_dimensions[col_letter].width = max(max_len + 3, 14)

    ws.column_dimensions["F"].width = 35  # Ajuste extra para o resumo

    wb.save(NOME_ARQUIVO)
    print(f"📊 Registro adicionado com sucesso na linha {row_idx}!")


# ==========================================
# TESTE DO FLUXO (SIMULAÇÃO)
# ==========================================
if __name__ == "__main__":
    # Simulação de e-mails processados (mock ou saída do Gemini)
    emails_simulados = [
        {
            "remetente": "suporte@servidor.com",
            "assunto": "Queda no Servidor Principal",
            "categoria": "TI / Infraestrutura",
            "urgencia": "Alta",
            "resumo": "Servidor de banco de dados offline desde 10:00.",
            "acao": "Acionar equipe de plantão imediatamente",
        },
        {
            "remetente": "compras@fornecedor.com",
            "assunto": "Envio da Nota Fiscal #8821",
            "categoria": "Financeiro",
            "urgencia": "Média",
            "resumo": "Fatura dos serviços prestados em Julho.",
            "acao": "Agendar pagamento no sistema",
        },
        {
            "remetente": "marketing@parceiro.com",
            "assunto": "Convite para Webinar de IA",
            "categoria": "Eventos",
            "urgencia": "Baixa",
            "resumo": "Convite para evento online sobre tendências de tecnologia.",
            "acao": "Arquivar",
        },
    ]

    print("🚀 Iniciando teste de gravação em lote...\n")
    for email in emails_simulados:
        salvar_email_na_planilha(email)

    print("\n🎉 Teste concluído com sucesso!")