"""Aplica decisiones congeladas; conserva nulos para el pipeline de 09."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from src.config import RAIZ, PROCESADOS, CSVS, OBJETIVO
from src.seleccion import (COLUMNAS_DATASET, PRINCIPALES, G2_OPCIONALES, NUMERICAS_CERO,
    NUMERICAS_COMPLETAS, CATEGORICAS, YA_LISTAS, columnas_pipeline, cohorte_desarrollo)


def cramer(x, y):
    a = pd.crosstab(x, y).to_numpy(dtype=float)
    n = a.sum(); r, k = a.shape
    if n <= 1 or min(r, k) <= 1:
        return np.nan
    expected = np.outer(a.sum(axis=1), a.sum(axis=0)) / n
    phi = max(0, ((a-expected)**2/expected).sum()/n - (k-1)*(r-1)/(n-1))
    den = min(r-1-(r-1)**2/(n-1), k-1-(k-1)**2/(n-1))
    return np.sqrt(phi/den) if den > 0 else np.nan


def evidencia(d, c, categorica):
    x, y = d[c], d[OBJETIVO]; ok = x.notna(); a, b = x[ok], y[ok]
    annual = ok.groupby(d.VALUATION_DATE.str[:4]).mean()*100
    corr = a.corr(b, method='spearman') if not categorica and a.nunique()>1 else np.nan
    pearson = a.corr(b) if not categorica and a.nunique()>1 else np.nan
    v = cramer(a,b) if categorica else np.nan
    return dict(feature=c, n=int(ok.sum()), cobertura_pct=100*ok.mean(),
        jugadores_con_dato=d.loc[ok,'PLAYER_ID'].nunique(), distintos=a.nunique(),
        spearman=corr, pearson=pearson, v_cramer=v, asociacion=v if categorica else abs(corr),
        prevalencia_presente_pct=100*b.mean(), prevalencia_ausente_pct=100*y[~ok].mean(),
        pct_ceros_conocidos=100*a.eq(0).mean() if not categorica else np.nan,
        cobertura_anual_min_pct=annual.min(), cobertura_anual_max_pct=annual.max())


def main():
    CSVS.mkdir(parents=True, exist_ok=True)
    src = PROCESADOS/'07_dataset_features.csv'; dst = PROCESADOS/'08_dataset_modelo.csv'
    manifest = pd.read_csv(RAIZ/'docs/08_decisiones_columnas.csv', keep_default_na=False)
    dic = pd.read_csv(CSVS/'07_diccionario_features.csv')
    assert manifest.feature.is_unique and set(manifest.feature)==set(dic.feature)
    assert set(manifest.loc[manifest.en_dataset,'feature'])==set(COLUMNAS_DATASET)
    assert set(manifest.loc[manifest.rol_08.eq('principal'),'feature'])==set(PRINCIPALES)
    assert set(manifest.loc[manifest.rol_08.eq('opcional'),'feature'])==set(G2_OPCIONALES)
    cand = dic.loc[dic.rol.str.startswith('candidata'),'feature'].tolist()
    # Categorical source columns, including conditioned ones: use nominal association.
    cat = set(CATEGORICAS + ['PAIS_COMPETICION','COUNTRY_OF_CITIZENSHIP','CONFEDERACION',
        'SUB_POSITION','POSITION','FOOT','TIPO_COMPETICION','SUBTIPO_COMPETICION'])
    columns = list(dict.fromkeys(COLUMNAS_DATASET+cand))
    pairs = manifest.loc[manifest.reemplazo.ne(''),['feature','reemplazo','motivo']]
    # MARKET_VALUE_IN_EUR is also retained as a non-predictor audit field.
    full_equal = {c:0 for c in pairs.feature}; dev_parts=[]; keys=[]; total=labels=0
    known = pd.Series(0,index=COLUMNAS_DATASET,dtype='int64')
    tmp = dst.with_suffix('.tmp')
    for d in pd.read_csv(src, usecols=columns, dtype={c:'string' for c in cat}, chunksize=20000):
        out = d[COLUMNAS_DATASET]
        known += out.notna().sum(); labels += out[OBJETIVO].notna().sum()
        keys.append(out[['PLAYER_ID','VALUATION_DATE']].copy())
        for c,b,_ in pairs.itertuples(index=False,name=None):
            full_equal[c] += int((d[c].eq(d[b]) | (d[c].isna() & d[b].isna())).sum())
        dev_parts.append(d.loc[cohorte_desarrollo(d),cand+['PLAYER_ID','VALUATION_DATE',OBJETIVO]])
        out.to_csv(tmp, mode='w' if total==0 else 'a', header=total==0, index=False)
        total += len(d)
    assert not pd.concat(keys,ignore_index=True).duplicated().any()
    assert known[NUMERICAS_COMPLETAS+YA_LISTAS].eq(total).all(), 'Nulos inesperados: revisar política, no imputar globalmente'
    tmp.replace(dst)
    d = pd.concat(dev_parts,ignore_index=True); del dev_parts,keys
    print(f'Dataset: {total} filas, {len(COLUMNAS_DATASET)} columnas; desarrollo: {len(d)}',flush=True)
    stats = pd.DataFrame([evidencia(d,c,c in cat) for c in cand])
    stats['grupo_calculado'] = np.select([
        stats.asociacion.ge(.1)&stats.cobertura_pct.ge(80), stats.asociacion.ge(.1),
        stats.cobertura_pct.lt(80)],['G1','G2','G3'],default='G4')
    audit = manifest.merge(stats,on='feature',how='left',validate='one_to_one')
    audit['cobertura_total_pct'] = audit.feature.map(known/total*100)
    # No fit ni cambio de los datos: simulación de las constantes ya aprobadas.
    audit['cobertura_tras_constante_pct']=np.nan; audit['spearman_tras_cero']=np.nan
    for c in NUMERICAS_CERO:
        m=audit.feature.eq(c); audit.loc[m,'cobertura_tras_constante_pct']=100
        audit.loc[m,'spearman_tras_cero']=d[c].fillna(0).corr(d[OBJETIVO],method='spearman')
    audit.loc[audit.feature.isin(CATEGORICAS),'cobertura_tras_constante_pct']=100
    audit.to_csv(CSVS/'08_diccionario_seleccion.csv',index=False)
    final = audit.set_index('feature').loc[PRINCIPALES+G2_OPCIONALES].reset_index()
    final.to_csv(CSVS/'08_features_seleccionadas.csv',index=False)
    audit.loc[audit.feature.isin(cand)].to_csv(CSVS/'08_clasificacion_recalculada.csv',index=False)
    r=[]
    for c,b,m in pairs.itertuples(index=False,name=None):
        x,z=d[c],d[b]; ok=x.notna()&z.notna()
        eq=x.eq(z)|(x.isna()&z.isna())
        r.append(dict(eliminada_de_X=c,referencia=b,motivo=m,n_pares=int(ok.sum()),
            spearman=x[ok].corr(z[ok],method='spearman'),misma_mascara_desarrollo=x.isna().equals(z.isna()),
            igualdad_desarrollo_pct=100*eq.mean(),igualdad_total_pct=100*full_equal[c]/total))
    pd.DataFrame(r).to_csv(CSVS/'08_redundancias_aprobadas.csv',index=False)
    pd.DataFrame([dict(filas=total,columnas=len(COLUMNAS_DATASET),principales=len(PRINCIPALES),
        opcionales=len(G2_OPCIONALES),metadatos_y_baseline=len(COLUMNAS_DATASET)-len(PRINCIPALES)-len(G2_OPCIONALES),
        etiquetas_disponibles=int(labels),desarrollo_etiquetado=len(d),positivos=int(d[OBJETIVO].sum()),
        jugadores_desarrollo=d.PLAYER_ID.nunique())]).to_csv(CSVS/'08_resumen.csv',index=False)
    from src.informe_seleccion import main as informe
    informe()
    print('Selección congelada; sin imputar ni asignar particiones.',flush=True)


if __name__=='__main__':
    main()
