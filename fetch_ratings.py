import requests
import os
import time

FOOTBALL_DATA_TOKEN = os.environ.get('FOOTBALL_DATA_TOKEN', '')
SUPABASE_URL = os.environ.get('SUPABASE_URL', '').rstrip('/')
SUPABASE_KEY = os.environ.get('SUPABASE_KEY', '')

headers_fd = {'X-Auth-Token': FOOTBALL_DATA_TOKEN}
headers_sb = {
    'apikey': SUPABASE_KEY,
    'Authorization': 'Bearer ' + SUPABASE_KEY,
    'Content-Type': 'application/json',
    'Prefer': 'resolution=merge-duplicates',
}

# Erişebildiğimiz ligler
LEAGUES = ['PL', 'CL', 'FL1', 'BL1', 'SA', 'PD', 'PPL', 'DED', 'BSA', 'ELC']

def get_wc_player_ids():
    """Supabase'deki tüm Dünya Kupası oyuncularının ID'lerini al"""
    url = SUPABASE_URL + '/rest/v1/players?select=id&limit=2000'
    r = requests.get(url, headers=headers_sb)
    ids = set([p['id'] for p in r.json()])
    print('Dunya Kupasi oyuncu sayisi: ' + str(len(ids)))
    return ids

def get_league_teams(league_code):
    """Ligin tüm takımlarını al"""
    r = requests.get(
        'https://api.football-data.org/v4/competitions/' + league_code + '/teams',
        headers=headers_fd
    )
    if r.status_code != 200:
        print(league_code + ' hatasi: ' + str(r.status_code))
        return []
    teams = r.json().get('teams', [])
    print(league_code + ': ' + str(len(teams)) + ' takim')
    return teams

def get_team_squad(team_id):
    """Takımın kadrosunu al"""
    r = requests.get(
        'https://api.football-data.org/v4/teams/' + str(team_id),
        headers=headers_fd
    )
    if r.status_code == 429:
        print('Rate limit! 70 saniye bekleniyor...')
        time.sleep(70)
        r = requests.get(
            'https://api.football-data.org/v4/teams/' + str(team_id),
            headers=headers_fd
        )
    if r.status_code != 200:
        return []
    return r.json().get('squad', [])

def update_player_club(player_id, club_id, club_name, league_name):
    """Oyuncunun kulüp bilgisini güncelle"""
    url = SUPABASE_URL + '/rest/v1/players?id=eq.' + str(player_id)
    patch_headers = dict(headers_sb)
    patch_headers['Prefer'] = 'return=minimal'
    requests.patch(url, headers=patch_headers, json={
        'clubid': club_id,
        'clubname': club_name,
        'leaguename': league_name,
    })

def main():
    print('=== Kulup Bilgisi Guncelleme Basladi ===')

    # 1. WC oyuncularının ID setini al
    wc_player_ids = get_wc_player_ids()
    if not wc_player_ids:
        print('Oyuncu bulunamadi!')
        return

    updated = 0

    # 2. Her ligi tara
    for league_code in LEAGUES:
        print('\n--- ' + league_code + ' taraniyor ---')
        teams = get_league_teams(league_code)
        time.sleep(1)

        for team in teams:
            team_id = team['id']
