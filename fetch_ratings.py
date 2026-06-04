import requests
import os
import time

API_FOOTBALL_KEY = os.environ['API_FOOTBALL_KEY']
SUPABASE_URL = os.environ['SUPABASE_URL']
SUPABASE_KEY = os.environ['SUPABASE_KEY']

SEASON = 2026

headers_api = {
    'x-rapidapi-host': 'v3.football.api-sports.io',
    'x-rapidapi-key': API_FOOTBALL_KEY,
}

headers_sb = {
    'apikey': SUPABASE_KEY,
    'Authorization': 'Bearer ' + SUPABASE_KEY,
    'Content-Type': 'application/json',
    'Prefer': 'resolution=merge-duplicates',
}

# 2026 Dünya Kupası'na katılan 48 milli takımın API-Football ID'leri
WORLD_CUP_TEAMS = [
    # KUZEY VE ORTA AMERİKA
    {'id': 1, 'name': 'USA', 'country': 'USA'},
    {'id': 6, 'name': 'Mexico', 'country': 'Mexico'},
    {'id': 101, 'name': 'Canada', 'country': 'Canada'},
    {'id': 88, 'name': 'Honduras', 'country': 'Honduras'},
    {'id': 85, 'name': 'Costa Rica', 'country': 'Costa Rica'},
    {'id': 86, 'name': 'Panama', 'country': 'Panama'},
    {'id': 87, 'name': 'Jamaica', 'country': 'Jamaica'},
    {'id': 90, 'name': 'Trinidad and Tobago', 'country': 'Trinidad and Tobago'},
    # GÜNEY AMERİKA
    {'id': 26, 'name': 'Brazil', 'country': 'Brazil'},
    {'id': 7, 'name': 'Argentina', 'country': 'Argentina'},
    {'id': 21, 'name': 'Colombia', 'country': 'Colombia'},
    {'id': 22, 'name': 'Uruguay', 'country': 'Uruguay'},
    {'id': 23, 'name': 'Ecuador', 'country': 'Ecuador'},
    {'id': 24, 'name': 'Paraguay', 'country': 'Paraguay'},
    {'id': 25, 'name': 'Chile', 'country': 'Chile'},
    {'id': 27, 'name': 'Venezuela', 'country': 'Venezuela'},
    {'id': 29, 'name': 'Bolivia', 'country': 'Bolivia'},
    {'id': 28, 'name': 'Peru', 'country': 'Peru'},
    # AVRUPA
    {'id': 2, 'name': 'Spain', 'country': 'Spain'},
    {'id': 3, 'name': 'France', 'country': 'France'},
    {'id': 4, 'name': 'Germany', 'country': 'Germany'},
    {'id': 10, 'name': 'England', 'country': 'England'},
    {'id': 768, 'name': 'Portugal', 'country': 'Portugal'},
    {'id': 768, 'name': 'Netherlands', 'country': 'Netherlands'},
    {'id': 15, 'name': 'Belgium', 'country': 'Belgium'},
    {'id': 768, 'name': 'Italy', 'country': 'Italy'},
    {'id': 24, 'name': 'Croatia', 'country': 'Croatia'},
    {'id': 768, 'name': 'Denmark', 'country': 'Denmark'},
    {'id': 768, 'name': 'Switzerland', 'country': 'Switzerland'},
    {'id': 768, 'name': 'Austria', 'country': 'Austria'},
    {'id': 768, 'name': 'Serbia', 'country': 'Serbia'},
    {'id': 768, 'name': 'Turkey', 'country': 'Turkey'},
    {'id': 768, 'name': 'Ukraine', 'country': 'Ukraine'},
    {'id': 768, 'name': 'Scotland', 'country': 'Scotland'},
    {'id': 768, 'name': 'Hungary', 'country': 'Hungary'},
    {'id': 768, 'name': 'Slovakia', 'country': 'Slovakia'},
    {'id': 768, 'name': 'Romania', 'country': 'Romania'},
    {'id': 768, 'name': 'Czech Republic', 'country': 'Czech Republic'},
    # AFRİKA
    {'id': 768, 'name': 'Morocco', 'country': 'Morocco'},
    {'id': 768, 'name': 'Senegal', 'country': 'Senegal'},
    {'id': 768, 'name': 'Nigeria', 'country': 'Nigeria'},
    {'id': 768, 'name': 'Cameroon', 'country': 'Cameroon'},
    {'id': 768, 'name': 'Egypt', 'country': 'Egypt'},
    {'id': 768, 'name': 'South Africa', 'country': 'South Africa'},
    # ASYA
    {'id': 768, 'name': 'Japan', 'country': 'Japan'},
    {'id': 768, 'name': 'South Korea', 'country': 'South Korea'},
    {'id': 768, 'name': 'Australia', 'country': 'Australia'},
    {'id': 768, 'name': 'Iran', 'country': 'Iran'},
]

