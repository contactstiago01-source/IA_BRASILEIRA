from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from server.api.routes import router
from server.core import config

app = FastAPI(title=config.APP_NAME, version=config.APP_VERSION, description="Núcleo experimental modular da IA Brasileira.", docs_url="/docs", redoc_url="/redoc")
app.add_middleware(CORSMiddleware, allow_origins=config.ALLOWED_ORIGINS, allow_credentials=False, allow_methods=["GET", "POST"], allow_headers=["Content-Type"])
app.include_router(router)
