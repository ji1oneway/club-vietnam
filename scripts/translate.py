"""아직 번역되지 않은 제목·본문을 영어·일본어로 번역해 data/tr.json에 더합니다.
Google Gemini 무료 API로 번역합니다 (저장소 비밀값 GEMINI_API_KEY).
한 번에 정해진 양만 번역하고, 남은 것은 다음 실행(30분 뒤)에 이어서 합니다. 최신 글부터 번역합니다."""
import json, os, re, sys, time, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import short, CATNO
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TR = os.path.join(ROOT, 'data', 'tr.json')
URL = 'https://generativelanguage.googleapis.com/v1beta/openai/chat/completions'
MODELS = [m for m in [os.environ.get('TR_MODEL'), 'gemini-3.5-flash-lite', 'gemini-flash-latest', 'gemini-3.5-flash'] if m]
BATCH = 40
MAX_CALLS = int(os.environ.get('TR_MAX_CALLS', '8'))
HANGUL = re.compile('[가-힣]')
PROMPT = ('You translate listings of a Korean military-vintage shop (Vietnam War US gear, ROK Army insignia, uniforms). '
          'Translate each Korean string into natural, concise English and Japanese for a shop website. Keep model numbers, years, sizes, '
          'unit designations and brand names as written. Do not add facts. Reply with JSON only: {"<index>": {"en": "...", "ja": "..."}, ...}')

def call(items, token, model):
    body = {'model': model, 'temperature': 0.2, 'response_format': {'type': 'json_object'},
            'messages': [{'role': 'system', 'content': PROMPT}, {'role': 'user', 'content': json.dumps({str(i): s for i, s in enumerate(items)}, ensure_ascii=False)}]}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'})
    raw = urllib.request.urlopen(req, timeout=180).read().decode('utf-8', 'replace')
    try:
        r = json.loads(raw)
        txt = r['choices'][0]['message']['content'].strip()
        txt = re.sub(r'^```(?:json)?\s*|\s*```$', '', txt)
        return json.loads(txt)
    except Exception:
        raise RuntimeError('예상과 다른 응답: ' + raw[:300])

def main():
    token = os.environ.get('GEMINI_API_KEY')
    if not token: print('번역 건너뜀: GEMINI_API_KEY 없음'); return
    models = list(MODELS)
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
        res = None
        for attempt in range(6):
            try: res = call(chunk, token, models[0]); break
            except urllib.error.HTTPError as e:
                if e.code == 404 and len(models) > 1:
                    print(f'{models[0]} 사용 불가 → {models[1]}로 바꿈'); models.pop(0); continue
                if e.code in (500, 503) and len(models) > 1 and attempt >= 1:
                    print(f'{models[0]} 혼잡 → {models[1]}로 바꿔 시도', flush=True); models.append(models.pop(0)); continue
                if e.code in (429, 500, 503) and attempt < 5:
                    print(f'구글 서버 혼잡 (HTTP {e.code}) · {30 * (attempt + 1)}초 뒤 다시 시도', flush=True); time.sleep(30 * (attempt + 1)); continue
                print(f'번역 중단 (HTTP {e.code}): {e.read()[:200]!r} · 다음 실행에서 이어서 합니다'); break
            except Exception as e:
                if attempt < 5: print(f'응답 지연 · 다시 시도 ({e})', flush=True); time.sleep(15); continue
                print(f'번역 실패: {e}')
        if res is None: break
        for j, s in enumerate(chunk):
            v = res.get(str(j)) or {}
            if v.get('en') and v.get('ja'): tr[s] = {'en': v['en'].strip(), 'ja': v['ja'].strip()}; done += 1
        json.dump(tr, open(TR, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        time.sleep(8)
    print(f'이번에 {done}개 번역 · 전체 번역 {len(tr)}개')

if __name__ == '__main__': main()
