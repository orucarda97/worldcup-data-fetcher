import requests
import os

API_KEY = os.environ.get('WORLDCUP_SECRET', '')
headers_api = {
    'x-rapidapi-host': 'v3.football.api-sports.io',
    'x-rapidapi-key': API_KEY,
}

r = requests.get('https://v3.football.api-sports.io/players',
                 headers=headers_api,
                 params={'league': 1, 'season': 2026, 'page': 1})
data = r.json()
print('Sonuc:', data.get('results'))
print('Toplam sayfa:', data.get('paging', {}).get('total'))

for p in data.get('response', [])[:5]:
    player = p['player']
    stats = p.get('statistics', [{}])[0]
    team = stats.get('team', {})
    print(player['name'], '->', team.get('name'))
