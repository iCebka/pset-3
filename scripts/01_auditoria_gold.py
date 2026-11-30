"""Auditoría descriptiva de Gold. No construye etiquetas ni modifica los datos."""
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.config import GOLD, CSVS, FIGS
from src.datos import CLAVES, FECHAS, leer_gold


def guardar(nombre, datos):
    datos.to_csv(CSVS / f"01_{nombre}.csv", index=False)


def huella(ruta):
    with ruta.open("rb") as archivo:
        return hashlib.file_digest(archivo, "sha256").hexdigest()


def auditar_tablas():
    resumen, columnas, relaciones, dominios, anios = [], [], [], [], []
    categorias = []
    dims = {t: leer_gold(t) for t in CLAVES if t.startswith("dim_")}
    destinos = {"PLAYER_ID": "dim_player", "PLAYER_ASSIST_ID": "dim_player",
                "PLAYER_IN_ID": "dim_player", "CLUB_ID": "dim_club",
                "OPPONENT_CLUB_ID": "dim_club", "FROM_CLUB_ID": "dim_club",
                "TO_CLUB_ID": "dim_club", "COMPETITION_ID": "dim_competition",
                "DOMESTIC_COMPETITION_ID": "dim_competition"}
    reducidas = {}
    for tabla, clave in CLAVES.items():
        ruta = GOLD / f"{tabla}.csv"
        d = dims[tabla] if tabla in dims else leer_gold(tabla)
        n = len(d)
        fecha = FECHAS.get(tabla)
        f = pd.to_datetime(d[fecha], errors="coerce") if fecha else None
        resumen.append(dict(tabla=tabla, filas=n, columnas=d.shape[1], bytes=ruta.stat().st_size,
                            sha256=huella(ruta), clave=" + ".join(clave),
                            clave_nula=int(d[clave].isna().any(axis=1).sum()),
                            clave_duplicada=int(d.duplicated(clave).sum()),
                            filas_duplicadas=int(d.duplicated().sum()),
                            fecha_min=f.min() if fecha else None, fecha_max=f.max() if fecha else None,
                            fechas_invalidas=int((d[fecha].notna() & f.isna()).sum()) if fecha else None))
        for c in d:
            s = d[c]
            columnas.append(dict(tabla=tabla, columna=c, dtype_csv=str(s.dtype),
                                 nulos=int(s.isna().sum()), pct_nulos=100*s.isna().mean(),
                                 distintos=s.nunique()))
            if (pd.api.types.is_numeric_dtype(s) and not pd.api.types.is_bool_dtype(s)
                    and not c.endswith(("_ID", "_KEY"))):
                dominios.append(dict(tabla=tabla, columna=c, min=s.min(), mediana=s.median(),
                                     max=s.max(), negativos=int((s<0).sum()), ceros=int((s==0).sum())))
            if c in {"EVENT_TYPE", "IS_WIN", "IS_STARTER", "IS_CAPTAIN", "HOME_OR_AWAY", "TYPE", "POSITION", "FOOT"}:
                for valor, cantidad in s.value_counts(dropna=False).items():
                    categorias.append(dict(tabla=tabla, columna=c, valor=valor, filas=cantidad))
            destino = destinos.get(c)
            if c.endswith("DATE_KEY") and tabla.startswith("fact_"):
                destino = "dim_date"
            if destino and destino != tabla:
                fuera = s.notna() & ~s.isin(dims[destino][CLAVES[destino][0]])
                relaciones.append(dict(tabla=tabla, columna=c, destino=destino,
                                       nulos=int(s.isna().sum()), sin_correspondencia=int(fuera.sum()),
                                       pct_sin_correspondencia=100*fuera.sum()/n,
                                       ejemplos=";".join(map(str,s[fuera].value_counts().head(5).index))))
        if fecha:
            for anio, cantidad in f.dt.year.value_counts().sort_index().items():
                anios.append(dict(tabla=tabla, anio=int(anio), filas=cantidad))
            if tabla.startswith("fact_"):
                c = fecha + "_KEY"
                dominios.append(dict(tabla=tabla, columna=c+"_inconsistente", negativos=None,
                                     ceros=None, min=None, mediana=None, max=None,
                                     inconsistencias=int((f.dt.strftime("%Y%m%d") != d[c].astype(str)).sum())))
        if tabla == "fact_player_valuation":
            reducidas[tabla] = d.assign(VALUATION_DATE=f)
        elif tabla == "fact_player_match":
            reducidas[tabla] = d[["PLAYER_ID", "GAME_DATE", "COMPETITION_ID"]].assign(GAME_DATE=f)
        elif tabla == "fact_transfer":
            reducidas[tabla] = d[["TRANSFER_DATE", "TO_CLUB_ID"]].assign(TRANSFER_DATE=f)
        del d
        print(tabla, f"{n:,} filas", flush=True)
    for nombre, filas in [("resumen_tablas",resumen),("columnas",columnas),
                           ("relaciones",relaciones),("dominios",dominios),("cobertura_anual",anios),
                           ("categorias",categorias)]:
        guardar(nombre, pd.DataFrame(filas))
    return dims, reducidas


