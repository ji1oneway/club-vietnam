"""data/posts.json + data/tr.json → site/data/ (홈페이지가 읽는 파일)."""
import json, os, re, shutil, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data')
OUT = os.path.join(ROOT, 'site', 'data')
THUMBS = os.path.join(ROOT, 'site', 'thumbs')

# 블로그 카테고리 번호 → 홈페이지 카테고리
CATNO = {'18': 'MILITARYITEM', '30': 'KOREANITEM', '32': 'MILITARYCLOTH', '36': 'HEADGEAR', '38': 'MILITARYRADIO', '24': 'SPECIALITEM',
         '19': 'MILITARYPATCH', '40': 'AIRSOFT/MODEL', '45': 'FOOTWEAR', '28': 'SPECIALPATCH', '20': 'COLLECTION', '9': 'BOARD'}
CATS = {
    'MILITARYITEM': ('MILITARY ITEM', '미군 장비 · 생활용품', 'US military gear · Everyday items', '米軍装備・日用品'),
    'KOREANITEM': ('KOREAN ITEM', '한국군 물품', 'ROK military items', '韓国軍用品'),
    'MILITARYCLOTH': ('MILITARY CLOTH', '군복', 'Uniforms', '軍服'),
    'HEADGEAR': ('HEAD GEAR', '모자 · 헬멧', 'Caps · Helmets', '帽子・ヘルメット'),
    'MILITARYRADIO': ('MILITARY RADIO', '무전기', 'Radios', '無線機'),
    'SPECIALITEM': ('SPECIAL ITEM', '2차대전 · 특별 물품', 'WWII · Special items', '第二次大戦・特別品'),
    'MILITARYPATCH': ('MILITARY PATCH', '패치', 'Patches', 'パッチ'),
    'AIRSOFT/MODEL': ('AIRSOFT/MODEL', '에어소프트 · 모형', 'Airsoft · Models', 'エアソフト・模型'),
    'FOOTWEAR': ('FOOT WEAR', '신발', 'Footwear', '靴'),
    'SPECIALPATCH': ('SPECIAL PATCH', '특별 패치', 'Special patches', '特別パッチ'),
    'COLLECTION': ('WW2~월남전 개인 컬렉션', '개인 소장품', 'Personal collection', '個人所蔵品', 'WW2–Vietnam personal collection'),
    'BOARD': ('게시판', '공지 · 행사', 'Announcements · Events', 'お知らせ・イベント', 'Notice board'),
}

def short(t):
    """목록에 쓰는 짧은 제목: 앞의 '판매완료]'와 ':' 뒤 설명을 뺍니다."""
    t = re.sub(r'^\s*\[?\s*판매\s*완료\s*[\]\)]?\s*', '', t).strip()
    return t.split(':')[0].strip()[:60] or t[:60]

def is_sold(t): return t.replace(' ', '').lstrip('[').startswith('판매완료')

# KOREAN ITEM 세부 분류 (제목 낱말로 자동 분류, 위에서부터 먼저 맞는 것)
KRULES = [
    ('사진·문서·기록', r'사진|문서|증명|수여증|감사패|기념패|자료|앨범|삐라|교범|신문|엽서|임명장|상장|표창장|위촉'),
    ('휘장·뱃지', r'휘장|뱃지|배지|패치|완장|계급장|견장|훈장|기장|약장|인식표|모표|윙|메달|수장|흉장|부대마크|마크|표지'),
    ('신발', r'전투화|군화|정글화|부츠|워커|단화|신발'),
    ('모자·헬멧', r'모자|헬멧|정모|베레|캡|철모|방한모|전투모|팔각모|예모|라이너'),
    ('군복', r'군복|상의|하의|바지|자켓|쟈켓|재킷|점퍼|야상|정복|예복|전투복|근무복|셔츠|파카|코트|조끼|우의|작업복|위장복|특수복|훈련복|체육복'),
]
def ksub(title, known):
    if known: return known
    for name, pat in KRULES:
        if re.search(pat, title): return name
    return '장비'

def main():
    db = json.load(open(os.path.join(DATA, 'posts.json'), encoding='utf-8'))
    tr = json.load(open(os.path.join(DATA, 'tr.json'), encoding='utf-8')) if os.path.exists(os.path.join(DATA, 'tr.json')) else {}
    known = json.load(open(os.path.join(DATA, 'korean_sub.json'), encoding='utf-8')) if os.path.exists(os.path.join(DATA, 'korean_sub.json')) else {}
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, 'p'))
    rows = []
    for pid, d in sorted(db.items(), key=lambda kv: -int(kv[0])):
        k = CATNO.get(str(d['cat']))
        if not k: continue  # 홈페이지에 없는 카테고리
        s = short(d['title']); t = tr.get(s, {})
        sub = ksub(s, known.get(pid)) if k == 'KOREANITEM' else ''
        thumb = 1 if os.path.exists(os.path.join(THUMBS, pid + '.jpg')) else 0
        rows.append([pid, s, t.get('en', ''), t.get('ja', ''), d['date'], k, 1 if is_sold(d['title']) else 0, thumb, sub])
        strings = {s, d['title']} | {x for b in d['b'] for x in (b.get('l') or [])} | {b['t'] for b in d['b'] if b.get('t')}
        json.dump({'title': d['title'], 'b': d['b'], 'tr': {x: tr[x] for x in strings if x in tr}},
                  open(os.path.join(OUT, 'p', pid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    cats = {k: {'name': v[0], 'nameEn': v[4] if len(v) > 4 else v[0], 'sub': {'ko': v[1], 'en': v[2], 'ja': v[3]}} for k, v in CATS.items()}
    built = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
    json.dump({'built': built, 'cats': cats, 'posts': rows}, open(os.path.join(OUT, 'index.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(f'홈페이지 데이터: 글 {len(rows)}개 · 작은 사진 {sum(r[7] for r in rows)}개 · 제목 번역 {sum(1 for r in rows if r[2])}개')

if __name__ == '__main__': main()
