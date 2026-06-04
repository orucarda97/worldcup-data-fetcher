import requests
import os
from datetime import datetime, timezone

API_FOOTBALL_KEY = os.environ['API_FOOTBALL_KEY']
SUPABASE_URL = os.environ['SUPABASE_URL']
SUPABASE_KEY = os.environ['SUPABASE_KEY']

WORLD_CUP_LEAGUE_ID = 1  # API-Football'da FIFA World Cup = 1
SEASON = 2026

headers_api = {
    'x-rapidapi-host': 'v3.football.api-sports.io',
    'x-rapidapi-key': API_FOOTBALL_KEY,
}

headers_sb = {
    'apikey': SUPABASE_KEY,
    'Authorization': f'Bearer {SUPABASE_KEY}',
    'Content-Type': 'application/json',
    'Prefer': 'resolution=merge-duplicates',
}

def get_finished_fixtures():
    url = 'https://v3.football.api-sports.io/fixtures'
    params = {
        'league': WORLD_CUP_LEAGUE_ID,
        'season': SEASON,
        'status': 'FT',  # sadece biten maçlar
    }
    r = requests.get(url, headers=headers_api, params=params)
    data = r.json()
    return [f['fixture']['id'] for f in data.get('response', [])]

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
            if rating and minutes and minutes >= 30:
                players.append({
                    'player_id': p['id'],
                    'player_name': p['name'],
                    'rating': float(rating),
                    'minutes': minutes,
                })
    return players

def get_player_club(player_id):
    url = 'https://v3.football.api-sports.io/players'
    params = {'id': player_id, 'season': SEASON}
    r = requests.get(url, headers=headers_api, params=params)
    data = r.json()
    resp = data.get('response', [])
    if not resp:
        return None
    p = resp[0]
    stats = p.get('statistics', [{}])[0]
    team = stats.get('team', {})
    league = stats.get('league', {})
    country = p['player'].get('nationality', '')
    return {
        'id': player_id,
        'name': p['player']['name'],
        'clubid': team.get('id'),
        'clubname': team.get('name'),
        'leagueid': league.get('id'),
        'leaguename': league.get('name'),
        'country': country,
    }

def upsert_player(player_info):
    url = f'{SUPABASE_URL}/rest/v1/players'
    requests.post(url, headers=headers_sb, json=player_info)

def upsert_rating(player_id, fixture_id, rating, minutes):
    url = f'{SUPABASE_URL}/rest/v1/match_ratings'
    data = {
        'playerid': player_id,
        'fixtureid': fixture_id,
        'rating': rating,
        'minutesplayed': minutes,
        'matchdate': datetime.now(timezone.utc).isoformat(),
    }
    # Aynı maç+oyuncu kombinasyonu zaten varsa ekleme
    check_url = f'{SUPABASE_URL}/rest/v1/match_ratings?playerid=eq.{player_id}&fixtureid=eq.{fixture_id}'
    check = requests.get(check_url, headers=headers_sb)
    if check.json():
        return  # zaten var
    requests.post(url, headers=headers_sb, json=data)

def main():
    print('Biten maçlar alınıyor...')
    fixture_ids = get_finished_fixtures()
    print(f'{len(fixture_ids)} maç bulundu.')

    for fixture_id in fixture_ids:
        print(f'Maç {fixture_id} işleniyor...')
        players = get_player_ratings(fixture_id)

        for p in players:
            club_info = get_player_club(p['player_id'])
            if not club_info or not club_info['clubid']:
                continue
            upsert_player(club_info)
            upsert_rating(
                player_id=p['player_id'],
                fixture_id=fixture_id,
                rating=p['rating'],
                minutes=p['minutes'],
            )

    print('Tamamlandı!')

if __name__ == '__main__':
    main()
