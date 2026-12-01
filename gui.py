import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime, timedelta   
import json
import os
from kelas import Kelas

# ===== LOKASI FILE DATA =====
FILE_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "jadwal.json")

# ===== DATA KELAS =====
daftar_kelas = []                                 
daftar_kelas.append(Kelas("Kelas 101", 50))      
daftar_kelas.append(Kelas("Kelas 102", 70))         
daftar_kelas.append(Kelas("Lab Komputer", 15))     
daftar_kelas.append(Kelas("Lab Fisika", 20))
daftar_kelas.append(Kelas("Kelas 201", 60))

# ===== MINGGU YANG SEDANG DITAMPILKAN =====
sekarang_awal = datetime.now()                                                                  
senin_tampil = sekarang_awal - timedelta(days=sekarang_awal.weekday())                          
senin_tampil = senin_tampil.replace(hour=0, minute=0, second=0, microsecond=0)                  


# ===== SIMPAN & MUAT DATA =====

# fungsi menyimpan semua jadwal ke file jadwal.json
def simpan_data():
    data = {}                                               
    for k in daftar_kelas:                                 
        data[k.nama] = {}                                   
        for (t, j), guru in k.jadwal.items():              
            data[k.nama][t + "|" + j] = guru                
    with open(FILE_DATA, "w", encoding="utf-8") as f:       
        json.dump(data, f, indent=4, ensure_ascii=False)   

# fungsi membaca jadwal dari file saat program dibuka
def muat_data():
    if not os.path.exists(FILE_DATA):                      
        return                                             
    try:                                                   
        with open(FILE_DATA, "r", encoding="utf-8") as f:   
            data = json.load(f)                             
    except (json.JSONDecodeError, OSError):                 
        return                                              
    for k in daftar_kelas:                                  
        if k.nama in data:                                  
            for kunci, guru in data[k.nama].items():        
                t, j = kunci.split("|")                     
                try:                                        
                    datetime.strptime(t, "%Y-%m-%d")        
                except ValueError:                          
                    continue                               
                k.jadwal[(t, j)] = guru                    

muat_data()                                                

# ===== JENDELA UTAMA =====
window = tk.Tk()                                            
window.title("Pemantauan Jadwal Kelas")                     

label_jam = tk.Label(window, font=("Arial", 14, "bold"))    
label_jam.pack(pady=5)                                     

frame_atas = tk.Frame(window)                               
frame_atas.pack(pady=5)                                     

tk.Label(frame_atas, text="Pilih kelas:").pack(side="left")               
nama_kelas = []                                                           
for k in daftar_kelas:                                                    
    nama_kelas.append(k.nama)                                             
dropdown = ttk.Combobox(frame_atas, values=nama_kelas, state="readonly")  
dropdown.current(0)                                                       
dropdown.pack(side="left", padx=5)                                        

label_info = tk.Label(window, text="")                      
label_info.pack()                                           

frame_minggu = tk.Frame(window)                             
frame_minggu.pack(pady=5)                                  

frame_tabel = tk.Frame(window)                             
frame_tabel.pack(padx=10, pady=10)                          

tombol = {}                                                 
label_hari = {}                                            
label_minggu = tk.Label(frame_minggu, font=("Arial", 10, "bold"))   

# fungsi mengambil objek kelas yang sedang dipilih
def kelas_dipilih():
    return daftar_kelas[dropdown.current()]                 

# fungsi mengubah nama hari (di minggu yang tampil) jadi tanggal, contoh "Rabu" -> "2026-12-02"
def tanggal_dari(hari):
    nomor = kelas_dipilih().hari.index(hari)                
    tanggal = senin_tampil + timedelta(days=nomor)          
    return tanggal.strftime("%Y-%m-%d")                   

# fungsi pindah minggu: -1 = minggu lalu, +1 = minggu depan
def ganti_minggu(selisih):
    global senin_tampil                                     
    senin_tampil = senin_tampil + timedelta(days=7 * selisih)   
    refresh()                                               

# fungsi kembali ke minggu yang sedang berjalan
def kembali_ke_sekarang():
    global senin_tampil                                     
    sekarang = datetime.now()                               
    senin_tampil = sekarang - timedelta(days=sekarang.weekday())                    
    senin_tampil = senin_tampil.replace(hour=0, minute=0, second=0, microsecond=0)  
    refresh()                                               

