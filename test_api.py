import requests
import os

token = os.environ.get('FOOTBALL_DATA_TOKEN', '')
headers = {'X-Auth-Token': token}

r = requests.get('https://api.football-data.org/v4/persons/44', headers=headers)
print('Kalan istek:', r.headers.get('X-Requests-Available-Minute'))
print('Dakika limiti:', r.headers.get('X-RequestCounter-Reset'))
