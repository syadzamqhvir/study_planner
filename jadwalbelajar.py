import datetime as date
import json
import os

FILE_JADWAL = "jadwal.json"
DAFTAR_HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]


def simpan_jadwal():
    """Simpan jadwal_list ke file JSON"""
    with open(FILE_JADWAL, "w", encoding="utf-8") as f:
        json.dump(jadwal_list, f, indent=2, ensure_ascii=False)


def muat_jadwal():
    """Baca jadwal dari file JSON (kosong kalau file belum ada / rusak)"""
    if not os.path.exists(FILE_JADWAL):
        return []
    try:
        with open(FILE_JADWAL, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return []


# List untuk menyimpan semua jadwal (dibaca dari JSON)
jadwal_list = muat_jadwal()


# ============ FUNGSI BANTU ============

def _normalisasi_hari(hari):
    """Kembalikan nama hari yang benar (Senin-Minggu), atau None kalau tidak valid"""
    for h in DAFTAR_HARI:
        if h.lower() == hari.strip().lower():
            return h
    return None


def _normalisasi_jam(jam):
    """Ubah '8:00' jadi '08:00'. None kalau format salah"""
    try:
        return date.datetime.strptime(jam.strip(), "%H:%M").strftime("%H:%M")
    except ValueError:
        return None


def _urutkan_jadwal():
    """Jadwal terurut per hari lalu jam. Dipakai lihat/edit/hapus
    supaya nomor di layar selalu cocok dengan data yang dipilih."""
    return sorted(
        jadwal_list,
        key=lambda x: (DAFTAR_HARI.index(x["hari"]) if x["hari"] in DAFTAR_HARI else 99, x["jam_mulai"])
    )


def _cek_bentrok(hari, jam_mulai, jam_selesai, abaikan=None):
    """Cari jadwal lain di hari yang sama dengan jam yang saling tumpang tindih.
    Kembalikan jadwal yang bentrok, atau None kalau aman."""
    for j in jadwal_list:
        if j is abaikan:
            continue
        if j["hari"] == hari and jam_mulai < j["jam_selesai"] and jam_selesai > j["jam_mulai"]:
            return j
    return None


def _pesan_bentrok(b):
    print(f" Jadwal bentrok dengan '{b['mata_kuliah']}' ({b['hari']}, {b['jam_mulai']} - {b['jam_selesai']})!")


def _validasi_jam(jam_mulai, jam_selesai):
    """Fungsi bantu: cek format jam & mulai < selesai"""
    try:
        dt_mulai = date.datetime.strptime(jam_mulai.strip(), "%H:%M")
        dt_selesai = date.datetime.strptime(jam_selesai.strip(), "%H:%M")
        return dt_mulai < dt_selesai
    except ValueError:
        return False


def _validasi_mata_kuliah(nama):
    """Kembalikan pesan kesalahan, atau None kalau nama mata kuliah valid"""
    nama = nama.strip()
    if not nama:
        return "Mata kuliah tidak boleh kosong!"
    if not any(c.isalpha() for c in nama):
        return "Mata kuliah tidak boleh hanya berisi angka/simbol!"
    if _normalisasi_hari(nama):
        return "Mata kuliah tidak boleh berupa nama hari!"
    return None


# ============ FITUR UTAMA ============

def tambah_jadwal_belajar():
    """Menambahkan jadwal belajar baru"""
    jadwal = input("Masukkan jadwal belajar (format: Hari, Jam Mulai - Jam Selesai, Mata Kuliah): ")
    
    # Split berdasarkan koma (spasi setelah koma tidak wajib)
    data = [d.strip() for d in jadwal.split(",")]
    
    # Validasi format (harus ada 3 bagian)
    if len(data) != 3:
        print(" Format salah! Gunakan: Hari, Jam Mulai - Jam Selesai, Mata Kuliah")
        print("   Contoh: Senin, 08:00 - 10:00, Matematika")
        return
    
    hari, waktu, mata_kuliah = data
    
    # Kumpulkan SEMUA kesalahan dulu, baru tampilkan sekaligus
    kesalahan = []
    
    # Validasi hari (Senin - Minggu)
    hari_valid = _normalisasi_hari(hari)
    if not hari_valid:
        kesalahan.append("Hari tidak valid! Gunakan: " + ", ".join(DAFTAR_HARI))
    
    # Validasi format waktu
    try:
        jam_mulai, jam_selesai = [w.strip() for w in waktu.split("-")]
        datetime_mulai = date.datetime.strptime(jam_mulai, "%H:%M")
        datetime_selesai = date.datetime.strptime(jam_selesai, "%H:%M")
        
        if datetime_mulai >= datetime_selesai:
            kesalahan.append("Jam mulai harus lebih awal dari jam selesai!")
    except ValueError:
        kesalahan.append("Format jam salah! Gunakan format HH:MM - HH:MM (contoh: 08:00 - 10:00)")
    
    # Validasi mata kuliah
    error_mk = _validasi_mata_kuliah(mata_kuliah)
    if error_mk:
        kesalahan.append(error_mk)
    
    if kesalahan:
        print(f" Ada {len(kesalahan)} kesalahan input:")
        for k in kesalahan:
            print(f"   - {k}")
        print("   Contoh: Senin, 08:00 - 10:00, Matematika")
        return
    
    hari = hari_valid
    
    # Rapikan jam (8:00 -> 08:00)
    jam_mulai = datetime_mulai.strftime("%H:%M")
    jam_selesai = datetime_selesai.strftime("%H:%M")
    
    # Cek jadwal bentrok / dobel
    bentrok = _cek_bentrok(hari, jam_mulai, jam_selesai)
    if bentrok:
        _pesan_bentrok(bentrok)
        return
    
    # Simpan jadwal
    jadwal_baru = {
        "hari": hari,
        "jam_mulai": jam_mulai,
        "jam_selesai": jam_selesai,
        "mata_kuliah": mata_kuliah
    }
    
    jadwal_list.append(jadwal_baru)
    simpan_jadwal()
    print(f" Jadwal '{mata_kuliah}' berhasil ditambahkan!")


def lihat_jadwal_belajar():
    """Menampilkan semua jadwal belajar"""
    print("\n" + "=" * 50)
    print("          JADWAL BELAJAR ")
    print("=" * 50)
    
    if not jadwal_list:
        print("Belum ada jadwal belajar.")
        print("Silakan tambahkan jadwal terlebih dahulu.")
    else:
        jadwal_terurut = _urutkan_jadwal()
        
        for i, jadwal in enumerate(jadwal_terurut, start=1):
            print(f"\n{i}. Hari        : {jadwal['hari']}")
            print(f"   Waktu       : {jadwal['jam_mulai']} - {jadwal['jam_selesai']}")
            print(f"   Mata Kuliah : {jadwal['mata_kuliah']}")
            print("-" * 50)
        
        print(f"Total: {len(jadwal_list)} jadwal\n")


def edit_jadwal_belajar():
    """Mengedit jadwal belajar yang sudah ada"""
    print("\n=== EDIT JADWAL BELAJAR ===")
    
    if not jadwal_list:
        print("Belum ada jadwal untuk diedit.")
        return
    
    # Tampilkan dulu daftar jadwal
    lihat_jadwal_belajar()
    
    # Pilih jadwal yang mau diedit (nomor sesuai tampilan di layar)
    terurut = _urutkan_jadwal()
    try:
        nomor = int(input("Masukkan nomor jadwal yang ingin diedit: "))
        if not (1 <= nomor <= len(terurut)):
            print(" Nomor tidak valid!")
            return
    except ValueError:
        print(" Input harus berupa angka!")
        return
    
    jadwal = terurut[nomor - 1]
    
    # Tampilkan data lama
    print("\n--- Data Lama ---")
    print(f"Hari        : {jadwal['hari']}")
    print(f"Waktu       : {jadwal['jam_mulai']} - {jadwal['jam_selesai']}")
    print(f"Mata Kuliah : {jadwal['mata_kuliah']}")
    
    # Menu pilihan field yang mau diedit
    print("\n--- Pilih yang ingin diedit ---")
    print("1. Hari")
    print("2. Jam Mulai")
    print("3. Jam Selesai")
    print("4. Mata Kuliah")
    print("5. Edit Semua")
    print("0. Batal")
    
    pilihan = input("Pilih (0-5): ").strip()
    
    if pilihan == "0":
        print("Dibatalkan.")
        return
    
    elif pilihan == "1":
        hari_baru = _normalisasi_hari(input(f"Hari baru (sekarang: {jadwal['hari']}): "))
        if not hari_baru:
            print(" Hari tidak valid! Gunakan: " + ", ".join(DAFTAR_HARI))
            return
        bentrok = _cek_bentrok(hari_baru, jadwal["jam_mulai"], jadwal["jam_selesai"], abaikan=jadwal)
        if bentrok:
            _pesan_bentrok(bentrok)
            return
        jadwal["hari"] = hari_baru
        print(" Hari berhasil diubah!")
    
    elif pilihan == "2":
        jam_baru = _normalisasi_jam(input(f"Jam mulai baru (sekarang: {jadwal['jam_mulai']}): ") or "x")
        if jam_baru and _validasi_jam(jam_baru, jadwal["jam_selesai"]):
            bentrok = _cek_bentrok(jadwal["hari"], jam_baru, jadwal["jam_selesai"], abaikan=jadwal)
            if bentrok:
                _pesan_bentrok(bentrok)
                return
            jadwal["jam_mulai"] = jam_baru
            print(" Jam mulai berhasil diubah!")
        else:
            print(" Jam tidak valid atau mulai >= selesai!")
            return
    
    elif pilihan == "3":
        jam_baru = _normalisasi_jam(input(f"Jam selesai baru (sekarang: {jadwal['jam_selesai']}): ") or "x")
        if jam_baru and _validasi_jam(jadwal["jam_mulai"], jam_baru):
            bentrok = _cek_bentrok(jadwal["hari"], jadwal["jam_mulai"], jam_baru, abaikan=jadwal)
            if bentrok:
                _pesan_bentrok(bentrok)
                return
            jadwal["jam_selesai"] = jam_baru
            print(" Jam selesai berhasil diubah!")
        else:
            print(" Jam tidak valid atau mulai >= selesai!")
            return
    
    elif pilihan == "4":
        mk_baru = input(f"Mata kuliah baru (sekarang: {jadwal['mata_kuliah']}): ").strip()
        if not mk_baru:
            print("Dibatalkan (input kosong).")
            return
        error_mk = _validasi_mata_kuliah(mk_baru)
        if error_mk:
            print(f" {error_mk}")
            return
        jadwal["mata_kuliah"] = mk_baru
        print(" Mata kuliah berhasil diubah!")
    
    elif pilihan == "5":
        # Edit semua field sekaligus
        print("\n(Kosongkan jika tidak ingin mengubah)")
        hari_baru = input(f"Hari ({jadwal['hari']}): ").strip()
        jam_mulai_baru = input(f"Jam mulai ({jadwal['jam_mulai']}): ").strip()
        jam_selesai_baru = input(f"Jam selesai ({jadwal['jam_selesai']}): ").strip()
        mk_baru = input(f"Mata kuliah ({jadwal['mata_kuliah']}): ").strip()
        
        # Kumpulkan SEMUA kesalahan dulu, baru tampilkan sekaligus
        kesalahan = []
        
        # Validasi hari
        h = jadwal["hari"]
        if hari_baru:
            h = _normalisasi_hari(hari_baru)
            if not h:
                kesalahan.append("Hari tidak valid! Gunakan: " + ", ".join(DAFTAR_HARI))
        
        # Validasi jam (gabung nilai lama + baru)
        jm = _normalisasi_jam(jam_mulai_baru) if jam_mulai_baru else jadwal["jam_mulai"]
        js = _normalisasi_jam(jam_selesai_baru) if jam_selesai_baru else jadwal["jam_selesai"]
        
        if not jm:
            kesalahan.append("Format jam mulai salah! Gunakan HH:MM (contoh: 08:00)")
        if not js:
            kesalahan.append("Format jam selesai salah! Gunakan HH:MM (contoh: 10:00)")
        if jm and js and not _validasi_jam(jm, js):
            kesalahan.append("Jam mulai harus lebih awal dari jam selesai!")
        
        # Validasi mata kuliah (hanya kalau diisi)
        if mk_baru:
            error_mk = _validasi_mata_kuliah(mk_baru)
            if error_mk:
                kesalahan.append(error_mk)
        
        if kesalahan:
            print(f" Ada {len(kesalahan)} kesalahan input:")
            for k in kesalahan:
                print(f"   - {k}")
            print(" Perubahan dibatalkan.")
            return
        
        # Cek bentrok dengan nilai akhir
        bentrok = _cek_bentrok(h, jm, js, abaikan=jadwal)
        if bentrok:
            _pesan_bentrok(bentrok)
            print(" Perubahan dibatalkan.")
            return
        
        jadwal["hari"] = h
        jadwal["jam_mulai"] = jm
        jadwal["jam_selesai"] = js
        if mk_baru:         jadwal["mata_kuliah"] = mk_baru
        print(" Jadwal berhasil diperbarui!")
    
    else:
        print(" Pilihan tidak valid!")
        return
    
    simpan_jadwal()


def hapus_jadwal_belajar():
    
    print("\n=== HAPUS JADWAL BELAJAR ===")
    
    if not jadwal_list:
        print("Belum ada jadwal untuk dihapus.")
        return
    
    lihat_jadwal_belajar()
    
    print("Pilih metode hapus:")
    print("1. Berdasarkan nomor urut")
    print("2. Berdasarkan nama mata kuliah")
    
    pilihan = input("Masukkan pilihan (1/2): ").strip()
    
    if pilihan == "1":
        terurut = _urutkan_jadwal()
        try:
            nomor = int(input("Masukkan nomor jadwal yang ingin dihapus: "))
            if 1 <= nomor <= len(terurut):
                terhapus = terurut[nomor - 1]
                jadwal_list.remove(terhapus)
                simpan_jadwal()
                print(f" Jadwal '{terhapus['mata_kuliah']}' berhasil dihapus!")
            else:
                print(" Nomor tidak valid!")
        except ValueError:
            print(" Input harus berupa angka!")
    
    elif pilihan == "2":
        nama = input("Masukkan nama mata kuliah: ").strip().lower()
        ditemukan = [j for j in jadwal_list if j["mata_kuliah"].lower() == nama]
        
        if not ditemukan:
            print(f" Jadwal dengan mata kuliah '{nama}' tidak ditemukan.")
        elif len(ditemukan) > 1:
            print(f"  Ada {len(ditemukan)} jadwal. Hapus semua? (y/n)")
            if input().strip().lower() == "y":
                for item in ditemukan:          # iterate hasil copy
                    jadwal_list.remove(item)
                simpan_jadwal()
                print(f" {len(ditemukan)} jadwal berhasil dihapus!")
            else:
                print("Dibatalkan.")
        else:
            jadwal_list.remove(ditemukan[0])
            simpan_jadwal()
            print(f" Jadwal '{ditemukan[0]['mata_kuliah']}' berhasil dihapus!")
    else:
        print(" Pilihan tidak valid!")