# fungsi memperbarui tampilan tabel
def refresh():
    kelas = kelas_dipilih()                                                     
    label_info.config(text="Kapasitas: " + str(kelas.kapasitas) + " orang")     
    akhir_tampil = senin_tampil + timedelta(days=6)                             
    label_minggu.config(text=senin_tampil.strftime("%d-%m-%Y") + "  s/d  " + akhir_tampil.strftime("%d-%m-%Y")) 
    for n in range(len(kelas.hari)):                                            
        h = kelas.hari[n]                                                       
        tgl = senin_tampil + timedelta(days=n)                                  
        label_hari[h].config(text=h + "\n" + tgl.strftime("%d-%m"))             
        for j in kelas.jam:                                                     
            status = kelas.cek_status(tanggal_dari(h), j)                       
            if status == "Kosong":                                              
                warna = "lightblue"                                             
            else:                                                               
                warna = "salmon"                                                
            if kelas.sudah_mulai(tanggal_dari(h), j):                           
                teks = status + "\n(lewat)"                                     
            else:                                                              
                teks = status                                                   
            tombol[(h, j)].config(text=teks, bg=warna)                          

# fungsi yang dijalankan saat tombol jadwal diklik
def klik(hari, jam):
    kelas = kelas_dipilih()                                                     
    tanggal = tanggal_dari(hari)                                                
    if kelas.cek_status(tanggal, jam) == "Kosong":                              
        guru = simpledialog.askstring("Booking", "Nama guru:")                  
        if guru is not None:                                                    
            berhasil, pesan = kelas.booking(tanggal, jam, guru.strip())         
            if berhasil:                                                        
                simpan_data()                                                   
                messagebox.showinfo("Info", pesan)                              
            else:                                                               
                messagebox.showwarning("Gagal", pesan)                          
    else:                                                                       
        tanya = messagebox.askyesno("Batalkan", "Batalkan jadwal ini?")         
        if tanya:                                                               
            berhasil, pesan = kelas.batalkan(tanggal, jam)                      
            if berhasil:                                                        
                simpan_data()                                                   
                messagebox.showinfo("Info", pesan)                              
            else:                                                               
                messagebox.showwarning("Gagal", pesan)                          
    refresh()                                                                   


# ===== TOMBOL PINDAH MINGGU =====
tk.Button(frame_minggu, text="<< Minggu lalu", command=lambda: ganti_minggu(-1)).pack(side="left", padx=5)  
label_minggu.pack(side="left", padx=5)                                                                      
tk.Button(frame_minggu, text="Minggu depan >>", command=lambda: ganti_minggu(1)).pack(side="left", padx=5)  
tk.Button(frame_minggu, text="Minggu ini", command=kembali_ke_sekarang).pack(side="left", padx=15)          

# ===== MEMBUAT TABEL (baris = jam, kolom = hari) =====
kelas_awal = daftar_kelas[0]                                                   
tk.Label(frame_tabel, text="Jam", width=8).grid(row=0, column=0)               
for c in range(len(kelas_awal.hari)):                                          
    lb = tk.Label(frame_tabel, text=kelas_awal.hari[c], width=12, font=("Arial", 10, "bold"))   
    lb.grid(row=0, column=c + 1)                                                
    label_hari[kelas_awal.hari[c]] = lb                                         
for r in range(len(kelas_awal.jam)):                                            
    tk.Label(frame_tabel, text=kelas_awal.jam[r]).grid(row=r + 1, column=0)     
    for c in range(len(kelas_awal.hari)):                                       
        h = kelas_awal.hari[c]                                                  
        j = kelas_awal.jam[r]                                                   
        b = tk.Button(frame_tabel, width=12, height=2, command=lambda h=h, j=j: klik(h, j))  
        b.grid(row=r + 1, column=c + 1, padx=2, pady=2)                        
        tombol[(h, j)] = b                                                      

dropdown.bind("<<ComboboxSelected>>", lambda e: refresh())                      

tk.Label(window, text="Biru = Tersedia | Merah = Terisi").pack(pady=5)          

# fungsi realtime: dipanggil berulang tiap 1 detik
def update_waktu():
    sekarang = datetime.now()                                                                               
    nama_hari = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]                            
    label_jam.config(text=nama_hari[sekarang.weekday()] + ", " + sekarang.strftime("%d-%m-%Y  %H:%M:%S"))   
    refresh()                                                                                               
    window.after(1000, update_waktu)                                                                        


update_waktu()      
window.mainloop()   