def get_correct_team_ids():
    """API'den doğru takım ID'lerini çek"""
    url = 'https://v3.football.api-sports.io/teams'
    all_teams = {}
    
    # Ülke bazlı arama
    country_names = list(set([t['country'] for t in WORLD_CUP_TEAMS]))
    
    for country in country_names:
        params = {'name': country}
        r = requests.get(url, headers=headers_api, params=params)
        data = r.json()
        for team in data.get('response', []):
            if team['team']['national'] == True:
                all_teams[country] = {
                    'id': team['team']['id'],
                    'name': team['team']['name'],
                    'country': country,
                }
                print('Bulundu: ' + team['team']['name'] + ' ID=' + str(team['team']['id']))
                break
        time.sleep(0.3)
    
    return all_teams

def get_squad(team_id, team_name, country):
    """Milli takım kadrosunu çek"""
    url = 'https://v3.football.api-sports.io/players/squads'
    params = {'team': team_id}
    r = requests.get(url, headers=headers_api, params=params)
    data = r.json()
    players = []
    for squad in data.get('response', []):
        for p in squad.get('players', []):
            players.append({
                'id': p['id'],
                'name': p['name'],
                'clubid': team_id,
                'clubname': team_name,
                'leagueid': 1,
                'leaguename': 'FIFA World Cup 2026',
                'country': country,
            })
    print(team_name + ': ' + str(len(players)) + ' oyuncu')
    return players

def get_player_club(player_id):
    """Oyuncunun kulüp bilgisini çek"""
    url = 'https://v3.football.api-sports.io/players'
    params = {'id': player_id, 'season': SEASON}
    r = requests.get(url, headers=headers_api, params=params)
    data = r.json()
    resp = data.get('response', [])
    if not resp:
        return None, None, None, None
    stats = resp[0].get('statistics', [{}])[0]
    team = stats.get('team', {})
    league = stats.get('league', {})
    return team.get('id'), team.get('name'), league.get('id'), league.get('name')

def upsert_players_batch(players_list):
    if not players_list:
        return
    url = SUPABASE_URL + '/rest/v1/players'
    for i in range(0, len(players_list), 50):
        batch = players_list[i:i+50]
        r = requests.post(url, headers=headers_sb, json=batch)
        print('Batch eklendi: ' + str(len(batch)) + ' oyuncu, status: ' + str(r.status_code))

def main():
    print('=== Kadro Yukleme Basladi ===')

    # Önce doğru takım ID'lerini bul
    print('\n--- Takim ID leri bulunuyor ---')
    teams = get_correct_team_ids()
    print(str(len(teams)) + ' takim bulundu')

    if not teams:
        print('Takim bulunamadi!')
        return

    # Her takımın kadrosunu çek
    print('\n--- Kadrolar cekiliyor ---')
    all_players = []
    for country, team in teams.items():
        squad = get_squad(team['id'], team['name'], country)
        all_players.extend(squad)
        time.sleep(0.5)

    print('\nToplam ' + str(len(all_players)) + ' oyuncu bulundu')

    # Oyuncuları kaydet (önce milli takım bilgisiyle)
    print('\n--- Oyuncular kaydediliyor ---')
    upsert_players_batch(all_players)

    # Şimdi her oyuncunun kulüp bilgisini güncelle
    print('\n--- Kulup bilgileri guncelleniyor ---')
    updated = 0
    for player in all_players:
        club_id, club_name, league_id, league_name = get_player_club(player['id'])
        if club_id and club_name:
            url = SUPABASE_URL + '/rest/v1/players?id=eq.' + str(player['id'])
            patch_headers = dict(headers_sb)
            patch_headers['Prefer'] = 'return=minimal'
            requests.patch(url, headers=patch_headers, json={
                'clubid': club_id,
                'clubname': club_name,
                'leagueid': league_id,
                'leaguename': league_name,
            })
            updated += 1
            if updated % 10 == 0:
                print(str(updated) + ' oyuncu guncellendi...')
        time.sleep(0.3)

    print('=== Tamamlandi: ' + str(updated) + ' oyuncu kulup bilgisiyle guncellendi ===')

if __name__ == '__main__':
    main()
