import requests
import os
import time

FOOTBALL_DATA_TOKEN = os.environ.get('FOOTBALL_DATA_TOKEN', '')
SUPABASE_URL = os.environ.get('SUPABASE_URL', '')
SUPABASE_KEY = os.environ.get('SUPABASE_KEY', '')

headers_fd = {'X-Auth-Token': FOOTBALL_DATA_TOKEN}
headers_sb = {
    'apikey': SUPABASE_KEY,
    'Authorization': 'Bearer ' + SUPABASE_KEY,
    'Content-Type': 'application/json',
    'Prefer': 'resolution=merge-duplicates',
}

def get_all_teams():
    r = requests.get('https://api.football-data.org/v4/competitions/WC/teams', headers=headers_fd)
    data = r.json()
    teams = data.get('teams', [])
    print(str(len(teams)) + ' takim bulundu')
    return teams

def get_squad(team_id, team_name):
    r = requests.get('https://api.football-data.org/v4/teams/' + str(team_id), headers=headers_fd)
    data = r.json()
    squad = data.get('squad', [])
    players = []
    for p in squad:
        current_team = p.get('currentTeam', {}) or {}
        players.append({
            'id': p['id'],
            'name': p['name'],
            'clubid': current_team.get('id') or team_id,
            'clubname': current_team.get('name') or team_name,
            'leagueid': 2000,
            'leaguename': 'FIFA World Cup 2026',
            'country': team_name,
        })
    return players

def upsert_players(players_list):
    if not players_list:
        return
    url = SUPABASE_URL + '/rest/v1/players'
    for i in range(0, len(players_list), 50):
        batch = players_list[i:i+50]
        r = requests.post(url, headers=headers_sb, json=batch)
        print('Batch: ' + str(len(batch)) + ' oyuncu, status: ' + str(r.status_code))

def get_finished_matches():
    r = requests.get(
        'https://api.football-data.org/v4/competitions/WC/matches',
        headers=headers_fd,
        params={'status': 'FINISHED'}
    )
    data = r.json()
    matches = data.get('matches', [])
    print(str(len(matches)) + ' biten mac bulundu')
    return matches

def main():
    print('=== Veri Yukleme Basladi ===')

    # 1. Tüm takımları al
    teams = get_all_teams()

    # 2. Her takımın kadrosunu çek
    all_players = []
    for team in teams:
        print('Kadro: ' + team['name'])
        squad = get_squad(team['id'], team['name'])
        print(team['name'] + ': ' + str(len(squad)) + ' oyuncu')
        all_players.extend(squad)
        time.sleep(0.5)  # rate limit

    print('Toplam: ' + str(len(all_players)) + ' oyuncu')

    # 3. Supabase'e kaydet
    # Önce temizle
    requests.delete(
        SUPABASE_URL + '/rest/v1/match_ratings?id=gte.0',
        headers=headers_sb
    )
    requests.delete(
        SUPABASE_URL + '/rest/v1/players?id=gte.0',
        headers=headers_sb
    )
    print('Eski veri temizlendi')

    upsert_players(all_players)

    # 4. Biten maçları işle
    matches = get_finished_matches()
    print('Biten mac yok - turnuva baslamadi') if not matches else None

    print('=== Tamamlandi ===')

if __name__ == '__main__':
    main()
