# Rekomendasi Laptop untuk Mahasiswa

Knowledge-based recommender system berbasis rule IF-THEN, dengan tampilan Streamlit.

## Cara menjalankan

Jalankan semua perintah dari folder yang berisi `app.py`.

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Jika PowerShell menolak menjalankan `Activate.ps1`, jalankan `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` lalu aktifkan lagi.

Browser akan terbuka di `http://localhost:8501`.

## Struktur folder dan pembagian tugas

| File | Isi | Anggota |
|---|---|---|
| `data_loader.py` | Membaca dataset dan pra-pemrosesan (teks menjadi atribut angka) | 1 |
| `knowledge_base.py` | Basis pengetahuan (rule IF-THEN) | 2 |
| `inference.py` | Inferensi rule, filter, dan pengurutan harga | 3 |
| `explanation.py` | Penjelasan alasan rekomendasi | 4 |
| `app.py` | Tampilan Streamlit | 5 |
| `data/laptop_price.csv` | Dataset 1.303 laptop (1.274 setelah duplikat dibuang) | - |

Anggota 2 menyusun struktur `knowledge_base.py`; setiap anggota mengisi rule kebutuhannya sendiri. Rule umum R6 (budget) dan R7 (mobilitas) dikerjakan bersama.

| Anggota | Rule kebutuhan |
|---|---|
| 1 | R1 Kuliah/perkantoran |
| 2 | R2 Programming |
| 3 | R3 Desain grafis/video |
| 4 | R4 Gaming |
| 5 | R5 Multimedia/hiburan |

## Alur sistem

1. Pengguna mengisi kebutuhan di panel kiri.
2. `inference.py` mengubah jawaban menjadi constraint dengan rule di `knowledge_base.py`.
3. Katalog difilter, lalu hasilnya diurutkan dari yang termurah.
4. Lima laptop teratas ditampilkan beserta penjelasannya. Jika tidak ada yang cocok, sistem menampilkan pesan.

## Sumber data

Varlı, M. *Laptop Price* [dataset]. Kaggle. https://www.kaggle.com/datasets/muhammetvarl/laptop-price
Harga dikonversi dari euro dengan asumsi 1 EUR = Rp18.000. Data berisi laptop sekitar tahun 2017.