def auditar_valoraciones(v, jugadores):
    v = v.sort_values(["PLAYER_ID", "VALUATION_DATE"]).copy()
    grupo = v.groupby("PLAYER_ID")
    gap = grupo.VALUATION_DATE.diff().dt.days
    previo = grupo.MARKET_VALUE_IN_EUR.shift()
    cambio = v.MARKET_VALUE_IN_EUR.div(previo.where(previo>0))-1
    validos = cambio.notna() & np.isfinite(cambio)
    guardar("valoraciones_estadisticas", pd.DataFrame({"metrica": [
        "valoraciones", "jugadores", "fecha_min", "fecha_max", "valor_no_positivo",
        "pct_valor_hasta_100k", "pares_validos", "pct_cambio_nulo_entre_pares",
        "pct_sin_competicion", "pct_junio_diciembre"], "valor": [
        len(v), v.PLAYER_ID.nunique(), v.VALUATION_DATE.min().date(), v.VALUATION_DATE.max().date(),
        (v.MARKET_VALUE_IN_EUR<=0).sum(), 100*v.MARKET_VALUE_IN_EUR.le(100000).mean(),
        validos.sum(), 100*cambio[validos].eq(0).mean(), 100*v.COMPETITION_ID.isna().mean(),
        100*v.VALUATION_DATE.dt.month.isin([6,12]).mean()]}))
    guardar("cadencia", gap.describe(percentiles=[.1,.25,.5,.75,.9,.99]).rename("dias").rename_axis("estadistico").reset_index())
    banda = pd.cut(previo, [0,1e5,2.5e5,5e5,1e6,5e6,np.inf],
                   labels=["<=100k","100-250k","250-500k","0.5-1M","1-5M",">5M"])
    # El 40% es una referencia descriptiva heredada, no el target definitivo.
    pares = pd.DataFrame({"banda_valor_previo": banda, "cambio": cambio,
                         "caida40": 100*v.MARKET_VALUE_IN_EUR <= 60*previo})[validos]
    escalon = pares.groupby("banda_valor_previo", observed=True).agg(
        pares=("cambio", "size"), cambios_no_nulos=("cambio", lambda s: s.ne(0).sum()),
        cambio_abs_mediano_no_nulo=("cambio", lambda s: s[s.ne(0)].abs().median()),
        caidas_ge40=("caida40", "sum"))
    escalon["pct_caidas_ge40_todos"] = 100*escalon.caidas_ge40/escalon.pares
    escalon["pct_caidas_ge40_cambios"] = 100*escalon.caidas_ge40/escalon.cambios_no_nulos
    guardar("cambio_por_banda", escalon.reset_index())
    fin = v.VALUATION_DATE.max()
    ult = grupo.tail(1).merge(jugadores[["PLAYER_ID","DATE_OF_BIRTH"]],on="PLAYER_ID",how="left",validate="many_to_one")
    ult["edad"] = (ult.VALUATION_DATE-pd.to_datetime(ult.DATE_OF_BIRTH,errors="coerce")).dt.days/365.2425
    filas = []
    for meses in (6,12,18,24):
        antigua = ult.VALUATION_DATE < fin-pd.DateOffset(months=meses)
        for estado, g in ult.groupby(antigua):
            filas.append(dict(meses=meses, ultima_anterior_al_corte=estado, jugadores=len(g),
                              edad_mediana=g.edad.median(), valor_mediano=g.MARKET_VALUE_IN_EUR.median()))
    guardar("ultima_valoracion",pd.DataFrame(filas))
    fig,ax = plt.subplots(1,2,figsize=(11,4))
    v.VALUATION_DATE.dt.to_period("M").value_counts().sort_index().plot(ax=ax[0])
    ax[0].set(title="Valoraciones por mes",xlabel="Fecha",ylabel="Observaciones")
    ax[1].hist(gap.dropna().clip(upper=730),bins=73)
    ax[1].axvline(gap.median(),ls="--",color="black",label=f"Mediana: {gap.median():.0f} días")
    ax[1].set(title="Intervalos entre valoraciones",xlabel="Días (≥730 agrupados)",ylabel="Intervalos")
    ax[1].legend(); fig.tight_layout(); fig.savefig(FIGS/"01_cadencia_valoraciones.png",dpi=150); plt.close(fig)
    return v


