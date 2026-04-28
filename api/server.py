import os

import uvicorn
from fastapi import FastAPI

from api.routes import router

app_api = FastAPI(title="AI-Скаут API", description="Шлюз для обработки заявок")
app_api.include_router(router)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    uvicorn.run(app_api, host="0.0.0.0", port=port)
