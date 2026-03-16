# Busy Status - Статус занятости

Веб-приложение для отображения статуса занятости человека с админ-панелью и API.

## 🚀 Быстрый старт

### Установка зависимостей

```bash
pip install -r requirements.txt
```

### Запуск сервера

```bash
python main.py
```

Сервер запустится на `http://localhost:8000`

## 📁 Структура проекта

```
Busy_New/
├── main.py              # Основной файл приложения (FastAPI)
├── requirements.txt     # Зависимости
├── .env                 # Переменные окружения
├── status.json          # Текущий статус (создаётся автоматически)
├── templates/
│   ├── index.html       # Главная страница
│   └── admin.html       # Админ-панель
└── static/              # Статические файлы
```

## 🔐 Настройки

Файл `.env`:
```
ADMIN_PASSWORD=admin123      # Пароль для входа в админку
API_KEY=busy_api_key_change_me  # API ключ для запросов
```

## 🌐 Страницы

- **Главная** - `http://localhost:8000/` - Отображение текущего статуса
- **Админка** - `http://localhost:8000/admin` - Управление статусом

## 📡 API Endpoints

### GET `/api/status`
Получить текущий статус.

**Ответ:**
```json
{
  "status": "Свободен",
  "gif_url": "https://...",
  "updated_at": "2026-03-16T10:30:00"
}
```

### POST `/api/status`
Обновить статус (требуется API ключ).

**Запрос:**
```json
{
  "status": "Занят",
  "gif_url": "https://..."
}
```

**Заголовки:**
```
Authorization: Bearer busy_api_key_change_me
```

### POST `/api/status/preset/{status_id}`
Обновить статус по пресету (требуется API ключ).

**Доступные status_id:**
- `free` - Свободен
- `busy` - Занят
- `meeting` - На встрече
- `lunch` - Обед
- `break` - Перерыв
- `vacation` - Отпуск

**Пример:**
```bash
curl -X POST http://localhost:8000/api/status/preset/busy \
  -H "Authorization: Bearer busy_api_key_change_me"
```

### GET `/api/statuses`
Получить список доступных статусов.

### POST `/api/admin/login`
Вход в админ-панель.

**Запрос:**
```
password=admin123
```

**Ответ:**
```json
{
  "message": "Успешный вход",
  "api_key": "busy_api_key_change_me"
}
```

### POST `/api/admin/status`
Обновить статус из админки.

**Параметры:**
- `status_id` - ID пресета (обязательно)
- `custom_status` - Свой текст статуса (необязательно)
- `custom_gif` - Своя GIF (необязательно)

## 🔧 Примеры использования API

### Python
```python
import requests

API_KEY = "busy_api_key_change_me"
BASE_URL = "http://localhost:8000"

# Получить статус
response = requests.get(f"{BASE_URL}/api/status")
print(response.json())

# Установить статус "Занят"
response = requests.post(
    f"{BASE_URL}/api/status/preset/busy",
    headers={"Authorization": f"Bearer {API_KEY}"}
)
print(response.json())

# Установить кастомный статус
response = requests.post(
    f"{BASE_URL}/api/status",
    headers={"Authorization": f"Bearer {API_KEY}"},
    json={
        "status": "В отъезде",
        "gif_url": "https://media.giphy.com/media/..."
    }
)
```

### cURL
```bash
# Получить статус
curl http://localhost:8000/api/status

# Установить статус
curl -X POST http://localhost:8000/api/status/preset/meeting \
  -H "Authorization: Bearer busy_api_key_change_me"
```

### JavaScript (fetch)
```javascript
const API_KEY = "busy_api_key_change_me";

// Получить статус
fetch('/api/status')
  .then(r => r.json())
  .then(data => console.log(data));

// Установить статус
fetch('/api/status/preset/lunch', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${API_KEY}`
  }
});
```

## 🎨 Доступные GIF по умолчанию

Каждому статусу соответствует своя GIF:
- Свободен - расслабленная анимация
- Занят - активная работа
- На встрече - совещание
- Обед - еда
- Перерыв - отдых
- Отпуск - пляж/путешествие

Можно задать свои GIF через API или админку.

## 🔄 Автообновление

Главная страница автоматически обновляет статус каждые 30 секунд.
