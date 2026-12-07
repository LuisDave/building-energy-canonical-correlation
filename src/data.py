from pathlib import Path
import hashlib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA = ROOT / 'data/raw/ENB2012_data.csv'
GEOMETRY = ['X1','X2','X3','X4','X5']
BASE = ['X1','X3','X4','X5','X7']
TARGETS = ['Y1','Y2']
NAMES = {'X1':'Compacidad relativa','X2':'Superficie total','X3':'Área de paredes','X4':'Área de techo','X5':'Altura total','X6':'Orientación','X7':'Fracción acristalada','X8':'Distribución del acristalamiento','Y1':'Carga de calefacción','Y2':'Carga de refrigeración'}


def load_data(path=DEFAULT_DATA):
    path = Path(path)
    df = pd.read_csv(path)
    expected = list(NAMES)
    if list(df.columns) != expected or not np.isfinite(df.to_numpy(dtype=float)).all():
        raise ValueError('Se requieren las diez columnas numéricas originales, sin faltantes ni infinitos.')
    if df.duplicated().any() or df.duplicated(expected[:8]).any():
        raise ValueError('Se encontraron configuraciones repetidas; revisar antes del análisis.')
    if not set(df.X6).issubset({2,3,4,5}) or not set(df.X8).issubset(range(6)):
        raise ValueError('Códigos categóricos inesperados.')
    groups = df.groupby(GEOMETRY, sort=True).ngroup().to_numpy() + 1
    audit = {'rows':len(df),'columns':len(df.columns),'missing':int(df.isna().sum().sum()),'duplicates':int(df.duplicated().sum()),'geometry_groups':int(len(set(groups))), 'surface_identity_max_error':float(np.abs(df.X2-df.X3-2*df.X4).max()),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
    return df, groups, audit


def design(df, variant='main'):
    # Los códigos de orientación y distribución no son medidas continuas.
    if variant == 'main':
        return df[BASE].copy()
    if variant == 'replace_wall':
        return df[['X1','X2','X4','X5','X7']].copy()
    if variant == 'all_continuous':
        return df[['X1','X2','X3','X4','X5','X7']].copy()
    if variant == 'with_categories':
        cats = pd.DataFrame({f'X6_{v}':(df.X6==v).astype(float) for v in [3,4,5]}, index=df.index)
        # Referencia X8=0 (sin vidrio), asociada a X7=0 en este diseño.
        for v in range(1,6):
            cats[f'X8_{v}'] = (df.X8==v).astype(float)
        return pd.concat([df[BASE],cats],axis=1)
    raise ValueError(variant)
