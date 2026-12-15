import pandas as pd
from knowledge_base import RULES_KEBUTUHAN, rules_umum

OPERATOR = {
    ">=": lambda kolom, v: kolom >= v,
    "<=": lambda kolom, v: kolom <= v,
    "==": lambda kolom, v: kolom == v,
}

def inferensi(profil):
    """Menjalankan rule: kebutuhan + budget + mobilitas -> constraint aktif."""
    rk = RULES_KEBUTUHAN[profil["kebutuhan"]]
    aktif = [(rk["id"], rk["label"], s) for s in rk["syarat"]]
    aktif += rules_umum(profil)
    return aktif

def rekomendasi(katalog, constraints):
    """Laptop yang memenuhi semua constraint, diurutkan dari yang termurah."""
    cocok = pd.Series(True, index=katalog.index)
    for _, _, (atribut, op, nilai) in constraints:
        cocok &= OPERATOR[op](katalog[atribut], nilai)
    return katalog[cocok].sort_values("harga_rp")
