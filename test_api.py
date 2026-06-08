import requests
import os

API_FOOTBALL_KEY = os.environ['WORLDCUP_SECRET']

headers_api = {
    'x-rapidapi-host': 'v3.football.api-sports.io',
    'x-rapidapi-key': API_FOOTBALL_KEY,
}

# Milli takımları listele
r = requests.get('https://v3.football.api-sports.io/teams', 
                 headers=headers_api, 
                 params={'national': 'true', 'league': 1, 'season': 2026})
print('Sonuc sayisi:', r.json().get('results'))
for team in r.json().get('response', [])[:10]:
    print(team['team']['id'], team['team']['name'], team['team']['country'])
