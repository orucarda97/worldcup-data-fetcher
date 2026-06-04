import requests
import os
import time

API_FOOTBALL_KEY = os.environ['API_FOOTBALL_KEY']
SUPABASE_URL = os.environ['SUPABASE_URL']
SUPABASE_KEY = os.environ['SUPABASE_KEY']

WORLD_CUP_LEAGUE_ID = 1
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

def get_league_id():
    url = 'https://v3.football.api-sports.io/leagues'
    params = {'season': SEASON, 'type': 'Cup'}
    r = requests.get(url, headers=headers_api, params=params)
    data = r.json()
    for league in data.get('response', []):
        name = league['league']['name'].lower()
        if 'world cup' in name or 'fifa world' in name:
            lid = league['league']['id']
            print('Bulundu: ' + league['league']['name'] + ' ID=' + str(lid))
            return lid
    print('World Cup bulunamadi, varsayilan ID=1')
    return 1

def get_all_teams(league_id):
    url = 'https://v3.football.api-sports.io/teams'
    params = {'league': league_id, 'season': SEASON}
    r = requests.get(url, headers=headers_api, params=params)
    data = r.json()
    teams = []
    for t in data.get('response', []):
        teams.append({
            'id': t['team']['id'],
            'name': t['team']['name'],
        })
    print(str(len(teams)) + ' takim bulundu')
    return teams

def get_squad(team_id, team_name, league_id):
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
                'leagueid': league_id,
                'leaguename': 'FIFA World Cup 2026',
                'country': '',
            })
    return players

def get_finished_fixtures(league_id):
    url = 'https://v3.football.api-sports.io/fixtures'
    params = {'league': league_id, 'season': SEASON, 'status': 'FT'}
    r = requests.get(url, headers=headers_api, params=params)
    data = r.json()
    fixtures = [f['fixture']['id'] for f in data.get('response', [])]
    print(str(len(fixtures)) + ' biten mac bulundu')
    return fixtures

def get_player_ratings(fixture_id):
    url = 'https://v3.football.api-sports.io/fixtures/players'
    params = {'fixture': fixture_id}
    r = requests.get(url, headers=headers_api, params=params)
    data = r.json()
    players = []
    for team in data.get('response', []):
        for player_data in team.get('players', []):
            p = player_data['player']
            stats = player_data['statistics'][0]
            rating = stats.get('games', {}).get('rating')
            minutes = stats.get('games', {}).get('minutes')
            if rating and minutes and int(minutes) >= 30:
                players.append({
                    'player_id': p['id'],
                    'rating': float(rating),
                    'minutes': int(minutes),
                })
    return players

def upsert_players(players_list):
    if not players_list:
        return
    url = SUPABASE_URL + '/rest/v1/players'
    for i in range(0, len(players_list), 50):
        batch = players_list[i:i+50]
        requests.post(url, headers=headers_sb, json=batch)
    print(str(len(players_list)) + ' oyuncu eklendi')

def upsert_rating(player_id, fixture_id, rating, minutes):
    check_url = SUPABASE_URL + '/rest/v1/match_ratings?playerid=eq.' + str(player_id) + '&fixtureid=eq.' + str(fixture_id)
    check = requests.get(check_url, headers=headers_sb)
    if check.json():
        return
    url = SUPABASE_URL + '/rest/v1/match_ratings'
    data = {
        'playerid': player_id,
        'fixtureid': fixture_id,
        'rating': rating,
        'minutesplayed': minutes,
    }
    requests.post(url, headers=headers_sb, json=data)

def main():
    print('=== World Cup 2026 Veri Cekme Basladi ===')

    league_id = get_league_id()
    print('League ID: ' + str(league_id))

    teams = get_all_teams(league_id)

    if teams:
        all_players = []
        for team in teams:
            print('Kadro cekiliyor: ' + team['name'])
            squad = get_squad(team['id'], team['name'], league_id)
            all_players.extend(squad)
            time.sleep(0.5)
        upsert_players(all_players)
    else:
        print('Takim bulunamadi - turnuva henuz API de olmayabilir')

    fixture_ids = get_finished_fixtures(league_id)

    for fixture_id in fixture_ids:
        print('Mac isleniyor: ' + str(fixture_id))
        players = get_player_ratings(fixture_id)
        for p in players:
            upsert_rating(
                player_id=p['player_id'],
                fixture_id=fixture_id,
                rating=p['rating'],
                minutes=p['minutes'],
            )
        time.sleep(1)

    print('=== Tamamlandi ===')

if __name__ == '__main__':
    main()
