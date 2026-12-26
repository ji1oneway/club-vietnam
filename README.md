# CLUB_VIETNAM 홈페이지

네이버 블로그 [club_vietnam](https://blog.naver.com/club_vietnam)과 자동으로 연동되는 홈페이지입니다.

## 어떻게 돌아가나요?

GitHub Actions가 **30분마다** 아래 순서로 자동 실행됩니다. 컴퓨터를 켜 둘 필요가 없습니다.

1. `scripts/crawl.py`: 블로그 새 글과 제목이 바뀐 글(판매완료 등)을 가져와 `data/posts.json`에 저장
2. `scripts/thumbs.py`: 목록용 작은 사진을 `site/thumbs/`에 저장
3. `scripts/translate.py`: 새 제목·본문을 Google Gemini 무료 API로 영어·일본어 번역 (`data/tr.json`)
4. `scripts/build.py`: 홈페이지가 읽는 `site/data/`를 만들고 GitHub Pages에 올림

## 아버님이 블로그에서 지키실 것

- 팔린 물건은 제목 앞에 **판매완료**를 붙이기 → 홈페이지에 SOLD로 표시 (6시간 안에 반영)
- 카테고리는 블로그 카테고리 그대로 홈페이지에 들어갑니다

## 손으로 바로 업데이트하려면

저장소의 **Actions → 블로그 자동 업데이트 → Run workflow**를 누르세요.

## 번역 고치기

`data/tr.json`에서 해당 문장의 `en`/`ja`를 고치면 다음 업데이트 때 반영됩니다.
