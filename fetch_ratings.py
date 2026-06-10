import requests
import os
import re
import time

SUPABASE_URL = os.environ.get('SUPABASE_URL', '').rstrip('/')
SUPABASE_KEY = os.environ.get('SUPABASE_KEY', '')

headers_sb = {
    'apikey': SUPABASE_KEY,
    'Authorization': 'Bearer ' + SUPABASE_KEY,
    'Content-Type': 'application/json',
    'Prefer': 'resolution=merge-duplicates',
}

def get_wikipedia_squads():
    url = 'https://en.wikipedia.org/w/api.php'
    params = {
        'action': 'parse',
        'page': '2026 FIFA World Cup squads',
        'format': 'json',
        'prop': 'wikitext',
    }
    r = requests.get(url, params=params, headers={'User-Agent': 'WorldCupApp/1.0'})
    data = r.json()
    return data.get('parse', {}).get('wikitext', {}).get('*', '')

def clean_name(raw):
    # [[Link|Gorunen]] -> Gorunen, [[Isim]] -> Isim
    m = re.match(r'\[\[([^|\]]+)\|([^\]]+)\]\]', raw)
    if m:
        return m.group(2).strip()
    m = re.match(r'\[\[([^\]]+)\]\]', raw)
    if m:
        return m.group(1).strip()
    return raw.strip()

def parse_squads(wikitext):
    players = []
    current_country = None
    player_id = 1

    lines = wikitext.split('\n')
    for line in lines:
        # Ulke basligi: ===Czech Republic=== gibi
        heading = re.match(r'^===\s*([^=]+?)\s*===$', line)
        if heading:
            current_country = heading.group(1).strip()
            continue

        # Oyuncu satiri
        if '{{nat fs g player' in line or '{{nat fs player' in line:
            name_m = re.search(r'\|name=([^|]+)', line)
            club_m = re.search(r'\|club=([^|}]+)', line)
            pos_m = re.search(r'\|pos=([^|]+)', line)

            if name_m and club_m and current_country:
                name = clean_name(name_m.group(1))
                club = clean_name(club_m.group(1))
                players.append({
                    'id': player_id,
                    'name': name,
                    'clubid': abs(hash(club)) % 1000000,
                    'clubname': club,
                    'leagueid': 0,
                    'leaguename': '',
                    'country': current_country,
                })
                player_id += 1

    return players

def clear_old_data():
    requests.delete(SUPABASE_URL + '/rest/v1/match_ratings?id=gte.0', headers=headers_sb)
    requests.delete(SUPABASE_URL + '/rest/v1/players?id=gte.0', headers=headers_sb)
    print('Eski veri temizlendi')

def upsert_players(players_list):
    url = SUPABASE_URL + '/rest/v1/players'
    ok = 0
    for i in range(0, len(players_list), 50):
        batch = players_list[i:i+50]
        r = requests.post(url, headers=headers_sb, json=batch)
        if r.status_code in (200, 201):
            ok += len(batch)
        else:
            print('Hata: ' + str(r.status_code) + ' - ' + r.text[:200])
    print(str(ok) + ' oyuncu kaydedildi')

def main():
    print('=== Wikipedia Kadro Cekme Basladi ===')

    wikitext = get_wikipedia_squads()
    print('Sayfa alindi: ' + str(len(wikitext)) + ' karakter')

    players = parse_squads(wikitext)
    print(str(len(players)) + ' oyuncu parse edildi')

    if not players:
        print('Oyuncu bulunamadi!')
        return

    # Ulke sayisini kontrol et
    countries = set([p['country'] for p in players])
    print(str(len(countries)) + ' ulke bulundu')

    clear_old_data()
    upsert_players(players)

    print('=== Tamamlandi ===')

if __name__ == '__main__':
    main()
