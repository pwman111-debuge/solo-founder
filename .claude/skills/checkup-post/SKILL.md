---
name: checkup-post
description: 검진 해석 블로그(checkupdoctor.tistory.com)에 글 1편을 작성·발행하고 쿠팡파트너스 링크 삽입, 스레드·링크드인 공유까지 Claude in Chrome으로 처리한다. 황원장님이 "블로그 글 작성하자", "검진 글 써줘", "/checkup-post" 등을 말할 때 사용.
---

# 검진 해석 블로그 발행 (Claude in Chrome)

대상: https://checkupdoctor.tistory.com (황원장의 검진 결과 해석실)
작업 폴더(절대경로): `C:\Users\hwang\OneDrive\바탕 화면\내과황원장\checkup-blog\` (keywords.csv, post_log.csv, template.html, drafts/) — 어느 폴더에서 실행하든 이 경로를 사용

모든 브라우저 작업은 **Claude in Chrome**(`mcp__claude-in-chrome__*`)으로 한다. Python/Playwright 파이프라인(`tistory-automation/`)은 doctorhwang 전용이며 여기서 쓰지 않는다.

## 0. 브라우저 준비
1. ToolSearch 한 번으로 로드: `tabs_context_mcp, tabs_create_mcp, navigate, computer, find, read_page, get_page_text, javascript_tool, browser_batch, tabs_close_mcp`
2. `tabs_context_mcp(createIfEmpty:true)` 호출.
3. **크롬 확장이 연결되지 않으면**("Browser extension is not connected"): 전역 설치된 agent-desktop CLI로 크롬을 띄운다 →
   `agent-desktop launch "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe" --activate` → 약 8초 후 `list_connected_browsers`로 연결 확인 → Claude in Chrome으로 계속. (크롬 재실행 시 티스토리 카카오 로그인이 풀릴 수 있음 → 원장님께 로그인 요청)
4. 로그인 화면(티스토리·쿠팡·스레드·링크드인)이 나오면 비밀번호 입력/로그인 클릭은 하지 않는다. 황원장님께 직접 로그인 요청 후 대기. 캡차도 황원장님 몫.

## 1. 키워드 선택
- `checkup-blog/keywords.csv`에서 `used=False` 첫 행 (황원장님이 키워드 지정 시 그것 사용).
- 하루 1편 원칙. 대량 발행 금지 (doctorhwang이 구글·네이버 유입 0인 교훈).

## 2. 글 작성 (Claude 본인이 직접 작성)
- `template.html` 구조를 따라 HTML로 작성, `checkup-blog/drafts/YYYYMMDD_키워드.html`에 저장.
- 분량 2,500~3,500자. 의사 1인칭, "안녕하세요, 내과 전문의 황원장입니다."
- **수치 구간별 해석 표 필수.** 기준치는 학회 가이드라인·국민건강보험공단 판정기준 등 공식 출처로 확인(WebSearch)하고 출처 명시. 불확실한 수치는 쓰지 말 것.
- 제목: 실제 검색어 + 수치/상황 포함. 예) "간수치 ALT 65, 지방간일까? 구간별로 정리했습니다". '내과 의사가 알려주는' 문구 금지, 매번 다른 패턴.
- **doctorhwang 유입 카드 필수(2026-12-13 원장님 결정)**: template.html의 "다음 단계" 카드(원인 섹션 뒤, 진료실 질문 앞)에 keywords.csv `dh_url1/dh_title1/dh_url2/dh_title2`를 넣는다. 비어 있으면 doctorhwang에서 관리법 글을 찾아 `map_doctorhwang.py`의 MAP에 slug 접두어를 추가하고 `python -E -P checkup-blog/map_doctorhwang.py` 재실행(키워드 추가 시에도 실행). 끝내 없으면 카드 생략.
- 하단 "함께 읽으면 좋은 글"은 checkupdoctor 내부 관련 글 1개(체류시간용).
- 블로그 전체 유입 장치(이미 설치, 건드리지 말 것): 상단 메뉴 "내과 황원장 블로그 ↗", 사이드바1 HTML 배너, 블로그 소개 페이지 "함께 운영하는 블로그" 섹션. 효과 측정은 doctorhwang 통계 > 유입경로.
- SNS 요약문도 같이 작성 (스레드용 300자 이내, 해시태그 3개).

## 3. 쿠팡파트너스 카드 — 중간 1개 + 하단 1개 (OpenAPI, doctorhwang 방식, 2026-12-19 원장님 결정)
초안은 template.html 그대로 쓰되 `<!-- COUPANG_MID -->`(구간표 바로 뒤), `<!-- COUPANG_BOTTOM -->` 표식을 남겨 두고 저장 → 아래 실행으로 카드 2개가 자동으로 들어간다 (브라우저 불필요):
```
python -E -P checkup-blog/coupang_cards.py drafts/<초안>.html "<coupang_query>" ["<대체 검색어>"]
```
- 쿠팡 OpenAPI(키는 `tistory-automation/.env`)로 검색 → 상품명에 검색어가 들어간 상품만, 이름 중복 제거 → 서로 다른 2개를 중간·하단에 배치. 카드에 가격 표시.
- 의료기기(혈압계·혈당계)는 엉뚱한 상품만 나오므로 그때는 대체 검색어로 넘어간다 → 대체 검색어를 꼭 같이 준다 (예: 혈압→"저염 소금", 혈당→"잡곡", 요산→"대용량 물병", 신장→"저염 간장"). 출력된 상품 2개가 글 주제에 맞는지 확인하고, 아니면 검색어를 바꿔 다시 실행.
- 상품이 1개뿐이면 같은 상품이 두 번 들어가니 대체 검색어로 다시 실행해 서로 다른 2개를 맞춘다.
- **고지 문구는 글 맨 위(필수) + 중간 카드 위(작게) + 하단 카드 위** (쿠팡 요구 문구: "이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.").
- API가 막히면(키 오류 등) 예전 방식으로 대체: partners.coupang.com `#affiliate/ws/link/0/<검색어>` → `.product-item .btn-generate-link` 클릭 → 단축 URL을 읽어 카드 HTML을 직접 넣는다.

