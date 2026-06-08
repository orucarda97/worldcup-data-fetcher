import requests

# football-data.org - ücretsiz tier
headers = {'X-Auth-Token': 'YOUR_TOKEN'}

# Önce tokensiz dene
r = requests.get('https://api.football-data.org/v4/competitions/WC/teams')
print('Status:', r.status_code)
print('Sonuc:', r.text[:500])

# 2026 Dünya Kupası maçları
r2 = requests.get('https://api.football-data.org/v4/competitions/WC/matches')
print('Maclar status:', r2.status_code)
print('Maclar:', r2.text[:500])
