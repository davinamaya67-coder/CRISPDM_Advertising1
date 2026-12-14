import joblib
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.metrics import mean_absolute_error
import joblib
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.metrics import mean_absolute_error

st.set_page_config(page_title="Prediksi Sales Iklan", layout="wide")


@st.cache_resource
def muat_model():
    return joblib.load("model_iklan.joblib")


b = muat_model()
model, fitur, rentang = b["model"], b["fitur"], b["rentang"]


def kategori(nilai):
    if nilai < b["batas_rendah"]:
        return "Rendah"
    if nilai < b["batas_tinggi"]:
        return "Sedang"
    return "Tinggi"


def di_luar_rentang(data):
    return pd.Series(
        np.any([~data[f].between(*rentang[f]) for f in fitur], axis=0),
        index=data.index,
    )


SARAN = {
    "Rendah": "Tinjau ulang anggaran. Coba simulasikan tambahan biaya TV atau Radio.",
    "Sedang": "Anggaran dapat dijalankan. Bandingkan dengan komposisi lain sebelum diputuskan.",
    "Tinggi": "Komposisi layak diprioritaskan. Pantau Sales aktualnya.",
}

st.title("Sistem Pendukung Keputusan Anggaran Iklan")
st.caption("CRISP-DM Fase 6: Deployment. Model: Random Forest Regressor.")

tab1, tab2, tab3 = st.tabs(["1. Prediksi Individu", "2. Prediksi Massal (CSV)", "3. Ringkasan Evaluasi"])

with tab1:
    kolom = st.columns(3)
    nilai = {
        f: k.number_input(f"Biaya iklan {f}", min_value=0.0, value=float(b["rata2"][f]), step=1.0)
        for f, k in zip(fitur, kolom)
    }
    data = pd.DataFrame([nilai])
    pred = float(model.predict(data)[0])
    dasar = float(model.predict(pd.DataFrame([b["rata2"]])[fitur])[0])

    a, c, d = st.columns(3)
    a.metric("Prediksi Sales", f"{pred:.2f}", f"{pred - dasar:+.2f} dari anggaran rata-rata")
    c.metric("Total biaya iklan", f"{sum(nilai.values()):.2f}")
    d.metric("Kategori", kategori(pred))
    st.info(SARAN[kategori(pred)])
    if di_luar_rentang(data).iloc[0]:
        st.warning("Ada biaya di luar rentang data latih, sehingga prediksi tidak dapat diandalkan.")

with tab2:
    st.write("Unggah CSV berkolom TV, Radio, Newspaper. Kolom Sales boleh disertakan untuk monitoring.")
    berkas = st.file_uploader("File CSV", type="csv")
    if berkas is not None:
        df = pd.read_csv(berkas)
        kurang = [f for f in fitur if f not in df.columns]
        if kurang:
            st.error(f"Kolom tidak ditemukan: {', '.join(kurang)}")
        else:
            valid = df[fitur].apply(pd.to_numeric, errors="coerce").notna().all(axis=1)
            if (~valid).any():
                st.warning(f"{(~valid).sum()} baris dilewati karena kosong atau bukan angka.")
            hasil = df[valid].copy()
            hasil[fitur] = hasil[fitur].apply(pd.to_numeric)
            if hasil.empty:
                st.error("Tidak ada baris yang bisa diproses.")
            else:
                hasil["Prediksi_Sales"] = model.predict(hasil[fitur]).round(2)
                hasil["Kategori"] = hasil["Prediksi_Sales"].apply(kategori)
                hasil["Di_Luar_Rentang"] = di_luar_rentang(hasil)
                hasil = hasil.sort_values("Prediksi_Sales", ascending=False)

                x, y = st.columns(2)
                x.metric("Jumlah data", len(hasil))
                y.metric("Kategori Rendah", int((hasil["Kategori"] == "Rendah").sum()))
                if "Sales" in hasil.columns:
                    ada = hasil.dropna(subset=["Sales"])
                    if len(ada):
                        mae = mean_absolute_error(ada["Sales"], ada["Prediksi_Sales"])
                        st.metric("MAE pada file ini", f"{mae:.2f}")
                        if mae > b["batas_mae"]:
                            st.error(f"MAE melewati batas {b['batas_mae']:.2f}: model perlu dilatih ulang.")
                        else:
                            st.success(f"MAE masih di bawah batas {b['batas_mae']:.2f}.")
                st.dataframe(hasil, hide_index=True)
                st.download_button("Unduh hasil", hasil.to_csv(index=False), "hasil_prediksi.csv", "text/csv")

with tab3:
    m = b["metrik"]
    for k, (nama, v) in zip(st.columns(len(m)), m.items()):
        k.metric(nama, f"{v:.3f}")
    st.subheader("Tingkat kepentingan fitur")
    st.bar_chart(pd.Series(b["penting"]))
    st.caption("Metrik dihitung pada 20% data uji. Hasil menunjukkan hubungan, bukan bukti sebab-akibat.")

