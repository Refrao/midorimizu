import pandas as pd
import glob
import os

# Importar arquivos

arquivos = [
    "KPI_52_BLOQUEIOS_1.csv",
    "KPI_52_BLOQUEIOS_2.csv",
    "KPI_52_BLOQUEIOS_3.csv",
    "KPI_52_BLOQUEIOS_4.csv",
    "KPI_52_BLOQUEIOS_5.csv",
    "KPI_52_BLOQUEIOS_6.csv",
]

caminho = os.path.join(os.path.expanduser("~"), "Downloads", "kpi")

dfs = []
for arquivo in arquivos:
    df = pd.read_csv(
        os.path.join(caminho, arquivo),
        sep=";",
        dtype={"COD_PROCESSO": "Int64", "VKONT": "Int64"},
    )
    dfs.append(df)

kpi = pd.concat(dfs, ignore_index=True)

# Filtrar arquivos e excluir final da tabela

kpi = kpi[kpi["BUKRS"] == "2005"].copy()
kpi["BUKRS"] = kpi["BUKRS"].astype(int)

# Criar tabela clientes por conta contrato e join

kpi_cc = kpi[kpi["XBLNR"].isna()].copy()

crclientes = crclientes.rename(columns={"numero_cliente": "BUKRS"})

# Saber o que não está no SAP/Synergia

result_cc = kpi_cc[~kpi_cc["VKONT"].isin(crclientes["numero_cliente"])].copy()

tipo_cc = (
    result_cc.groupby("LOCKR")
    .size()
    .reset_index(name="qtd")
)

# Cria tabela de faturas e análise

kpi_fat = kpi[kpi["XBLNR"].notna()].copy()

tipo_fat = (
    kpi_fat.groupby("LOCKR")
    .size()
    .reset_index(name="qtd")
)