## 4. 자체 검수 후 바로 발행 (원장님 검수 없음 — 2026-12-12 원장님 결정)
원장님은 완전 자동화를 원하며 발행·SNS 공유를 사전 승인했다. 묻지 말고 진행하되, 발행 전 아래를 스스로 점검한다:
- 표의 모든 기준치가 공식 출처와 일치하는가 (WebSearch로 재확인, 불확실하면 그 행 삭제)
- 약 이름·용량·진단 단정 표현이 없는가 ("~일 수 있습니다", "진료로 확인" 형태 유지)
- 쿠팡 고지 문구, 면책 문구, 쿠팡 카드 2개(중간·하단)와 링크 동작 여부, 초안에 `COUPANG_` 표식이 남아 있지 않은지
- 제목에 키워드 포함, 본문 2,500자 이상
하나라도 실패하면 고쳐서 재점검. 고칠 수 없으면 그 편은 발행하지 말고 보고.

## 5. 티스토리 발행 (Chrome)
1. https://checkupdoctor.tistory.com/manage/newpost/ 로 이동. "이어서 작성" 팝업이 뜨면 새 글로 진행(취소).
2. 제목: `#post-title-inp` 클릭 후 입력.
3. 본문: `javascript_tool`로
   ```js
   const ed = tinymce.activeEditor; ed.setContent(HTML); ed.save(); ed.getContent().length
   ```
   반환 길이가 원본의 60% 이상인지 확인 (미달 시 재시도).
4. 카테고리 선택 — keywords.csv `group` → 카테고리: 간→간수치, 지질→콜레스테롤·중성지방, 혈당→혈당·당화혈색소, 신장→신장·요산, 소변→소변검사, 갑상선→갑상선, 빈혈/혈액→빈혈·혈액검사, 혈압/체성분/영양/감염/심장→혈압·비만(또는 가장 가까운 것), 내시경→내시경, 초음파/영상→초음파·영상검사, 골밀도→골밀도, 암표지자→암표지자, 총론→검진 결과지 보는 법.
5. 태그: 키워드 관련 5~8개.
6. "완료"(`#publish-layer-btn`) → 발행 레이어 기본값이 **비공개**이므로 반드시 "공개" 라디오 클릭 → **대표이미지 업로드** → "공개 발행" 클릭.
   - **대표이미지 필수(2026-12-13 원장님 지시)**: 없으면 스레드·링크드인 미리보기가 티스토리 'T' 로고로 나옴. 발행 전에 `python -E -P checkup-blog/make_thumb.py t_<영문키>.jpg "<제목 1줄>" "<제목 2줄>" "<카테고리>"` 로 1200x630 썸네일 생성(배경 assets/og_base.jpg = 원장님 제공 사진, 디자인 자유) → 발행 레이어에서 `find "대표이미지 file input"` → `file_upload`로 `checkup-blog/assets/thumbs/t_*.jpg` 업로드 → 우측 미리보기에 이미지 뜨는지 확인. 발행 후 글 페이지 `og:image`가 kakaocdn/daumcdn 이미지인지 확인.
   - 제목은 `#post-title-inp`(textarea)에 native value setter + input 이벤트로 넣으면 안정적.
   - 카테고리: 좌상단 "카테고리" 드롭다운 클릭 후 항목 클릭. 태그: `태그입력` 칸에 입력 후 Enter 반복.
