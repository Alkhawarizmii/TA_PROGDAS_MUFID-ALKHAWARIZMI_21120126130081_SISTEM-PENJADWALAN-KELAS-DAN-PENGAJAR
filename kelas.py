from datetime import datetime  # mengambil waktu asli (realtime) dari komputer

# ===== CLASS KELAS: menyimpan data & logika satu ruang kelas =====
class Kelas:
    def __init__(self, nama, kapasitas):                            # constructor, dijalankan saat objek dibuat
        self.nama = nama                                            # menyimpan nama kelas
        self.kapasitas = kapasitas                                  # menyimpan kapasitas kelas
        self.hari = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat"]   # daftar hari (GANTI di sini jika perlu)
        self.jam = ["07-08", "08-09", "09-10", "13-14", "14-15"]    # daftar jam (GANTI di sini jika perlu)
        self.jadwal = {}                                            # menyimpan jadwal: kunci (hari, jam), isi nama guru

    # Fungsi cek kelas kosong atau terisi
    def cek_status(self, hari, jam):                               
        if (hari, jam) in self.jadwal:                              # jika jadwal ada di data
            return self.jadwal[(hari, jam)]                         # kembalikan nama guru
        else:                                                       # jika tidak ada
            return "Kosong"                                         # berarti kosong

    # Fungsi cek apakah jam tersebut sudah dimulai/lewat (pakai waktu asli)
    def sudah_mulai(self, hari, jam):                               
        sekarang = datetime.now()                                   # ambil waktu sekarang
        hari_ini = sekarang.weekday()                               # nomor hari ini: 0=Senin ... 6=Minggu
        nomor_hari = self.hari.index(hari)                          # nomor hari jadwal: 0=Senin ... 4=Jumat
        jam_mulai = int(jam[0:2])                                   # ambil 2 angka depan, "13-14" jadi 13
        if nomor_hari < hari_ini:                                   # jika harinya sudah lewat
            return True                                             # berarti sudah mulai/lewat
        elif nomor_hari == hari_ini and jam_mulai <= sekarang.hour: # jika hari ini dan jamnya sudah tiba
            return True                                             # berarti sudah mulai/lewat
        else:                                                       # selain itu
            return False                                            # berarti belum mulai

    # fungsi booking, mengembalikan (berhasil, pesan)
    def booking(self, hari, jam, guru):                                             
        if guru == "":                                                              # jika nama guru kosong
            return False, "Nama guru tidak boleh kosong!"                           # pesan gagal
        elif (hari, jam) in self.jadwal:                                            # jika sudah terisi
            return False, "Kelas sudah dipakai " + self.jadwal[(hari, jam)]         # pesan gagal
        elif self.sudah_mulai(hari, jam):                                           # jika jamnya sudah lewat
            return False, "Jam tersebut sudah dimulai/lewat, tidak bisa booking."   # pesan gagal
        else:                                                                       # jika semua aman
            self.jadwal[(hari, jam)] = guru                                         # simpan nama guru
            return True, "Booking berhasil!"                                        # pesan sukses

    # fungsi batalkan jadwal, mengembalikan (berhasil, pesan)
    def batalkan(self, hari, jam):                                      
        if (hari, jam) not in self.jadwal:                              # jika jadwal tidak ada
            return False, "Jadwal masih kosong."                        # pesan gagal
        elif self.sudah_mulai(hari, jam):                               # jika sudah mulai
            return False, "Jam sudah dimulai, tidak bisa dibatalkan."   # pesan gagal
        else:                                                           # jika belum mulai
            del self.jadwal[(hari, jam)]                                # hapus jadwal
            return True, "Jadwal berhasil dibatalkan!"                  # pesan sukses