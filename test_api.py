import requests
import os

token = os.environ.get('FOOTBALL_DATA_TOKEN', '')
headers = {'X-Auth-Token': token}

# Tek oyuncunun detayını çek - Mbappe ID: 44
r = requests.get('https://api.football-data.org/v4/persons/44', headers=headers)
print('Status:', r.status_code)
import json
print(json.dumps(r.json(), indent=2, ensure_ascii=False)[:1000])