7. 블로그 홈(https://checkupdoctor.tistory.com/)에서 `/entry/` 링크를 읽어 실제 URL 확인 (슬러그에 '·' 등 특수문자가 남으므로 추측 금지). SNS에는 퍼센트 인코딩된 URL 사용.

## 5-1. 구글 색인 요청 (Chrome)
- https://search.google.com/search-console 상단 검색창에 새 글 URL(퍼센트 인코딩) 입력 → Enter → "색인 생성 요청" → 1~2분 대기 → "색인 생성 요청됨" 확인. (속성·사이트맵은 2026-12-12 등록 완료)

## 6. SNS 공유 (Chrome)
- **스레드**(**@hwanghongseock 계정으로만** — 2026-12-12 원장님 지시. 작성 모달 상단 계정명이 hwanghongseock인지 먼저 확인하고, plenet2026 등 다른 계정이면 게시하지 말고 원장님께 계정 전환 요청): https://www.threads.com/ → 상단 작성칸 클릭 → 모달 입력창에 요약문 + 글 URL 입력 → 링크 미리보기가 붙으며 "게시" 버튼 위치가 아래로 이동하니 스크린샷으로 위치 재확인 후 클릭 → 프로필에서 게시 확인.
  - **셀프 답글(2026-12-13)**: 게시 후 해당 스레드 페이지 → 하단 "hwanghongseock님에게 답글 남기기..." 클릭 → `수치를 확인하셨다면 다음은 관리법입니다. <한 줄 요약>은 여기 정리했어요 👉 <dh_url1>` 를 **한 줄로** 입력(**줄바꿈 금지 — 인라인 답글창은 Enter가 곧 게시라 링크가 잘림**) → 우하단 ↑ 버튼 클릭 → "게시되었습니다" 확인. dh_url1 없으면 생략. 링크드인은 링크 1개 유지(답글 없음).
- **링크드인**: https://www.linkedin.com/feed/ → "글 올리기" → 모달의 "생각 나누기" 문구 위치를 **직접 클릭해야** 입력됨(포커스 없이 type하면 무시됨) → 요약문 + `🔗 글 URL` + 해시태그 → "게시물" → 하단 "올렸습니다" 토스트 확인. **토스트 뜨기 전에 다른 페이지로 이동하면 게시가 취소됨**(2026-12-13) → 6초 이상 대기 후 이동, 여러 편이면 마지막에 `/in/me/recent-activity/all/`에서 전부 올라갔는지 확인.
- 게시 전 입력 내용 스크린샷 확인. 실패하면 해당 채널 ✗ 기록 후 계속.

## 6-1. 쿠팡 최종승인용 스크린샷 (새 사이트 첫 글일 때만)
- 글 상단(고지 문구) 스크린샷 + 쿠팡 카드 부분 스크린샷을 PIL로 세로로 붙이고 사이에 ⋮ 표시 → `checkup-blog/screenshots/`에 저장 → 쿠팡파트너스 내 정보(#affiliate/profile)에서 해당 사이트 행의 file input에 업로드. 약관 확인 체크·저장은 원장님 확인 후.

## 7. 기록·마무리
- `post_log.csv`에 한 줄 추가: date,keyword,title,post_url,coupang_url,threads(✓/✗),linkedin(✓/✗)
- `keywords.csv` 해당 행 used=True.
- 사용한 탭 닫기. `C:\Users\hwang\OneDrive\바탕 화면\내과황원장` 에서 git commit → push (`solo-founder` repo).
- 황원장님께 발행 URL과 채널별 결과를 2~3줄로 보고 (발행 후 보고, 사전 확인 없음).

## 8. 애드센스 승인 준비 (2026-12-13 착수)
완료: 블로그 소개·개인정보처리방침(구글 쿠키 광고 고지 포함) 페이지 + 상단 메뉴 연결, 구글·네이버 서치콘솔 등록. 원본: `checkup-blog/pages/`.
- 메뉴에 페이지를 걸 때는 "직접 입력" 금지(http://https// 로 깨짐) → 유형 드롭다운 **"페이지"** 선택.
- 매 발행 후 post_log.csv 행 수를 세어 보고에 "애드센스 진행률 N/20" 한 줄 추가.
- **신청 조건(모두 충족 시 원장님께 신청 제안)**: 공개 글 20편 이상 · 첫 글 후 4주 이상 경과 · 서치콘솔 색인된 페이지 10개 이상.
- 신청 방법: doctorhwang과 같은 애드센스 계정(1인 1계정)에 사이트 추가. 티스토리 관리 > 수익 > 애드센스 연동(구글 로그인은 원장님) → 애드센스 '사이트'에 checkupdoctor.tistory.com 추가 → 심사 대기.
- 심사 중에도 하루 1편 유지, 글 삭제·대량 발행 금지.

## 주의
- 한국어 파일은 PowerShell Set-Content 금지 → Write/Edit 도구 사용.
- 쿠팡 고지 문구 누락 금지 (공정위 표시광고 지침).
- 애드센스는 블로그 글 20~30편 쌓인 뒤 신청 (doctorhwang과 같은 애드센스 계정에 사이트 추가).
