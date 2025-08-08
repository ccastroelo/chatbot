from fastapi import FastAPI
from app.routes import endpoints
from fastapi.staticfiles import StaticFiles
import os

app = FastAPI()

app.include_router(endpoints.router)

# caminho absoluto para a pasta 'frontend/curator'
curator_path = os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "curator")

# Monta a pasta da interface de curadoria
app.mount("/curator", StaticFiles(directory=curator_path, html=True), name="curator")
