import requests
from dotenv import dotenv_values

url = "https://127.0.0.1:8443/v1/predict"
entetes = {"X-API-Key": dotenv_values(".env")["API_KEY"]}
transaction = {"montant": 1800, "anciennete": 30, "freq_24h": 4, "nuit": 1}

sans_nuit = transaction.copy()
del sans_nuit["nuit"]

cas = [
    ("Montant negatif", dict(transaction, montant=-5000)),
    ("Nuit hors limite", dict(transaction, nuit=7)),
    ("Montant au-dessus du maximum", dict(transaction, montant=1_000_001)),
    ("Champ inconnu", dict(transaction, pays="MA")),
    ("Montant sous forme de texte", dict(transaction, montant="abc")),
    ("Champ nuit manquant", sans_nuit),
]

for libelle, corps in cas:
    reponse = requests.post(
        url, json=corps, headers=entetes,
        verify="certs/client.pem", timeout=5,
    )
    assert reponse.status_code == 422, f"{libelle} : HTTP {reponse.status_code}"
    erreur = reponse.json()["detail"][0]
    print(f"{libelle} : HTTP 422 - {erreur['loc'][-1]} ({erreur['type']})")
