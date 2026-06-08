import requests
import os

TOKEN = os.environ['FOOTBALL_DATA_TOKEN']
headers = {'X-Auth-Token': 0ec707275a1a4de5a4d34cf541d30c85}

# Turnuvalar listesi
r = requests.get('https://api.football-data.org/v4/competitions', headers=headers)
print('Status:', r.status_code)
for c in r.json().get('competitions', [])[:10]:
    print(c['code'], c['name'])
