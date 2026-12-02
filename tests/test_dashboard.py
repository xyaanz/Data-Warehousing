
from pathlib import Path
import sys
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
DASH = ROOT / "dashboarddd"
sys.path.insert(0, str(DASH))

at = AppTest.from_file(
    str(DASH / "app_final.py"),
    default_timeout=90
).run()

def widget(items, label):
    return next(x for x in items if x.label == label)

def check(label, wilayah=None):
    assert not at.exception, label
    assert not at.error, label
    assert len(at.tabs) == 4, label

    if wilayah is not None:
        metric = widget(at.metric, "Wilayah")
        assert int(metric.value) == wilayah, label

    print(label + ": LULUS", flush=True)

widget(at.sidebar.radio, "Sumber data").set_value(
    "DuckDB lokal V3"
).run()

check("Dashboard utama", 38)

for jenis, jumlah in [
    (["Kabupaten"], 29),
    (["Kota"], 9),
    (["Kabupaten", "Kota"], 38)
]:
    widget(
        at.sidebar.multiselect, "Jenis wilayah"
    ).set_value(jenis).run()

    check("Filter " + str(jenis), jumlah)

for jenjang in [["SD"], ["SMP"], ["SMA"], ["SD","SMP","SMA"]]:
    widget(
        at.sidebar.multiselect, "Jenjang pendidikan"
    ).set_value(jenjang).run()

    check("Jenjang " + str(jenjang), 38)

for cakupan in [
    "10 tertinggi", "10 terendah", "Semua wilayah"
]:
    widget(
        at.sidebar.selectbox, "Tampilkan peringkat"
    ).set_value(cakupan).run()

    check("Ranking " + cakupan)

for indikator in ["sekolah", "guru", "murid"]:

    widget(
        at.selectbox, "Indikator OLAP"
    ).set_value(indikator).run()

    for operasi in [
        "Roll-up", "Cube", "Drill-down", "Pivot"
    ]:
        widget(
            at.radio, "Eksplorasi data"
        ).set_value(operasi).run()

        check(indikator + " - " + operasi)

print("TOTAL: 23/23 PENGUJIAN LULUS")
