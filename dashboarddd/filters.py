
def filter_data(w, p, jenis, wilayah, jenjang):
    ws = w[w.jenis_wilayah.isin(jenis)].copy()

    if wilayah:
        ws = ws[ws.kabupaten_kota.isin(wilayah)]

    ps = p[
        p.kabupaten_kota.isin(ws.kabupaten_kota)
        & p.jenjang.isin(jenjang)
    ].copy()

    return ws, ps


def select_ranking(df, indikator, cakupan):
    df = df.dropna(subset=[indikator])

    tertinggi = cakupan != "10 terendah"

    result = df.sort_values(
        [indikator, "kabupaten_kota"],
        ascending=[not tertinggi, True]
    )

    if cakupan != "Semua wilayah":
        result = result.head(10)

    return result
