"""Generate a minimal workbook with fictitious data for local demos and CI."""

from io import BytesIO

from openpyxl import Workbook


def demo_workbook():
    sheets = {
        "SEG_REGIAO": (
            "REGI_ID_REGIAO REGI_NM_REGIAO REGI_FL_SITUAC",
            [(1, "Região fictícia", "A")],
        ),
        "SEG_MUNICIPIO": (
            "MUNI_ID_MUNICIPIO MUNI_CD_IBGE MUNI_NM_MUNICIPIO REGI_ID_REGIAO MUNI_FL_SITUAC",
            [(1, 9999999, "Município fictício", 1, "A")],
        ),
        "SEG_RISP": (
            "RISP_ID_RISP RISP_NR_RISP RISP_NM_RISP RISP_DS_AREA RISP_FL_SITUAC",
            [(1, 1, "RISP fictícia", None, "A")],
        ),
        "SEG_AISP": (
            "AISP_ID_AISP AISP_NR_AISP AISP_NM_AISP AISP_DS_AREA RISP_ID_RISP AISP_FL_SITUAC",
            [(1, 1, "AISP fictícia", None, 1, "A")],
        ),
        "SEG_CISP": (
            "CISP_ID_CISP CISP_NR_CISP CISP_NM_CISP CISP_DS_UNIDADE_TERRITORIAL CISP_FL_SITUAC",
            [(1, 1, "CISP fictícia", None, "A")],
        ),
        "SEG_CISP_MUNICIPIO": (
            "CIMU_ID_CISP_MUNICIPIO CISP_ID_CISP MUNI_ID_MUNICIPIO",
            [(1, 1, 1)],
        ),
        "SEG_PERIODO": (
            "PERI_ID_PERIODO PERI_NR_MES PERI_NR_ANO",
            [(1, 1, 2025), (2, 2, 2025)],
        ),
        "SEG_CATEGORIA_OCORRENCIA": (
            "CAOC_ID_CATEGORIA_OCORRENCIA CAOC_NM_CATEGORIA CAOC_FL_SITUAC",
            [(1, "Categoria fictícia", "A")],
        ),
        "SEG_TIPO_OCORRENCIA": (
            "TIOC_ID_TIPO_OCORRENCIA TIOC_CD_TIPO_OCORRENCIA TIOC_NM_TIPO_OCORRENCIA "
            "CAOC_ID_CATEGORIA_OCORRENCIA TIOC_FL_SITUAC",
            [(1, "demo", "Indicador fictício", 1, "A")],
        ),
        "SEG_REGISTRO_MENSAL": (
            "REME_ID_REGISTRO_MENSAL CISP_ID_CISP AISP_ID_AISP PERI_ID_PERIODO REME_QT_REGISTRO_OCORRENCIAS",
            [(1, 1, 1, 1, 12), (2, 1, 1, 2, 18)],
        ),
        "SEG_OCORRENCIA_MENSAL": (
            "OCME_ID_OCORRENCIA_MENSAL REME_ID_REGISTRO_MENSAL TIOC_ID_TIPO_OCORRENCIA OCME_QT_OCORRENCIA",
            [(1, 1, 1, 2), (2, 2, 1, 3)],
        ),
    }
    workbook = Workbook(write_only=True)
    for name, (columns, rows) in sheets.items():
        sheet = workbook.create_sheet(name)
        sheet.append(columns.split())
        for row in rows:
            sheet.append(row)

    buffer = BytesIO()
    workbook.save(buffer)
    buffer.seek(0)
    return buffer
