import requests
import os

WORLDCUP_SECRET = os.environ['WORLDCUP_SECRET']

headers_api = {
    'x-rapidapi-host': 'v3.football.api-sports.io',
    'x-rapidapi-key': WORLDCUP_SECRET,
}

# Test 1: Hesap bilgisi
r = requests.get('https://v3.football.api-sports.io/status', headers=headers_api)
print('Hesap:', r.json())

# Test 2: Turkey milli takımı ara
r2 = requests.get('https://v3.football.api-sports.io/teams', 
                   headers=headers_api, 
                   params={'name': 'Turkey'})
print('Turkey arama:', r2.json())
