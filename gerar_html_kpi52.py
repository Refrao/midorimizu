import pandas as pd
import os
from datetime import datetime


def carregar_dados(caminho):
    """Carrega e concatena os arquivos CSV do KPI 52."""
    arquivos = [
        "KPI_52_BLOQUEIOS_1.csv",
        "KPI_52_BLOQUEIOS_2.csv",
        "KPI_52_BLOQUEIOS_3.csv",
        "KPI_52_BLOQUEIOS_4.csv",
        "KPI_52_BLOQUEIOS_5.csv",
        "KPI_52_BLOQUEIOS_6.csv",
    ]

    dfs = []
    for arquivo in arquivos:
        filepath = os.path.join(caminho, arquivo)
        if os.path.exists(filepath):
            df = pd.read_csv(
                filepath,
                sep=";",
                dtype={"COD_PROCESSO": "Int64", "VKONT": "Int64"},
            )
            dfs.append(df)

    if not dfs:
        raise FileNotFoundError(f"Nenhum arquivo CSV encontrado em: {caminho}")

    kpi = pd.concat(dfs, ignore_index=True)
    kpi = kpi[kpi["BUKRS"] == "2005"].copy()
    kpi["BUKRS"] = kpi["BUKRS"].astype(int)
    return kpi


def processar_dados(kpi):
    """Processa os dados e retorna as tabelas resumo."""
    kpi_cc = kpi[kpi["XBLNR"].isna()].copy()
    tipo_cc = kpi_cc.groupby("LOCKR").size().reset_index(name="qtd")

    kpi_fat = kpi[kpi["XBLNR"].notna()].copy()
    tipo_fat = kpi_fat.groupby("LOCKR").size().reset_index(name="qtd")

    resumo = {
        "total_registros": len(kpi),
        "total_conta_contrato": len(kpi_cc),
        "total_faturas": len(kpi_fat),
    }

    return tipo_cc, tipo_fat, resumo


def dataframe_para_html(df, titulo):
    """Converte um DataFrame em uma tabela HTML formatada."""
    if df.empty:
        return f"<p>Sem dados para: {titulo}</p>"

    linhas = ""
    for _, row in df.iterrows():
        linhas += "<tr>"
        for val in row:
            linhas += f"<td style=\"padding:8px 12px;border:1px solid #ddd;text-align:center;\">{val}</td>"
        linhas += "</tr>\n"

    cabecalho = ""
    for col in df.columns:
        cabecalho += f"<th style=\"padding:8px 12px;border:1px solid #ddd;background-color:#2e7d32;color:#fff;text-align:center;\">{col}</th>"

    return f"""
    <h3 style="color:#2e7d32;margin-top:24px;">{titulo}</h3>
    <table style="border-collapse:collapse;width:auto;font-family:Arial,sans-serif;font-size:14px;">
      <thead><tr>{cabecalho}</tr></thead>
      <tbody>{linhas}</tbody>
    </table>"""


def gerar_html(tipo_cc, tipo_fat, resumo):
    """Gera o conteudo HTML completo para envio por e-mail."""
    data_atual = datetime.now().strftime("%d/%m/%Y")

    tabela_cc = dataframe_para_html(tipo_cc, "Bloqueios por Conta Contrato (sem fatura)")
    tabela_fat = dataframe_para_html(tipo_fat, "Bloqueios por Fatura")

    html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Relatorio KPI 52 - Bloqueios</title>
</head>
<body style="margin:0;padding:0;background-color:#f5f5f5;font-family:Arial,sans-serif;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background-color:#f5f5f5;">
    <tr>
      <td align="center" style="padding:20px 0;">
        <table role="presentation" width="700" cellpadding="0" cellspacing="0" style="background-color:#ffffff;border-radius:8px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,0.1);">

          <!-- Cabecalho -->
          <tr>
            <td style="background-color:#2e7d32;padding:24px 32px;text-align:center;">
              <h1 style="margin:0;color:#ffffff;font-size:22px;">Relatorio KPI 52 - Bloqueios</h1>
              <p style="margin:6px 0 0;color:#c8e6c9;font-size:14px;">Data de geracao: {data_atual}</p>
            </td>
          </tr>

          <!-- Resumo -->
          <tr>
            <td style="padding:24px 32px;">
              <h2 style="color:#333;font-size:18px;margin-top:0;">Resumo Geral</h2>
              <table style="border-collapse:collapse;width:100%;font-size:14px;">
                <tr>
                  <td style="padding:10px 16px;background-color:#e8f5e9;border:1px solid #ddd;font-weight:bold;">Total de Registros</td>
                  <td style="padding:10px 16px;border:1px solid #ddd;text-align:center;">{resumo['total_registros']}</td>
                </tr>
                <tr>
                  <td style="padding:10px 16px;background-color:#e8f5e9;border:1px solid #ddd;font-weight:bold;">Bloqueios por Conta Contrato</td>
                  <td style="padding:10px 16px;border:1px solid #ddd;text-align:center;">{resumo['total_conta_contrato']}</td>
                </tr>
                <tr>
                  <td style="padding:10px 16px;background-color:#e8f5e9;border:1px solid #ddd;font-weight:bold;">Bloqueios por Fatura</td>
                  <td style="padding:10px 16px;border:1px solid #ddd;text-align:center;">{resumo['total_faturas']}</td>
                </tr>
              </table>

              <!-- Tabelas detalhadas -->
              {tabela_cc}
              {tabela_fat}
            </td>
          </tr>

          <!-- Rodape -->
          <tr>
            <td style="background-color:#e8f5e9;padding:16px 32px;text-align:center;font-size:12px;color:#666;">
              <p style="margin:0;">Relatorio gerado automaticamente - KPI 52 Bloqueios</p>
              <p style="margin:4px 0 0;">BUKRS 2005 | {data_atual}</p>
            </td>
          </tr>

        </table>
      </td>
    </tr>
  </table>
</body>
</html>"""
    return html


def salvar_html(html, caminho_saida):
    """Salva o HTML em arquivo."""
    with open(caminho_saida, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Arquivo HTML salvo em: {caminho_saida}")


if __name__ == "__main__":
    caminho_csv = os.path.join(os.path.expanduser("~"), "Downloads", "kpi")
    caminho_html = os.path.join(
        os.path.expanduser("~"), "Downloads", "kpi", "relatorio_kpi52.html"
    )

    kpi = carregar_dados(caminho_csv)
    tipo_cc, tipo_fat, resumo = processar_dados(kpi)
    html = gerar_html(tipo_cc, tipo_fat, resumo)
    salvar_html(html, caminho_html)
