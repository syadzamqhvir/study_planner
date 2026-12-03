import jadwalbelajar as jb

def menu1():
    while True:
        print("\n======================")
        print("     MENU JADWAL BELAJAR         ")
        print("========================")
        print("1. Tambah Jadwal Belajar")
        print("2. Lihat Jadwal Belajar")
        print("3. Edit Jadwal Belajar")      
        print("4. Hapus Jadwal Belajar")
        print("5. Kembali ke Menu Utama")
        print("=========================")
        
        pilih = input("pilih (1/2/3/4/5) : ")
        
        if pilih == "1":
            jb.tambah_jadwal_belajar()
            
        elif pilih == "2":
            jb.lihat_jadwal_belajar()
        
        elif pilih == "3":
            jb.edit_jadwal_belajar()       
        
        elif pilih == "4":
            jb.hapus_jadwal_belajar()
        
        elif pilih == "5":
            break
        
        else:
            print("Pilihan Tidak Tersedia!")
            continue
