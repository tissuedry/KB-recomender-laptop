# explanation.py

def rupiah(x):
    return f"Rp{x:,.0f}".replace(",", ".")


def teks_constraint(c):
    rid, label, (atribut, op, nilai) = c
    if atribut == "harga_rp":
        nilai = rupiah(nilai)
    return f"{rid} {label}: {atribut} {op} {nilai}"


def jelaskan(laptop, constraints):
    """Setiap constraint beserta nilai laptop yang memenuhinya."""
    alasan = []
    for rid, label, (atribut, op, nilai) in constraints:
        punya = laptop[atribut]
        if atribut == "harga_rp":
            punya, nilai = rupiah(punya), rupiah(nilai)
        alasan.append(f"{rid} {label}: {atribut} = {punya} (syarat {op} {nilai})")
    return alasan
