import json
from pathlib import Path


def load_config(explicit=None):
    candidates = []
    if explicit:
        candidates.append(Path(explicit))
    candidates.append(Path.cwd() / "config" / "default.json")
    candidates.append(Path(__file__).resolve().parents[2] / "config" / "default.json")
    for path in candidates:
        if path.is_file():
            return json.loads(path.read_text(encoding="utf-8"))
    raise SystemExit("Lipsește config/default.json")

def run(data, config):
    firm = config.get("firm") or "Firma ta"
    person = config.get("person") or "eu"
    phone = (config.get("phone") or "").strip()
    client = (data.get("client") or "").strip()
    hello = f"Bună ziua, {client}" if client else "Bună ziua"
    bill = round(float(data.get("monthly_bill") or 0))
    lines = [
        f"{hello}, sunt {person} de la {firm}.",
        f"Am notat o factură de aproximativ {bill} lei.",
    ]
    net = data.get("net_lei")
    if net:
        kit = data.get("kit_name") or "Sistemul"
        kwp = data.get("kwp")
        size = f" ({kwp} kW)" if kwp else ""
        lines.append(f"{kit}{size} iese, la prețul de lucru de azi, în jur de {round(float(net))} lei.")
    else:
        lines.append("Îți confirm prețul după ce îl trec în fișă. Nu vreau să-ți dau o cifră din memorie.")
    year = data.get("year_one_lei")
    if year:
        lines.append(f"Estimare de discuție, nu proiect: cam {round(float(year))} lei în primul an, dacă umbra nu taie producția.")
    lines.append("Putem trece 20 de minute, fără obligație.")
    lines.append(person + (f", {phone}" if phone else ""))
    return {"text": "\n".join(lines)}
