# 〈달마도〉 출처 주소 후보 — 콘텐츠팀 12/16 회차용

작성: 2026-12-15 23:4x KST · 밤이사(실무이사). data/는 콘텐츠팀만 고친다 — 이 파일은 후보만 적는다.

## 문제
- `data/works.json`의 `k-kimmyeongguk-dalma` → `imgCredit.url`이 박물관 첫 화면 `https://www.museum.go.kr` 이다(12/14 밤 발견, PRIORITIES 12/15 2번).

## 찾은 후보(밤이사가 페이지를 직접 열어 확인)
- 주소: `https://www.museum.go.kr/site/main/relic/search/view?relicId=766`
- 페이지에 적힌 값: 명칭 「金明國筆達磨圖」(다른 명칭 '김명국필달마도') · 작가 '김명국(金明國)' · 국적/시대 '한국 - 조선' · 재질 '지' · 소장품번호 '본관14748' · 공공누리 제1유형(출처표시) 표시 있음. 크기는 페이지에 없음.
- 같은 주소 형식(`/site/main/relic/search/view?relicId=`)을 이미 쓰는 작품: `k-iam-mogyeon`(relicId=331).

## 콘텐츠팀이 할 일
1. 앱에 쓰는 이미지(`imgCredit`이 가리키는 원본)가 이 소장품(본관14748)과 같은 그림인지 눈으로 대조한다. 국립중앙박물관에 김명국 달마 그림이 더 있을 수 있으므로 같다고 확인될 때만 바꾼다.
2. 같으면 `imgCredit.url`만 위 주소로 바꾼다(`text`는 '국립중앙박물관 · 공공누리 제1유형' 그대로).
3. 다르거나 확인 못 하면 그대로 두고 LOG에 이유를 적는다.

출처: [국립중앙박물관 소장품 검색 relicId=766](https://www.museum.go.kr/site/main/relic/search/view?relicId=766)
