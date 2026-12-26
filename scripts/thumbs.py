"""목록용 작은 사진(360px)을 site/thumbs/<글번호>.jpg로 만듭니다. 이미 있는 것은 건너뜁니다."""
import json, os, io, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'site', 'thumbs')
H = {'User-Agent': 'Mozilla/5.0', 'Referer': 'https://blog.naver.com/'}
S = 360

def first_img(d):
    for b in d['b']:
        if b['k'] == 'img' and b['u']: return b['u'][0]
    return None

def make(item):
    pid, url = item
    for _ in range(3):
        try:
            raw = urllib.request.urlopen(urllib.request.Request(url + '?type=w580', headers=H), timeout=40).read()
            im = Image.open(io.BytesIO(raw)).convert('RGB')
            w, h = im.size; m = min(w, h)
            im = im.crop(((w - m) // 2, (h - m) // 2, (w - m) // 2 + m, (h - m) // 2 + m)).resize((S, S), Image.LANCZOS)
            im.save(os.path.join(OUT, pid + '.jpg'), quality=74, optimize=True, progressive=True)
            return True
        except Exception: pass
    return False

def main():
    os.makedirs(OUT, exist_ok=True)
    db = json.load(open(os.path.join(ROOT, 'data', 'posts.json'), encoding='utf-8'))
    have = {f[:-4] for f in os.listdir(OUT)}
    todo = [(pid, first_img(d)) for pid, d in sorted(db.items(), key=lambda kv: -int(kv[0])) if pid not in have and first_img(d)]
    limit = int(os.environ.get('THUMB_LIMIT', '0')) or len(todo)
    todo = todo[:limit]
    with ThreadPoolExecutor(int(os.environ.get('THREADS', '4'))) as ex:
        ok = sum(ex.map(make, todo))
    print(f'작은 사진 {ok}/{len(todo)}개 새로 만듦 · 전체 {len(os.listdir(OUT))}개')

if __name__ == '__main__': main()
