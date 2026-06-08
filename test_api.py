import requests
import os

API_FOOTBALL_KEY = os.environ['WORLDCUP_SECRET']

headers_api = {
    'x-rapidapi-host': 'v3.football.api-sports.io',
    'x-rapidapi-key': API_FOOTBALL_KEY,
}

# 2024 sezonu ile dene
r = requests.get('https://v3.football.api-sports.io/teams', 
                 headers=headers_api, 
                 params={'national': 'true', 'league': 1, 'season': 2024})
print('2024 sonuc:', r.json().get('results'))
for team in r.json().get('response', [])[:5]:
    print(team['team']['id'], team['team']['name'])

# League ID 1 nedir kontrol et
r2 = requests.get('https://v3.football.api-sports.io/leagues',
                  headers=headers_api,
                  params={'id': 1})
print('League 1:', r2.json().get('response', [{}])[0].get('league', {}).get('name') if r2.json().get('response') else 'bulunamadi')

# World Cup league ara
r3 = requests.get('https://v3.football.api-sports.io/leagues',
                  headers=headers_api,
                  params={'name': 'World Cup', 'type': 'Cup'})
print('World Cup ligler:')
for l in r3.json().get('response', [])[:5]:
    print(l['league']['id'], l['league']['name'], l['country']['name'])
