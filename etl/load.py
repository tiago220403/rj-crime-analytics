"""Load the normalized original workbook, with validation and atomic upserts."""
import argparse
import os
from pathlib import Path
import pandas as pd

TABLES = ['SEG_REGIAO','SEG_MUNICIPIO','SEG_RISP','SEG_AISP','SEG_CISP','SEG_CISP_MUNICIPIO','SEG_PERIODO','SEG_CATEGORIA_OCORRENCIA','SEG_TIPO_OCORRENCIA','SEG_REGISTRO_MENSAL','SEG_OCORRENCIA_MENSAL']
KEYS = {'SEG_REGIAO':['REGI_NM_REGIAO'],'SEG_MUNICIPIO':['MUNI_CD_IBGE'],'SEG_RISP':['RISP_NR_RISP'],'SEG_AISP':['AISP_NR_AISP'],'SEG_CISP':['CISP_NR_CISP'],'SEG_CISP_MUNICIPIO':['CISP_ID_CISP','MUNI_ID_MUNICIPIO'],'SEG_PERIODO':['PERI_NR_MES','PERI_NR_ANO'],'SEG_CATEGORIA_OCORRENCIA':['CAOC_NM_CATEGORIA'],'SEG_TIPO_OCORRENCIA':['TIOC_CD_TIPO_OCORRENCIA'],'SEG_REGISTRO_MENSAL':['CISP_ID_CISP','PERI_ID_PERIODO'],'SEG_OCORRENCIA_MENSAL':['REME_ID_REGISTRO_MENSAL','TIOC_ID_TIPO_OCORRENCIA']}
FK = {'SEG_MUNICIPIO':{'REGI_ID_REGIAO':'SEG_REGIAO'},'SEG_AISP':{'RISP_ID_RISP':'SEG_RISP'},'SEG_CISP_MUNICIPIO':{'CISP_ID_CISP':'SEG_CISP','MUNI_ID_MUNICIPIO':'SEG_MUNICIPIO'},'SEG_TIPO_OCORRENCIA':{'CAOC_ID_CATEGORIA_OCORRENCIA':'SEG_CATEGORIA_OCORRENCIA'},'SEG_REGISTRO_MENSAL':{'CISP_ID_CISP':'SEG_CISP','AISP_ID_AISP':'SEG_AISP','PERI_ID_PERIODO':'SEG_PERIODO'},'SEG_OCORRENCIA_MENSAL':{'REME_ID_REGISTRO_MENSAL':'SEG_REGISTRO_MENSAL','TIOC_ID_TIPO_OCORRENCIA':'SEG_TIPO_OCORRENCIA'}}
DEFAULT = Path(__file__).resolve().parents[1] / 'datasets' / 'PLANILHA EXPLICADA.xlsx'

def extract(path=DEFAULT):
    return pd.read_excel(path, sheet_name=TABLES, engine='openpyxl')

def validate(frames):
    for table in TABLES:
        df=frames[table]
        if df.empty or df.iloc[:,0].isna().any() or df.iloc[:,0].duplicated().any() or df[KEYS[table]].isna().any().any() or df.duplicated(KEYS[table]).any():
            raise ValueError(f'Invalid keys: {table}')
        for column,parent in FK.get(table,{}).items():
            if not df[column].isin(frames[parent].iloc[:,0]).all():
                raise ValueError(f'Orphan foreign key: {table}.{column}')
        for column in df.columns:
            if '_QT_' in column:
                n=pd.to_numeric(df[column],errors='raise')
                if n.isna().any() or (n<0).any() or (n%1!=0).any():
                    raise ValueError(f'Invalid count: {table}.{column}')
    if not frames['SEG_PERIODO']['PERI_NR_MES'].between(1,12).all():
        raise ValueError('Invalid month')
    return {t:len(frames[t]) for t in TABLES}

def load(frames):
    import pymysql
    conn=pymysql.connect(host=os.getenv('DB_HOST','localhost'),port=int(os.getenv('DB_PORT','3306')),user=os.environ['DB_USER'],password=os.environ['DB_PASSWORD'],database=os.getenv('DB_NAME','seg_dashboard'),charset='utf8mb4',autocommit=False)
    try:
        with conn.cursor() as cur:
            for table in TABLES:
                df=frames[table]; cols=list(df.columns)
                # Explicit schema allowlist: verify workbook columns against database.
                cur.execute(f'SHOW COLUMNS FROM `{table}`')
                if cols != [r[0] for r in cur.fetchall()]:
                    raise ValueError(f'Unexpected columns: {table}')
                # Reject reused surrogate IDs with different natural keys.
                cur.execute(f'SELECT {",".join(f"`{c}`" for c in [cols[0],*KEYS[table]])} FROM `{table}`')
                existing={r[0]:tuple(r[1:]) for r in cur.fetchall()}
                reverse={v:k for k,v in existing.items()}
                for row in df[[cols[0],*KEYS[table]]].itertuples(index=False,name=None):
                    if (row[0] in existing and existing[row[0]]!=tuple(row[1:])) or (tuple(row[1:]) in reverse and reverse[tuple(row[1:])]!=row[0]):
                        raise ValueError(f'Conflicting identifiers: {table}')
                sql=f'INSERT INTO `{table}` ({",".join(f"`{c}`" for c in cols)}) VALUES ({",".join(["%s"]*len(cols))}) ON DUPLICATE KEY UPDATE '+','.join(f'`{c}`=VALUES(`{c}`)' for c in cols[1:])
                data=df.astype(object).where(pd.notna(df),None)
                for start in range(0,len(df),1000):
                    cur.executemany(sql,list(data.iloc[start:start+1000].itertuples(index=False,name=None)))
        conn.commit()
    except Exception:
        conn.rollback(); raise
    finally: conn.close()

def main():
    parser = argparse.ArgumentParser()
    source = parser.add_mutually_exclusive_group()
    source.add_argument('--input', type=Path, default=DEFAULT)
    source.add_argument('--demo', action='store_true')
    parser.add_argument('--validate-only', action='store_true')
    args = parser.parse_args()
    if args.demo:
        from etl.demo import demo_workbook
        with demo_workbook() as workbook:
            frames = extract(workbook)
    else:
        if not args.input.is_file():
            parser.error('Workbook missing. See README for authorized import or use --demo.')
        frames = extract(args.input)
    print(validate(frames))
    if not args.validate_only:
        load(frames)
if __name__=='__main__': main()
