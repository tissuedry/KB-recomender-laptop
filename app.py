from pathlib import Path

import pandas as pd
import streamlit as st

from data_loader import muat_katalog
from knowledge_base import RULES_KEBUTUHAN, rules_umum, tabel_rule
from inference import inferensi, rekomendasi
from explanation import rupiah, teks_constraint, jelaskan

st.set_page_config(page_title="Rekomendasi Laptop", layout="wide")


@st.cache_data
def katalog_laptop():
    return muat_katalog(Path(__file__).parent / "data" / "laptop_price.csv")


katalog = katalog_laptop()


def baca_budget(teks):
    """Teks budget -> (angka atau None jika kosong, valid?). Titik dan "Rp" diabaikan.
    Budget yang diisi harus lebih dari nol."""
    angka = teks.strip().lower().removeprefix("rp").replace(".", "").replace(" ", "")
    if not angka:
        return None, True
    return (int(angka), True) if angka.isdigit() and int(angka) > 0 else (None, False)


def rapikan_budget(kunci):
    """Setelah Enter: 15000000 -> 15.000.000."""
    budget, valid = baca_budget(st.session_state[kunci])
    if valid and budget is not None:
        st.session_state[kunci] = f"{budget:,}".replace(",", ".")


def muat_lagi():
    st.session_state.jumlah_tampil += 5


LABEL_MOBILITAS = {"tinggi": "Hampir setiap hari", "sedang": "Kadang-kadang",
                   "rendah": "Jarang, lebih sering di meja"}


# ---------- Panel kiri: pertanyaan ke pengguna ----------
with st.sidebar:
    st.header("Kebutuhan Anda")
    kebutuhan = st.selectbox(
        "Laptop dipakai terutama untuk apa?",
        list(RULES_KEBUTUHAN), format_func=lambda k: RULES_KEBUTUHAN[k]["label"])
    st.text_input("Budget maksimal (Rupiah)", key="budget_teks", on_change=rapikan_budget,
                  args=("budget_teks",), placeholder="Contoh: 15000000, kosongkan jika bebas")
    budget, budget_valid = baca_budget(st.session_state.budget_teks)
    if not budget_valid:
        st.error("Budget harus berupa angka lebih dari nol, misalnya 15000000.")
    mobilitas = st.radio(
        "Seberapa sering dibawa bepergian?", list(LABEL_MOBILITAS),
        format_func=LABEL_MOBILITAS.get)
    cari = st.button("Cari rekomendasi", type="primary", width="stretch", disabled=not budget_valid)

st.title("Rekomendasi Laptop untuk Mahasiswa")
st.caption("Knowledge-based recommender system berbasis rule IF-THEN")
tab_rek, tab_kb, tab_katalog = st.tabs(["Rekomendasi", "Basis Pengetahuan", "Katalog Produk"])

# ---------- Tab 1: hasil rekomendasi ----------
with tab_rek:
    if cari:
        st.session_state.profil = {
            "kebutuhan": kebutuhan,
            "budget": budget,
            "mobilitas": mobilitas,
        }
        st.session_state.jumlah_tampil = 5
    profil = st.session_state.get("profil")

    if profil is None:
        st.info("Isi kebutuhan Anda di panel kiri, lalu klik **Cari rekomendasi**.")
    else:
        constraints = inferensi(profil)
        rk = RULES_KEBUTUHAN[profil["kebutuhan"]]

        st.subheader("Rule yang aktif")
        for c in constraints:
            st.markdown(f"- `{teks_constraint(c)}`")
        st.caption(f"Alasan rule {rk['id']}: {rk['alasan']}")

        hasil = rekomendasi(katalog, constraints)
        if len(hasil) == 0:
            st.warning("Tidak ada laptop yang memenuhi semua syarat. Coba naikkan budget "
                       "atau pilih mobilitas yang lebih longgar.")
        else:
            st.success(f"Ditemukan **{len(hasil)} laptop** yang cocok. "
                       f"Menampilkan {min(st.session_state.jumlah_tampil, len(hasil))} termurah.")
            for i, (_, lp) in enumerate(hasil.head(st.session_state.jumlah_tampil).iterrows(), 1):
                with st.container(border=True):
                    kiri, kanan = st.columns([3, 1])
                    kiri.markdown(f"### {i}. {lp.merek} {lp.model}")
                    kiri.caption(f"{lp.cpu} · RAM {lp.ram_gb} GB · SSD {lp.ssd_gb} GB · {lp.gpu} · "
                                 f"{lp.layar_inch}\" {lp.resolusi} · {lp.berat_kg} kg")
                    kanan.metric("Harga", rupiah(lp.harga_rp))
                    with kiri.expander("Kenapa direkomendasikan?"):
                        for alasan in jelaskan(lp, constraints):
                            st.markdown(f"✅ {alasan}")

            sisa = len(hasil) - st.session_state.jumlah_tampil
            if sisa > 0:
                st.button(f"Muat {min(sisa, 5)} lagi", on_click=muat_lagi, width="stretch")

