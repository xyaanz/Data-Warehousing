"""Build a new, independent local warehouse from the original Excel and two BPS CSVs.
Run from any directory: python warehouse/build_warehouse.py. No cloud credentials needed.
"""
from pathlib import Path
import os
import pandas as pd
import duckdb

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'raw_data'
YEAR = 2025
KEY = ['kabupaten_kota', 'tahun']
LEVELS = ['sd', 'smp', 'sma']

def clean(df, columns, label, integer=False):
    df = df.copy()
    df.columns = ['kabupaten_kota', *columns]
    df['kabupaten_kota'] = df['kabupaten_kota'].astype('string').str.strip().str.replace(r'^Kabupaten\s+', '', regex=True)
    for col in columns:
        df[col] = pd.to_numeric(df[col], errors='raise')
    df['tahun'] = YEAR
    check(df, columns, label, integer)
    return df

def check(df, columns, label, integer=False):
    if len(df) != 38 or df[KEY].isna().any().any() or df.duplicated(KEY).any():
        raise ValueError(f'{label}: expected 38 unique region-year rows')
    if set(df.tahun) != {YEAR} or df.kabupaten_kota.str.strip().eq('').any():
        raise ValueError(f'{label}: invalid region or year')
    for c in columns:
        if df[c].isna().any() or (~df[c].map(lambda x: float('-inf') < x < float('inf'))).any() or (df[c] < 0).any():
            raise ValueError(f'{label}: invalid value in {c}')
        if integer and (df[c] % 1 != 0).any():
            raise ValueError(f'{label}: noninteger count in {c}')
        if integer:
            df[c] = df[c].astype('int64')
    return df

def extract():
    data = {}
    data['ipm'] = clean(pd.read_excel(RAW/'IPM 2025.xlsx',sheet_name='IPM Jawa Timur'), ['ipm'], 'ipm')
    for key, sheet in [('jumlah_sekolah','Jumlah Sekolah'),('jumlah_guru','Jumlah Guru'),('jumlah_murid','Jumlah Murid')]:
        data[key] = clean(pd.read_excel(RAW/'dataset_integrasi_sekolah_guru_murid_jawa_timur.xlsx',sheet_name=sheet),LEVELS,key,True)
    r = pd.read_excel(RAW/'rataratalamasekolah.xlsx',header=None).iloc[:,:2].copy()
    r.columns = ['kabupaten_kota','rls_15plus']
    # Header includes year 2025 as a row. Remove ONLY known non-observation labels.
    r['kabupaten_kota'] = r.kabupaten_kota.astype('string').str.strip()
    r = r[r.kabupaten_kota.notna() & ~r.kabupaten_kota.isin(['Kab/Kota','2025','2025.0','Jawa Timur']) & ~r.kabupaten_kota.str.startswith('Rata-rata Lama Sekolah', na=False)]
    data['rls_15plus'] = clean(r,['rls_15plus'],'rls_15plus')
    for key,col in [('rls_25plus','rls_25plus'),('kemiskinan_maret','kemiskinan_pct')]:
        df = pd.read_csv(RAW/('rls_25plus_2025.csv' if key=='rls_25plus' else 'kemiskinan_maret_2025.csv'))
        df['kabupaten_kota'] = df.kabupaten_kota.astype('string').str.strip()
        data[key] = check(df,[col],key)
    ref = set(map(tuple,data['ipm'][KEY].to_numpy()))
    for key, df in data.items():
        if set(map(tuple,df[KEY].to_numpy())) != ref:
            raise ValueError(f'{key}: keys differ from IPM')
    for key,col,maxval in [('ipm','ipm',100),('rls_15plus','rls_15plus',30),('rls_25plus','rls_25plus',30),('kemiskinan_maret','kemiskinan_pct',100)]:
        if (data[key][col]>maxval).any(): raise ValueError(f'{key}: out of range')
    return data

def build(data=None):
    data = extract() if data is None else data
    out = ROOT/'warehouse'/'jawa_timur_v2.duckdb'
    tmp = out.with_suffix('.building.duckdb')
    if tmp.exists(): tmp.unlink()
    con = duckdb.connect(str(tmp))
    try:
        con.execute('BEGIN TRANSACTION; CREATE SCHEMA raw; CREATE SCHEMA dw;')
        for name,df in data.items():
            con.register('incoming',df)
            con.execute(f'CREATE TABLE raw.{name} AS SELECT * FROM incoming')
            con.unregister('incoming')
        con.execute((ROOT/'sql'/'schema.sql').read_text(encoding='utf-8'))
        checks = con.execute((ROOT/'sql'/'validation.sql').read_text(encoding='utf-8')).df()
        print(checks.to_string(index=False))
        if not checks['lulus'].all(): raise ValueError('warehouse validation failed')
        con.execute('COMMIT; CHECKPOINT;')
    except Exception:
        con.close()
        raise
    con.close()
    # Publish only the validated, closed database; leave previous version untouched until then.
    os.replace(tmp,out)
    # Build two genuinely new standalone raw DBs from the new sources.
    (ROOT/'duckdb_raw').mkdir(exist_ok=True)
    for name in ('rls_25plus','kemiskinan_maret'):
        p=ROOT/'duckdb_raw'/f'{name}.duckdb'
        ptmp=p.with_suffix('.building.duckdb')
        if ptmp.exists(): ptmp.unlink()
        with duckdb.connect(str(ptmp)) as c:
            c.register('incoming',data[name]); c.execute(f'CREATE TABLE {name} AS SELECT * FROM incoming'); c.execute('CHECKPOINT')
        os.replace(ptmp,p)
    with duckdb.connect(str(out),read_only=True) as c:
        print(c.sql('SELECT COUNT(*) AS wilayah FROM dw.v_wilayah').df().to_string(index=False))
    print('Database created:',out)
    return out

if __name__=='__main__': build()
