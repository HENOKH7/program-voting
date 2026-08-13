from django.contrib import admin

from .models import Kandidat, Pemilih


@admin.register(Kandidat)
class KandidatAdmin(admin.ModelAdmin):
    list_display = ('nomor_urut', 'nama', 'jumlah_suara')
    search_fields = ('nama',)


@admin.register(Pemilih)
class PemilihAdmin(admin.ModelAdmin):
    list_display = ('nis', 'nama', 'sudah_memilih')
    search_fields = ('nis', 'nama')
