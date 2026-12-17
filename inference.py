import pandas as pd
from knowledge_base import RULES_KEBUTUHAN, rules_umum

OPERATOR = {
    ">=": lambda kolom, v: kolom >= v,
    "<=": lambda kolom, v: kolom <= v,
    "==": lambda kolom, v: kolom == v,
}

def inferensi(profil):
    """Gabungkan syarat kebutuhan, anggaran, dan mobilitas dari profil pengguna.

    Setiap entri berisi ID rule, label rule, dan tuple (atribut, operator, nilai).
    """
    rk = RULES_KEBUTUHAN[profil["kebutuhan"]]
    aktif = [(rk["id"], rk["label"], s) for s in rk["syarat"]]
    aktif += rules_umum(profil)
    return aktif

def rekomendasi(katalog, constraints):
    """Saring laptop yang memenuhi semua syarat, lalu urutkan dari termurah.

    Jika daftar syarat kosong, seluruh katalog dikembalikan dalam urutan harga.
    """
    cocok = pd.Series(True, index=katalog.index)
    for _, _, (atribut, op, nilai) in constraints:
        cocok &= OPERATOR[op](katalog[atribut], nilai)
    return katalog[cocok].sort_values("harga_rp")
