import os
import time
import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://is27264632-create.github.io"],
    allow_credentials=False,
    allow_methods=["POST", "GET"],
    allow_headers=["Content-Type"],
)

last_notification = 0.0
COOLDOWN_SECONDS = 5

@app.get("/")
async def health():
    return {"status": "ok"}

@app.post("/notify")
async def notify(request: Request):
    global last_notification
    if os.environ.get("NOTIFICATIONS_ENABLED", "true").lower() != "true":
        raise HTTPException(status_code=503, detail="Уведомления временно отключены.")
    now = time.time()
    if now - last_notification < COOLDOWN_SECONDS:
        raise HTTPException(status_code=429, detail="Подожди несколько секунд перед повторным нажатием.")
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("OWNER_CHAT_ID")
    if not token or not chat_id:
        raise HTTPException(status_code=500, detail="Сервер ещё не настроен.")
    async with httpx.AsyncClient(timeout=15) as client:
        response = await client.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={
                "chat_id": chat_id,
                "text": "🎄 Вика посмотрела новогоднюю открытку! ❤️"
            },
        )
    if response.status_code != 200 or not response.json().get("ok"):
        raise HTTPException(status_code=502, detail="Telegram не принял уведомление.")
    last_notification = now
    return {"ok": True}
