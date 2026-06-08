import requests
import os

token = os.environ.get('FOOTBALL_DATA_TOKEN', '')
print('Token uzunlugu:', len(token))

headers = {'X-Auth-Token': token}

r = requests.get('https://api.football-data.org/v4/competitions', headers=headers)
print('Status:', r.status_code)
print('Sonuc:', r.text[:300])
