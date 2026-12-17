# ---------- Rule kebutuhan (R1-R5): satu rule per anggota ----------
RULES_KEBUTUHAN = {
    # Anggota 1
    "kuliah": {
        "id": "R1", "label": "Kuliah / perkantoran",
        "syarat": [("ram_gb", ">=", 4), ("cpu_tier", ">=", 1)],
        "alasan": "Aplikasi perkantoran dan browsing cukup dengan RAM 4 GB dan prosesor minimal kelas i3.",
    },
    # Anggota 2
    "programming": {
        "id": "R2", "label": "Programming",
        "syarat": [("ram_gb", ">=", 8), ("cpu_tier", ">=", 2), ("ssd_gb", ">=", 128)],
        "alasan": "IDE, compiler, dan emulator butuh RAM minimal 8 GB, prosesor minimal kelas i5, dan SSD.",
    },
    # Anggota 3
    "desain": {
        "id": "R3", "label": "Desain grafis / video editing",
        "syarat": [("ram_gb", ">=", 16), ("gpu_dedicated", "==", 1), ("full_hd_keatas", "==", 1)],
        "alasan": "Software desain berat di memori dan GPU, dan butuh layar resolusi tinggi.",
    },
    # Anggota 4
    "gaming": {
        "id": "R4", "label": "Gaming",
        "syarat": [("gpu_tier", ">=", 2), ("ram_gb", ">=", 8), ("cpu_tier", ">=", 2)],
        "alasan": "Game modern butuh GPU dedicated kelas menengah ke atas, RAM minimal 8 GB, dan prosesor i5 ke atas.",
    },
    # Anggota 5
    "multimedia": {
        "id": "R5", "label": "Multimedia / hiburan",
        "syarat": [("full_hd_keatas", "==", 1), ("ips", "==", 1), ("ram_gb", ">=", 4)],
        "alasan": "Menonton film dan streaming paling dipengaruhi kualitas layar: Full HD dan panel IPS.",
    },
}


# ---------- Rule umum (R6-R7): dikerjakan bersama ----------
def rules_umum(profil):
    """Hasil: list (id, label, (atribut, operator, nilai))."""
    c = []
    if profil.get("budget") is not None:
        c.append(("R6", "Budget maksimal", ("harga_rp", "<=", profil["budget"])))
    if profil.get("mobilitas") == "tinggi":
        c.append(("R7a", "Sering dibawa bepergian", ("berat_kg", "<=", 1.5)))
    elif profil.get("mobilitas") == "sedang":
        c.append(("R7b", "Kadang dibawa", ("berat_kg", "<=", 2.2)))
    return c

def tabel_rule():
    """Semua rule dalam bentuk tabel, untuk ditampilkan di aplikasi."""
    baris = []
    for r in RULES_KEBUTUHAN.values():
        then = ", ".join(f"{a} {o} {v}" for a, o, v in r["syarat"])
        baris.append({"ID": r["id"], "IF": r["label"], "THEN": then, "Alasan": r["alasan"]})
    baris += [
        {"ID": "R6", "IF": "Budget maksimal X", "THEN": "harga_rp <= X", "Alasan": "Batas kemampuan beli"},
        {"ID": "R7a", "IF": "Sering dibawa", "THEN": "berat_kg <= 1.5", "Alasan": "Ringan untuk dibawa setiap hari"},
        {"ID": "R7b", "IF": "Kadang dibawa", "THEN": "berat_kg <= 2.2", "Alasan": "Masih nyaman dibawa sesekali"},
    ]
    return baris
