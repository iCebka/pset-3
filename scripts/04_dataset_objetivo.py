"""H12_U30 ±90: última valoración en ventana, incluye candidatas inmaduras.
Mantiene histórico con valor inicial positivo; sin imputación, features ni splits.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
from src.config import (PROCESADOS, CSVS, HORIZONTE_MESES, TOLERANCIA_DIAS,
                        UMBRAL_DEPRECIACION, OBJETIVO)
from src.datos import leer_gold
from src.objetivo import construir_objetivo, buscar_ultima_futura

KEY = ['PLAYER_ID', 'VALUATION_DATE']
FUT = ['FECHA_OBJETIVO', 'FUT_FECHA', 'FUT_VALOR_EUR', 'DESV_DIAS']
INICIO_DESCRIPTIVO = pd.Timestamp('2014-01-01')
RESERVA_DESCRIPTIVA = pd.Timestamp('2023-07-01')


def comparar_reglas(v, f, dev):
    """Contrasta el nuevo objetivo con 03 en la misma cohorte madura de desarrollo."""
    suf = f'_H{HORIZONTE_MESES}'
    anterior = pd.read_csv(PROCESADOS/'02_valuaciones_horizontes.csv',
                          usecols=KEY+[c+suf for c in FUT],
                          parse_dates=['VALUATION_DATE','FUT_FECHA'+suf])
    anterior = anterior.sort_values(KEY).reset_index(drop=True)
    assert anterior[KEY].equals(v[KEY])
    valid = anterior['DESV_DIAS'+suf].abs().le(TOLERANCIA_DIAS)
    assert valid.equals(f.FUT_FECHA.notna())
    sel = dev & valid & v.MARKET_VALUE_IN_EUR.gt(0)
    actual = v.loc[sel,'MARKET_VALUE_IN_EUR']
    a = anterior.loc[sel,'FUT_VALOR_EUR'+suf]
    b = f.loc[sel,'FUT_VALOR_EUR']
    assert f.loc[sel,'FUT_FECHA'].ge(anterior.loc[sel,'FUT_FECHA'+suf]).all()
    rows=[]
    for u in (20,30,40,50,60):
        y = 100*a <= (100-u)*actual
        z = 100*b <= (100-u)*actual
        for regla, valor, objetivo in [('cercana',a,y),('ultima',b,z)]:
            perdida = actual-valor
            anual = objetivo.groupby(v.loc[sel,'VALUATION_DATE'].dt.year).mean()*100
            rows.append(dict(regla=regla,umbral=u,n=len(actual),positivos=int(objetivo.sum()),
                prevalencia_pct=100*objetivo.mean(),perdida_mediana=perdida[objetivo].median(),
                cobertura_monetaria_pct=100*perdida[objetivo].sum()/perdida[perdida.gt(0)].sum(),
                anual_min_pct=anual.min(),anual_max_pct=anual.max(),anual_std_pp=anual.std(ddof=1),
                fecha_cambiada=int(f.loc[sel,'FUT_FECHA'].ne(anterior.loc[sel,'FUT_FECHA'+suf]).sum()),
                etiqueta_cambiada=int(y.ne(z).sum()),de_0_a_1=int((~y&z).sum()),de_1_a_0=int((y&~z).sum())))
    pd.DataFrame(rows).to_csv(CSVS/'04_comparacion_reglas_desarrollo.csv',index=False)


def main():
    CSVS.mkdir(parents=True, exist_ok=True)
    PROCESADOS.mkdir(parents=True, exist_ok=True)
    v = leer_gold('fact_player_valuation')
    v.VALUATION_DATE = pd.to_datetime(v.VALUATION_DATE)
    v = v.sort_values(KEY).reset_index(drop=True)
    assert not v.duplicated(KEY).any()
    d = v.assign(ULTIMA_VALORACION=v.groupby('PLAYER_ID').VALUATION_DATE.transform('max'))
    f = buscar_ultima_futura(v,HORIZONTE_MESES,TOLERANCIA_DIAS)
    # Verificar pertenencia de cada candidata a Gold y límites inclusivos.
    presente = f.FUT_FECHA.notna()
    assert presente.equals(f.FUT_VALOR_EUR.notna())
    assert presente.equals(f.DESV_DIAS.notna())
    assert f.loc[presente,'DESV_DIAS'].abs().le(TOLERANCIA_DIAS).all()
    assert f.loc[presente,'FUT_FECHA'].gt(v.loc[presente,'VALUATION_DATE']).all()
    lookup = v.set_index(KEY).MARKET_VALUE_IN_EUR
    idx = pd.MultiIndex.from_arrays([v.loc[presente,'PLAYER_ID'],f.loc[presente,'FUT_FECHA']])
    assert (lookup.reindex(idx).to_numpy()==f.loc[presente,'FUT_VALOR_EUR'].to_numpy()).all()
    corte = v.VALUATION_DATE.max()
    estados = construir_objetivo(d,f,TOLERANCIA_DIAS,UMBRAL_DEPRECIACION,corte,incluir_inmaduras=True)
    salida = pd.concat([v,f,estados.rename(columns={'TARGET':OBJETIVO})],axis=1)
    salida['FECHA_MADUREZ'] = f.FECHA_OBJETIVO + pd.Timedelta(days=TOLERANCIA_DIAS)
    salida['FUT_DESV_DIAS'] = salida.pop('DESV_DIAS').astype('Int64')
    keep = v.MARKET_VALUE_IN_EUR.gt(0)
    salida = salida.loc[keep].copy()
    assert salida[KEY].equals(v.loc[keep,KEY]) and not salida.duplicated(KEY).any()
    assert salida[OBJETIVO].notna().equals(salida.ESTADO_ETIQUETA.isin(['etiquetada','inmadura_con_candidata']))
    assert salida.loc[salida.ESTADO_ETIQUETA.eq('etiquetada'),'FECHA_MADUREZ'].le(corte).all()
    assert salida.loc[salida.ESTADO_ETIQUETA.eq('inmadura_con_candidata'),'FECHA_MADUREZ'].gt(corte).all()
    salida.to_csv(PROCESADOS/'04_dataset_objetivo.csv',index=False)
    resumen = salida.groupby('ESTADO_ETIQUETA',sort=True).size().rename('filas').reset_index()
    resumen.to_csv(CSVS/'04_resumen_objetivo.csv',index=False)
    dev = v.VALUATION_DATE.ge(INICIO_DESCRIPTIVO)&(f.FECHA_OBJETIVO+pd.Timedelta(days=TOLERANCIA_DIAS)).lt(RESERVA_DESCRIPTIVA)
    y = salida.loc[dev.loc[salida.index],OBJETIVO].dropna()
    stats = pd.DataFrame([dict(ambito='desarrollo_descriptivo_03',filas=int((dev&keep).sum()),etiquetadas=len(y),positivas=int(y.sum()),negativas=int(y.eq(0).sum()),prevalencia_pct=100*y.mean())])
    stats.to_csv(CSVS/'04_distribucion_desarrollo.csv',index=False)
    comparar_reglas(v,f,dev)
    print(f'Snapshot: {corte.date()} | Filas: {len(salida):,} | Excluidas: {(~keep).sum()} | Jugadores: {salida.PLAYER_ID.nunique():,}')
    print(resumen.to_string(index=False)); print(stats.to_string(index=False))


if __name__ == '__main__':
    main()
