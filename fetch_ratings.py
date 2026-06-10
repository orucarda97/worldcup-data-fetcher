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

LEAGUES = ['BL1', 'SA', 'PD', 'PPL', 'DED', 'BSA', 'ELC', 'FL1']

def get_wc_player_ids():
    url = SUPABASE_URL + '/rest/v1/players?select=id&limit=2000'
    r = requests.get(url, headers=headers_sb)
    ids = set([p['id'] for p in r.json()])
    print('WC oyuncu sayisi: ' + str(len(ids)))
    return ids

def get_league_teams(league_code):
    for attempt in range(3):
        try:
            r = requests.get(
                'https://api.football-data.org/v4/competitions/' + league_code + '/teams',
                headers=headers_fd,
                timeout=30
            )
            if r.status_code == 429:
                print(league_code + ' rate limit, 70 sn bekleniyor...')
                time.sleep(70)
                continue
            if r.status_code != 200:
                print(league_code + ' hatasi: ' + str(r.status_code))
                return []
            teams = r.json().get('teams', [])
            print(league_code + ': ' + str(len(teams)) + ' takim')
            return teams
        except Exception:
            print(league_code + ' baglanti hatasi, 10 sn bekleniyor...')
            time.sleep(10)
    return []

def get_team_squad(team_id):
    for attempt in range(3):
        try:
            r = requests.get(
                'https://api.football-data.org/v4/teams/' + str(team_id),
                headers=headers_fd,
                timeout=30
            )
            if r.status_code == 429:
                print('Rate limit! 70 saniye bekleniyor...')
                time.sleep(70)
                continue
            if r.status_code != 200:
                return []
            return r.json().get('squad', [])
        except Exception as e:
            print('Baglanti hatasi, 10 sn bekleniyor... (' + str(attempt+1) + '/3)')
            time.sleep(10)
    return []

def update_player_club(player_id, club_id, club_name, league_name):
    url = SUPABASE_URL + '/rest/v1/players?id=eq.' + str(player_id)
    patch_headers = dict(headers_sb)
    patch_headers['Prefer'] = 'return=minimal'
    for attempt in range(3):
        try:
            requests.patch(url, headers=patch_headers, json={
                'clubid': club_id,
                'clubname': club_name,
                'leaguename': league_name,
            }, timeout=30)
            return
        except Exception:
            time.sleep(5)

def main():
    print('=== Kulup Bilgisi Guncelleme Basladi ===')

    wc_player_ids = get_wc_player_ids()
    if not wc_player_ids:
        print('Oyuncu bulunamadi!')
        return

    updated = 0

    for league_code in LEAGUES:
        print('--- ' + league_code + ' taraniyor ---')
        teams = get_league_teams(league_code)
        time.sleep(1)

        for team in teams:
            team_id = team['id']
            team_name = team['name']
            league_name = league_code
            if team.get('runningCompetitions'):
                league_name = team['runningCompetitions'][0].get('name', league_code)
            squad = get_team_squad(team_id)
            time.sleep(1)

            for player in squad:
                player_id = player.get('id')
                if player_id in wc_player_ids:
                    update_player_club(player_id, team_id, team_name, league_name)
                    updated += 1
                    print('Guncellendi: ' + str(player.get('name', '')) + ' -> ' + team_name)

    print('=== Tamamlandi: ' + str(updated) + ' oyuncu guncellendi ===')

if __name__ == '__main__':
    main()
