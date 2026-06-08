import requests
import os

token = os.environ.get('FOOTBALL_DATA_TOKEN', '')
headers = {'X-Auth-Token': token}

r = requests.get('https://api.football-data.org/v4/competitions', headers=headers)
print('Tum turnuvalar:')
for c in r.json().get('competitions', []):
    print(c['code'], '-', c['name'], '-', c['plan'])
