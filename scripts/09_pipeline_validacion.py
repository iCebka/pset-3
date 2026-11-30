"""Congela manifiestos y verifica fit/transform solo en desarrollo. No entrena modelos."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from src.config import CSVS, OBJETIVO
from src.pipeline import crear_pipeline, entradas, FEATURE_SETS
from src.seleccion import columnas_pipeline
from src.validacion import (ANIOS_CV, CORTE, leer_datos, guardar_manifiestos,
                           indices_cv, leer_manifiestos, PROTOCOLO, construir_manifiestos)


def auditar(d, train_idx, val_idx, feature_set, nombre):
    a, b = d.iloc[train_idx], d.iloc[val_idx]
    x, z = entradas(a, feature_set), entradas(b, feature_set)
    assert not x.columns.duplicated().any()
    p = crear_pipeline(feature_set=feature_set)
    p.fit(x)
    ct = p.named_steps["preparacion"]
    g = columnas_pipeline(feature_set == "CORE_G2")
    med = g["numericas_mediana"]
    im = ct.named_transformers_["mediana"].named_steps["imputar"]
    np.testing.assert_allclose(im.statistics_, x[med].median().to_numpy())
    np.testing.assert_allclose(ct.named_transformers_["completas"].mean_, x[g["numericas_completas"]].mean().to_numpy(), rtol=1e-10, atol=1e-8)
    for grupo, estrategia in [("mediana", "median"), ("cero", "constant")]:
        cols = g["numericas_"+grupo]
        v = x[cols].fillna(x[cols].median() if estrategia == "median" else 0)
        scaler = ct.named_transformers_[grupo].named_steps["escalar"]
        np.testing.assert_allclose(scaler.mean_, v.mean(), rtol=1e-10, atol=1e-8)
        np.testing.assert_allclose(scaler.var_, v.var(ddof=0), rtol=1e-9, atol=1e-8)
    im_cat = ct.named_transformers_["categoricas"]
    for col, cats in zip(g["categoricas"], im_cat.named_steps["codificar"].categories_):
        assert set(cats) == set(x[col].fillna("DESCONOCIDO"))
    n_out = len(p.get_feature_names_out())
    for frame in (x, z):
        for k in range(0, len(frame), 8192):
            t = frame.iloc[k:k+8192]
            arr = p.transform(t)
            assert arr.shape == (len(t), n_out) and np.isfinite(arr).all()
            sl = ct.output_indices_["ausencia"]
            np.testing.assert_array_equal(arr[:, sl], t[med].isna().to_numpy())
    return {"fold": nombre, "feature_set": feature_set, "n_train": len(a), "n_val": len(b), "n_entrada": x.shape[1], "n_salida": n_out, "indicadores": len(med), "fit_mediana_train": True, "fit_escalado_train": True, "vocabulario_train": True, "transform_finitas": True}


def main():
    d = leer_datos()
    if PROTOCOLO.exists():
        split, cv = leer_manifiestos(d)
        s2, c2 = construir_manifiestos(d)
        assert split.equals(s2) and cv.equals(c2)
    else:
        split, cv = guardar_manifiestos(d)
    train = d.loc[split.split.eq("train").to_numpy()].reset_index(drop=True)
    del d
    assert train[OBJETIVO].isin([0, 1]).all()
    assert train.FECHA_MADUREZ.max() < CORTE
    resumen, resultados = [], []
    for yr, (a,b) in zip(ANIOS_CV, indices_cv(cv)):
        t, v = train.iloc[a], train.iloc[b]
        assert len(set(a) & set(b)) == 0
        assert t.FECHA_MADUREZ.max() < v.VALUATION_DATE.min()
        assert t[OBJETIVO].nunique() == v[OBJETIVO].nunique() == 2
        resumen.append({"fold": yr, "train": len(a), "val": len(b), "purga": int(cv[f"cv_{yr}"].eq("purga").sum()), "train_fecha_max": t.VALUATION_DATE.max(), "train_madurez_max": t.FECHA_MADUREZ.max(), "val_fecha_min": v.VALUATION_DATE.min(), "val_fecha_max": v.VALUATION_DATE.max(), "prevalencia_train": t[OBJETIVO].mean(), "prevalencia_val": v[OBJETIVO].mean()})
        for fs in FEATURE_SETS:
            resultados.append(auditar(train, a, b, fs, yr))
            print(yr, fs, resultados[-1]["n_salida"], flush=True)
    for fs in FEATURE_SETS:
        resultados.append(auditar(train, np.arange(len(train)), np.array([], dtype=int), fs, "train_completo"))
    CSVS.mkdir(parents=True, exist_ok=True)
    split.split.value_counts().rename_axis("split").reset_index(name="n").to_csv(CSVS/"09_resumen_split.csv", index=False)
    pd.DataFrame(resumen).to_csv(CSVS/"09_resumen_cv.csv", index=False)
    pd.DataFrame(resultados).to_csv(CSVS/"09_auditoria_pipeline.csv", index=False)
    print(pd.DataFrame(resumen).to_string(index=False))
    print(split.split.value_counts())


if __name__ == "__main__":
    main()
