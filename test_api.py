import requests
import os

API_FOOTBALL_KEY = os.environ['API_FOOTBALL_KEY']

headers_api = {
    'x-rapidapi-host': 'v3.football.api-sports.io',
    'x-rapidapi-key': API_FOOTBALL_KEY,
}

# Test 1: Hesap bilgisi
r = requests.get('https://v3.football.api-sports.io/status', headers=headers_api)
print('Hesap:', r.json())

# Test 2: Turkey milli takımı ara
r2 = requests.get('https://v3.football.api-sports.io/teams', 
                   headers=headers_api, 
                   params={'name': 'Turkey'})
print('Turkey arama:', r2.json())
