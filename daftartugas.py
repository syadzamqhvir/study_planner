import datetime as date
import json
import os

FILE_TUGAS = "tugas.json"


def simpan_tugas():
    """Simpan daftar_tugas ke file JSON (deadline diubah jadi teks)"""
    data = [
        {**t, "deadline": t["deadline"].strftime("%Y-%m-%d")}
        for t in daftar_tugas
    ]
    with open(FILE_TUGAS, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def muat_tugas():
    """Baca data dari file JSON (kosong kalau file belum ada / rusak)"""
    if not os.path.exists(FILE_TUGAS):
        return []
    try:
        with open(FILE_TUGAS, "r", encoding="utf-8") as f:
            data = json.load(f)
        return [
            {**t, "deadline": date.datetime.strptime(t["deadline"], "%Y-%m-%d").date()}
            for t in data
        ]
    except (json.JSONDecodeError, KeyError, ValueError):
        return []


daftar_tugas = muat_tugas()

def tambah_daftar_tugas():
    """Menambahkan daftar tugas baru"""
    tugas = input("Masukkan daftar tugas (format: Tugas, Deadline(YYYY-MM-DD), Mata Kuliah): ")
    
    # Split berdasarkan koma
    data = tugas.split(", ")
    
    # Validasi format
    if len(data) != 3:
        print(" Format salah! Gunakan: Tugas, Deadline, Mata Kuliah")
        print("   Contoh: Tugas Matematika, 2024-06-30, Matematika")
        return
    
    nama_tugas, deadline_str, mata_kuliah = data
    
    # Validasi format tanggal
    try:
        deadline = date.datetime.strptime(deadline_str.strip(), "%Y-%m-%d").date()
    except ValueError:
        print(" Format tanggal salah! Gunakan format YYYY-MM-DD (contoh: 2024-06-30)")
        return
    
    # Simpan daftar tugas
    daftar_tugas_baru = {
        "nama_tugas": nama_tugas.strip(),
        "deadline": deadline,
        "mata_kuliah": mata_kuliah.strip()
    }
    
    daftar_tugas.append(daftar_tugas_baru)
    simpan_tugas()
    
    # Menyimpan ke file atau database bisa dilakukan di sini
    print(f" Daftar tugas '{nama_tugas.strip()}' berhasil ditambahkan dengan deadline {deadline}! dan mata kuliah '{mata_kuliah.strip()}'")
    
def lihat_daftar_tugas():
    """Menampilkan semua daftar tugas"""
    print("\n" + "=" * 50)
    print("      Daftar Tugas  ")
    print("=" * 50)
    
    if not daftar_tugas:
        print("Belum ada daftar tugas. Silakan tambahkan daftar tugas terlebih dahulu. ")
        
    else:
        daftar_tugas_terurut = sorted(daftar_tugas, key=lambda x: x["deadline"])
        
        # --- LANJUTAN (tadinya terpotong) ---
        for i, tugas in enumerate(daftar_tugas_terurut, start=1):
            print(f"\n{i}. Tugas        : {tugas['nama_tugas']}")
            print(f"   Deadline     : {tugas['deadline']}")
            print(f"   Mata Kuliah  : {tugas['mata_kuliah']}")
            print("-" * 50)
        
        print(f"Total: {len(daftar_tugas)} tugas\n")


# ============ BAGIAN BARU ============

def edit_daftar_tugas():
    """Mengedit daftar tugas yang sudah ada"""
    print("\n=== EDIT DAFTAR TUGAS ===")
    
    if not daftar_tugas:
        print("Belum ada tugas untuk diedit.")
        return
    
    lihat_daftar_tugas()
    
    # Pakai urutan yang sama dengan yang tampil di layar
    terurut = sorted(daftar_tugas, key=lambda x: x["deadline"])
    
    try:
        nomor = int(input("Masukkan nomor tugas yang ingin diedit: "))
        if not (1 <= nomor <= len(terurut)):
            print(" Nomor tidak valid!")
            return
    except ValueError:
        print(" Input harus berupa angka!")
        return
    
    tugas = terurut[nomor - 1]
    
    print("\n--- Data Lama ---")
    print(f"Tugas       : {tugas['nama_tugas']}")
    print(f"Deadline    : {tugas['deadline']}")
    print(f"Mata Kuliah : {tugas['mata_kuliah']}")
    
    print("\n--- Pilih yang ingin diedit ---")
    print("1. Nama Tugas")
    print("2. Deadline")
    print("3. Mata Kuliah")
    print("0. Batal")
    
    pilihan = input("Pilih (0-3): ").strip()
    
    if pilihan == "0":
        print("Dibatalkan.")
    
    elif pilihan == "1":
        baru = input(f"Nama tugas baru (sekarang: {tugas['nama_tugas']}): ").strip()
        if baru:
            tugas["nama_tugas"] = baru
            print(" Nama tugas berhasil diubah!")
        else:
            print("Dibatalkan (input kosong).")
    
    elif pilihan == "2":
        baru = input(f"Deadline baru YYYY-MM-DD (sekarang: {tugas['deadline']}): ").strip()
        try:
            tugas["deadline"] = date.datetime.strptime(baru, "%Y-%m-%d").date()
            print(" Deadline berhasil diubah!")
        except ValueError:
            print(" Format tanggal salah! Gunakan format YYYY-MM-DD.")
    
    elif pilihan == "3":
        baru = input(f"Mata kuliah baru (sekarang: {tugas['mata_kuliah']}): ").strip()
        if baru:
            tugas["mata_kuliah"] = baru
            print(" Mata kuliah berhasil diubah!")
        else:
            print("Dibatalkan (input kosong).")
    
    else:
        print(" Pilihan tidak valid!")
    
    simpan_tugas()


def hapus_daftar_tugas():
    """Menghapus daftar tugas"""
    print("\n=== HAPUS DAFTAR TUGAS ===")
    
    if not daftar_tugas:
        print("Belum ada tugas untuk dihapus.")
        return
    
    lihat_daftar_tugas()
    
    terurut = sorted(daftar_tugas, key=lambda x: x["deadline"])
    
    try:
        nomor = int(input("Masukkan nomor tugas yang ingin dihapus: "))
        if 1 <= nomor <= len(terurut):
            terhapus = terurut[nomor - 1]
            daftar_tugas.remove(terhapus)
            simpan_tugas()
            print(f" Tugas '{terhapus['nama_tugas']}' berhasil dihapus!")
        else:
            print(" Nomor tidak valid!")
    except ValueError:
        print(" Input harus berupa angka!")