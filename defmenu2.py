import daftartugas as dt

def menu2():
    while True:
        print("\n======================")
        print("     MENU DAFTAR TUGAS         ")
        print("========================")
        print("1. Tambah Daftar Tugas ")
        print("2. Lihat Daftar Tugas ")
        print("3. Edit Daftar Tugas ")
        print("4. Hapus Daftar Tugas ")
        print("5. Kembali ke Menu Utama ")
        print("=========================")
        
        pilih = input("pilih (1/2/3/4/5) : ")
        
        if pilih == "1":
            dt.tambah_daftar_tugas()
            
        elif pilih == "2":
            dt.lihat_daftar_tugas()
        
        elif pilih == "3":
            dt.edit_daftar_tugas()
        
        elif pilih == "4":
            dt.hapus_daftar_tugas()
        
        elif pilih == "5":
            break
        
        else:
            print("Pilihan Tidak Tersedia!")
            continue