from pathlib import Path
import os
import duckdb
import pandas as pd
import plotly.express as px
import streamlit as st
from data_access import load_data
from olap import olap_data
from filters import filter_data, select_ranking

ROOT = Path(__file__).resolve().parents[1]

st.set_page_config(
    page_title="Jawa Timur Analytics 2025",
    layout="wide"
)

WARNA = {"Kabupaten": "#60A5FA", "Kota": "#1D4ED8"}
JENJANG = ["SD", "SMP", "SMA"]

LABEL = {
    "ipm": "Indeks Pembangunan Manusia",
    "rls_15plus": "RLS usia 15+ (tahun)",
    "rls_25plus": "RLS usia 25+ (tahun)",
    "hls": "Harapan Lama Sekolah (tahun)",
    "kemiskinan_pct": "Penduduk miskin Maret (%)",
    "penduduk_miskin_ribu": "Penduduk miskin (ribu jiwa)",
    "garis_kemiskinan": "Garis kemiskinan (Rp/kapita/bulan)",
    "sekolah": "Jumlah sekolah",
    "guru": "Jumlah guru",
    "murid": "Jumlah murid",
    "rasio": "Murid per guru"
}

def fmt(x, d=0):
    return f"{x:,.{d}f}".replace(",", "_").replace(".", ",").replace("_", ".")

def ranking(df, kolom):
    df = df.sort_values(kolom)
    fig = px.bar(
        df, x=kolom, y="kabupaten_kota",
        color="jenis_wilayah",
        color_discrete_map=WARNA,
        orientation="h", barmode="overlay",
        title=LABEL[kolom] + " menurut wilayah",
        labels=LABEL,
        height=max(400, 26 * len(df) + 100)
    )
    fig.update_yaxes(
        categoryorder="array",
        categoryarray=df.kabupaten_kota.tolist()[::-1],
        title=None
    )
    fig.update_layout(legend_title="Jenis wilayah")
    return fig

def scatter(df, x, y):
    fig = px.scatter(
        df, x=x, y=y,
        color="jenis_wilayah",
        color_discrete_map=WARNA,
        hover_name="kabupaten_kota",
        labels=LABEL,
        title=f"{LABEL[x]} dan {LABEL[y]}"
    )
    st.plotly_chart(fig, key=f"scatter_{x}_{y}")
    if len(df) >= 3 and df[x].nunique() > 1 and df[y].nunique() > 1:
        st.metric("Korelasi Pearson", fmt(df[x].corr(df[y]), 4))
    st.caption(f"n = {len(df)} wilayah. Korelasi bukan sebab-akibat.")

try:
    token = st.secrets.get("MOTHERDUCK_TOKEN")
except Exception:
    token = None

token = (
    token or os.getenv("motherduck_token")
    or os.getenv("MOTHERDUCK_TOKEN")
)

@st.cache_data(ttl=300)

def load(source):
    return load_data(source, ROOT, token)


st.sidebar.title("Filter Analisis")

source = st.sidebar.radio(
    "Sumber data",
    ["MotherDuck V3", "DuckDB lokal V3"],
    index=0 if token else 1
)

try:
    w, p = load(source)
except Exception:
    st.error("Koneksi sumber data gagal. Periksa token atau pilih DuckDB lokal.")
    st.stop()

jenis = st.sidebar.multiselect(
    "Jenis wilayah", ["Kabupaten", "Kota"],
    default=["Kabupaten", "Kota"]
)

opt = sorted(w[w.jenis_wilayah.isin(jenis)].kabupaten_kota.tolist())


if "wilayah_filter" in st.session_state:
    st.session_state["wilayah_filter"] = [
        x for x in st.session_state["wilayah_filter"]
        if x in opt
    ]

sel = st.sidebar.multiselect(
    "Wilayah", opt,
    key="wilayah_filter",
    help="Kosongkan untuk menampilkan semua wilayah."
)

level = st.sidebar.multiselect(
    "Jenjang pendidikan", JENJANG, default=JENJANG
)

ws, ps = filter_data(w, p, jenis, sel, level)

st.sidebar.caption(
    f"Cakupan: {len(ws)} wilayah | {len(level)} jenjang"
)

st.sidebar.caption(
    "Filter jenjang hanya memengaruhi indikator pendidikan."
)

if ws.empty or ps.empty:
    st.warning("Pilih minimal satu wilayah dan satu jenjang.")
    st.stop()

d = ps.groupby(
    ["kabupaten_kota", "jenis_wilayah"], as_index=False
)[["sekolah", "guru", "murid"]].sum()

d["rasio"] = d.murid.div(d.guru.where(d.guru != 0))

gabung = ws.merge(d, on=["kabupaten_kota", "jenis_wilayah"])


st.title("Jawa Timur dalam Angka 2025")
st.caption("Pendidikan dan kondisi sosial kabupaten/kota")
st.sidebar.caption(f"Sumber aktif: {source}")

