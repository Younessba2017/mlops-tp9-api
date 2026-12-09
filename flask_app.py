import joblib
import pandas as pd
from flask import Flask, jsonify, request

app = Flask(__name__)
modele = joblib.load("models/model.pkl")


@app.get("/health")
def health():
    return jsonify(statut="ok")


@app.post("/predict")
def predict():
    donnees = request.get_json()
    colonnes = ["montant", "anciennete", "freq_24h", "nuit"]
    transaction = pd.DataFrame([donnees])[colonnes]
    probabilite = float(modele.predict_proba(transaction)[0, 1])
    return jsonify(fraude=probabilite > 0.5, probabilite=round(probabilite, 4))
