from django.db import transaction
from django.db.models import F
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .models import Kandidat, Pemilih


def login_voter(request):
    """Mengecek login pemilih berdasarkan NIS dan token."""
    if request.method != 'POST':
        return render(request, 'voting/login.html')

    nis = (request.POST.get('nis') or '').strip()
    token = (request.POST.get('token') or '').strip()

    if not nis or not token:
        return render(request, 'voting/login.html', {'error': 'NIS dan token wajib diisi.'})

    try:
        pemilih = Pemilih.objects.get(nis=nis, token=token)
    except Pemilih.DoesNotExist:
        return render(request, 'voting/login.html', {'error': 'NIS atau token tidak valid.'})

    # Jika pemilih sudah pernah memilih, maka hak suara tidak boleh dipakai lagi.
    if pemilih.sudah_memilih:
        return render(request, 'voting/login.html', {'error': 'Anda sudah menggunakan hak pilih.'})

    request.session['pemilih_id'] = pemilih.id
    return redirect('voting:voting_page')


def voting_page(request):
    """Menampilkan halaman voting hanya jika sesi pemilih valid."""
    pemilih_id = request.session.get('pemilih_id')
    if not pemilih_id:
        return redirect('voting:login_voter')

    try:
        pemilih = Pemilih.objects.get(pk=pemilih_id)
    except Pemilih.DoesNotExist:
        request.session.flush()
        return redirect('voting:login_voter')

    # Jika pemilih sudah memilih, sesi dibereskan agar tidak bisa kembali ke halaman voting.
    if pemilih.sudah_memilih:
        request.session.flush()
        return redirect('voting:login_voter')

    kandidat_list = Kandidat.objects.order_by('nomor_urut')
    return render(request, 'voting/voting_page.html', {'kandidat_list': kandidat_list, 'pemilih': pemilih})


def results_page(request):
    """Menampilkan hasil pemungutan suara per kandidat."""
    kandidat_list = Kandidat.objects.order_by('-jumlah_suara', 'nomor_urut')
    total_suara = sum(kandidat.jumlah_suara for kandidat in kandidat_list)
    total_pemilih_sudah_memilih = Pemilih.objects.filter(sudah_memilih=True).count()
    return render(request, 'voting/results.html', {
        'kandidat_list': kandidat_list,
        'total_suara': total_suara,
        'total_pemilih_sudah_memilih': total_pemilih_sudah_memilih,
    })


@require_POST
def submit_vote(request):
    """Menerima suara pemilih dan memperbarui jumlah suara secara aman."""
    pemilih_id = request.session.get('pemilih_id')
    if not pemilih_id:
        return redirect('voting:login_voter')

    try:
        pemilih = Pemilih.objects.get(pk=pemilih_id)
    except Pemilih.DoesNotExist:
        request.session.flush()
        return redirect('voting:login_voter')

    # Verifikasi ulang bahwa pemilih masih berhak memilih.
    if pemilih.sudah_memilih:
        request.session.flush()
        return redirect('voting:login_voter')

    kandidat_id = request.POST.get('kandidat_id')
    if not kandidat_id:
        kandidat_list = Kandidat.objects.order_by('nomor_urut')
        return render(request, 'voting/voting_page.html', {
            'kandidat_list': kandidat_list,
            'pemilih': pemilih,
            'error': 'Silakan pilih salah satu kandidat.'
        })

    try:
        kandidat = Kandidat.objects.get(pk=kandidat_id)
    except Kandidat.DoesNotExist:
        kandidat_list = Kandidat.objects.order_by('nomor_urut')
        return render(request, 'voting/voting_page.html', {
            'kandidat_list': kandidat_list,
            'pemilih': pemilih,
            'error': 'Kandidat yang dipilih tidak ditemukan.'
        })

    # Menggunakan transaksi + F() untuk mencegah race condition saat vote diproses bersamaan.
    with transaction.atomic():
        Kandidat.objects.filter(pk=kandidat.id).update(jumlah_suara=F('jumlah_suara') + 1)

        pemilih = Pemilih.objects.select_for_update().get(pk=pemilih_id)
        pemilih.sudah_memilih = True
        pemilih.save(update_fields=['sudah_memilih'])

    # Logout otomatis setelah suara berhasil masuk.
    request.session.flush()
    return render(request, 'voting/login.html', {'success': 'Suara Anda telah berhasil tercatat. Terima kasih.'})