LABEL.update({
    "kabupaten_kota": "Kabupaten/Kota",
    "jenis_wilayah": "Jenis wilayah",
    "jenjang": "Jenjang pendidikan"
})

cakupan = st.sidebar.selectbox(
    "Tampilkan peringkat",
    ["10 tertinggi", "10 terendah", "Semua wilayah"]
)

def bar_rank(df, ind, key):

    df = select_ranking(df, ind, cakupan)

    fig = px.bar(
        df, x=ind, y="kabupaten_kota",
        color="jenis_wilayah",
        color_discrete_map=WARNA,
        orientation="h",
        barmode="overlay",
        labels=LABEL,
        title=LABEL[ind],
        height=max(380, len(df)*25+100)
    )

    fig.update_yaxes(
        categoryorder="array",
        categoryarray=df.kabupaten_kota.tolist()[::-1],
        title=None
    )

    fig.update_layout(
        legend_title_text="",
        legend_orientation="h",
        bargap=0.25
    )

    st.plotly_chart(fig, key=key)

tabs = st.tabs([
    "Ringkasan", "Pendidikan",
    "Sosial & Kemiskinan", "OLAP"
])

with tabs[0]:
    guru = ps.guru.sum()
    rasio = ps.murid.sum()/guru if guru else float("nan")

    kpi = [
        ("Wilayah", len(ws)),
        ("Sekolah", fmt(ps.sekolah.sum())),
        ("Guru", fmt(guru)),
        ("Murid", fmt(ps.murid.sum())),
        ("Murid per guru", fmt(rasio,2)),
        ("Rerata IPM", fmt(ws.ipm.mean(),2))
    ]

    for c,(label,value) in zip(st.columns(3)+st.columns(3),kpi):
        c.metric(label,value)

    st.caption("Rerata IPM antarwilayah, bukan IPM resmi provinsi.")

    st.header("Persebaran pendidikan")

    from peta import (
        muat_geojson, titik_wilayah,
        bangun_peta_html, ambang_tiga_kelas
    )

    ind = st.radio(
        "Indikator peta",
        ["sekolah", "guru", "murid"],
        format_func=lambda x: LABEL[x],
        horizontal=True
    )

    color = st.checkbox("Warnai wilayah berdasarkan IPM")

    geo = muat_geojson()
    coords = titik_wilayah(geo)

    counts = ps.groupby("kabupaten_kota")[ind].sum()
    all_counts = p[p.jenjang.isin(level)].groupby("kabupaten_kota")[ind].sum()

    points = []

    for r in ws.itertuples():
        if r.kabupaten_kota in coords:
            lat, lon = coords[r.kabupaten_kota]

            points.append(dict(
                nama=r.kabupaten_kota,
                lat=lat, lon=lon,
                nilai=int(counts[r.kabupaten_kota]),
                rincian=[
                    ["IPM", fmt(r.ipm, 2)],
                    ["RLS 15+", fmt(r.rls_15plus, 2)],
                    ["RLS 25+", fmt(r.rls_25plus, 2)],
                    ["HLS", fmt(r.hls, 2)],
                    ["Kemiskinan Maret (%)", fmt(r.kemiskinan_pct, 2)]
                ]
            ))

    st.iframe(
        bangun_peta_html(
            points, geo,
            judul=LABEL[ind],
            ambang=ambang_tiga_kelas(all_counts),
            ipm=dict(zip(w.kabupaten_kota, w.ipm)),
            warna_ipm=color
        ),
        height=650
    )

    st.caption(
        "Marker merupakan agregat kabupaten/kota, bukan lokasi sekolah. "
        "Marker yang berdekatan dijumlahkan saat zoom out."
    )



with tabs[1]:
    ind = st.selectbox(
        "Pilih indikator pendidikan",
        ["murid","guru","sekolah","rasio"],
        format_func=lambda x: LABEL[x]
    )

    total = ps.groupby("jenjang",as_index=False)[
        ["sekolah","guru","murid"]
    ].sum()

    total["rasio"] = total.murid.div(
        total.guru.where(total.guru != 0)
    )

    st.plotly_chart(px.bar(
        total, x="jenjang", y=ind,
        color="jenjang",
        text_auto=".3s",
        category_orders={"jenjang":JENJANG},
        title="Perbandingan antarjenjang",
        labels=LABEL
    ),key="jenjang")

    bar_rank(d,ind,"ranking_pendidikan")

    st.caption("Rasio = jumlah murid dibagi jumlah guru.")

