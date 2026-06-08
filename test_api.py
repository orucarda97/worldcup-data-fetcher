import requests
import os
import json

token = os.environ.get('FOOTBALL_DATA_TOKEN', '')
headers = {'X-Auth-Token': token}

# Bir maçın kadrosunu çek - kulüp bilgisi var mı?
r = requests.get('https://api.football-data.org/v4/competitions/PL/teams', headers=headers)
print('Status:', r.status_code)
teams = r.json().get('teams', [])
print('Takim sayisi:', len(teams))
if teams:
    # İlk takımın kadrosunu göster
    print(json.dumps(teams[0], indent=2, ensure_ascii=False)[:500])
