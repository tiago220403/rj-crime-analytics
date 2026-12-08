import pytest
from etl.demo import demo_workbook
from etl.load import DEFAULT, extract, validate

@pytest.fixture(scope='module')
def frames():
    with demo_workbook() as workbook:
        return extract(workbook)

def test_demo_snapshot(frames):
    counts = validate(frames)
    assert len(counts) == 11
    assert counts['SEG_REGISTRO_MENSAL'] == 2
    assert frames['SEG_REGISTRO_MENSAL']['REME_QT_REGISTRO_OCORRENCIAS'].sum() == 30

@pytest.mark.skipif(not DEFAULT.is_file(), reason='Authorized A3 workbook is optional')
def test_original_snapshot():
    frames = extract()
    counts=validate(frames)
    assert counts['SEG_REGISTRO_MENSAL']==1644
    assert counts['SEG_OCORRENCIA_MENSAL']==83844
    assert counts['SEG_TIPO_OCORRENCIA']==51
    assert frames['SEG_REGISTRO_MENSAL']['REME_QT_REGISTRO_OCORRENCIAS'].sum()==965208

def test_duplicate_rejected(frames):
    import pandas as pd
    bad=dict(frames); table='SEG_PERIODO'; bad[table]=pd.concat([frames[table],frames[table].iloc[:1]])
    with pytest.raises(ValueError,match='Invalid keys'): validate(bad)

def test_orphan_rejected(frames):
    bad=dict(frames); table='SEG_REGISTRO_MENSAL'; bad[table]=frames[table].copy(); bad[table].loc[0,'CISP_ID_CISP']=999999
    with pytest.raises(ValueError,match='Orphan'): validate(bad)
