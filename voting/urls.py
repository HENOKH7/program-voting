from django.urls import path

from .views import login_voter, results_page, submit_vote, voting_page

app_name = 'voting'

urlpatterns = [
    # Halaman login pemilih.
    path('login/', login_voter, name='login_voter'),

    # Halaman daftar kandidat untuk voting.
    path('vote/', voting_page, name='voting_page'),

    # Halaman hasil pemungutan suara.
    path('results/', results_page, name='results_page'),

    # Endpoint untuk submit suara.
    path('submit-vote/', submit_vote, name='submit_vote'),
]
