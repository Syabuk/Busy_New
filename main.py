import os
from fastapi import FastAPI, HTTPException, Depends, status, Form, Request, UploadFile, File
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
import shutil
from pydantic import BaseModel
from pydantic_settings import BaseSettings
from typing import Optional
from datetime import datetime
import json

# Настройки


class Settings(BaseSettings):
    admin_password: str = "admin123"
    api_key: str = "busy_api_key_change_me"

    model_config = {"env_file": ".env", "protected_namespaces": ()}


settings = Settings()

# Модель статуса


class StatusModel(BaseModel):
    status: str
    gif_url: str
    updated_at: Optional[str] = None


# Хранилище статуса (в памяти, можно заменить на файл/БД)
STATUS_FILE = "status.json"


def load_status() -> dict:
    if os.path.exists(STATUS_FILE):
        with open(STATUS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "status": "Свободен",
        "gif_url": "https://media.giphy.com/media/v1.Y2lkZXR5cGVfaW50ZXJuYWwmY3Q9cw/l41YcGTf7pBOJEAZy/giphy.gif",
        "updated_at": datetime.now().isoformat()
    }


def save_status(data: dict):
    with open(STATUS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# Инициализация статуса по умолчанию
if not os.path.exists(STATUS_FILE):
    save_status(load_status())

# Приложение FastAPI
app = FastAPI(title="Busy Status API", version="1.0.0")

# Статические файлы
app.mount("/static", StaticFiles(directory="static"), name="static")

# Security
security = HTTPBearer(auto_error=False)

# Доступные статусы
AVAILABLE_STATUSES = [
    {"id": "free", "name": "Свободен", "color": "#28a745"},
    {"id": "busy", "name": "Занят", "color": "#dc3545"},
    {"id": "meeting", "name": "На встрече", "color": "#ffc107"},
    {"id": "lunch", "name": "Обед", "color": "#fd7e14"},
    {"id": "break", "name": "Перерыв", "color": "#17a2b8"},
    {"id": "vacation", "name": "Отпуск", "color": "#6f42c1"},
]

# GIF для разных статусов
GIF_URLS = {
    "free": "https://media.giphy.com/media/v1.Y2lkZXR5cGVfaW50ZXJuYWwmY3Q9cw/l41YcGTf7pBOJEAZy/giphy.gif",
    "busy": "https://media.giphy.com/media/v1.Y2lkZXR5cGVfaW50ZXJuYWwmY3Q9cw/3o7TKSjRrfIPjeiVyM/giphy.gif",
    "meeting": "https://media.giphy.com/media/v1.Y2lkZXR5cGVfaW50ZXJuYWwmY3Q9cw/xT9IgN8YKRr0RBzZ8A/giphy.gif",
    "lunch": "https://media.giphy.com/media/v1.Y2lkZXR5cGVfaW50ZXJuYWwmY3Q9cw/3o6Zt6ML6LklcU7Jma/giphy.gif",
    "break": "https://media.giphy.com/media/v1.Y2lkZXR5cGVfaW50ZXJuYWwmY3Q9cw/l41Yh18rvLqRt0wwU/giphy.gif",
    "vacation": "https://media.giphy.com/media/v1.Y2lkZXR5cGVfaW50ZXJuYWwmY3Q9cw/3o7bu3XilJ5BOiSGic/giphy.gif",
}


def get_default_gif(status_id: str) -> str:
    return GIF_URLS.get(status_id, GIF_URLS["free"])

# Проверка API ключа


async def verify_api_key(credentials: HTTPAuthorizationCredentials = Depends(security)):
    if credentials is None or credentials.credentials != settings.api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный API ключ"
        )
    return credentials.credentials

# Главная страница


@app.get("/", response_class=HTMLResponse)
async def index():
    with open("templates/index.html", "r", encoding="utf-8") as f:
        return f.read()

# Страница админки


