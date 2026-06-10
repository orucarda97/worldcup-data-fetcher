import requests

# Wikipedia'dan Dünya Kupası kadroları
url = 'https://en.wikipedia.org/w/api.php'
params = {
    'action': 'parse',
    'page': '2026 FIFA World Cup squads',
    'format': 'json',
    'prop': 'wikitext',
}

r = requests.get(url, params=params, headers={'User-Agent': 'WorldCupApp/1.0'})
data = r.json()
wikitext = data.get('parse', {}).get('wikitext', {}).get('*', '')
print('Sayfa uzunlugu:', len(wikitext))
print('Ornek:', wikitext[5000:6000])
