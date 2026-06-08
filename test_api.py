import requests
import os

token = os.environ.get('FOOTBALL_DATA_TOKEN', '')
headers = {'X-Auth-Token': token}

# Fransa takımının kadrosunu çek
r = requests.get('https://api.football-data.org/v4/teams/773', headers=headers)
data = r.json()
squad = data.get('squad', [])
print('Oyuncu sayisi:', len(squad))
for p in squad[:5]:
    print(p['name'], '-', p.get('currentTeam', {}) if p.get('currentTeam') else 'YOK')