with tabs[2]:
    ind = st.selectbox(
        "Pilih indikator sosial",
        [
            "ipm","rls_15plus","rls_25plus","hls",
            "kemiskinan_pct","penduduk_miskin_ribu",
            "garis_kemiskinan"
        ],
        format_func=lambda x: LABEL[x]
    )

    bar_rank(ws,ind,"ranking_sosial")

    st.subheader("Analisis korelasi antarindikator")

    pilihan_korelasi = [
        "ipm",
        "rls_15plus",
        "rls_25plus",
        "hls",
        "kemiskinan_pct",
        "penduduk_miskin_ribu",
        "garis_kemiskinan",
        "sekolah",
        "guru",
        "murid",
        "rasio"
    ]

    pilihan_y = [
        i for i in pilihan_korelasi if i != ind
    ]

    default_y = (
        "rls_15plus"
        if ind == "kemiskinan_pct"
        else "kemiskinan_pct"
    )

    c1, c2 = st.columns(2)

    with c1:
        st.caption("Variabel X — indikator terpilih")
        st.info(LABEL[ind])

    with c2:
        pembanding = st.selectbox(
            "Variabel Y — indikator pembanding",
            pilihan_y,
            index=pilihan_y.index(default_y),
            format_func=lambda x: LABEL[x],
            key=f"korelasi_{ind}"
        )

    data_korelasi = gabung.dropna(
        subset=[ind, pembanding]
    )

    scatter(data_korelasi, ind, pembanding)

    st.caption(
        "Korelasi mengikuti filter wilayah. "
        "Indikator pendidikan mengikuti filter jenjang."
    )


    st.caption(
        "Kemiskinan diukur pada Maret 2025. "
        "Korelasi tidak membuktikan sebab-akibat."
    )


with tabs[3]:

    st.caption("Filter wilayah dan jenjang mendukung Slice dan Dice.")

    indikator = st.selectbox(
        "Indikator OLAP",
        ["murid", "guru", "sekolah"],
        format_func=lambda x: LABEL[x]
    )

    operasi = st.radio(
        "Eksplorasi data",
        ["Roll-up", "Cube", "Drill-down", "Pivot"],
        horizontal=True
    )

    roll, cube, pivot = olap_data(ps, indikator)

    st.metric(
        "Total " + LABEL[indikator],
        fmt(ps[indikator].sum())
    )

    if operasi == "Roll-up":

        st.plotly_chart(px.bar(
            roll[roll.jenjang != "TOTAL"],
            x="jenjang", y="nilai",
            text_auto=".3s",
            category_orders={"jenjang": JENJANG},
            labels={"nilai": LABEL[indikator]},
            title="Agregasi berdasarkan jenjang"
        ), key="rollup")

        hasil = roll

    elif operasi == "Cube":

        detail = cube[
            (cube.jenjang != "TOTAL")
            & (cube.jenis_wilayah != "TOTAL")
        ]

        st.plotly_chart(px.bar(
            detail,
            x="jenjang", y="nilai",
            color="jenis_wilayah",
            color_discrete_map=WARNA,
            barmode="stack",
            category_orders={"jenjang": JENJANG},
            labels={"nilai": LABEL[indikator]},
            title="Agregasi multidimensional"
        ), key="cube")

        hasil = cube

    elif operasi == "Drill-down":

        wilayah = st.selectbox(
            "Pilih wilayah",
            sorted(ws.kabupaten_kota)
        )

        hasil = ps[ps.kabupaten_kota.eq(wilayah)]

        st.plotly_chart(px.bar(
            hasil,
            x="jenjang", y=indikator,
            text_auto=True,
            category_orders={"jenjang": JENJANG},
            labels=LABEL,
            title=f"Rincian pendidikan di {wilayah}"
        ), key="drilldown")

    else:

        st.plotly_chart(px.imshow(
            pivot,
            aspect="auto",
            color_continuous_scale="Blues",
            labels={"color": LABEL[indikator]},
            title="Perbandingan wilayah dan jenjang",
            height=max(350, len(pivot)*23)
        ), key="pivot")

        hasil = pivot.reset_index()

    with st.expander("Detail hasil OLAP"):
        st.dataframe(hasil)

    st.download_button(
        "Unduh hasil OLAP",
        hasil.to_csv(index=False),
        f"olap_{operasi.lower()}_{indikator}.csv",
        "text/csv"
    )


with st.expander("Sumber data, metodologi dan unduhan"):
    st.write(
        "10 indikator, 38 wilayah, periode referensi 2025. "
        "Kemiskinan: Maret 2025. "
        "RLS 25+ dan HLS merupakan komponen IPM. "
        "Persentase kemiskinan tidak boleh dijumlahkan."
    )

    st.caption(
        "Verifikasi sumber asli pendidikan dan nilai HLS "
        "masih perlu dilengkapi."
    )

    st.markdown("[BPS Jawa Timur](https://jatim.bps.go.id/)")

    st.download_button(
        "Unduh data sosial",
        ws.to_csv(index=False),"sosial.csv","text/csv"
    )

    st.download_button(
        "Unduh data pendidikan",
        ps.to_csv(index=False),"pendidikan.csv","text/csv"
    )
