# # app/routes.py
# import os
# from fastapi import APIRouter, Request, Form, UploadFile, File, Depends
# from fastapi.responses import HTMLResponse, RedirectResponse
# from fastapi.templating import Jinja2Templates
# from sqlalchemy.orm import Session
# from .database import SessionLocal, engine
# from .models import Reporte, Base
# import shutil

# router = APIRouter()
# templates = Jinja2Templates(directory="templates")

# UPLOAD_FOLDER = "uploads"
# os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Base.metadata.create_all(bind=engine)

# def get_db():
#     db = SessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()

# @router.get("/", response_class=HTMLResponse)
# async def home(request: Request):
#     return templates.TemplateResponse("index.html", {"request": request})

# @router.get("/report", response_class=HTMLResponse)
# async def report_page(request: Request):
#     return templates.TemplateResponse("report.html", {"request": request})

# @router.post("/submit")
# async def submit_report(
#     request: Request,
#     full_name: str = Form(...),
#     email: str = Form(...),
#     category: str = Form(...),
#     description: str = Form(...),
#     latitude: float = Form(...),
#     longitude: float = Form(...),
#     image: UploadFile = File(None),
#     audio: UploadFile = File(None),
#     db: Session = Depends(get_db)
# ):
#     image_path = None
#     audio_path = None
#     audio_text = None

#     if image:
#         image_path = os.path.join(UPLOAD_FOLDER, image.filename)
#         with open(image_path, "wb") as buffer:
#             shutil.copyfileobj(image.file, buffer)

#     if audio:
#         audio_path = os.path.join(UPLOAD_FOLDER, audio.filename)
#         with open(audio_path, "wb") as buffer:
#             shutil.copyfileobj(audio.file, buffer)

#         # Aquí podrías agregar lógica para transcribir el audio
#         audio_text = "Transcripción no disponible"

#     reporte = Reporte(
#         full_name=full_name,
#         email=email,
#         category=category,
#         description=description,
#         latitude=latitude,
#         longitude=longitude,
#         image_path=image_path,
#         audio_path=audio_path,
#         audio_text=audio_text
#     )

#     db.add(reporte)
#     db.commit()
#     db.refresh(reporte)

#     return RedirectResponse(url="/my_reports", status_code=303)

# @router.get("/my_reports", response_class=HTMLResponse)
# def my_reports(request: Request, db: Session = Depends(get_db)):
#     reports = db.query(Reporte).all()
#     return templates.TemplateResponse("my_reports.html", {"request": request, "reports": reports})

# @router.get("/map", response_class=HTMLResponse)
# def map_page(request: Request, db: Session = Depends(get_db)):
#     reports = db.query(Reporte).all()
#     return templates.TemplateResponse("map.html", {"request": request, "reports": reports})


from fastapi import APIRouter, Request, Depends, Form, UploadFile, File
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import get_db
from app import models
from datetime import datetime
import shutil
import os
import speech_recognition as sr
from utils.transcriber import transcribe_audio

router = APIRouter()
templates = Jinja2Templates(directory="templates")

UPLOAD_DIR = "static/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.get("/")
def root():
    return RedirectResponse("/report")

@router.get("/report")
def show_report_form(request: Request):
    return templates.TemplateResponse("report_form.html", {"request": request})

@router.post("/report")
def submit_report(
    request: Request,
    category: str = Form(...),
    description: str = Form(""),
    latitude: float = Form(None),
    longitude: float = Form(None),
    image: UploadFile = File(None),
    audio: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    image_filename = None
    audio_filename = None

    # Guardar imagen si se proporciona
    if image:
        image_filename = f"{datetime.utcnow().timestamp()}_{image.filename}"
        image_path = os.path.join(UPLOAD_DIR, image_filename)
        with open(image_path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)

    # Guardar audio y transcribir
    if audio:
        audio_filename = f"{datetime.utcnow().timestamp()}_{audio.filename}"
        audio_path = os.path.join(UPLOAD_DIR, audio_filename)
        with open(audio_path, "wb") as buffer:
            shutil.copyfileobj(audio.file, buffer)

        try:
            # Transcribir con tu función
            transcription = transcribe_audio(audio_path)
            if transcription:
                description += f"\n\n[Transcripción automática]: {transcription}"
        except Exception as e:
            print(f"Error al transcribir el audio: {e}")

    # Usar ubicación por defecto si no se proporciona
    if latitude is None:
        latitude = -16.3989
    if longitude is None:
        longitude = -71.5350

    # Crear el objeto Feedback
    feedback = models.Feedback(
        category=category,
        description=description,
        latitude=str(latitude),
        longitude=str(longitude),
        image_filename=image_filename,
        audio_filename=audio_filename
    )

    db.add(feedback)
    db.commit()
    db.refresh(feedback)

    return RedirectResponse("/my_reports", status_code=303)

@router.get("/my_reports")
def my_reports(request: Request, db: Session = Depends(get_db)):
    reports = db.query(models.Feedback).order_by(models.Feedback.timestamp.desc()).all()
    return templates.TemplateResponse("my_reports.html", {"request": request, "reports": reports})

@router.get("/map")
def map_view(request: Request, db: Session = Depends(get_db)):
    reports = db.query(models.Feedback).all()

    report_dicts = [
        {
            "latitude": float(r.latitude),
            "longitude": float(r.longitude),
            "category": r.category,
            "description": r.description,
            "image_url": f"/static/uploads/{r.image_filename}" if r.image_filename else None,
            "audio_url": f"/static/uploads/{r.audio_filename}" if r.audio_filename else None
        }
        for r in reports
    ]

    return templates.TemplateResponse("map.html", {"request": request, "reports": report_dicts})


