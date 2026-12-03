import defmenu1 as menu1
import defmenu2 as menu2


#menu utama
while True: 
    print("\n======================")
    print("     MENU UTAMA         ")
    print("========================")
    print("1. Sub Menu Jadwal Belajar")
    print("2. Sub Menu Daftar Tugas")
    print("3. keluar")
    print("=========================")
    
    pilih = input("pilih (1/2/3) : ")
    
    if pilih == "1":
        menu1.menu1()
        
    elif pilih == "2":
        menu2.menu2()
    
    elif pilih == "3":
        print("Terima Kasih, Program Selesai")
        break
    
    else:
        print("Pilihan Tidak Valid!")
        continue