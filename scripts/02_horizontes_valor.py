"""Horizontes y tolerancias: cobertura, desviación y cambios descriptivos."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from src.config import PROCESADOS, CSVS, FIGS
from src.datos import leer_gold
from src.objetivo import buscar_futuras, estados_ventana

HORIZONTES = (3, 6, 9, 12, 18, 24)
TOLERANCIAS = (15, 30, 45, 60, 65, 90, 120)
# Solo para describir retornos históricos, no es el split definitivo.
CORTE_DESCRIPTIVO = pd.Timestamp('2022-06-30')


def pct(n,d):
    return 100*n/d if d else np.nan


def resumen(estados, positiva):
    c = estados.value_counts()
    con = int(c.get('madura_con_candidata',0))
    termina = int(c.get('madura_serie_terminada',0))
    hueco = int(c.get('madura_hueco',0))
    maduras = con+termina+hueco
    utilizables = int(((estados=='madura_con_candidata') & positiva).sum())
    return dict(total=len(estados),maduras=maduras,maduras_con_candidata=con,
                maduras_serie_terminada=termina,maduras_hueco=hueco,
                inmaduras_con_candidata=int(c.get('inmadura_con_candidata',0)),
                inmaduras_sin_candidata=int(c.get('inmadura_sin_candidata',0)),
                cobertura_pct=pct(con,maduras),utilizables=utilizables,
                utilizables_total_pct=pct(utilizables,len(estados)))


def main():
    for ruta in (PROCESADOS, CSVS, FIGS):
        ruta.mkdir(parents=True,exist_ok=True)
    base = leer_gold('fact_player_valuation')
    base['VALUATION_DATE'] = pd.to_datetime(base.VALUATION_DATE,errors='raise')
    base = base.sort_values(['PLAYER_ID','VALUATION_DATE']).reset_index(drop=True)
    assert not base[['PLAYER_ID','VALUATION_DATE','MARKET_VALUE_IN_EUR']].isna().any().any()
    assert not base.duplicated(['PLAYER_ID','VALUATION_DATE']).any()
    assert base.MARKET_VALUE_IN_EUR.ge(0).all()
    corte = base.VALUATION_DATE.max()
    base['ULTIMA_VALORACION'] = base.groupby('PLAYER_ID').VALUATION_DATE.transform('max')
    positiva = base.MARKET_VALUE_IN_EUR.gt(0)
    anio = base.VALUATION_DATE.dt.year
    fecha_max = base.VALUATION_DATE + pd.DateOffset(months=max(HORIZONTES)) + pd.Timedelta(days=max(TOLERANCIAS))
    comun = fecha_max.le(corte)
    historica = fecha_max.le(min(corte,CORTE_DESCRIPTIVO)) & positiva
    salida = base.copy()
    filas, anuales, desvios, cambios = [], [], [], []
    for h in HORIZONTES:
        fut = buscar_futuras(base,h,max(TOLERANCIAS))
        salida = pd.concat([salida,fut.add_suffix(f'_H{h}')],axis=1)
        for tol in TOLERANCIAS:
            e = estados_ventana(base,fut,tol,corte)
            claves = dict(horizonte_meses=h,tolerancia_dias=tol)
            rc = resumen(e[comun],positiva[comun])
            filas.append({**claves,**resumen(e,positiva),'comun_total':rc['total'],
                          'comun_con_candidata':rc['maduras_con_candidata'],
                          'comun_cobertura_pct':rc['cobertura_pct']})
            for a, ix in anio.groupby(anio).groups.items():
                anuales.append({**claves,'anio':a,**resumen(e.loc[ix],positiva.loc[ix])})
            d = fut.loc[e.eq('madura_con_candidata'),'DESV_DIAS']
            desvios.append({**claves,'n':len(d),'mediana_firmada':d.median(),
                            'mediana_abs':d.abs().median(),'p90_abs':d.abs().quantile(.9),
                            'p95_abs':d.abs().quantile(.95),'antes_pct':100*d.lt(0).mean(),
                            'exacta_pct':100*d.eq(0).mean(),'despues_pct':100*d.gt(0).mean()})
            ok = historica & fut.DESV_DIAS.abs().le(tol)
            ret = 100*(fut.loc[ok,'FUT_VALOR_EUR']/base.loc[ok,'MARKET_VALUE_IN_EUR']-1)
            cambios.append({**claves,'universo_historico':int(historica.sum()),'n':len(ret),
                            'p10':ret.quantile(.1),'p25':ret.quantile(.25),'mediana':ret.median(),
                            'p75':ret.quantile(.75),'p90':ret.quantile(.9),'caida_pct':100*ret.lt(0).mean(),
                            'sin_cambio_pct':100*ret.eq(0).mean(),'aumento_pct':100*ret.gt(0).mean()})
        print(f'H={h}m: completado',flush=True)
    tablas = {'cobertura':pd.DataFrame(filas),'cobertura_anual':pd.DataFrame(anuales),
              'desviaciones':pd.DataFrame(desvios),'cambios_historicos':pd.DataFrame(cambios)}
    for nombre,tabla in tablas.items():
        tabla.to_csv(CSVS/f'02_{nombre}.csv',index=False)
    salida.to_csv(PROCESADOS/'02_valuaciones_horizontes.csv',index=False)
    c = tablas['cobertura']
    for campo,nombre,titulo in [('cobertura_pct','cobertura','Cobertura de ventanas maduras'),
                               ('comun_cobertura_pct','cobertura_comun','Cobertura sobre fechas base comunes')]:
        fig,ax = plt.subplots(figsize=(8,4.5))
        p = c.pivot(index='horizonte_meses',columns='tolerancia_dias',values=campo)
        im = ax.imshow(p,vmin=0,vmax=100,cmap='Blues',aspect='auto')
        ax.set(xticks=range(len(p.columns)),xticklabels=p.columns,yticks=range(len(p.index)),
               yticklabels=p.index,xlabel='Tolerancia (días)',ylabel='Horizonte (meses)',title=titulo)
        for i in range(len(p.index)):
            for j in range(len(p.columns)):
                v = p.iloc[i,j]
                ax.text(j,i,f'{v:.1f}',ha='center',va='center',color='white' if v>60 else 'black')
        fig.colorbar(im,ax=ax,label='%'); fig.tight_layout(); fig.savefig(FIGS/f'02_{nombre}.png',dpi=150); plt.close(fig)
    a = tablas['cobertura_anual']
    fig,ax = plt.subplots(figsize=(10,4.5))
    for h in HORIZONTES:
        t = a[(a.horizonte_meses==h)&(a.tolerancia_dias==90)&(a.maduras>0)]
        ax.plot(t.anio,t.cobertura_pct,marker='.',label=f'{h}m')
    ax.set(xlabel='Año de valoración base',ylabel='Cobertura madura (%)',title='Cobertura anual (±90 días)',ylim=(0,100))
    ax.legend(ncol=3); ax.grid(alpha=.25); fig.tight_layout(); fig.savefig(FIGS/'02_cobertura_anual.png',dpi=150); plt.close(fig)
    print(f'Snapshot: {corte.date()}; filas: {len(base):,}; cohorte común: {comun.sum():,}; histórica positiva: {historica.sum():,}')


if __name__=='__main__':
    main()
