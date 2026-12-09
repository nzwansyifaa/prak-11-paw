from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers.matkul import router as matkul_router

app = FastAPI(title="API KRS")

# Tingkat 3: izinkan halaman Next.js lokal mengambil data dari API ini.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(matkul_router)


@app.get("/")
def beranda():
    return {"pesan": "API KRS berjalan"}


@app.get("/halo/{nama}")
def halo(nama: str):
    return {"pesan": f"Halo, {nama}!"}
