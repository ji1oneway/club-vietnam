"""아직 번역되지 않은 제목·본문을 영어·일본어로 번역해 data/tr.json에 더합니다.
GitHub Actions에서는 GitHub Models(무료, GITHUB_TOKEN 사용)로 번역합니다.
한 번에 정해진 양만 번역하고, 남은 것은 다음 실행(30분 뒤)에 이어서 합니다. 최신 글부터 번역합니다."""
import json, os, re, sys, time, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import short, CATNO
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TR = os.path.join(ROOT, 'data', 'tr.json')
URL = 'https://models.github.ai/inference/chat/completions'
MODEL = os.environ.get('TR_MODEL', 'openai/gpt-4.1-mini')
BATCH = 60
MAX_CALLS = int(os.environ.get('TR_MAX_CALLS', '8'))
HANGUL = re.compile('[가-힣]')
PROMPT = ('You translate listings of a Korean military-vintage shop (Vietnam War US gear, ROK Army insignia, uniforms). '
          'Translate each Korean string into natural, concise English and Japanese for a shop website. Keep model numbers, years, sizes, '
          'unit designations and brand names as written. Do not add facts. Reply with JSON only: {"<index>": {"en": "...", "ja": "..."}, ...}')

def call(items, token):
    body = {'model': MODEL, 'temperature': 0.2, 'response_format': {'type': 'json_object'},
            'messages': [{'role': 'system', 'content': PROMPT}, {'role': 'user', 'content': json.dumps({str(i): s for i, s in enumerate(items)}, ensure_ascii=False)}]}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={'Authorization': f'Bearer {token}', 'Content-Type': 'application/json', 'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28'})
    raw = urllib.request.urlopen(req, timeout=120).read().decode('utf-8', 'replace')
    try:
        r = json.loads(raw)
        txt = r['choices'][0]['message']['content'].strip()
        txt = re.sub(r'^```(?:json)?\s*|\s*```$', '', txt)
        return json.loads(txt)
    except Exception:
        raise RuntimeError('예상과 다른 응답: ' + raw[:300])

def main():
    token = os.environ.get('GITHUB_TOKEN') or os.environ.get('GH_MODELS_TOKEN')
    if not token: print('번역 건너뜀: GITHUB_TOKEN 없음'); return
    db = json.load(open(os.path.join(ROOT, 'data', 'posts.json'), encoding='utf-8'))
    tr = json.load(open(TR, encoding='utf-8')) if os.path.exists(TR) else {}
    need, seen = [], set()
    def add(s):
        if s and s not in seen and s not in tr and HANGUL.search(s): seen.add(s); need.append(s)
    posts = [d for pid, d in sorted(db.items(), key=lambda kv: -int(kv[0])) if str(d['cat']) in CATNO]
    for d in posts: add(short(d['title']))          # 1) 모든 제목 먼저
    for d in posts:                                  # 2) 그다음 본문, 최신 글부터
        for b in d['b']:
            for x in b.get('l') or []: add(x)
            add(b.get('t'))
    print(f'번역 필요 {len(need)}개 · 이번 실행 최대 {MAX_CALLS * BATCH}개', flush=True)
    done = 0
    for i in range(0, min(len(need), MAX_CALLS * BATCH), BATCH):
        chunk = need[i:i + BATCH]
        try: res = call(chunk, token)
        except urllib.error.HTTPError as e:
            print(f'번역 중단 (HTTP {e.code}): {e.read()[:300]!r} · 다음 실행에서 이어서 합니다'); break
        except Exception as e:
            print(f'번역 실패: {e}'); break
        for j, s in enumerate(chunk):
            v = res.get(str(j)) or {}
            if v.get('en') and v.get('ja'): tr[s] = {'en': v['en'].strip(), 'ja': v['ja'].strip()}; done += 1
        json.dump(tr, open(TR, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        time.sleep(4)
    print(f'이번에 {done}개 번역 · 전체 번역 {len(tr)}개')

if __name__ == '__main__': main()
