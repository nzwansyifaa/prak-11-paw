from fastapi import APIRouter, Depends, Header, HTTPException, Query, Response, status
from pydantic import BaseModel, Field

# NIM 124140169, jadi A = 9 dan B = 6.
NIM = "124140169"
A = 9
B = 6

router = APIRouter(prefix="/matkul", tags=["Mata kuliah"])

DATA: list[dict] = [
    {"kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3},
    {"kode": "IF25-22017", "nama": "Pengembangan Aplikasi Mobile", "sks": 3},
    {"kode": "IF25-21012", "nama": "Basis Data", "sks": 3},
    {"kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 2},
]


class MatkulIn(BaseModel):
    kode: str = Field(pattern=r"^IF\d{2}-\d{5}$", examples=["IF25-22014"])
    nama: str = Field(min_length=3, examples=["Pengembangan Aplikasi Web"])
    sks: int = Field(ge=1, le=6, examples=[3])


class MatkulOut(BaseModel):
    kode: str = Field(pattern=r"^IF\d{2}-\d{5}$", examples=["IF25-22014"])
    nama: str = Field(min_length=3, examples=["Pengembangan Aplikasi Web"])
    sks: int = Field(ge=1, le=6, examples=[3])


def wajib_kunci(x_kunci: str | None = Header(default=None, alias="X-Kunci")):
    """Dependency pengayaan untuk endpoint yang mengubah data."""
    if x_kunci != f"rahasia-{NIM}":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Header X-Kunci tidak valid",
        )


def cari_matkul(kode: str) -> dict | None:
    return next((matkul for matkul in DATA if matkul["kode"] == kode), None)


@router.get("", response_model=list[MatkulOut])
def daftar_matkul(
    sks: int | None = Query(default=None, description="Saring berdasarkan jumlah SKS"),
    batas: int = Query(default=5 + A, ge=1, description="Jumlah maksimum data"),
):
    hasil = DATA
    if sks is not None:
        hasil = [matkul for matkul in hasil if matkul["sks"] == sks]
    return hasil[:batas]


@router.get("/{kode}", response_model=MatkulOut)
def detail_matkul(kode: str):
    matkul = cari_matkul(kode)
    if matkul is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mata kuliah {kode} tidak ditemukan",
        )
    return matkul


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=MatkulOut,
    dependencies=[Depends(wajib_kunci)],
)
def tambah_matkul(matkul: MatkulIn):
    if cari_matkul(matkul.kode) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Kode {matkul.kode} sudah ada",
        )
    data_baru = matkul.model_dump()
    DATA.append(data_baru)
    return data_baru


@router.put("/{kode}", response_model=MatkulOut, dependencies=[Depends(wajib_kunci)])
def ubah_matkul(kode: str, matkul: MatkulIn):
    data_lama = cari_matkul(kode)
    if data_lama is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mata kuliah {kode} tidak ditemukan",
        )
    pemilik_kode_baru = cari_matkul(matkul.kode)
    if pemilik_kode_baru is not None and pemilik_kode_baru is not data_lama:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Kode {matkul.kode} sudah ada",
        )
    data_lama.update(matkul.model_dump())
    return data_lama


@router.delete(
    "/{kode}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(wajib_kunci)],
)
def hapus_matkul(kode: str):
    matkul = cari_matkul(kode)
    if matkul is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mata kuliah {kode} tidak ditemukan",
        )
    DATA.remove(matkul)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
