"use client";

import { useEffect, useState } from "react";
import KartuMatkul from "../components/KartuMatkul";

const API = "http://localhost:8000/matkul";
const KUNCI = "rahasia-124140169";

export default function Beranda() {
  const [matkul, setMatkul] = useState([]);
  const [memuat, setMemuat] = useState(true);
  const [gagal, setGagal] = useState("");
  const [formulir, setFormulir] = useState({ kode: "", nama: "", sks: 3 });
  const [pesanFormulir, setPesanFormulir] = useState("");
  const [berhasil, setBerhasil] = useState(false);

  async function ambilMatkul() {
    setMemuat(true);
    setGagal("");
    try {
      const respons = await fetch(API);
      if (!respons.ok) throw new Error("API tidak dapat dibaca");
      setMatkul(await respons.json());
    } catch {
      setGagal("Gagal mengambil mata kuliah dari API FastAPI.");
    } finally {
      setMemuat(false);
    }
  }

  useEffect(() => {
    ambilMatkul();
  }, []);

  function ubahFormulir(event) {
    const { name, value } = event.target;
    setFormulir((sebelumnya) => ({
      ...sebelumnya,
      [name]: name === "sks" ? Number(value) : value,
    }));
  }

  async function kirimFormulir(event) {
    event.preventDefault();
    setPesanFormulir("");
    setBerhasil(false);

    try {
      const respons = await fetch(API, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-Kunci": KUNCI,
        },
        body: JSON.stringify(formulir),
      });
      const data = await respons.json().catch(() => null);

      if (respons.status === 422) {
        setPesanFormulir(data?.detail?.[0]?.msg ?? "Data formulir tidak valid.");
        return;
      }
      if (!respons.ok) {
        setPesanFormulir(
          typeof data?.detail === "string" ? data.detail : "Mata kuliah gagal ditambahkan.",
        );
        return;
      }

      setBerhasil(true);
      setPesanFormulir(`Mata kuliah ${data.nama} berhasil ditambahkan.`);
      setFormulir({ kode: "", nama: "", sks: 3 });
      await ambilMatkul();
    } catch {
      setPesanFormulir("Gagal menghubungi API FastAPI.");
    }
  }

  const totalSks = matkul.reduce((total, item) => total + item.sks, 0);

  return (
    <main>
      <h1>Mata kuliah</h1>
      <p>Total: {totalSks} SKS</p>

      {memuat && <p>Memuat mata kuliah...</p>}
      {gagal && <p role="alert">{gagal}</p>}
      {!memuat && !gagal && matkul.length === 0 && <p>Belum ada mata kuliah.</p>}
      {matkul.map((item) => (
        <KartuMatkul key={item.kode} {...item} />
      ))}

      <form onSubmit={kirimFormulir}>
        <h2>Tambah mata kuliah</h2>
        <label>
          Kode
          <input
            name="kode"
            value={formulir.kode}
            onChange={ubahFormulir}
            placeholder="IF25-22014"
            required
          />
        </label>
        <label>
          Nama
          <input
            name="nama"
            value={formulir.nama}
            onChange={ubahFormulir}
            placeholder="Pengembangan Aplikasi Web"
            required
          />
        </label>
        <label>
          SKS
          <input
            name="sks"
            type="number"
            value={formulir.sks}
            onChange={ubahFormulir}
            required
          />
        </label>

        {pesanFormulir && (
          <p role={berhasil ? "status" : "alert"}>{pesanFormulir}</p>
        )}
        <button type="submit">Tambah</button>
      </form>
    </main>
  );
}
