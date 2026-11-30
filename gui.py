import tkinter as tk  
from tkinter import ttk, messagebox, simpledialog  
from datetime import datetime  
import json  
import os 
from kelas import Kelas  

# ===== LOKASI FILE DATA =====
FILE_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "jadwal.json") 

# ===== DATA KELAS =====
daftar_kelas = []                                   # list untuk menyimpan semua objek kelas
daftar_kelas.append(Kelas("Kelas 101", 50))         # tambah kelas
daftar_kelas.append(Kelas("Kelas 102", 70))         # tambah kelas 
daftar_kelas.append(Kelas("Lab Komputer", 15))      # tambah Lab Komputer 
daftar_kelas.append(Kelas("Lab Fisika", 20))


# ===== SIMPAN & MUAT DATA =====

# fungsi menyimpan semua jadwal ke file jadwal.json
def simpan_data():                                          
    data = {}                                               # dictionary penampung data semua kelas
    for k in daftar_kelas:                                  # perulangan semua kelas
        data[k.nama] = {}                                   # siapkan tempat untuk kelas ini
        for (h, j), guru in k.jadwal.items():               # perulangan tiap jadwal yang terisi
            data[k.nama][h + "|" + j] = guru                # kunci tuple diubah jadi teks "hari|jam" (JSON tidak bisa pakai tuple)
    with open(FILE_DATA, "w", encoding="utf-8") as f:       # buka file untuk ditulis
        json.dump(data, f, indent=4, ensure_ascii=False)    # tulis data ke file

# fungsi membaca jadwal dari file saat program dibuka
def muat_data():                                            
    if not os.path.exists(FILE_DATA):                       # jika file belum ada (pertama kali dijalankan)
        return                                              # tidak ada yang dimuat
    try:                                                    # coba baca file
        with open(FILE_DATA, "r", encoding="utf-8") as f:   # buka file untuk dibaca
            data = json.load(f)                             # baca isi file
    except (json.JSONDecodeError, OSError):                 # jika file rusak/tidak bisa dibaca
        return                                              # abaikan, mulai dari data kosong
    for k in daftar_kelas:                                  # perulangan semua kelas
        if k.nama in data:                                  # jika kelas ini ada di file
            for kunci, guru in data[k.nama].items():        # perulangan tiap jadwal tersimpan
                h, j = kunci.split("|")                     # pecah "hari|jam" kembali jadi hari dan jam
                k.jadwal[(h, j)] = guru                     # masukkan lagi ke jadwal kelas

muat_data()                                                 # panggil sekali saat program mulai

# ===== JENDELA UTAMA =====
window = tk.Tk()                                            # membuat jendela utama
window.title("Pemantauan Jadwal Kelas")                     # judul jendela

label_jam = tk.Label(window, font=("Arial", 14, "bold"))    # label untuk jam realtime
label_jam.pack(pady=5)                                      # tampilkan label jam

frame_atas = tk.Frame(window)                               # wadah untuk pilihan kelas
frame_atas.pack(pady=5)                                     # tampilkan wadah

tk.Label(frame_atas, text="Pilih kelas:").pack(side="left")               # tulisan "Pilih kelas"
nama_kelas = []                                                           # list berisi nama-nama kelas untuk dropdown
for k in daftar_kelas:                                                    # perulangan semua kelas
    nama_kelas.append(k.nama)                                             # masukkan nama ke list
dropdown = ttk.Combobox(frame_atas, values=nama_kelas, state="readonly")  # dropdown pilihan kelas
dropdown.current(0)                                                       # pilih kelas pertama secara default
dropdown.pack(side="left", padx=5)                                        # tampilkan dropdown

label_info = tk.Label(window, text="")                      # label untuk info kapasitas
label_info.pack()                                           # tampilkan label info

frame_tabel = tk.Frame(window)                              # wadah untuk tabel jadwal
frame_tabel.pack(padx=10, pady=10)                          # tampilkan wadah tabel

tombol = {}                                                 # menyimpan semua tombol jadwal, kuncinya (hari, jam)

# fungsi mengambil objek kelas yang sedang dipilih
def kelas_dipilih():                                        
    return daftar_kelas[dropdown.current()]                 # kembalikan objek sesuai urutan dropdown