# ---------- Tab 2: isi basis pengetahuan ----------
with tab_kb:
    st.subheader("Rule IF-THEN")
    st.table(pd.DataFrame(tabel_rule()).set_index("ID"))
    st.caption(f"Katalog: {len(katalog)} laptop dari dataset Laptop Price (Muhammet Varlı, Kaggle).")

with tab_katalog:
    st.subheader("Katalog Produk")
    kata = st.text_input("Cari merek atau model", placeholder="Contoh: Asus VivoBook").strip()

    # Filter berbasis rule; "Semua" atau kosong berarti rule tersebut tidak dipakai
    f_kategori, f_budget, f_mobilitas = st.columns(3)
    kategori = f_kategori.selectbox(
        "Kategori kebutuhan (R1-R5)", [None, *RULES_KEBUTUHAN],
        format_func=lambda k: RULES_KEBUTUHAN[k]["label"] if k else "Semua")
    f_budget.text_input("Harga maksimal (R6)", key="filter_budget", on_change=rapikan_budget,
                        args=("filter_budget",), placeholder="Contoh: 15000000")
    batas, batas_valid = baca_budget(st.session_state.filter_budget)
    if not batas_valid:
        f_budget.error("Harga harus berupa angka lebih dari nol, misalnya 15000000.")
    bawa = f_mobilitas.selectbox(
        "Mobilitas (R7)", [None, "tinggi", "sedang"],
        format_func=lambda k: LABEL_MOBILITAS[k] if k else "Semua")

    filter_profil = {"kebutuhan": kategori, "budget": batas, "mobilitas": bawa}
    aturan = inferensi(filter_profil) if kategori else rules_umum(filter_profil)

    tampil = katalog
    if kata:
        nama = katalog.merek + " " + katalog.model
        tampil = katalog[nama.str.contains(kata, case=False, regex=False)]
    # sort_index: pertahankan urutan asli katalog, bukan urutan harga
    tampil = rekomendasi(tampil, aturan).sort_index()

    if aturan:
        st.markdown("Rule aktif: " + " · ".join(f"`{teks_constraint(c)}`" for c in aturan))
    st.caption(f"Menampilkan {len(tampil)} dari {len(katalog)} laptop.")
    if tampil.empty:
        st.warning("Tidak ada laptop yang cocok dengan filter ini. Coba longgarkan salah satu filter.")
    kolom = {"merek": "Merek", "model": "Model", "tipe": "Tipe", "harga_rp": "Harga", "cpu": "Prosesor",
             "ram_gb": "RAM (GB)", "ssd_gb": "SSD (GB)", "hdd_gb": "HDD (GB)", "gpu": "Kartu grafis",
             "layar_inch": "Layar (inci)", "resolusi": "Resolusi", "berat_kg": "Berat (kg)"}
    tabel = tampil[list(kolom)].rename(columns=kolom)
    st.dataframe(tabel.style.format({"Harga": rupiah, "Layar (inci)": "{:g}", "Berat (kg)": "{:g}"}),
                 hide_index=True, width="stretch", height=600)
