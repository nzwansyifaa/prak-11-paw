from fastapi.testclient import TestClient

from main import app
from routers.matkul import DATA

client = TestClient(app)
KUNCI = {"X-Kunci": "rahasia-124140169"}


def setup_function():
    DATA[:] = [
        {"kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3},
        {"kode": "IF25-22017", "nama": "Pengembangan Aplikasi Mobile", "sks": 3},
        {"kode": "IF25-21012", "nama": "Basis Data", "sks": 3},
        {"kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 2},
    ]


def test_daftar_dan_penyaring():
    respons = client.get("/matkul")
    assert respons.status_code == 200
    assert len(respons.json()) == 4

    respons = client.get("/matkul", params={"sks": 2})
    assert respons.json() == [
        {"kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 2}
    ]

    respons = client.get("/matkul", params={"batas": 2})
    assert len(respons.json()) == 2


def test_detail_dan_404():
    assert client.get("/matkul/IF25-22014").status_code == 200
    respons = client.get("/matkul/IF25-99999")
    assert respons.status_code == 404
    assert "tidak ditemukan" in respons.json()["detail"]


def test_tambah_duplikat_dan_validasi():
    data = {"kode": "IF25-22020", "nama": "Sistem Operasi", "sks": 3}
    assert client.post("/matkul", json=data).status_code == 401
    assert client.post("/matkul", json=data, headers=KUNCI).status_code == 201
    assert client.post("/matkul", json=data, headers=KUNCI).status_code == 409

    tidak_valid = {"kode": "IF25-22021", "nama": "Jaringan Komputer", "sks": 9}
    respons = client.post("/matkul", json=tidak_valid, headers=KUNCI)
    assert respons.status_code == 422
    assert respons.json()["detail"][0]["msg"]


def test_ubah_dan_hapus():
    data = {"kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 3}
    respons = client.put("/matkul/IF25-21099", json=data, headers=KUNCI)
    assert respons.status_code == 200
    assert respons.json()["sks"] == 3

    respons = client.delete("/matkul/IF25-21099", headers=KUNCI)
    assert respons.status_code == 204
    assert client.get("/matkul/IF25-21099").status_code == 404


def test_halo_dan_query_tidak_valid():
    respons = client.get("/halo/Nazwa")
    assert respons.status_code == 200
    assert respons.json() == {"pesan": "Halo, Nazwa!"}

    respons = client.get("/matkul", params={"sks": "tiga"})
    assert respons.status_code == 422
    detail = respons.json()["detail"][0]
    assert detail["loc"] == ["query", "sks"]
    assert "valid integer" in detail["msg"]


def test_empat_body_tidak_valid():
    bodies = [
        {"kode": "PAW-11", "nama": "Pengembangan Aplikasi Web", "sks": 3},
        {"kode": "IF25-22020", "nama": "PA", "sks": 3},
        {"kode": "IF25-22020", "nama": "Sistem Operasi", "sks": 9},
        {"kode": "IF25-22020", "nama": "Sistem Operasi", "sks": "tiga"},
    ]
    for body in bodies:
        respons = client.post("/matkul", json=body, headers=KUNCI)
        assert respons.status_code == 422
        detail = respons.json()["detail"][0]
        assert detail["loc"][0] == "body"
        assert detail["msg"]


def test_cors_nextjs():
    respons = client.options(
        "/matkul",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert respons.headers["access-control-allow-origin"] == "http://localhost:3000"
