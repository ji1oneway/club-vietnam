// CLUB_VIETNAM 홈페이지: data/ 폴더의 블로그 데이터를 읽어 화면을 그립니다.
// 데이터는 GitHub Actions가 30분마다 블로그에서 새로 가져와 갱신합니다.
(function () {
  'use strict';
  const IG = 'https://www.instagram.com/club.vietnam_official/';
  const BLOG = 'https://blog.naver.com/club_vietnam';
  const MAIN_CATS = ['MILITARYITEM', 'KOREANITEM', 'MILITARYCLOTH', 'HEADGEAR', 'MILITARYRADIO', 'SPECIALITEM', 'MILITARYPATCH', 'AIRSOFT/MODEL', 'FOOTWEAR', 'SPECIALPATCH'];
  const ALL_CATS = MAIN_CATS.concat(['COLLECTION', 'BOARD']);
  const NON_ITEM = ['COLLECTION', 'BOARD'];
  const ROWS = ['MILITARYITEM', 'KOREANITEM', 'MILITARYCLOTH'];
  const KSUBS = [['군복', 'Uniforms', '軍服'], ['장비', 'Field gear', '装備'], ['휘장·뱃지', 'Insignia & badges', '徽章・バッジ'], ['모자·헬멧', 'Headgear', '帽子・ヘルメット'], ['사진·문서·기록', 'Photos & papers', '写真・文書'], ['신발', 'Footwear', '靴']];
  const PER = 24;

  const UI = {
    ko: { search: '품명·모델명 검색', ask: '문자 문의', s1: '영업 시작', s2: '블로그에 남긴 기록', s3: '베트남전 리인액트 주최', cta1: '최근 입고 보기 ↓', cta2: '블로그 바로가기 →',
      h: '전장의 물건엔,\n이야기가 남는다.', p: 'CLUB_VIETNAM은 1995년부터 군장을 판매해 왔고, \n 베트남전 리인액트 행사 DREAM MAKER와 밀리터리 행사를 직접 열어 왔습니다.\n국내외에서 찾은 실물을 정확한 설명으로 소개합니다.',
      today: '최근 입고', todaySub: (n) => `최근 7일 블로그 새 글 ${n}건`, viewAll: '전체 보기 →', all: (n) => `${n}개 전체 보기 →`, avail: '판매중', sold: 'SOLD OUT · 판매완료', allCats: 'ALL CATEGORIES', catSub: '블로그 분류 그대로',
      back: '← 목록으로', home: '← 홈으로', cnt: (n) => `전체 ${n}개`, fAll: '전체', fAvail: '판매중', fSold: '판매완료', prev: '← 이전', next: '다음 →',
      res: (q) => `‘${q}’ 검색 결과`, allc: '전체 카테고리', none: '검색 결과가 없어요. 다른 단어로 찾아보세요.', photos: (n) => `사진 ${n}장`,
      inqT: '문자로 문의하기', inqB: '010-4597-8853\n아침 9시 ~ 오후 8시 사이에만 문자 주세요.', inqS: '판매완료된 물건입니다', inqSB: '비슷한 물건을 찾으시면 문자로 문의해 주세요.\n010-4597-8853 · 09:00–20:00',
      vid: '동영상은 블로그 원문에서 볼 수 있어요.', vidLink: '블로그에서 보기 →', note: '블로그 글의 사진과 설명을 순서대로 자동으로 가져온 내용입니다.', loading: '불러오는 중…', fail: '글을 불러오지 못했어요. 잠시 후 다시 시도해 주세요.',
      f1: '1995년부터 모아 온 실물 군용 빈티지.\n모든 사진은 직접 촬영합니다.', f2h: '문자 문의', f2: '010-4597-8853 · 09:00–20:00\n가격·재고는 문자로만 안내합니다.', f3h: '배송', f3: '우체국 택배만 이용 · 예약·문화상품권 불가\n사진 무단 사용 시 민·형사상 책임을 묻습니다.', upd: (d) => `블로그와 자동 연동 · 마지막 갱신 ${d}`, sub: '세부 분류' },
    en: { search: 'Search items or models', ask: 'Inquire', s1: 'Collecting since', s2: 'Archived blog posts', s3: 'Vietnam War reenactment host', cta1: 'See new arrivals ↓', cta2: 'Visit our blog →',
      h: 'Original military gear,\nchosen by people who wear it', p: 'CLUB_VIETNAM has collected since 1995 and hosts the DREAM MAKER Vietnam War reenactment and military camping events. We source originals abroad and list each with its production year and measurements.',
      today: 'New arrivals', todaySub: (n) => `${n} new blog posts in the last 7 days`, viewAll: 'View all →', all: (n) => `${n} items · view all →`, avail: 'AVAILABLE', sold: 'SOLD OUT', allCats: 'ALL CATEGORIES', catSub: 'Same categories as our blog',
      back: '← Back', home: '← Home', cnt: (n) => `${n} posts`, fAll: 'All', fAvail: 'Available', fSold: 'Sold', prev: '← Prev', next: 'Next →',
      res: (q) => `Results for “${q}”`, allc: 'All categories', none: 'No results. Try another word.', photos: (n) => `${n} photos`,
      inqT: 'How to inquire', inqB: 'Overseas: Instagram DM @club.vietnam_official or [email]', inqS: 'This item has been sold', inqSB: 'Looking for something similar?\nInstagram DM @club.vietnam_official',
      vid: 'Video is available in the original blog post.', vidLink: 'Open the blog post →', note: 'Photos and text imported in order from the blog post; text machine-translated from Korean.', loading: 'Loading…', fail: 'Could not load this post. Please try again later.',
      f1: 'Original military vintage, collected since 1995.\nEvery photo is our own.', f2h: 'Inquiries', f2: 'Overseas: Instagram DM or [email]\nPrices and stock on request only.', f3h: 'Shipping', f3: 'Korea Post (overseas shipping: [TBD])', upd: (d) => `Synced with our blog · last update ${d}`, sub: 'Subcategory' },
    ja: { search: '品名・モデル名で検索', ask: 'お問い合わせ', s1: '収集開始', s2: 'ブログの記録', s3: 'ベトナム戦争リエナクト主催', cta1: '最近の入荷を見る ↓', cta2: 'ブログへ →',
      h: '自ら着て再現してきた者が\n選ぶ実物ミリタリー', p: 'CLUB_VIETNAMは1995年から収集を続け、ベトナム戦争リエナクト「DREAM MAKER」やミリタリーキャンプを主催してきました。海外で見つけた実物だけを、製造年と実寸を添えてご紹介します。',
      today: '最近の入荷', todaySub: (n) => `直近7日間のブログ新着 ${n}件`, viewAll: 'すべて見る →', all: (n) => `${n}件 すべて見る →`, avail: '販売中', sold: 'SOLD OUT · 売約済み', allCats: 'ALL CATEGORIES', catSub: 'ブログと同じ分類',
      back: '← 一覧へ', home: '← ホームへ', cnt: (n) => `全${n}件`, fAll: 'すべて', fAvail: '販売中', fSold: '売約済み', prev: '← 前へ', next: '次へ →',
      res: (q) => `「${q}」の検索結果`, allc: '全カテゴリー', none: '該当する商品がありません。別の言葉でお試しください。', photos: (n) => `写真 ${n}枚`,
      inqT: 'お問い合わせ方法', inqB: '海外の方: Instagram DM @club.vietnam_official または [メール]', inqS: '売約済みの商品です', inqSB: '似た商品をお探しの方はお問い合わせください。\nInstagram DM @club.vietnam_official',
      vid: '動画はブログの元記事でご覧いただけます。', vidLink: 'ブログで見る →', note: 'ブログ記事の写真と説明を順番どおりに取り込み、韓国語から自動翻訳しています。', loading: '読み込み中…', fail: '記事を読み込めませんでした。しばらくしてからお試しください。',
      f1: '1995年から集めてきた実物ミリタリーヴィンテージ。\n写真はすべて自社撮影です。', f2h: 'お問い合わせ', f2: '海外の方: Instagram DM または [メール]\n価格・在庫はお問い合わせのみ。', f3h: '配送', f3: '韓国郵便（海外発送: [未定]）', upd: (d) => `ブログと自動連携 · 最終更新 ${d}`, sub: 'サブカテゴリー' }
  };

  let L = localStorage.getItem('lang') || ((navigator.language || 'ko').startsWith('ja') ? 'ja' : (navigator.language || 'ko').startsWith('ko') ? 'ko' : 'en');
  if (!UI[L]) L = 'ko';
  let D = null; // index data
  const T = () => UI[L];
  const LI = { ko: 1, en: 2, ja: 3 };
  const PHONE = '010-4597-8853';
  const tel = (h) => h.split(PHONE).join(`<a class="phone" href="sms:${PHONE.replace(/-/g, '')}">${PHONE}</a>`);
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const $ = (id) => document.getElementById(id);
  // 게시글 행: [id, 한국어 제목, 영어, 일본어, 날짜, 카테고리, 판매완료(0/1), 작은사진(0/1), 세부분류]
  const title = (r) => (L === 'ko' ? r[1] : r[LI[L]] || r[1]);
  const thumb = (r) => (r[7] ? `thumbs/${r[0]}.jpg` : '');
  const catName = (k) => (D.cats[k] ? (L === 'ko' ? D.cats[k].name : D.cats[k].nameEn || D.cats[k].name) : k);
  const catSub = (k) => (D.cats[k] ? D.cats[k].sub[L] || D.cats[k].sub.ko : '');
  const ksub = (ko) => { const s = KSUBS.find((x) => x[0] === ko); return s ? s[{ ko: 0, en: 1, ja: 2 }[L]] : ko; };
  const isItem = (k) => !NON_ITEM.includes(k);
  const shortDate = (d) => d.replace(/\.\s*$/, '');

  function card(r) {
    const item = isItem(r[5]);
    const band = !item ? catName(r[5]) : r[6] ? T().sold : T().avail;
    const cls = 'card' + (r[6] && item ? ' sold' : '') + (!item ? ' plain' : '');
    const bg = thumb(r) ? ` style="background-image:url('${thumb(r)}')"` : '';
    return `<a class="${cls}" href="#/p/${r[0]}"><div class="pic" role="img" aria-label="${esc(title(r))}"${bg}></div><div class="band">${esc(band)}</div><div class="nm">${esc(title(r))}</div><div class="dt">${esc(shortDate(r[4]))}</div></a>`;
  }

  function chrome() {
    document.documentElement.lang = L;
    $('q').placeholder = T().search; $('q').setAttribute('aria-label', T().search);
    $('ask').textContent = T().ask;
    document.querySelectorAll('.langs button').forEach((b) => b.setAttribute('aria-pressed', b.dataset.lang === L ? 'true' : 'false'));
    const cur = (location.hash.match(/^#\/c\/([^?/]+)/) || [])[1];
    $('catnav').innerHTML = MAIN_CATS.map((k) => `<a href="#/c/${encodeURIComponent(k)}"${cur && decodeURIComponent(cur) === k ? ' aria-current="page"' : ''}>${esc(D ? catName(k) : k)}</a>`).join('');
    const upd = D ? new Date(D.built).toLocaleString(L === 'ko' ? 'ko-KR' : L === 'ja' ? 'ja-JP' : 'en-US', { dateStyle: 'medium', timeStyle: 'short' }) : '';
    $('foot').innerHTML = `<div><span class="logo-main">CLUB_VIETNAM</span><p>${esc(T().f1)}</p></div>
      <div><h3>${esc(T().f2h)}</h3><p>${tel(esc(T().f2))}</p></div>
      <div><h3>${esc(T().f3h)}</h3><p>${esc(T().f3)}\nInstagram <a href="${IG}" target="_blank" rel="noopener">@club.vietnam_official</a>\nBlog <a href="${BLOG}" target="_blank" rel="noopener">blog.naver.com/club_vietnam</a></p></div>
      <div class="upd">${esc(D ? T().upd(upd) : '')}</div>`;
  }

  function home() {
    const P = D.posts;
    const items = P.filter((r) => isItem(r[5]));
    const weekAgo = Date.now() - 7 * 864e5;
    const parseD = (s) => { const m = s.match(/(\d{4})\.\s*(\d+)\.\s*(\d+)/); return m ? new Date(+m[1], +m[2] - 1, +m[3]).getTime() : Date.now(); };
    const recent = P.filter((r) => parseD(r[4]) >= weekAgo).length;
    const mos = items.slice(0, 5).map((r, i) => `<a href="#/p/${r[0]}" class="${r[6] ? 'sold' : ''}" style="background-image:url('${thumb(r)}')" aria-label="${esc(title(r))}"><span class="cap">${i === 0 ? `<small>${esc(catName(r[5]))} · ${esc(shortDate(r[4]))}</small>` : ''}${esc(title(r))}</span></a>`).join('');
    const row = (k) => {
      const list = P.filter((r) => r[5] === k);
      const subs = k === 'KOREANITEM' ? `<nav class="subs" aria-label="${esc(T().sub)}">${KSUBS.map((s) => `<a href="#/c/KOREANITEM?sub=${encodeURIComponent(s[0])}">${esc(ksub(s[0]))}<span>${list.filter((r) => r[8] === s[0]).length}</span></a>`).join('')}</nav>` : '';
      return `<section class="sec wrap"><div class="sec-head"><h2>${esc(catName(k))} <small>${esc(catSub(k))}</small></h2><a href="#/c/${encodeURIComponent(k)}">${esc(T().all(list.length))}</a></div>${subs}<div class="grid">${list.slice(0, 4).map(card).join('')}</div></section>`;
    };
    const cats = ALL_CATS.map((k) => `<a href="#/c/${encodeURIComponent(k)}"><div><b>${esc(catName(k))}</b><small>${esc(catSub(k))}</small></div><span>${P.filter((r) => r[5] === k).length}</span></a>`).join('');
    return `<section class="hero"><div class="hero-pic" role="img" aria-label="Military helmet, radio and boots"></div><div class="wrap"><div class="hero-text">
        <h1>${esc(T().h)}</h1><p>${esc(T().p)}</p>
        <div class="stats"><div><b>1995</b><span>${esc(T().s1)}</span></div><div><b>${P.length.toLocaleString()}</b><span>${esc(T().s2)}</span></div><div><b>DREAM MAKER</b><span>${esc(T().s3)}</span></div></div>
        <div class="ctas"><a class="btn fill" href="#new">${esc(T().cta1)}</a><a class="btn" href="${BLOG}" target="_blank" rel="noopener">${esc(T().cta2)}</a></div>
      </div></div></section>
      <section class="sec wrap" id="new"><div class="sec-head"><h2>${esc(T().today)} <small>${esc(T().todaySub(recent))}</small></h2></div><div class="mosaic">${mos}</div></section>
      ${ROWS.map(row).join('')}
      <section class="sec wrap"><div class="sec-head"><h2>${esc(T().allCats)} <small>${esc(T().catSub)}</small></h2></div><div class="cats">${cats}</div></section>`;
  }

  function listPage(rows, opt) {
    const qs = opt.qs;
    const item = opt.item;
    const sf = item ? qs.get('s') || 'all' : 'all';
    const sub = opt.subs ? qs.get('sub') || '' : '';
    let base = rows;
    if (sub) base = base.filter((r) => r[8] === sub);
    const list = base.filter((r) => sf === 'all' || (sf === 'sold' ? r[6] : !r[6]));
    const np = Math.max(1, Math.ceil(list.length / PER));
    const pg = Math.min(Math.max(1, +qs.get('p') || 1), np);
    const link = (o) => { const q = new URLSearchParams(qs); Object.entries(o).forEach(([k, v]) => (v ? q.set(k, v) : q.delete(k))); const s = q.toString(); return opt.path + (s ? '?' + s : ''); };
    const chips = item ? [['all', T().fAll, base.length], ['avail', T().fAvail, base.filter((r) => !r[6]).length], ['sold', T().fSold, base.filter((r) => r[6]).length]]
      .map(([k, lab, n]) => `<a href="${link({ s: k === 'all' ? '' : k, p: '' })}" aria-pressed="${sf === k}">${esc(lab)} ${n}</a>`).join('') : '';
    const subChips = opt.subs ? `<nav class="subs" aria-label="${esc(T().sub)}"><a href="${link({ sub: '', p: '' })}" aria-current="${!sub}">${esc(T().fAll)}<span>${rows.length}</span></a>${KSUBS.map((s) => `<a href="${link({ sub: s[0], p: '' })}" aria-current="${sub === s[0]}">${esc(ksub(s[0]))}<span>${rows.filter((r) => r[8] === s[0]).length}</span></a>`).join('')}</nav>` : '';
    const lo = Math.max(1, Math.min(pg - 3, np - 6)), hi = Math.min(np, lo + 6);
    let pager = `<a href="${link({ p: pg - 1 > 1 ? String(pg - 1) : '' })}" class="${pg <= 1 ? 'off' : ''}">${esc(T().prev)}</a>`;
    for (let i = lo; i <= hi; i++) pager += `<a href="${link({ p: i > 1 ? String(i) : '' })}"${i === pg ? ' aria-current="page"' : ''}>${i}</a>`;
    pager += `<a href="${link({ p: String(pg + 1) })}" class="${pg >= np ? 'off' : ''}">${esc(T().next)}</a>`;
    const grid = list.length ? `<div class="grid">${list.slice((pg - 1) * PER, pg * PER).map(card).join('')}</div>${np > 1 ? `<nav class="pager">${pager}</nav>` : ''}` : `<p class="empty">${esc(T().none)}</p>`;
    return `<section class="page wrap"><div class="crumb"><a class="back" href="#/">${esc(T().home)}</a><span>HOME › <b>${esc(opt.name)}</b></span></div>
      <div class="list-title"><h1>${esc(opt.name)} <small>${esc(opt.sub)}</small></h1><span>${esc(T().cnt(rows.length))}</span></div>
      ${subChips}${chips ? `<div class="chips" role="group">${chips}</div>` : ''}${grid}</section>`;
  }

  function search(q) {
    const s = q.trim().toLowerCase(), ns = s.replace(/\s+/g, '');
    const rows = D.posts.filter((r) => { const h = (r[1] + ' ' + (r[2] || '') + ' ' + (r[3] || '')).toLowerCase(); return h.includes(s) || h.replace(/\s+/g, '').includes(ns); });
    return listPage(rows, { qs: new URLSearchParams(location.hash.split('?')[1] || ''), item: true, path: '#/s/' + encodeURIComponent(q), name: T().res(q), sub: T().allc });
  }

  const POST_CACHE = {};
  function detail(id) {
    const r = D.posts.find((x) => x[0] === id);
    const shell = (inner) => `<section class="page wrap"><div class="crumb"><a class="back" href="javascript:history.length>1?history.back():location.assign('#/')">${esc(T().back)}</a><span>HOME › ${r ? `<a href="#/c/${encodeURIComponent(r[5])}">${esc(catName(r[5]))}</a> › ` : ''}<b>${r ? esc(title(r)) : ''}</b></span></div>${inner}</section>`;
    const draw = (p) => {
      const tr = (s) => (L === 'ko' || !s ? s : (p.tr && p.tr[s] && p.tr[s][L]) || s);
      let photos = 0;
      const flow = p.b.map((b) => {
        if (b.k === 'img') { photos += b.u.length; return b.u.map((u) => `<img loading="lazy" src="${esc(u)}?type=w773" alt="${esc(title(r))}">`).join(''); }
        if (b.k === 'cap') return `<p class="imgcap">${esc(tr(b.t))}</p>`;
        if (b.k === 'txt') return `<div class="txt">${b.l.map((x) => `<p>${esc(tr(x))}</p>`).join('')}</div>`;
        if (b.k === 'vid') return `<div class="vid">${esc(T().vid)} <a href="${BLOG}/${id}" target="_blank" rel="noopener">${esc(T().vidLink)}</a></div>`;
        return '';
      }).join('');
      const item = isItem(r[5]), sold = item && r[6];
      return shell(`<div class="detail"><div class="flow">${flow}</div><aside class="side">
        <div class="meta">${esc(catName(r[5]))} · ${esc(shortDate(r[4]))}${photos ? ' · ' + esc(T().photos(photos)) : ''}</div>
        <h1>${esc(title(r))}</h1>
        ${item ? `<div class="stat${sold ? ' sold' : ''}">${esc(sold ? T().sold : T().avail)}</div>
        <div class="inq"><h2>${esc(sold ? T().inqS : T().inqT)}</h2><p>${tel(esc(sold ? T().inqSB : T().inqB))}</p></div>` : ''}
        <p class="note">${esc(T().note)}</p></aside></div>`);
    };
    if (!r) return shell(`<p class="empty">${esc(T().fail)}</p>`);
    if (POST_CACHE[id]) return draw(POST_CACHE[id]);
    fetch(`data/p/${id}.json`).then((x) => { if (!x.ok) throw 0; return x.json(); }).then((p) => { POST_CACHE[id] = p; if (location.hash === '#/p/' + id) render(); })
      .catch(() => { if (location.hash === '#/p/' + id) $('app').innerHTML = shell(`<p class="empty">${esc(T().fail)}</p>`); });
    return shell(`<p class="empty">${esc(T().loading)}</p>`);
  }

  let lastRoute = '';
  function render() {
    chrome();
    if (!D) return;
    const h = location.hash || '#/';
    const [path, query] = h.slice(1).split('?');
    const qs = new URLSearchParams(query || '');
    let html;
    const m = path.match(/^\/(c|s|p)\/(.+)$/);
    if (m && m[1] === 'c') {
      const k = decodeURIComponent(m[2]);
      html = listPage(D.posts.filter((r) => r[5] === k), { qs, item: isItem(k), subs: k === 'KOREANITEM', path: '#/c/' + encodeURIComponent(k), name: catName(k), sub: catSub(k) });
    } else if (m && m[1] === 's') { html = search(decodeURIComponent(m[2])); $('q').value = decodeURIComponent(m[2]); }
    else if (m && m[1] === 'p') html = detail(m[2]);
    else html = home();
    $('app').innerHTML = html;
    const route = path + (m && m[1] !== 'p' ? '' : '');
    if (route !== lastRoute || qs.get('p')) window.scrollTo(0, 0);
    lastRoute = route;
  }

  $('search-form').addEventListener('submit', (e) => { e.preventDefault(); const q = $('q').value.trim(); location.hash = q ? '#/s/' + encodeURIComponent(q) : '#/'; });
  let typing;
  $('q').addEventListener('input', () => { clearTimeout(typing); typing = setTimeout(() => { const q = $('q').value.trim(); if (q.length >= 2) location.replace('#/s/' + encodeURIComponent(q)); else if (!q && location.hash.startsWith('#/s/')) location.replace('#/'); }, 350); });
  document.querySelectorAll('.langs button').forEach((b) => b.addEventListener('click', () => { L = b.dataset.lang; localStorage.setItem('lang', L); render(); }));
  window.addEventListener('hashchange', () => { if (location.hash === '#new' || location.hash === '#contact') { const el = document.getElementById(location.hash.slice(1)); if (el) el.scrollIntoView({ behavior: 'smooth' }); history.replaceState(null, '', '#/'); return; } render(); });

  chrome();
  fetch('data/index.json').then((x) => x.json()).then((d) => { D = d; render(); }).catch(() => { $('app').innerHTML = '<p class="wrap empty">데이터를 불러오지 못했어요.</p>'; });
})();
