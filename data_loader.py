import re
import pandas as pd

KURS = 18000  # asumsi 1 EUR = Rp18.000


def cpu_tier(nama_cpu):
    c = nama_cpu.lower()
    if re.search(r"i7|i9|xeon|ryzen 7|ryzen 1700", c):
        return 3  # tinggi
    if re.search(r"i5|ryzen 5|ryzen 1600", c):
        return 2  # menengah
    if re.search(r"i3|core m|ryzen 3|a12|a10", c):
        return 1  # dasar
    return 0      # entry: Celeron, Pentium, Atom, AMD E/A6/A9


def gpu_tier(nama_gpu):
    g = re.sub(r"gtx\s*", "gtx ", nama_gpu.lower())  # "GTX1060" -> "gtx 1060"
    if re.search(r"gtx 10[6-8]0|gtx 980|quadro p[3-5]|rx 580", g):
        return 3
    if re.search(r"gtx 1050|gtx 9[56]0|quadro|rx 5[46]0|radeon pro|firepro", g):
        return 2
    return 1


def penyimpanan(teks):
    ssd = hdd = 0
    for bagian in teks.split("+"):
        bagian = bagian.strip()
        angka = re.match(r"([\d\.]+)(GB|TB)", bagian)
        gb = float(angka.group(1)) * (1000 if angka.group(2) == "TB" else 1)
        if "SSD" in bagian or "Flash" in bagian:
            ssd += gb
        else:
            hdd += gb
    return pd.Series([int(ssd), int(hdd)])


def muat_katalog(path="data/laptop_price.csv"):
    raw = pd.read_csv(path, encoding="latin-1")
    for kolom in ["Gpu", "Cpu", "Product"]:
        raw[kolom] = raw[kolom].str.strip()

    d = pd.DataFrame()
    d["merek"] = raw.Company
    d["model"] = raw.Product
    d["tipe"] = raw.TypeName
    d["layar_inch"] = raw.Inches
    res = raw.ScreenResolution.str.extract(r"(\d+)x(\d+)").astype(int)
    d["resolusi"] = res[0].astype(str) + "x" + res[1].astype(str)
    d["full_hd_keatas"] = (res[0] >= 1920).astype(int)
    d["ips"] = raw.ScreenResolution.str.contains("IPS").astype(int)
    d["cpu"] = raw.Cpu
    d["cpu_tier"] = raw.Cpu.map(cpu_tier)
    d["ram_gb"] = raw.Ram.str.replace("GB", "").astype(int)
    d[["ssd_gb", "hdd_gb"]] = raw.Memory.apply(penyimpanan)
    d["gpu"] = raw.Gpu
    d["gpu_dedicated"] = raw.Gpu.str.contains(
        "Nvidia|Radeon RX|Radeon Pro|FirePro|Radeon R7 M|Radeon R5 M|Radeon 5[234]0|R9 M|R17M",
        case=False).astype(int)
    d["gpu_tier"] = raw.Gpu.map(gpu_tier).where(d.gpu_dedicated == 1, 0)
    d["berat_kg"] = pd.to_numeric(raw.Weight.str.replace("kg", ""), errors="coerce")
    d["harga_rp"] = (raw.Price_euros * KURS).round(-5).astype(int)
    return (
        d.dropna(subset=["berat_kg"])
        .drop_duplicates()
        .reset_index(drop=True)
    )
