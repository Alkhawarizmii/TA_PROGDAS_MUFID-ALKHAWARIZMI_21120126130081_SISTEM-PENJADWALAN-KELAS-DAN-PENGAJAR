from datetime import datetime  

# ===== CLASS KELAS: menyimpan data & logika satu ruang kelas =====
class Kelas:
    def __init__(self, nama, kapasitas):                            
        self.nama = nama                                            
        self.kapasitas = kapasitas                                  
        self.hari = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]   
        self.jam = ["07-08", "08-09", "09-10", "13-14", "14-15"]    
        self.jadwal = {}                                            

    # Fungsi cek kelas kosong atau terisi pada tanggal & jam tertentu
    def cek_status(self, tanggal, jam):
        if (tanggal, jam) in self.jadwal:                           
            return self.jadwal[(tanggal, jam)]                      
        else:                                                       
            return "Kosong"                                         

    # Fungsi cek apakah tanggal & jam tersebut sudah dimulai/lewat (pakai waktu asli)
    def sudah_mulai(self, tanggal, jam):
        jam_mulai = int(jam[0:2])                                   
        waktu_jadwal = datetime.strptime(tanggal, "%Y-%m-%d")       
        waktu_jadwal = waktu_jadwal.replace(hour=jam_mulai)         
        return waktu_jadwal <= datetime.now()                       

    # fungsi booking, mengembalikan (berhasil, pesan)
    def booking(self, tanggal, jam, guru):
        if guru == "":                                                              
            return False, "Nama guru tidak boleh kosong!"                           
        elif (tanggal, jam) in self.jadwal:                                         
            return False, "Kelas sudah dipakai " + self.jadwal[(tanggal, jam)]      
        elif self.sudah_mulai(tanggal, jam):                                        
            return False, "Jam tersebut sudah dimulai/lewat, tidak bisa booking."   
        else:                                                                       
            self.jadwal[(tanggal, jam)] = guru                                      
            return True, "Booking berhasil!"                                        

    # fungsi batalkan jadwal, mengembalikan (berhasil, pesan)
    def batalkan(self, tanggal, jam):
        if (tanggal, jam) not in self.jadwal:                           
            return False, "Jadwal masih kosong."                        
        elif self.sudah_mulai(tanggal, jam):                            
            return False, "Jam sudah dimulai, tidak bisa dibatalkan."   
        else:                                                           
            del self.jadwal[(tanggal, jam)]                             
            return True, "Jadwal berhasil dibatalkan!"                  