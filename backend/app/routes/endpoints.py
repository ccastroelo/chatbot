from datetime import datetime
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import uuid
import json
import os
from openai import OpenAI
from dotenv import load_dotenv
from app.utils.text_sanitizer import anonimizar_texto
from app.utils.audit_logger import registrar_evento



load_dotenv()  # Lê a chave do arquivo .env

# openai.api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

router = APIRouter()

DATA_PATH = "data/user_conversations"
os.makedirs(DATA_PATH, exist_ok=True)

# Modelo para envio de mensagem
class Message(BaseModel):
    user_id: str
    message: str

# Modelo para consentimento
class Consent(BaseModel):
    user_id: str
    consent_given: bool

# Modelo para exclusão de dados
class DeleteRequest(BaseModel):
    user_id: str

class ExportRequest(BaseModel):
    user_id: str


# Rota para enviar mensagem
@router.post("/chat/send-message")
def send_message(payload: Message):
    try:

        mensagem_anonima = anonimizar_texto(payload.message)        
        completion = client.chat.completions.create(
            model="gpt-3.5-turbo",  # ou "gpt-4" se você tiver acesso
            messages=[
                {"role": "system", "content": "Você é um chatbot simpático que respeita a privacidade do usuário."},
                {"role": "user", "content": mensagem_anonima}
            ]
        )
        response_text = completion.choices[0].message.content

        conversation_id = str(uuid.uuid4())
        filename = os.path.join(DATA_PATH, f"{payload.user_id}_{conversation_id}.json")
        with open(filename, "w") as f:
            json.dump({
                "user_id": payload.user_id,
                "message": mensagem_anonima,
                "response": response_text
            }, f)

        return {"response": response_text}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Rota para registrar consentimento
@router.post("/privacy/consent")
def register_consent(payload: Consent):
    filename = os.path.join(DATA_PATH, f"{payload.user_id}_consent.json")
    with open(filename, "w") as f:
        json.dump({"consent": payload.consent_given}, f)
    registrar_evento(payload.user_id, "register_consent", "/privacy/consent")
    return {"status": "consentimento registrado"}


# Rota para deletar dados
@router.post("/privacy/delete-data")
def delete_user_data(payload: DeleteRequest):
    deleted = 0
    for file in os.listdir(DATA_PATH):
        if file.startswith(payload.user_id):
            os.remove(os.path.join(DATA_PATH, file))
            deleted += 1
            registrar_evento(payload.user_id, "delete_data", "/privacy/delete-data")
    if deleted == 0:
        raise HTTPException(status_code=404, detail="Nenhum dado encontrado para este usuário.")
    return {"status": f"{deleted} arquivo(s) excluído(s)"}

@router.post("/privacy/export-data")
def export_user_data(payload: ExportRequest):
    user_data = {"user_id": payload.user_id, "conversations": [], "consent": None}
    registrar_evento(payload.user_id, "export_data", "/privacy/export-data")


    for file in os.listdir(DATA_PATH):
        if file.startswith(payload.user_id):
            with open(os.path.join(DATA_PATH, file), "r") as f:
                content = json.load(f)
                if "consent" in content:
                    user_data["consent"] = content
                else:
                    user_data["conversations"].append(content)

    if not user_data["conversations"] and not user_data["consent"]:
        raise HTTPException(status_code=404, detail="Nenhum dado encontrado para este usuário.")

    return user_data

@router.get("/curation/conversations")
def listar_conversas_para_curadoria():
    itens = []
    for file in os.listdir(DATA_PATH):
        if file.endswith(".json") and "consent" not in file:
            with open(os.path.join(DATA_PATH, file), "r") as f:
                content = json.load(f)
                itens.append({
                    "id": file,
                    "message": content.get("message"),
                    "response": content.get("response")
                })
    return itens


@router.post("/curation/save")
def salvar_curadoria(dados: dict):
    os.makedirs("data/curation", exist_ok=True)
    log_file = "data/curation/curation_log.json"

    try:
        with open(log_file, "r") as f:
            registros = json.load(f)
    except:
        registros = []

    dados["timestamp"] = datetime.now().isoformat()
    registros.append(dados)

    with open(log_file, "w") as f:
        json.dump(registros, f, indent=2)

    return {"status": "Curadoria registrada"}