@app.get("/admin", response_class=HTMLResponse)
async def admin_page():
    with open("templates/admin.html", "r", encoding="utf-8") as f:
        return f.read()

# API: Получить текущий статус


@app.get("/api/status")
async def get_status():
    return load_status()

# API: Обновить статус (требуется API ключ)


@app.post("/api/status")
async def update_status(
    status_data: StatusModel,
    api_key: str = Depends(verify_api_key)
):
    current = load_status()
    current["status"] = status_data.status
    current["gif_url"] = status_data.gif_url
    current["updated_at"] = datetime.now().isoformat()
    save_status(current)
    return {"message": "Статус обновлен", **current}

# API: Обновить статус по preset (требуется API ключ)


@app.post("/api/status/preset/{status_id}")
async def update_status_preset(
    status_id: str,
    api_key: str = Depends(verify_api_key)
):
    preset = next(
        (s for s in AVAILABLE_STATUSES if s["id"] == status_id), None)
    if not preset:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Неизвестный статус: {status_id}. Доступные: {[s['id'] for s in AVAILABLE_STATUSES]}"
        )

    current = load_status()
    current["status"] = preset["name"]
    current["gif_url"] = get_default_gif(status_id)
    current["updated_at"] = datetime.now().isoformat()
    save_status(current)
    return {"message": "Статус обновлен", **current}

# API: Получить доступные статусы


@app.get("/api/statuses")
async def get_available_statuses():
    return AVAILABLE_STATUSES

# API: Логин в админку


@app.post("/api/admin/login")
async def admin_login(password: str = Form(...)):
    if password != settings.admin_password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный пароль"
        )
    return {"message": "Успешный вход", "api_key": settings.api_key}

# API: Обновить статус из админки


@app.post("/api/admin/status")
async def admin_update_status(
    status_id: str = Form(...),
    custom_status: Optional[str] = Form(None),
    custom_gif: Optional[str] = Form(None),
    gif_file: Optional[UploadFile] = File(None)
):
    preset = next(
        (s for s in AVAILABLE_STATUSES if s["id"] == status_id), None)
    if not preset:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Неизвестный статус: {status_id}"
        )

    current = load_status()
    current["status"] = custom_status if custom_status else preset["name"]

    # Обработка загруженного файла
    if gif_file and gif_file.filename:
        # Сохраняем файл в static/uploads
        upload_dir = "static/uploads"
        os.makedirs(upload_dir, exist_ok=True)

        # Генерируем уникальное имя файла
        ext = os.path.splitext(gif_file.filename)[1]
        filename = f"status_gif{ext}"
        filepath = os.path.join(upload_dir, filename)

        with open(filepath, "wb") as buffer:
            shutil.copyfileobj(gif_file.file, buffer)

        current["gif_url"] = f"/static/uploads/{filename}"
    elif custom_gif:
        current["gif_url"] = custom_gif
    else:
        current["gif_url"] = get_default_gif(status_id)

    current["updated_at"] = datetime.now().isoformat()
    save_status(current)
    return {"message": "Статус обновлен", **current}

# API: Загрузка GIF файла


@app.post("/api/upload/gif")
async def upload_gif(
    file: UploadFile = File(...),
    api_key: str = Depends(verify_api_key)
):
    # Проверка типа файла
    if not file.filename.lower().endswith(('.gif', '.mp4', '.webm')):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Разрешены только GIF, MP4 или WebM файлы"
        )

    # Сохраняем файл
    upload_dir = "static/uploads"
    os.makedirs(upload_dir, exist_ok=True)

    ext = os.path.splitext(file.filename)[1]
    filename = f"uploaded_{int(datetime.now().timestamp())}{ext}"
    filepath = os.path.join(upload_dir, filename)

    with open(filepath, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {
        "message": "Файл загружен",
        "url": f"/static/uploads/{filename}",
        "filename": filename
    }

# Обработка ошибок


@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    return JSONResponse(
        status_code=404,
        content={"detail": "Страница не найдена"}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, port=8000)