def auditar_cobertura(v, p, competiciones):
    # Una aparición anterior dentro de 365 días demuestra presencia de registros,
    # pero no demuestra cobertura completa. Excluir el mismo día por precaución.
    base = v[["PLAYER_ID","VALUATION_DATE","COMPETITION_ID"]].sort_values("VALUATION_DATE")
    hist = p[["PLAYER_ID","GAME_DATE"]].drop_duplicates().sort_values("GAME_DATE")
    base = pd.merge_asof(base,hist,by="PLAYER_ID",left_on="VALUATION_DATE",right_on="GAME_DATE",
                         direction="backward",allow_exact_matches=False,tolerance=pd.Timedelta(days=365))
    base["con_registro_previo"] = base.GAME_DATE.notna()
    base["anio"] = base.VALUATION_DATE.dt.year
    cobertura = base.groupby("anio").con_registro_previo.agg(filas="size",con_registro="sum",proporcion="mean")
    guardar("cobertura_deportiva_anual",cobertura.reset_index())
    por_liga = base.groupby("COMPETITION_ID",dropna=False).con_registro_previo.agg(
        valoraciones="size",con_registro="sum",proporcion="mean").reset_index()
    partidos = p.groupby("COMPETITION_ID",dropna=False).GAME_DATE.agg(
        apariciones="size",primer_partido="min",ultimo_partido="max").reset_index()
    tabla = competiciones[["COMPETITION_ID","TYPE","NAME"]].merge(partidos,how="outer",on="COMPETITION_ID")
    tabla = tabla.merge(por_liga,how="outer",on="COMPETITION_ID")
    guardar("cobertura_competiciones",tabla)
    fig,ax=plt.subplots(figsize=(9,4)); ax.plot(cobertura.index,100*cobertura.proporcion,marker=".")
    ax.set(title="Valoraciones con alguna aparición previa registrada",xlabel="Año",ylabel="% en los 365 días anteriores",ylim=(0,100))
    fig.tight_layout(); fig.savefig(FIGS/"01_cobertura_deportiva.png",dpi=150); plt.close(fig)


def main():
    CSVS.mkdir(parents=True,exist_ok=True); FIGS.mkdir(parents=True,exist_ok=True)
    dims, facts = auditar_tablas()
    resumen = pd.read_csv(CSVS / "01_resumen_tablas.csv")
    if resumen[["clave_nula", "clave_duplicada"]].to_numpy().any():
        raise ValueError("Claves inválidas en Gold; revisar la auditoría antes de continuar.")
    v = auditar_valoraciones(facts["fact_player_valuation"],dims["dim_player"])
    auditar_cobertura(v,facts["fact_player_match"],dims["dim_competition"])
    contrato = pd.to_datetime(dims["dim_player"].CONTRACT_EXPIRATION_DATE,errors="coerce")
    t=facts["fact_transfer"]
    guardar("riesgos_temporales",pd.DataFrame({"metrica":["contratos_nulos","contrato_min","contrato_max",
        "transferencias_posteriores_ultima_valoracion","transferencias_destino_515",
        "altura_menor_100cm", "transferencias_posteriores_ultimo_partido"],"valor":[
        contrato.isna().sum(),contrato.min(),contrato.max(),(t.TRANSFER_DATE>v.VALUATION_DATE.max()).sum(),
        t.TO_CLUB_ID.eq(515).sum(),dims["dim_player"].HEIGHT_IN_CM.lt(100).sum(),
        (t.TRANSFER_DATE>facts["fact_player_match"].GAME_DATE.max()).sum()]}))
    print("Auditoría terminada:",CSVS)


if __name__ == "__main__":
    main()
