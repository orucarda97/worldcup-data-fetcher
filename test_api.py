import requests
import os

token = os.environ.get('FOOTBALL_DATA_TOKEN', '')
headers = {'X-Auth-Token': token}

# World Cup takımları
r = requests.get('https://api.football-data.org/v4/competitions/WC/teams', headers=headers)
print('Status:', r.status_code)
print('Sonuc:', r.text[:500])
