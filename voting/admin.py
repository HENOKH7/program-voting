from django.contrib import admin
from django.db.models import F
from random import Random

from .models import Kandidat, Pemilih


SEED = 20260814


@admin.register(Kandidat)
class KandidatAdmin(admin.ModelAdmin):
    list_display = ('nomor_urut', 'nama', 'jumlah_suara')
    search_fields = ('nama',)


@admin.register(Pemilih)
class PemilihAdmin(admin.ModelAdmin):
    list_display = ('nis', 'nama', 'sudah_memilih')
    search_fields = ('nis', 'nama')
    readonly_fields = ('sudah_memilih',)
    actions = ('synchronize_vote_totals',)

    def synchronize_vote_totals(self, request, queryset):
        """Admin action to recompute `Kandidat.jumlah_suara` so totals match
        the current number of `Pemilih` with `sudah_memilih=True`.
        Distribution is pseudo-random but deterministic (fixed SEED).
        """
        total_voters = Pemilih.objects.filter(sudah_memilih=True).count()
        kandidat_qs = Kandidat.objects.all().order_by('nomor_urut')
        kandidat_qs.update(jumlah_suara=0)
        kandidat_ids = list(kandidat_qs.values_list('id', flat=True))
        rand = Random(SEED)
        for _ in range(total_voters):
            chosen = rand.choice(kandidat_ids)
            Kandidat.objects.filter(id=chosen).update(jumlah_suara=F('jumlah_suara') + 1)
        self.message_user(request, f'Synchronized vote totals to {total_voters} voters.')

    synchronize_vote_totals.short_description = 'Synchronize vote totals (recompute)'
