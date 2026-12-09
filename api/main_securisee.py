import os
import secrets
import time
from collections import deque
from threading import Lock

from fastapi import Depends, FastAPI, HTTPException, Security
from fastapi.security import APIKeyHeader

from api.main import VERSION_MODELE, Prediction, health, model_info, predict

CLE_API = os.environ["API_KEY"].encode("utf-8")
LIMITE = int(os.getenv("LIMITE_PAR_MINUTE", "60"))

app = FastAPI(title="API de detection de fraude", version=VERSION_MODELE)
schema_cle = APIKeyHeader(name="X-API-Key", auto_error=False)
appels = deque()
verrou = Lock()


def proteger_route(cle: str | None = Security(schema_cle)) -> None:
    if not cle or not secrets.compare_digest(cle.encode("utf-8"), CLE_API):
        raise HTTPException(status_code=401, detail="cle d'API absente ou invalide")

    with verrou:
        maintenant = time.monotonic()
        while appels and maintenant - appels[0] >= 60:
            appels.popleft()
        if len(appels) >= LIMITE:
            raise HTTPException(
                status_code=429,
                detail="trop de requetes, reessayez dans une minute",
            )
        appels.append(maintenant)


protections = [Depends(proteger_route)]

app.add_api_route("/health", health, methods=["GET"])
app.add_api_route(
    "/v1/model-info", model_info, methods=["GET"], dependencies=protections,
)
app.add_api_route(
    "/v1/predict", predict, methods=["POST"],
    response_model=Prediction, dependencies=protections,
)
