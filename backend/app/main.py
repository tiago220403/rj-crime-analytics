import os
from contextlib import closing
from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app=FastAPI(title='RJ Crime Analytics',version='1.0.0')
app.add_middleware(CORSMiddleware,allow_origins=['http://localhost:5173','http://localhost:8080'],allow_methods=['GET'],allow_headers=['*'])

def query(sql,params=()):
    import pymysql
    try:
        with closing(pymysql.connect(host=os.getenv('DB_HOST','localhost'),port=int(os.getenv('DB_PORT','3306')),user=os.environ['DB_USER'],password=os.environ['DB_PASSWORD'],database=os.getenv('DB_NAME','seg_dashboard'),cursorclass=pymysql.cursors.DictCursor,connect_timeout=5,read_timeout=20)) as conn:
            with conn.cursor() as cur:
                cur.execute(sql,params); return cur.fetchall()
    except pymysql.MySQLError as exc:
        raise HTTPException(503,'Banco de dados indisponível') from exc

BASE=' FROM SEG_REGISTRO_MENSAL r JOIN SEG_PERIODO p ON p.PERI_ID_PERIODO=r.PERI_ID_PERIODO JOIN SEG_AISP a ON a.AISP_ID_AISP=r.AISP_ID_AISP JOIN SEG_RISP g ON g.RISP_ID_RISP=a.RISP_ID_RISP '
@app.get('/api/health')
def health():
    query('SELECT 1'); return {'status':'ok'}
@app.get('/api/filters')
def filters():
    return {**({'demo': True} if os.getenv('RJ_DEMO') == '1' else {}), 'years':query('SELECT DISTINCT PERI_NR_ANO AS year FROM SEG_PERIODO ORDER BY year'), 'indicators':query('SELECT TIOC_CD_TIPO_OCORRENCIA AS code,TIOC_NM_TIPO_OCORRENCIA AS name FROM SEG_TIPO_OCORRENCIA ORDER BY name'),'regions':query('SELECT RISP_NR_RISP AS id,RISP_NM_RISP AS name FROM SEG_RISP ORDER BY id')}
@app.get('/api/dashboard')
def dashboard(year:int=Query(2025,ge=2000,le=2100),indicator:str=Query('bo',max_length=50),region:int|None=Query(None,ge=1,le=7)):
    params=[]; source=BASE; metric='r.REME_QT_REGISTRO_OCORRENCIAS'
    if indicator!='bo':
        if not query('SELECT 1 FROM SEG_TIPO_OCORRENCIA WHERE TIOC_CD_TIPO_OCORRENCIA=%s',(indicator,)): raise HTTPException(404,'Indicador desconhecido')
        source+=' JOIN SEG_OCORRENCIA_MENSAL o ON o.REME_ID_REGISTRO_MENSAL=r.REME_ID_REGISTRO_MENSAL JOIN SEG_TIPO_OCORRENCIA t ON t.TIOC_ID_TIPO_OCORRENCIA=o.TIOC_ID_TIPO_OCORRENCIA '
        metric='o.OCME_QT_OCORRENCIA'
    where=' WHERE p.PERI_NR_ANO=%s'; params.append(year)
    if indicator!='bo': where+=' AND t.TIOC_CD_TIPO_OCORRENCIA=%s'; params.append(indicator)
    if region is not None: where+=' AND g.RISP_NR_RISP=%s'; params.append(region)
    monthly=query(f'SELECT p.PERI_NR_MES AS month,SUM({metric}) AS total'+source+where+' GROUP BY month ORDER BY month',params)
    regions=query(f'SELECT g.RISP_NR_RISP AS id,g.RISP_NM_RISP AS name,SUM({metric}) AS total'+source+where+' GROUP BY id,name ORDER BY id',params)
    for row in monthly+regions: row['total']=int(row['total'])
    return {'year':year,'indicator':indicator,'total':sum(x['total'] for x in monthly),'monthly':monthly,'regions':regions}