# fungsi memperbarui tampilan tabel
def refresh():                                                                  
    kelas = kelas_dipilih()                                                     # ambil kelas yang dipilih
    label_info.config(text="Kapasitas: " + str(kelas.kapasitas) + " orang")     # update info kapasitas
    for h in kelas.hari:                                                        # perulangan tiap hari
        for j in kelas.jam:                                                     # perulangan tiap jam
            status = kelas.cek_status(h, j)                                     # cek status jadwal
            if status == "Kosong":                                              # jika kosong
                warna = "lightblue"                                             # warna biru
            else:  # jika terisi
                warna = "salmon"                                                # warna merah
            if kelas.sudah_mulai(h, j):                                         # jika jam sudah mulai/lewat
                teks = status + "\n(lewat)"                                     # tambah keterangan lewat
            else:                                                               # jika belum mulai
                teks = status                                                   # teks biasa
            tombol[(h, j)].config(text=teks, bg=warna)                          # update teks & warna tombol

# fungsi yang dijalankan saat tombol jadwal diklik
def klik(hari, jam):                                                            
    kelas = kelas_dipilih()                                                     # ambil kelas yang dipilih
    if kelas.cek_status(hari, jam) == "Kosong":                                 # jika jadwal kosong -> booking
        guru = simpledialog.askstring("Booking", "Nama guru:")                  # popup input nama guru
        if guru is not None:  # jika user tidak menekan Cancel
            berhasil, pesan = kelas.booking(hari, jam, guru.strip())            # proses booking
            if berhasil:                                                        # jika berhasil
                simpan_data()                                                   # SIMPAN ke file supaya tidak hilang
                messagebox.showinfo("Info", pesan)                              # popup sukses
            else:  # jika gagal
                messagebox.showwarning("Gagal", pesan)                          # popup gagal
    else:                                                                       # jika sudah terisi -> batalkan
        tanya = messagebox.askyesno("Batalkan", "Batalkan jadwal ini?")         # popup konfirmasi
        if tanya:                                                               # jika user pilih Yes
            berhasil, pesan = kelas.batalkan(hari, jam)                         # proses batalkan
            if berhasil:                                                        # jika berhasil
                simpan_data()                                                   # SIMPAN perubahan ke file
                messagebox.showinfo("Info", pesan)                              # popup sukses
            else:                                                               # jika gagal
                messagebox.showwarning("Gagal", pesan)                          # popup gagal
    refresh()                                                                   # perbarui tampilan setelah aksi


# ===== MEMBUAT TABEL (baris = jam, kolom = hari) =====
kelas_awal = daftar_kelas[0]                                                    # pakai kelas pertama untuk ambil daftar hari & jam
tk.Label(frame_tabel, text="Jam", width=8).grid(row=0, column=0)                # judul kolom jam
for c in range(len(kelas_awal.hari)):                                           # perulangan membuat judul hari
    tk.Label(frame_tabel, text=kelas_awal.hari[c], width=14, font=("Arial", 10, "bold")).grid(row=0, column=c + 1)  # judul hari
for r in range(len(kelas_awal.jam)):                                            # perulangan tiap jam (baris)
    tk.Label(frame_tabel, text=kelas_awal.jam[r]).grid(row=r + 1, column=0)     # tulisan jam di kiri
    for c in range(len(kelas_awal.hari)):                                       # perulangan tiap hari (kolom)
        h = kelas_awal.hari[c]                                                  # nama hari
        j = kelas_awal.jam[r]                                                   # nama jam
        b = tk.Button(frame_tabel, width=14, height=2, command=lambda h=h, j=j: klik(h, j))  # tombol jadwal
        b.grid(row=r + 1, column=c + 1, padx=2, pady=2)                         # letakkan tombol di tabel
        tombol[(h, j)] = b                                                      # simpan tombol ke dictionary

dropdown.bind("<<ComboboxSelected>>", lambda e: refresh())                      # saat ganti kelas, tampilan diperbarui

tk.Label(window, text="Biru = Tersedia | Merah = Terisi").pack(pady=5)          # petunjuk penggunaan

# fungsi realtime: dipanggil berulang tiap 1 detik
def update_waktu():                                                                                         
    sekarang = datetime.now()                                                                               # ambil waktu sekarang
    nama_hari = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]                            # daftar nama hari
    label_jam.config(text=nama_hari[sekarang.weekday()] + ", " + sekarang.strftime("%d-%m-%Y  %H:%M:%S"))   # tampilkan hari & jam
    refresh()                                                                                               # perbarui tabel agar status "lewat" ikut realtime
    window.after(1000, update_waktu)                                                                        # jalankan lagi fungsi ini setelah 1000 ms (1 detik)


update_waktu()      # panggil pertama kali untuk memulai realtime
window.mainloop()   # menjalankan jendela sampai ditutup