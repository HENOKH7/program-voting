from django.db import models


class Kandidat(models.Model):
    # Nomor urut kandidat harus unik agar tidak ada duplikasi urutan.
    nomor_urut = models.IntegerField(unique=True)
    nama = models.CharField(max_length=255)
    visi_misi = models.TextField()
    foto = models.ImageField(upload_to='kandidat_foto/', null=True, blank=True)
    jumlah_suara = models.IntegerField(default=0)

    def __str__(self):
        return self.nama


class Pemilih(models.Model):
    # NIS dan token bersifat unik untuk menjaga keamanan dan identitas pemilih.
    nis = models.CharField(max_length=20, unique=True)
    nama = models.CharField(max_length=255)
    token = models.CharField(max_length=255, unique=True)
    sudah_memilih = models.BooleanField(default=False)

    def __str__(self):
        return self.nama
