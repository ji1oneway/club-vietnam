"""블로그 글 수집: 새 글과 제목이 바뀐 글(판매완료 등)을 가져와 data/posts.json에 저장합니다."""
import re, json, html, time, os, sys, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
BLOG = 'club_vietnam'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'posts.json')
H = {'User-Agent': 'Mozilla/5.0', 'Referer': 'https://blog.naver.com/'}
# 블로그 글마다 반복되는 연락처·결제·저작권 안내는 홈페이지 공통 안내로 대신합니다.
BAD = re.compile(r'문자상담|문자 상담|아침\s*9시|우체국|편의점|문화상품권|예약도|무단|민·형사|민,형사|o1o|사5구7|88오삼|010|사진출처')

def get(u):
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=40).read().decode('utf-8', 'ignore')
        except Exception: time.sleep(2 + i * 3)
    return ''

def absdate(d):
    """'6시간 전', '방금 전' 같은 상대 시간을 한국 시간 기준 'YYYY. M. D.'로 바꿉니다."""
    import datetime, re as _re
    if _re.match(r'^\d{4}\.', d.strip()): return d.strip()
    now = datetime.datetime.utcnow() + datetime.timedelta(hours=9)
    m = _re.match(r'(\d+)\s*(분|시간|일)\s*전', d)
    if m: unit = {'분': 'minutes', '시간': 'hours', '일': 'days'}[m.group(2)]; now -= datetime.timedelta(**{unit: int(m.group(1))})
    elif '어제' in d: now -= datetime.timedelta(days=1)
    return f'{now.year}. {now.month}. {now.day}.'

def clean(x): return html.unescape(re.sub(r'<[^>]+>', '', x)).replace('\u200b', '').strip()

def titles(max_pages=None):
    out, p = [], 1
    while True:
        txt = get(f'https://blog.naver.com/PostTitleListAsync.naver?blogId={BLOG}&viewdate=&currentPage={p}&categoryNo=0&parentCategoryNo=&countPerPage=30')
        try: d = json.loads(txt.replace("\\'", "'"))
        except Exception: break
        rows = d.get('postList') or []
        if not rows: break
        for x in rows:
            out.append({'id': x['logNo'], 'title': html.unescape(urllib.parse.unquote_plus(x['title'])).strip(), 'date': absdate(x['addDate']), 'cat': str(x.get('categoryNo'))})
        if len(rows) < 30 or (max_pages and p >= max_pages): break
        p += 1; time.sleep(0.3)
    return out

def blocks(n):
    """글 본문을 블로그에 보이는 순서대로: 글(txt), 사진 묶음(img), 사진 설명(cap), 동영상(vid)."""
    t = get(f'https://blog.naver.com/PostView.naver?blogId={BLOG}&logNo={n}')
    if not t: return None
    out, pend = [], []
    def flush():
        nonlocal pend
        if pend: out.append({'k': 'img', 'u': pend}); pend = []
    for c in re.split(r'<div class="se-component ', t)[1:]:
        kind = c.split('"')[0].split()[0]
        if kind == 'se-documentTitle': continue
        if kind.startswith('se-image'):
            pend += [u.split('?')[0] for u in re.findall(r'data-lazy-src="(https://postfiles\.pstatic\.net/[^"]+)"', c)]
            cap = [clean(x) for x in re.findall(r'<div class="se-caption[^"]*".*?<p[^>]*>(.*?)</p>', c, re.S)]
            cap = [x for x in cap if x and not BAD.search(x)]
            if cap: flush(); out.append({'k': 'cap', 't': ' '.join(cap)})
        elif kind in ('se-text', 'se-quotation', 'se-table'):
            lines = [clean(x) for x in re.findall(r'<p class="se-text-paragraph[^"]*"[^>]*>(.*?)</p>', c, re.S)]
            lines = [x for x in lines if x and not BAD.search(x)]
            if lines: flush(); out.append({'k': 'txt', 'l': lines})
        elif kind in ('se-video', 'se-oembed'):
            flush(); out.append({'k': 'vid'})
    flush()
    return out

def main():
    db = json.load(open(DB, encoding='utf-8')) if os.path.exists(DB) else {}
    for v in db.values():  # 예전에 상대 시간으로 저장된 날짜 고치기
        if not v['date'][:4].isdigit(): v['date'] = absdate(v['date'])
    full = not db or os.environ.get('FULL') == '1'
    lst = titles(None if full else 10)
    todo = [r for r in lst if r['id'] not in db or db[r['id']]['title'] != r['title'] or 'b' not in db[r['id']]]
    print(f'목록 {len(lst)}개 · 가져올 글 {len(todo)}개', flush=True)
    def one(r):
        old = db.get(r['id'])
        b = old['b'] if old and old.get('b') is not None and old['title'] != r['title'] and not os.environ.get('REFETCH') else blocks(r['id'])
        return r, b
    done = 0
    with ThreadPoolExecutor(int(os.environ.get('THREADS', '4'))) as ex:
        for r, b in ex.map(one, todo):
            if b is None: continue
            db[r['id']] = {'title': r['title'], 'date': r['date'], 'cat': r['cat'], 'b': b}
            done += 1
            if done % 100 == 0:
                json.dump(db, open(DB, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print(f'{done}/{len(todo)}', flush=True)
    if full:  # 블로그에서 지운 글은 홈페이지에서도 뺍니다
        live = {r['id'] for r in lst}
        if len(live) > 0.9 * len(db):
            for k in [k for k in db if k not in live]: del db[k]
    json.dump(db, open(DB, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(f'완료 · 전체 {len(db)}개 · 이번에 {done}개 갱신', flush=True)

if __name__ == '__main__': main()
