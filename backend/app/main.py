"""OrkestrAI FastAPI uygulaması."""
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .config import settings
from .database import Base, engine
from .routes import auth, products

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="OrkestrAI API",
    description="E-ticaret için uçtan uca ürün görselleştirme ve pazarlama ağı",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(products.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}


# --- Frontend (tek servis / tek link) ---
# Production'da (Docker) React build'i buraya kopyalanır ve FastAPI hem API'yi
# hem arayüzü aynı domain'den sunar. Klasör yoksa (lokal dev) bu bölüm atlanır;
# lokalde frontend'i `npm run dev` ile ayrı çalıştırırsınız.
_FRONTEND_DIST = Path(__file__).resolve().parents[1] / "frontend_dist"

if _FRONTEND_DIST.is_dir():
    _assets_dir = _FRONTEND_DIST / "assets"
    if _assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=_assets_dir), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_spa(full_path: str):
        # /api/* isteklerini SPA'ya yutturmayalım → gerçek 404 dönsün
        if full_path.startswith("api"):
            raise HTTPException(status_code=404, detail="Not Found")
        # Gerçek bir dosya varsa (favicon vb.) onu döndür
        candidate = _FRONTEND_DIST / full_path
        if full_path and candidate.is_file():
            return FileResponse(candidate)
        # Aksi halde SPA giriş noktası → React Router yönlendirir
        return FileResponse(_FRONTEND_DIST / "index.html")