st.set_page_config(page_title="Prediksi Sales Iklan", layout="wide")


@st.cache_resource
def muat_model():
    return joblib.load("model_iklan.joblib")


b = muat_model()
model, fitur, rentang = b["model"], b["fitur"], b["rentang"]


def kategori(nilai):
    if nilai < b["batas_rendah"]:
        return "Rendah"
    if nilai < b["batas_tinggi"]:
        return "Sedang"
    return "Tinggi"


def di_luar_rentang(data):
    return pd.Series(
        np.any([~data[f].between(*rentang[f]) for f in fitur], axis=0),
        index=data.index,
    )


SARAN = {
    "Rendah": "Tinjau ulang anggaran. Coba simulasikan tambahan biaya TV atau Radio.",
    "Sedang": "Anggaran dapat dijalankan. Bandingkan dengan komposisi lain sebelum diputuskan.",
    "Tinggi": "Komposisi layak diprioritaskan. Pantau Sales aktualnya.",
}

st.title("Sistem Pendukung Keputusan Anggaran Iklan")
st.caption("CRISP-DM Fase 6: Deployment. Model: Random Forest Regressor.")

tab1, tab2, tab3 = st.tabs(["1. Prediksi Individu", "2. Prediksi Massal (CSV)", "3. Ringkasan Evaluasi"])

with tab1:
    kolom = st.columns(3)
    nilai = {
        f: k.number_input(f"Biaya iklan {f}", min_value=0.0, value=float(b["rata2"][f]), step=1.0)
        for f, k in zip(fitur, kolom)
    }
    data = pd.DataFrame([nilai])
    pred = float(model.predict(data)[0])
    dasar = float(model.predict(pd.DataFrame([b["rata2"]])[fitur])[0])

    a, c, d = st.columns(3)
    a.metric("Prediksi Sales", f"{pred:.2f}", f"{pred - dasar:+.2f} dari anggaran rata-rata")
    c.metric("Total biaya iklan", f"{sum(nilai.values()):.2f}")
    d.metric("Kategori", kategori(pred))
    st.info(SARAN[kategori(pred)])
    if di_luar_rentang(data).iloc[0]:
        st.warning("Ada biaya di luar rentang data latih, sehingga prediksi tidak dapat diandalkan.")

with tab2:
    st.write("Unggah CSV berkolom TV, Radio, Newspaper. Kolom Sales boleh disertakan untuk monitoring.")
    berkas = st.file_uploader("File CSV", type="csv")
    if berkas is not None:
        df = pd.read_csv(berkas)
        kurang = [f for f in fitur if f not in df.columns]
        if kurang:
            st.error(f"Kolom tidak ditemukan: {', '.join(kurang)}")
        else:
            valid = df[fitur].apply(pd.to_numeric, errors="coerce").notna().all(axis=1)
            if (~valid).any():
                st.warning(f"{(~valid).sum()} baris dilewati karena kosong atau bukan angka.")
            hasil = df[valid].copy()
            hasil[fitur] = hasil[fitur].apply(pd.to_numeric)
            if hasil.empty:
                st.error("Tidak ada baris yang bisa diproses.")
            else:
                hasil["Prediksi_Sales"] = model.predict(hasil[fitur]).round(2)
                hasil["Kategori"] = hasil["Prediksi_Sales"].apply(kategori)
                hasil["Di_Luar_Rentang"] = di_luar_rentang(hasil)
                hasil = hasil.sort_values("Prediksi_Sales", ascending=False)

                x, y = st.columns(2)
                x.metric("Jumlah data", len(hasil))
                y.metric("Kategori Rendah", int((hasil["Kategori"] == "Rendah").sum()))
                if "Sales" in hasil.columns:
                    ada = hasil.dropna(subset=["Sales"])
                    if len(ada):
                        mae = mean_absolute_error(ada["Sales"], ada["Prediksi_Sales"])
                        st.metric("MAE pada file ini", f"{mae:.2f}")
                        if mae > b["batas_mae"]:
                            st.error(f"MAE melewati batas {b['batas_mae']:.2f}: model perlu dilatih ulang.")
                        else:
                            st.success(f"MAE masih di bawah batas {b['batas_mae']:.2f}.")
                st.dataframe(hasil, hide_index=True)
                st.download_button("Unduh hasil", hasil.to_csv(index=False), "hasil_prediksi.csv", "text/csv")

with tab3:
    m = b["metrik"]
    for k, (nama, v) in zip(st.columns(len(m)), m.items()):
        k.metric(nama, f"{v:.3f}")
    st.subheader("Tingkat kepentingan fitur")
    st.bar_chart(pd.Series(b["penting"]))
    st.caption("Metrik dihitung pada 20% data uji. Hasil menunjukkan hubungan, bukan bukti sebab-akibat.")
