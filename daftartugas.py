import datetime as date
import json
import os

FILE_TUGAS = "tugas.json"
FILE_TUGAS_TMP = FILE_TUGAS + ".tmp"

# pemformatan 
def _parse_tanggal(teks):
    """Parse 'YYYY-MM-DD' -> date. Raise ValueError kalau salah."""
    return date.datetime.strptime(teks.strip(), "%Y-%m-%d").date()


def _format_tanggal(tgl):
    """date -> 'YYYY-MM-DD'."""
    return tgl.strftime("%Y-%m-%d")


def _minta_input(prompt):
    """
    Wrapper input() yang menangani EOF / Ctrl+C.
    Return None kalau user membatalkan.
    """
    try:
        return input(prompt)
    except (EOFError, KeyboardInterrupt):
        print("\nDibatalkan.")
        return None


def _konfirmasi(prompt):
    """Minta konfirmasi y/n. Return True kalau 'y'/'ya'."""
    jawab = _minta_input(prompt)
    if jawab is None:
        return False
    return jawab.strip().lower() in ("y", "ya")


def _normalisasi_tugas(t):
    """
    Pastikan satu dict tugas punya field lengkap & tipe benar.
    Raise (KeyError/ValueError/TypeError) kalau tidak valid.
    """
    nama = str(t["nama_tugas"]).strip()
    matkul = str(t["mata_kuliah"]).strip()
    if not nama or not matkul:
        raise ValueError("nama/matkul kosong")
    return {
        "nama_tugas": nama,
        "deadline": _parse_tanggal(t["deadline"]),
        "mata_kuliah": matkul,
    }

