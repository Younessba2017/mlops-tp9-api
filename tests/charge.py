import argparse
import math
import statistics
import time
from concurrent.futures import ThreadPoolExecutor

import requests

SCENARIOS = {
    "standard": (8000, 200, 1),
    "rechargement": (8001, 200, 1),
    "workers": (8000, 400, 20),
}
TRANSACTION = {"montant": 1800, "anciennete": 30, "freq_24h": 4, "nuit": 1}

parser = argparse.ArgumentParser()
parser.add_argument("scenario", choices=SCENARIOS)
options = parser.parse_args()
port, nombre_requetes, nombre_clients = SCENARIOS[options.scenario]
url = f"http://127.0.0.1:{port}/v1/predict"


def mesurer_requete(_):
    debut = time.perf_counter()
    reponse = requests.post(url, json=TRANSACTION, timeout=30, allow_redirects=False)
    latence_ms = (time.perf_counter() - debut) * 1000
    reponse.raise_for_status()
    if reponse.json()["probabilite"] != 0.8899:
        raise ValueError("Probabilite inattendue")
    return latence_ms


debut = time.perf_counter()
with ThreadPoolExecutor(max_workers=nombre_clients) as pool:
    latences = sorted(pool.map(mesurer_requete, range(nombre_requetes)))

duree = time.perf_counter() - debut
p95 = latences[math.ceil(0.95 * nombre_requetes) - 1]
print(
    f"{nombre_requetes} requetes, {nombre_clients} client(s) : "
    f"{nombre_requetes / duree:.1f} req/s, "
    f"mediane {statistics.median(latences):.1f} ms, p95 {p95:.1f} ms"
)