# Crud 2 
def simpan_tugas():
    """
    Simpan daftar_tugas ke JSON secara aman (atomic via file .tmp).
    Return True kalau berhasil, False kalau gagal.
    """
    try:
        data = [
            {**t, "deadline": _format_tanggal(t["deadline"])}
            for t in daftar_tugas
        ]
        with open(FILE_TUGAS_TMP, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(FILE_TUGAS_TMP, FILE_TUGAS)  # atomic-ish
        return True
    except OSError as e:
        print(f"⚠️  Gagal menyimpan data: {e}")
        return False


def muat_tugas():
    """
    Baca data dari JSON. Entri yang rusak DILEWATI (tidak membuang semua).
    Return list tugas yang valid.
    """
    if not os.path.exists(FILE_TUGAS):
        return []

    try:
        with open(FILE_TUGAS, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            print("⚠️  Format file tugas tidak dikenali. Mulai dari kosong.")
            return []
    except (json.JSONDecodeError, OSError) as e:
        print(f"⚠️  File tugas rusak/tak terbaca ({e}). Mulai dari kosong.")
        return []

    hasil = []
    jumlah_rusak = 0
    for t in data:
        try:
            hasil.append(_normalisasi_tugas(t))
        except (KeyError, ValueError, TypeError):
            jumlah_rusak += 1

    if jumlah_rusak:
        print(f"⚠️  {jumlah_rusak} entri tugas rusak dilewati.")
    return hasil


# ============================================================
# BAGIAN 3: VALIDASI INPUT SPESIFIK
# ============================================================

def _parse_input_tambah(teks):
    """
    Parse 'Tugas, Deadline, Matkul' (fleksibel spasi).
    Return dict tugas baru, atau None kalau tidak valid.
    """
    bagian = [b.strip() for b in teks.split(",", 2)]
    if len(bagian) != 3:
        print("❌ Format salah! Gunakan: Tugas, Deadline(YYYY-MM-DD), Mata Kuliah")
        print("   Contoh: Tugas Matematika, 2024-06-30, Matematika")
        return None

    nama_tugas, deadline_str, mata_kuliah = bagian

    if not nama_tugas:
        print("❌ Nama tugas tidak boleh kosong!")
        return None
    if not mata_kuliah:
        print("❌ Mata kuliah tidak boleh kosong!")
        return None

    try:
        deadline = _parse_tanggal(deadline_str)
    except ValueError:
        print("❌ Format tanggal salah! Gunakan YYYY-MM-DD (contoh: 2024-06-30)")
        return None

    return {
        "nama_tugas": nama_tugas,
        "deadline": deadline,
        "mata_kuliah": mata_kuliah,
    }


def _parse_input_hapus(teks):
    """
    Parse input hapus:
      - 'semua' / 'all'            -> ('semua', None)
      - '1,2,3' / '1 2 3'          -> ('nomor', [1,2,3])
      - selain itu                 -> (None, None)
    """
    teks = teks.strip().lower()
    if teks in ("semua", "all"):
        return ("semua", None)
    try:
        nomor = [int(n) for n in teks.replace(",", " ").split() if n]
        if not nomor:
            return (None, None)
        return ("nomor", sorted(set(nomor)))
    except ValueError:
        return (None, None)


def _validasi_nomor(nomor_list, batas):
    """Return list nomor yang tidak valid (di luar 1..batas)."""
    return [n for n in nomor_list if not (1 <= n <= batas)]

#crud utama 

def tambah_daftar_tugas():
    """Menambahkan daftar tugas baru."""
    print("\n=== TAMBAH DAFTAR TUGAS ===")
    teks = _minta_input(
        "Masukkan daftar tugas (format: Tugas, Deadline(YYYY-MM-DD), Mata Kuliah): "
    )
    if teks is None:
        return

    tugas_baru = _parse_input_tambah(teks)
    if tugas_baru is None:
        return

    daftar_tugas.append(tugas_baru)
    if simpan_tugas():
        print(
            f"✅ Tugas '{tugas_baru['nama_tugas']}' berhasil ditambahkan "
            f"(deadline {tugas_baru['deadline']}, matkul '{tugas_baru['mata_kuliah']}')"
        )
    else:
        # rollback supaya memori & file konsisten
        daftar_tugas.pop()
        print("❌ Gagal menyimpan, penambahan dibatalkan.")


def lihat_daftar_tugas():
    """Menampilkan semua daftar tugas (urut deadline)."""
    print("\n" + "=" * 50)
    print("      Daftar Tugas")
    print("=" * 50)

    if not daftar_tugas:
        print("Belum ada daftar tugas. Silakan tambahkan terlebih dahulu.")
        return

    terurut = sorted(daftar_tugas, key=lambda x: x["deadline"])
    for i, tugas in enumerate(terurut, start=1):
        print(f"\n{i}. Tugas        : {tugas['nama_tugas']}")
        print(f"   Deadline     : {tugas['deadline']}")
        print(f"   Mata Kuliah  : {tugas['mata_kuliah']}")
        print("-" * 50)
    print(f"Total: {len(daftar_tugas)} tugas\n")


def edit_daftar_tugas():
    """Mengedit daftar tugas yang sudah ada."""
    print("\n=== EDIT DAFTAR TUGAS ===")
    if not daftar_tugas:
        print("Belum ada tugas untuk diedit.")
        return

    lihat_daftar_tugas()
    terurut = sorted(daftar_tugas, key=lambda x: x["deadline"])

    # --- pilih nomor ---
    teks = _minta_input("Masukkan nomor tugas yang ingin diedit: ")
    if teks is None:
        return
    try:
        nomor = int(teks.strip())
    except ValueError:
        print("❌ Input harus berupa angka!")
        return
    if not (1 <= nomor <= len(terurut)):
        print("❌ Nomor tidak valid!")
        return

    tugas = terurut[nomor - 1]

    # --- tampilkan data lama & menu ---
    print("\n--- Data Lama ---")
    print(f"Tugas       : {tugas['nama_tugas']}")
    print(f"Deadline    : {tugas['deadline']}")
    print(f"Mata Kuliah : {tugas['mata_kuliah']}")

    print("\n--- Pilih yang ingin diedit ---")
    print("1. Nama Tugas")
    print("2. Deadline")
    print("3. Mata Kuliah")
    print("0. Batal")

    pilihan = _minta_input("Pilih (0-3): ")
    if pilihan is None:
        return
    pilihan = pilihan.strip()

    berhasil = _edit_field_terpilih(tugas, pilihan)
    if berhasil:
        if simpan_tugas():
            print("✅ Perubahan berhasil disimpan.")
        else:
            print("⚠️  Perubahan ada di memori tapi GAGAL disimpan ke file.")


def _edit_field_terpilih(tugas, pilihan):
    """Logika edit per-field. Return True kalau ada perubahan."""
    if pilihan == "0":
        print("Dibatalkan.")
        return False

    if pilihan == "1":
        baru = _minta_input(f"Nama tugas baru (sekarang: {tugas['nama_tugas']}): ")
        if baru is None:
            return False
        baru = baru.strip()
        if not baru:
            print("Dibatalkan (input kosong).")
            return False
        tugas["nama_tugas"] = baru
        print("✅ Nama tugas berhasil diubah!")
        return True

    if pilihan == "2":
        baru = _minta_input(f"Deadline baru YYYY-MM-DD (sekarang: {tugas['deadline']}): ")
        if baru is None:
            return False
        baru = baru.strip()
        if not baru:
            print("Dibatalkan (input kosong).")
            return False
        try:
            tugas["deadline"] = _parse_tanggal(baru)
        except ValueError:
            print("❌ Format tanggal salah! Gunakan format YYYY-MM-DD.")
            return False
        print("✅ Deadline berhasil diubah!")
        return True

    if pilihan == "3":
        baru = _minta_input(f"Mata kuliah baru (sekarang: {tugas['mata_kuliah']}): ")
        if baru is None:
            return False
        baru = baru.strip()
        if not baru:
            print("Dibatalkan (input kosong).")
            return False
        tugas["mata_kuliah"] = baru
        print("✅ Mata kuliah berhasil diubah!")
        return True

    print("❌ Pilihan tidak valid!")
    return False


def hapus_daftar_tugas():
    """Menghapus daftar tugas (satuan, beberapa, atau semua)."""
    print("\n=== HAPUS DAFTAR TUGAS ===")
    if not daftar_tugas:
        print("Belum ada tugas untuk dihapus.")
        return

    lihat_daftar_tugas()
    terurut = sorted(daftar_tugas, key=lambda x: x["deadline"])

    print("\nOpsi:")
    print("  - Masukkan 1 nomor       → hapus 1 tugas      (contoh: 2)")
    print("  - Masukkan beberapa      → hapus beberapa    (contoh: 1,2,3)")
    print("  - Masukkan 'all'/'semua' → hapus SEMUA tugas")

    teks = _minta_input("\nMasukkan pilihan: ")
    if teks is None:
        return

    mode, nomor_list = _parse_input_hapus(teks)
    if mode is None:
        print("❌ Input tidak valid! Gunakan angka (1,2,3) atau 'semua'.")
        return

    if mode == "semua":
        _hapus_semua()
    else:
        _hapus_beberapa(terurut, nomor_list)


def _hapus_semua():
    """Hapus seluruh tugas dengan konfirmasi."""
    jumlah = len(daftar_tugas)
    if not _konfirmasi(f"⚠️  Yakin hapus SEMUA {jumlah} tugas? (y/n): "):
        print("❌ Penghapusan dibatalkan.")
        return

    cadangan = list(daftar_tugas)
    daftar_tugas.clear()
    if simpan_tugas():
        print(f"✅ Semua tugas ({jumlah} buah) berhasil dihapus!")
    else:
        daftar_tugas.extend(cadangan)  # rollback
        print("❌ Gagal menyimpan, penghapusan dibatalkan.")


def _hapus_beberapa(terurut, nomor_list):
    """Hapus tugas-tugas tertentu berdasarkan nomor urut."""
    tidak_valid = _validasi_nomor(nomor_list, len(terurut))
    if tidak_valid:
        print(f"❌ Nomor tidak valid: {tidak_valid}")
        return

    tugas_terhapus = [terurut[n - 1] for n in nomor_list]

    # konfirmasi kalau lebih dari 1
    if len(tugas_terhapus) > 1:
        print("\nTugas yang akan dihapus:")
        for i, t in enumerate(tugas_terhapus, 1):
            print(f"  {i}. {t['nama_tugas']} (deadline: {t['deadline']})")
        if not _konfirmasi(f"\nYakin hapus {len(tugas_terhapus)} tugas ini? (y/n): "):
            print("❌ Penghapusan dibatalkan.")
            return

    # hapus dari daftar_tugas
    for t in tugas_terhapus:
        for i, x in enumerate(daftar_tugas):
            if x is t:
                del daftar_tugas[i]
                break

    if simpan_tugas():
        print(f"\n✅ Berhasil menghapus {len(tugas_terhapus)} tugas:")
        for t in tugas_terhapus:
            print(f"   - {t['nama_tugas']}")
    else:
        daftar_tugas.extend(tugas_terhapus)  # rollback
        print("❌ Gagal menyimpan, penghapusan dibatalkan.")


#menu utama
def tampilkan_menu():
    print("\n" + "=" * 50)
    print("     APLIKASI MANAJEMEN TUGAS")
    print("=" * 50)
    print("1. Tambah Tugas")
    print("2. Lihat Tugas")
    print("3. Edit Tugas")
    print("4. Hapus Tugas")
    print("0. Keluar")
    print("=" * 50)

def main():
    while True:
        tampilkan_menu()
        pilihan = _minta_input("Pilih menu (0-4): ")
        if pilihan is None:
            break
        pilihan = pilihan.strip()

        if pilihan == "1":
            tambah_daftar_tugas()
        elif pilihan == "2":
            lihat_daftar_tugas()
        elif pilihan == "3":
            edit_daftar_tugas()
        elif pilihan == "4":
            hapus_daftar_tugas()
        elif pilihan == "0":
            print("👋 Terima kasih! Sampai jumpa.")
            break
        else:
            print("❌ Pilihan tidak valid! Masukkan 0-4.")

daftar_tugas = muat_tugas()

if __name__ == "__main__":
    main()