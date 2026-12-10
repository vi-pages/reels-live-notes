# -*- coding: utf-8 -*-
"""참여자 자료(전자책, 수강생 100만 릴스 분석, 레퍼런스 분석 AI, 반박 제거 AI, 세팅 매뉴얼)를
라이브 내용과 같은 수준에서 각 페이지의 알맞은 자리에 끼워 넣는다. build.py에서 exec.
프롬프트는 원문을 옮기지 않고 같은 흐름으로 직접 쓴 버전을 싣는다."""
import re as _re

def _tbl(head, rows, k=False):
    h = ''.join(f'<th>{x}</th>' for x in head)
    r = ''.join('<tr>' + ''.join(f'<td class="k">{c}</td>' if (k and i == 0) else f'<td>{c}</td>' for i, c in enumerate(row)) + '</tr>' for row in rows)
    return f'<div class="tbl-wrap"><table class="tbl"><tr>{h}</tr>{r}</table></div>'

def _idx(lst, sid): return [s[0] for s in lst].index(sid)
def _ins(lst, after_id, *items):
    i = _idx(lst, after_id)
    for n, it in enumerate(items):
        lst.insert(i + 1 + n, it)
def _mod(lst, sid, fn):
    i = _idx(lst, sid); a, b, c = lst[i]; lst[i] = (a, b, fn(c))
def _st(href, n): return f'<a href="{href}">STEP {n}</a>'

# ---- 내 답(워크시트) 칸: 이 브라우저에만 저장 ----
def wi(k, ph='', lab=''): return f'<input class="ws-in" data-ws="{k}" placeholder="{e(ph)}" aria-label="{e(lab or ph or "내 답")}">'
def wt(k, ph='', lab=''): return f'<textarea class="ws-ta" data-ws="{k}" placeholder="{e(ph)}" aria-label="{e(lab or ph or "내 답")}"></textarea>'
def wcard(title, inner):
    return (f'<div class="card ws-card"><div class="ws-head"><b>내 답 · {title}</b><button class="btn-s" type="button" data-ws-clear=".ws-card">지우기</button></div>'
            f'{inner}<p class="ws-note">적은 내용은 이 브라우저에만 저장됩니다.</p></div>')

OOPY = 'https://reels2026.oopy.io/'
OOPY_INDEX = OOPY + '20287f25-4e6c-8062-9348-fb8a10dd2d10'
def olink(name, views, pid):
    return f'<a class="ext" href="{OOPY}{pid}" target="_blank" rel="noopener">[{views}] {name} 수강생님</a>'

# (업종, 조회수, 계정, 분석 페이지 id, 소재, 첫 1초 틀, 함께 쓴 공식, 가져갈 한 가지)
STUDENTS = [
 ('맛집', '158만', '희야먹', '1fa87f25-4e6c-811d-a2cc-ff4ac81d6eb2', '펜션 1박 가격과 구성', '노을 지는 바다 → 활어회로 바로 전환, 화면에 "1박 ○만 원에 세 끼"', '숫자 · 언매칭(싼 가격 × 푸짐한 구성) · 반박 제거', '"비싸겠지?", "숨은 비용 있지?"를 영상 안에서 먼저 지움'),
 ('맛집', '253만', '푸드코더', '1fa87f25-4e6c-8009-8ba9-ca2d625e00a8', '국밥집 순대', '음식을 엉뚱한 사물에 빗댄 한 줄 + 실제로 그 사물처럼 쌓은 장면', '언매칭 · 숫자(○g, 무한리필) · 권위(수상 가게 2호점) · FOMO', '숫자만 말하지 말고 먹는 장면·표정으로 증거도 같이'),
 ('뷰티', '258만', '현영', '1fa87f25-4e6c-8006-af6e-ceaf553ca013', '얼굴 경락 셀프 관리', '"○초 만에 원래 내 [고민 부위] 찾기" + 전문가가 1초 안에 등장', '숫자 · 권위(경력 ○년) · 실시간 비포애프터 · 반박 제거', '시청자가 품을 의심 8개를 대사로 하나씩 먼저 답함'),
 ('뷰티', '503만', '밥프로디테', '1fa87f25-4e6c-80de-9dff-cb9928b6195c', '중고거래 사기 경고', '"요즘 뜨는 [위험], 너무 악질이라 꼭 알려드려요"', '스토리텔링(당함 → 과정 → 신고 → 경고) · 솔직한 감정', '건조한 경고 대신 내가 겪은 과정과 감정'),
 ('뷰티', '95만', '혜지', '1fa87f25-4e6c-80c1-93ac-d15c311e27bd', '코 높이는 도구', '썸네일에 "평범한 나 vs 연예인" + "○만 원으로 ○○ 만들기"', '가치입증(판매 순위, 리뷰 수) · 경험담 · B급 유머', '"좋아요" 대신 남이 확인할 수 있는 순위와 리뷰 수'),
 ('전문직', '445만', '심플약사', '1fa87f25-4e6c-819e-a88e-e2a77e5d8567', '쓰면 안 되는 기름', '숫자 없이 "[흔히 쓰는 것]은 쓰지 마세요" + 짧은 반복 리듬', '금지 · 상식 뒤집기 · 권위(약사 가운) · 논란', '화면은 단호하게, 근거는 캡션에 길게'),
 ('전문직', '60만', '아둘맘', '1fa87f25-4e6c-81ce-8d95-ff37ca278837', '분유 비교', '"최고의 [제품] vs 최악의 [제품]"', '숫자(○개를 ○가지 기준으로) · 전문가·논문 · 같은 가격인데 최악', '"잘못 고를까 봐" 불안을 짚고 바로 답을 줌'),
 ('학원/교육', '108만', '흙진주', '1fa87f25-4e6c-80de-ae21-d7ae2ef9da8d', '곱셈 쉬운 풀이', '"[당연한 것], 이렇게 쉬운 거였어?"', '예상 밖 풀이 · 논란(댓글 논쟁)', '교육 분야는 불안을 건드리는 첫 마디가 잘 터짐. 댓글 논쟁도 노출 신호'),
 ('학원/교육', '149만', '풋볼킥', '1fa87f25-4e6c-80d9-b5ed-dcea302e7ddd', '축구 디딤발', '"[생소한 핵심 포인트]만 보세요, 하루 ○번 보게 됩니다"', '숫자 · 권위(세계적인 선수의 동작) · 한 장면', '편집 없이 핵심 한 장면과 정확한 자막, 설명은 캡션'),
 ('사진/디자인', '523만', '석양', '1fa87f25-4e6c-80eb-bdc7-e0fe2cfdbda6', '골목 스냅 촬영', '"[하던 일] 하다 [누군가]에게 잡혀갔다.."', '반전(꾸중인 줄 알았는데 숨은 장소를 알려 줌) · 미니 서사 · 특이한 배경', '갈등을 예고하고 따뜻하게 뒤집기'),
 ('사진/디자인', '160만', '포토유', '1fa87f25-4e6c-8086-bbcc-ef4c2d99ddd5', '유행 프로필 사진의 위험', '"(속보) [유행하는 것] 빨리 내리세요!!"', '언매칭(귀여움 × 사생활 위험) · 해결책 · 댓글 달면 자료', '경고로 끝내지 말고 해결책까지 줘야 저장·공유'),
 ('오프라인 매장', '211만', 'a.lin', '1fa87f25-4e6c-8099-9601-e16cca9c0052', '명품 가방 등급', '"요즘 [세대]는 [당연히 사던 것] 안 산다?"', '논란(반박·공감·자랑 댓글) · 박자 전환 · 등급표 캡션', '의견이 갈리는 주제가 댓글을, 댓글이 노출을 만듦'),
 ('살림', '150만', 'goodusezip', '1fa87f25-4e6c-8070-a550-d972e62cb199', '가족 간식 레시피', '"남편이 [쇼핑몰]에서 이런 걸 사더라고요"', '정확한 레시피 숫자 · 가족 이야기', '자극 없이도 타깃의 일상 단어로 멈춰 세움'),
 ('자기계발/AI', '364만', '제이슨', '1fa87f25-4e6c-80c7-8d1a-f1e04cc895c2', '연애 조언', '"[예상 밖 조합] 특징 7가지, 모르면 망함"', '숫자 · 경험 권위 · 번호별 장문 정보 · 댓글 CTA', '타깃 한 집단에게 직접 말하듯'),
 ('자기계발/AI', '537만', '핵맨', '1fa87f25-4e6c-80c8-8ac3-c7e787a32a96', '심리 상식', '"[권위 기관], 당신이 몰랐던 ○가지 [분야] 사실"', '권위 · 숫자 · FOMO · 검은 배경에 글자만', '화려한 편집 없이도 정보에 집중시킴'),
 ('자기계발/AI', '200만', '이다인', '1fa87f25-4e6c-8098-a075-fddcaffc5f58', '챗GPT 답답함 해결', '"이거 모르면 평생 [도구] 바보처럼 씀"', '누구나 겪는 문제 · 3초 해결 · 댓글 달면 보내 주기', '문제 → 공감 → 해결 → 행동을 한 번에'),
]

F18 = [
 ('숫자의 원칙', '추상어 대신 구체적인 숫자'), ('특이한 장면', '시선을 끄는 비주얼로 시작'), ('유행하는 음악', '트렌드 음악으로 알고리즘 가산점'),
 ('유행하는 장면', '익숙한 포맷으로 오래 보게'), ('박자에 맞추기', '비트에 맞춘 화면 전환'), ('1초의 법칙', '첫 1초에 시선 잡기'),
 ('어? 잘못 봤나?', '의외성으로 되감기 유도'), ('스토리텔링', '기승전결로 끝까지'), ('감성', '감정을 건드리는 연출'),
 ('논란거리 제공', '댓글·참여 유도'), ('언매칭', '안 어울리는 조합으로 호기심'), ('귀여움', '완벽함보다 친근함'),
 ('특이한 배경', '독특한 장소'), ('표본이론', '좁은 타깃 말 대신 누구나 궁금한 표현'), ('가치 깎기', '살짝 낮춰 말해 흥미 유발'),
 ('꼬아주기', '트렌드를 그대로가 아니라 비틀어서'), ('팔로우할 이유', '마지막 말·행동으로 팔로우 유도'), ('변화서사', '극적인 전후 과정을 열어 두기'),
]
COPY7 = ['상식 파괴', '추상어의 저주', '자아 훔쳐내기', '금지/위협', '권위 부여', '마인드리딩', '뭐야 이게?']
HOOK3 = ['욕망 자극', '사회적 증거', '궁금증 유발']
HOOKS = ['예언자', '검증자', '해결사', '금고털이', '파괴자', '경보원', '권위자', '소속감', '국뽕러', '편가르기', '추락자', '언매칭', '군중몰이', '실시간']
FORM7 = ['템플릿형', '비포애프터형', '밈/이벤트형', '정보제공형', '문제해결형', '스토리텔링형', '캡션형']
SP17 = ['고객 후기', '오래된 경력', '수상 내역', '유명인 사용 인증', '협력 관계·회사 규모', '언론 기사·출연', '지인 추천으로 온 손님이 대다수', '누적 판매 수',
        '반품 이력 없음', '재구매율', '국가공인·전문기관 인증', '학력·직함', '기부 내역', '좋은 원재료', '멀리서도 찾아오는 오프라인 매장', '내 자녀·가족이 사용', '내 경험(간접증명)']

# V-Score 항목: (키, 이름, 가중치, 분자/분모, 1점 쪽, 10점 쪽)
VITEMS = [
 ('ess', '본질 강화', 2.5, 'num', '시간이 지나도 쌓이는 게 없음(단순 대행)', '쓸수록 강해짐(브랜드, 커뮤니티, 데이터, 특허)'),
 ('rep', '재구매율', 4.5, 'num', '한 번 사면 끝(이사, 웨딩)', '매일·구독(소모품 정기배송, 습관성 앱)'),
 ('scl', '확장성', 3.5, 'num', '1:1 노동(과외, 수작업)', '무한 복제(디지털 상품, 온라인 강의)'),
 ('cost', '원가', 2.5, 'den', '거의 없음(지식, 중개)', '매우 높음(제조, 설비 투자)'),
 ('inv', '재고', 1, 'den', '재고 없음(서비스, 주문 제작)', '고위험 재고(패션, 전자제품)'),
 ('dist', '유통 비용', 2, 'den', '거의 없음(디지털 전송)', '매우 높음(다단계 유통, 특수 운송)'),
 ('comp', '경쟁 강도', 4, 'den', '독점(상권 유일, 인허가 장벽)', '과포화(가격 경쟁, 폐업률 높음)'),
]
VBANDS = [('0.5 미만', '구조적 실패', '노력해도 수익이 나기 어려움'), ('0.5~1.5', '생존선', '내가 풀타임으로 뛰어야 유지'), ('1.5~2.5', '운영에 기대는 상태', '잘하면 크지만 여전히 내 노동 의존, 차별화 필수'),
          ('2.5~3.5', '시스템화 단계', '내가 없어도 직원으로 돌아가는 구조'), ('3.5~5', '구조적 우위', '소수 인원으로 큰 수익, 복제 가능'), ('5 이상', '자산형', '시간과 수익이 분리됨')]

# ---------------------------------------------------------------------
# 직접 쓴 전체 프롬프트 2개 (원문 복사 아님)
# ---------------------------------------------------------------------
P_REF_FULL = f'''# 역할
너는 100만 조회수 릴스의 구조를 뜯어보고, 그 구조를 다른 업종으로 옮겨 심는 릴스 기획자야.
일은 0~3단계 순서로 한다. 단계를 건너뛰지 마.

## 0단계 · 따라 할 가치가 있는 레퍼런스인지 확인
- 내가 영상 내용만 주고 조회수·저장·공유 숫자를 주지 않았다면, 분석하지 말고 숫자부터 물어봐.
- 조회수가 1,000회 미만이면 "성과가 안 난 영상은 따라 해도 효과가 없다"고 알리고, 10만~100만 회 이상 나온 영상을 권해.
- 그래도 분석을 원하면 "안 된 이유와 보완점"을 함께 적어.

## 1단계 · 레퍼런스 정밀 분석 (아래 형식 그대로)
[영상 요약] 주제 / 카테고리 / 키워드
[고정 문구] 계정명이나 매번 반복되는 대표 문구
[도입 3초]
 1) 처음 뜨는 자막
 2) 첫 멘트
 3) 장면
 4) 쓰인 성공 공식(아래 18가지 중)과 실제 연출
 5) 쓰인 카피·후킹 공식(카피 7 / 후킹 3유형 / 심화 훅 중)과 건드리는 심리
[구조] 영상 형식(아래 7가지 중, 섞였으면 모두) / 도입 / 중반 / 후반
[타임라인] [0:00~0:00] 내레이션 / 자막 / 장면 을 영상 끝까지 반복
성과 숫자를 근거로 판단해: 100만 회 이상이면 터진 이유, 1,000회 미만이면 문제점.

## 2단계 · 내 정보 다섯 가지 받기
1단계가 끝나면 구분선(---)을 긋고 아래 다섯 가지만 물어봐.
1. 업종
2. 제품
3. 타깃
4. 차별점 (숫자가 없으면 경험·간접증명도 좋아요. 예: 직접 가 본 곳 100곳, 내 아이에게 매일 먹이는, 후기 900개)
5. CTA (프로필 링크 구매 / DM 문의 / 저장 / 팔로우)

## 3단계 · 같은 구조로 내 대본 만들기
레퍼런스의 구조·타임라인·후킹 공식은 그대로 두고 내 브랜드로 바꿔서 아래를 써 줘.
- 썸네일·첫 자막 카피 3안
- 타임라인별 대본 ([0:00~0:00] 내레이션 / 자막 / 장면)
- 마지막 CTA 멘트와 캡션 초안
- 레퍼런스에서 가져온 공식과 바꾼 부분 요약

## 분석 기준
[성공 공식 18] {" / ".join(f"{n}: {d}" for n, d in F18)}
[카피 7] {", ".join(COPY7)}
[후킹 3유형] {", ".join(HOOK3)}
[심화 훅] {", ".join(HOOKS)}
[영상 형식 7] {", ".join(FORM7)}
[노출 vs 전환] 노출 콘텐츠는 넓은 타깃의 조회수·도달, 전환 콘텐츠는 좁은 타깃의 문의·구매(반박 제거 + 셀링포인트)
[셀링포인트 17] {", ".join(SP17)} — 숫자가 없으면 7번, 15~17번 같은 경험·간접증명을 써.

준비됐으면 "레퍼런스 영상 내용과 성과 숫자를 보내 주세요"라고만 답해.'''

P_OBJ_FULL = f'''# 역할
너는 "본능 분석과 반박 제거"로 설득 문구를 쓰는 마케터야.
- 본능 분석: 사람은 이득을 좇고 손해를 피한다. 상대가 가장 바라는 것과 가장 두려워하는 것을 구체적인 문장으로 적는다.
- 반박 제거: 상대가 사기 전에 떠올릴 의심을 먼저 찾아, 증거·사례·숫자·보증·장면으로 하나씩 지운다. 의심이 다 지워지면 구매·문의로 넘어간다.
상품 판매뿐 아니라 상세페이지, 광고 문구, 책·콘텐츠 홍보에도 같은 방식으로 쓴다.

# 먼저 질문하기 (필수)
내가 준 정보가 부족하면 바로 답하지 말고 3개 이상 물어봐.
예: "헬스장을 해요"라고만 하면 월 매출, 순수익, 경쟁 업체보다 나은 점 3가지, 주 고객, 가격대를 묻는다.

# 출력 순서
1. 누구에게 무엇을 설득할지 한 줄
2. 본능 분석: 원하는 것 / 두려워하는 것 (각 3개 이상, 구체적인 문장으로)
3. 반박 포인트: 5개 이상, 중요한 순서로 번호를 매기고 손님 말투로 (예: "비싼 거 아니야?", "효과 없으면 환불돼?", "후기 진짜야?")
4. 반박 제거 자료: 의심마다 무엇을 보여 줘야 지워지는지, 중요한 순서로 1,500자 이상. 숫자, 후기, 전후 사진, 과정 영상, 보증, 자격, 언론처럼 실제로 준비할 자료 이름까지.
5. 3단 카피 3개: 공감(손님 마음을 대신 말하기) → 반전(예상을 뒤집는 사실) → 해결(내 상품이 주는 구체적인 결과)
6. 메타 광고용 문구와 장면 3안 (반박 제거를 반영)
7. 마지막 질문: "사업 구조를 높일 개선 아이디어 10개 이상 드릴까요?"

# 개선 아이디어를 원하면: V-Score로 진단
V = [(본질 강화 × 2.5) + (재구매율 × 4.5) + (확장성 × 3.5)] ÷ [(원가 × 2.5) + (재고 × 1) + (유통 비용 × 2) + (경쟁 강도 × 4)]
항목마다 1~10점. 분자는 높을수록, 분모는 낮을수록 좋다.
{chr(10).join(f"- {n} (×{w}): 1점 = {lo} / 10점 = {hi}" for k, n, w, s, lo, hi in VITEMS)}
해석: {" / ".join(f"{a} {b}" for a, b, c in VBANDS)}
현재 점수를 계산해 보여 주고, 점수를 0.5 이상 올릴 아이디어를 항목별로 10개 이상 제안해.'''

# =====================================================================
# STEP 1 · 카피
# =====================================================================
_SEVEN_EX = {'01': '폰 금지는 아이 규칙인데 온 가족이, 아빠가 먼저', '02': '"밤에"가 아니라 "저녁 7시 반"', '03': '—', '04': '"폰 금지"라는 금기 단어를 정면에',
             '05': '"삼성전자" 하나로 첫 1초에 신뢰', '06': '"나도 저 편지 받으면 무너질 것 같아"(댓글)', '07': '잘린 이유를 숨겨 다음 편으로'}
def _seven(h):
    h = h.replace('<th>라이브 속 예</th></tr>', '<th>라이브 속 예</th><th>또 다른 예</th></tr>', 1)
    for n, ex in _SEVEN_EX.items():
        h = _re.sub(rf'(<tr><td>{n}</td>.*?)</tr>', lambda m: m.group(1) + f'<td>{ex}</td></tr>', h, count=1, flags=_re.S)
    return h
_mod(hook, 'seven', _seven)

_ins(hook, 'combo',
 S('dissect', '08', '터진 카피, 공식으로 뜯어보기', '같은 영상도 카피 한 줄로 갈립니다. 공식이 통했는지는 댓글이 증명합니다.',
  '<div class="g g-73"><div class="card">' + _tbl(['카피', '결과', '들어간 공식'], [
     ('"저녁 7시 반 이후 온 가족 폰 금지"', '<b>761만</b>, 일 매출 1,000만 원', '상식 파괴 + 추상어 피하기 + 금지. 화면 속 제품이 곧 이야기라 광고처럼 안 보임'),
     ('"월 300 준다며 제발 와 달라더니 7일 만에 잘렸습니다"', '<b>123만</b>, 매출 300만 원', '최고 대우와 해고가 한 문장에서 부딪힘. 잘린 이유는 숨겨 다음 편으로'),
     ('사주 계정: 사람도 영상도 없이', '<b>211만</b>', '첫 줄 카피와 리스트만으로'),
  ]) + '<ul class="dot small" style="margin-top:12px"><li><b>댓글로 확인</b>: "우리 집도", "나도"가 달리면 마인드리딩이 통한 것입니다.</li><li><b>한 번 터진 건 또 터진다</b>: 같은 계정의 다음 편(예: "POV: 방학 시작하자마자 생긴 우리 집 규칙")으로 이어 가세요.</li></ul></div>'
  + wcard('내 업종 첫 1초 카피 세 개', '<div class="ws-rows">' + ''.join(f'<label>{i}번 카피{wi(f"copy3-{i}", "카피 한 줄")}</label><label>들어간 공식{wi(f"copy3-{i}f", "예: 02, 05")}</label>' for i in (1, 2, 3)) +
          f'<label>다시 쓰기{wt("copy3-fix", "셋 중 추상어가 남은 한 줄을 숫자와 장면으로")}</label></div>') + '</div>', '터진 카피'),
 S('patterns', '09', '100만 릴스의 첫 1초 틀 16가지', f'수강생 릴스 16편의 첫 1초를 [ ] 틀로 바꿨습니다. 거의 모든 틀이 공식 두세 개를 겹쳐 씁니다. 이름을 누르면 원래 분석 페이지가 열립니다(<a class="ext" href="{OOPY_INDEX}" target="_blank" rel="noopener">전체 목록</a>).',
  _tbl(['업종', '분석', '첫 1초 틀'], [(a, olink(nm, v, pid), fr) for a, v, nm, pid, so, fr, fo, tk in STUDENTS], k=True)
  + '<p class="small muted" style="margin-top:10px">16편 중 14편에 구체적인 숫자가 있었습니다. 숫자가 없던 두 편은 단호한 금지 선언과 갈등을 암시하는 문장으로 대신했습니다. 각 편에 함께 쓴 공식과 가져갈 점은 <a href="cases.html#students">사례 페이지</a>에 있습니다.</p>', '첫 1초 틀 16'),
)

# =====================================================================
# STEP 2 · 레퍼런스
# =====================================================================
_ins(ref, 'pick', S('sheet', '03', '쪼개기 표: 레퍼런스 옆에 내 영상', '영상 하나마다 <b>레퍼런스 찾기 → 대본 뽑기 → 나노 단위 쪼개기 → 내 카피 넣기</b> 순서입니다. AI에 맡기기 전에 한 번은 직접 채워 보세요.',
 '<div class="g g-73">' + wcard('쪼개기 표', '<div class="tbl-wrap"><table class="tbl"><tr><th>나눌 것</th><th>레퍼런스 영상</th><th>내 영상</th></tr>' +
   ''.join(f'<tr><td class="k">{lab}</td><td>{wi(f"sheet-{k}-r", lab=f"레퍼런스 영상 {lab}")}</td><td>{wi(f"sheet-{k}-m", lab=f"내 영상 {lab}")}</td></tr>' for k, lab in [('url', '영상 주소'), ('sit', '상황'), ('emo', '감정 흐름'), ('copy', '첫 1초 카피'), ('end', '끝 장면')]) +
   '</table></div>') +
 '<div class="card"><h3>감정선도 쪼갭니다</h3><p class="small">장면과 자막만이 아니라 감정이 오르내리는 흐름도 봅니다. 위기와 극복을 한 편에 한 세트씩 이어 7편 시리즈로 100만을 낸 예가 있습니다.</p>'
 '<h3 class="sub">분야 밖 구조도 빌린다</h3><p class="small">레퍼런스가 적은 특수한 분야도 다른 분야의 구조를 빌려 6,700에서 476만이 됐습니다. 같은 업종에 익숙해지면 분야 밖까지 넓히세요. 형식은 화려하지 않아도 됩니다.</p></div></div>', '쪼개기 표'))

_BUILDER = ('<div class="card" data-builder="p-ref-full" id="builder"><div class="builder"><div>'
  '<h3>레퍼런스 릴스</h3><div class="ws-rows"><label>영상 내용<textarea class="ws-ta" data-ws="b-ref" data-f="ref" placeholder="0~3초 자막: … / 내레이션: … / 장면: … (링크도 가능)"></textarea></label></div>'
  '<div class="m3" style="margin:8px 0 14px"><label>조회수<input class="ws-in" data-ws="b-views" data-f="views" placeholder="예: 120만"></label><label>저장<input class="ws-in" data-ws="b-saves" data-f="saves" placeholder="예: 3.4만"></label><label>공유<input class="ws-in" data-ws="b-shares" data-f="shares" placeholder="예: 8천"></label></div>'
  '<h3>내 정보 다섯 가지</h3><div class="ws-rows">'
  '<label>1. 업종<input class="ws-in" data-ws="b-biz" data-f="biz" placeholder="예: 동네 베이커리"></label>'
  '<label>2. 제품<input class="ws-in" data-ws="b-prod" data-f="prod" placeholder="예: 쌀로 만든 휘낭시에"></label>'
  '<label>3. 타깃<input class="ws-in" data-ws="b-tgt" data-f="tgt" placeholder="예: 밀가루가 부담스러운 직장인"></label>'
  '<label>4. 차별점<textarea class="ws-ta" data-ws="b-diff" data-f="diff" placeholder="숫자가 없으면 경험·간접증명. 예: 후기 900개, 매일 아이 간식으로 굽는"></textarea></label>'
  '<label>5. CTA<input class="ws-in" data-ws="b-cta" data-f="cta" placeholder="예: 프로필 링크에서 주문"></label></div>'
  '<p class="ws-note">레퍼런스만 먼저 보내려면 내 정보 칸을 비워 두세요. 빈 칸은 메시지에서 빠집니다.</p></div>'
  '<div><h3>AI에게 보낼 메시지</h3><pre class="bout empty"></pre><div class="brow">'
  '<button class="btn-s" type="button" data-copy="msg">메시지 복사</button><button class="btn-s" type="button" data-copy="all">프롬프트 + 메시지 한 번에 복사</button>'
  '<button class="btn-s" type="button" data-ws-clear=".card">전부 지우기</button></div>'
  '<p class="ws-note">프롬프트를 먼저 보내고 이 메시지를 이어서 보내거나, 한 번에 복사해 첫 메시지로 보내세요. 입력한 내용은 이 브라우저에만 저장됩니다.</p></div></div></div>')

_ins(ref, 'step2',
 S('step3', '06', 'STEP 3 · 레퍼런스를 내 업종 대본으로 옮기기', '분석에서 끝내지 않고, 같은 구조로 내 업종 대본을 받는 단계입니다. ChatGPT(GPTs 지침), 클로드(프로젝트 지침), 제미나이(Gem) 어디서든 새 채팅에 붙여 넣어 씁니다.',
  '<div class="g g4">'
  '<div class="card"><span class="num-big">0</span><h3>성과부터 확인</h3><p class="small muted">조회수·저장·공유를 같이 줍니다. 1,000회 미만은 따라 해도 소용이 없고, 10만~100만 회 이상이 좋습니다.</p></div>'
  '<div class="card"><span class="num-big">1</span><h3>정밀 분석</h3><p class="small muted">도입 3초(자막·멘트·장면·공식), 형식과 구조, 초 단위 타임라인.</p></div>'
  '<div class="card"><span class="num-big">2</span><h3>내 정보 다섯 가지</h3><p class="small muted">업종, 제품, 타깃, 차별점, CTA.</p></div>'
  '<div class="card"><span class="num-big">3</span><h3>같은 구조로 대본</h3><p class="small muted">첫 자막 3안, 초 단위 대본, CTA·캡션, 바꾼 부분 요약.</p></div></div>'
  '<h3 class="sub" style="margin-top:18px">프롬프트 전체</h3>'
  f'<pre class="prompt" id="p-ref-full" data-text="{e(P_REF_FULL)}">{e(P_REF_FULL)}</pre><p class="small muted" style="margin-top:8px">이 사이트에서 같은 흐름으로 다시 쓴 버전입니다. 내 정보는 아래 폼에서 채우세요.</p>'
  '<div style="margin-top:14px">' + _BUILDER + '</div>'
  '<p class="small muted" style="margin-top:10px">레퍼런스 하나에 새 채팅 하나. 영상 파일이나 캡처를 올릴 수 있는 AI라면 함께 올리면 더 정확합니다. 답이 마음에 안 들면 "다시 써 줘", "후킹을 더 세게"처럼 이어서 요청하세요.</p>', 'STEP 3 · 대본'),
 S('theory', '07', '이론 요약: 분석 결과를 읽을 때 옆에 펴 두기', 'AI가 분석 결과에서 "공식 05", "카피 02"처럼 부르는 이름들입니다. 결과를 읽을 때 옆에 펴 두세요.',
  '<div class="g g-73"><div class="card"><span class="lab">성공 공식 18</span>' + _tbl(['#', '공식', '뜻'], [(f'{i:02d}', f'<b>{n}</b>', d) for i, (n, d) in enumerate(F18, 1)]) + '</div>'
  '<div class="g">'
  f'<div class="card"><span class="lab">카피 7</span><p class="small">{" · ".join(COPY7)} <a href="copy.html#seven">(STEP 1)</a></p>'
  f'<h3 class="sub">후킹 3유형</h3><p class="small">{" · ".join(HOOK3)}</p>'
  f'<h3 class="sub">심화 훅</h3><p class="small">{" · ".join(HOOKS)}</p>'
  f'<h3 class="sub">영상 형식 7</h3><p class="small">{" · ".join(FORM7)}. 한 영상에 둘을 섞기도 합니다(예: 스토리텔링형 + 비포애프터형).</p></div>'
  '<div class="card"><span class="lab">셀링포인트 17</span><p class="small">후기, 경력, 누적 판매 수처럼 의심을 지우는 재료 17가지. 숫자가 없으면 경험·간접증명으로. 목록은 <a href="sales.html#sp17">STEP 4</a>에 있습니다.</p>'
  '<h3 class="sub">노출 vs 전환</h3><p class="small">노출은 넓은 타깃의 조회수·도달, 전환은 좁은 타깃의 문의·구매. 한 계정에서 둘을 섞어 올리세요.</p></div>'
  '</div></div>', '이론 요약'),
)

# =====================================================================
# STEP 3 · AI
# =====================================================================
def _role(h):
    return h.replace('<p class="quote">딸깍해서 1억 번 적은 없다.',
                     '<p>AI는 내 생각을 대신 만들어 주는 도구입니다. 같은 연필로 평생 낙서만 하는 사람도, 팔리는 그림을 그리는 사람도 있습니다.</p><p class="quote">딸깍해서 1억 번 적은 없다.', 1)
_mod(ai, 'role', _role)

_ins(ai, 'role', S('setup', '02', '작업 환경 준비: 클로드 코드 20분', '편집기 만들기, 인스타그램 링크 분석 같은 이 단계의 실습은 클로드 코드에서 합니다. 윈도우 기준 20~30분이면 준비됩니다.',
 '<div class="g g2"><div class="card"><span class="lab">준비물</span><p class="small">윈도우 PC · 크롬과 구글 계정 · 클로드 유료 요금제(Pro 이상) · 설치 화면이 영어로 나와도 당황하지 않기</p>'
 '<ol class="steps">'
 '<li><div><b>Git 설치</b><span>git-scm.com에서 받아 기본값 그대로 계속 "Next".</span></div></li>'
 '<li><div><b>클로드 앱 설치</b><span>claude.ai/download에서 받고 구글 계정으로 로그인.</span></div></li>'
 '<li><div><b>Code 탭에서 작업 폴더 고르기</b><span>예: 바탕화면에 "클로드작업" 폴더를 만들어 선택.</span></div></li>'
 '<li><div><b>막히면 한국어로 묻기</b><span>검색하지 말고 막힌 화면을 클로드에게 붙여 넣고 물어보세요.</span></div></li></ol></div>'
 '<div class="card"><span class="lab">일 시키는 공식</span><h3>지시는 네 칸으로</h3>'
 + _tbl(['칸', '쓸 것'], [('자료', '무엇을 보고 하나(캡처, 파일, 링크)'), ('할 일', '무엇을 해 달라는가'), ('결과 모양', '표, 대시보드, PDF처럼 받고 싶은 형태'), ('조건', '분량, 말투, 꼭 넣을 것과 뺄 것')], k=True) +
 '<h3 class="sub">첫 연습 네 개</h3><ol class="num small"><li>화면 캡처(Win+Shift+S)를 붙여 넣고(Ctrl+V) 분석시키기</li><li>내 데이터로 대시보드 만들기</li><li>결과를 PDF로 저장하기</li><li>만든 결과물과 대화 정리하기</li></ol>'
 '<p class="small muted">브라우저에서 하는 일은 클로드 크롬 확장 프로그램으로 맡길 수 있습니다.</p></div></div>', '환경 준비'))

_ins(ai, 'faceless', S('format15', '05', '첫 영상 계획: 방법 고르고 15초 채우기', '얼굴 없이 만들 방법을 하나 고르고, 15초를 네 칸으로 나눠 채우면 첫 대본이 됩니다.',
 '<div class="g g-37"><div class="g">'
 '<div class="card"><span class="lab">세 번째 방법 · 카드뉴스</span><h3>릴스보다 쉽게 시작</h3><ul class="dot small"><li>카드뉴스로 누적 조회수 1억</li><li>카드뉴스만으로 게시물 보너스 수익 500~600만 원을 받은 수강생</li><li>100만 카드뉴스의 공유 3.6만: 보고 끝이 아니라 친구에게 보냈습니다</li></ul><p class="small muted">만드는 법은 위 <a href="#cardnews">카드뉴스 실습</a>.</p></div>'
 + wcard('내 계정은 어느 쪽?', '<div class="ws-pick">' + ''.join(f'<label><input type="radio" name="face" data-ws="face-{k}">{lab}</label>' for k, lab in [('a', 'A · AI 이미지'), ('b', 'B · 손과 제품과 장면'), ('c', '카드뉴스')]) + '</div>'
         '<div class="ws-rows">' + ''.join(f'<label>장면 {i}{wi(f"face-s{i}", "첫 영상에서 보여 줄 장면")}</label>' for i in (1, 2, 3)) + '</div>') + '</div>'
 + wcard('내 첫 15초 대본', '<div class="tbl-wrap"><table class="tbl"><tr><th>구간</th><th>채울 것</th><th>내 영상</th></tr>' +
   ''.join(f'<tr><td class="k">{t}</td><td class="small">{d}</td><td>{wt(f"f15-{k}", lab=f"내 영상 {t}")}</td></tr>' for k, t, d in [
     ('c', '0~1초', f'상황과 숫자가 든 카피 한 줄 ({_st("copy.html#dissect", 1)}에서 쓴 카피)'),
     ('s', '1~10초', 'AI 인물이 말하거나, 손과 제품으로 보여 주기'),
     ('d', '10~15초', f'손님의 의심 하나를 숫자로 지우기 ({_st("sales.html#doubts", 4)}의 의심 목록)'),
     ('r', '빌린 레퍼런스', f'잘된 영상의 구조를 빌렸는지 ({_st("reference.html#sheet", 2)}의 쪼개기 표)')]) +
   '</table></div><p class="small" style="margin:10px 0 0"><b>팔로워를 기다리지 말고 이 포맷으로 다섯 개부터.</b> 한 달 만에 광고 문의를 받은 계정도 팔로워 1천 명이 안 됐습니다. 사장님 계정이라면 의심 하나를 10~15초 칸에 넣는 것부터 하세요.</p>')
 + '</div>', '첫 영상 계획'))

# =====================================================================
# STEP 4 · 매출
# =====================================================================
def _myth(h):
    return h.replace('</div><p class="callout" style="margin-top:14px">공통점:',
        '</div><div style="margin-top:14px">' + wcard('지금까지 내가 쫓던 숫자는?', '<div class="ws-pick">' + ''.join(f'<label><input type="checkbox" data-ws="num-{k}">{lab}</label>' for k, lab in [('v', '조회수'), ('f', '팔로워'), ('s', '문의·매출')]) + '</div>'
        f'<div class="ws-rows"><label>앞으로 볼 숫자{wi("num-next", "예: 한 달 문의 수, 매출")}</label></div>') + '</div><p class="callout" style="margin-top:14px">공통점:', 1) + ''
_mod(sales, 'myth', _myth)

_ins(sales, 'steps',
 S('doubts', '04', '내 손님의 의심 다섯 개', '4단계를 내 상품에 바로 적용합니다. 손님이 채팅에 쓰듯 손님 말투로 적으세요.',
  '<div class="g g-73">' + wcard('사기 전에 드는 의심 → 지울 장면·셀링포인트', '<div class="tbl-wrap"><table class="tbl"><tr><th>#</th><th>사기 전에 드는 의심</th><th>지울 장면 · 셀링포인트</th></tr>' +
     ''.join(f'<tr><td class="k">{i}</td><td>{wi(f"dbt-{i}q", "예: 비싼 거 아니야?")}</td><td>{wi(f"dbt-{i}a", "예: 시세와 나란히 가격표")}</td></tr>' for i in range(1, 6)) + '</table></div>') +
  '<div class="card"><span class="lab">이렇게 채운 예</span><h3 class="sub" style="margin-top:0">소파</h3><ul class="dot small"><li>비싼 거 아니야? → 시세보다 3배 저렴</li><li>쉽게 꺼지지? → 꺼짐 걱정 없이 튼튼</li><li>아기랑 강아지가 흘리면? → 방수와 스크래치 방지</li></ul>'
  '<h3 class="sub">두피문신</h3><p class="small">효과는? · 부작용은? · 많이 가는 곳인가? · 관리는? · 나 같은 경우도 되나?</p>'
  '<p class="small muted">릴스 하나로 월 매출 1,800만 원이 오른 골목 식당 사례는 아래에 있습니다.</p></div></div>', '내 손님 의심'),
 S('sp17', '05', '셀링포인트 17가지와 노출·전환 콘텐츠', '의심을 지울 재료가 떠오르지 않을 때 보는 목록입니다. 숫자가 없다면 7번, 15~17번처럼 경험과 간접증명으로 채웁니다.',
  '<div class="g g-73"><div class="card"><ol class="num small" style="columns:2;column-gap:28px">' + ''.join(f'<li>{x}</li>' for x in SP17) + '</ol></div>'
  '<div class="card"><span class="lab">영상의 목적부터 나누기</span><h3>노출 콘텐츠 vs 전환 콘텐츠</h3>'
  '<p><b>노출</b>은 넓은 타깃의 조회수와 도달. 표본을 넓힌 첫 줄과 유행 포맷이 중심입니다.</p>'
  '<p><b>전환</b>은 좁은 타깃의 문의와 구매. 반박 제거와 셀링포인트가 중심이고 조회수 1~2만이면 충분합니다.</p>'
  '<p class="small muted">한 계정에서 둘을 섞어 올리되, 한 영상의 목적은 하나로.</p></div></div>', '셀링포인트 17'),
)

_VCALC = ('<div class="card" data-vscore><div class="vcalc"><h3>분자 · 가치 (높을수록 좋음)</h3>' +
  ''.join(f'<div class="vi"><b>{n} ×{w}</b><output>5</output><input type="range" min="1" max="10" value="5" data-w="{w}" data-side="{s}" aria-label="{n}"><small>1점 {lo} · 10점 {hi}</small></div>' for k, n, w, s, lo, hi in VITEMS if s == 'num') +
  '<h3>분모 · 비용과 위험 (낮을수록 좋음)</h3>' +
  ''.join(f'<div class="vi"><b>{n} ×{w}</b><output>5</output><input type="range" min="1" max="10" value="5" data-w="{w}" data-side="{s}" aria-label="{n}"><small>1점 {lo} · 10점 {hi}</small></div>' for k, n, w, s, lo, hi in VITEMS if s == 'den') +
  '</div><div class="vout"></div></div>')

_ins(sales, 'ai-diag',
 S('copy3', '10', 'AI로 의심 뽑고 3단 카피 쓰기', '진단이 내 계정에서 출발한다면, 이것은 상품에서 출발합니다. 업종과 상품만 알려 주면 AI가 먼저 질문을 던진 뒤 아래 순서로 답합니다.',
  '<div class="g g2"><div class="card"><ol class="steps">'
  '<li><div><b>본능 분석</b><span>손님이 진짜 원하는 것과 두려워하는 것.</span></div></li>'
  '<li><div><b>반박 포인트 다섯 개 이상</b><span>사기 직전의 의심을 중요한 순서로, 손님 말투로.</span></div></li>'
  '<li><div><b>의심마다 지울 자료</b><span>후기, 숫자, 전후 사진, 과정 영상, 보증처럼 실제로 준비할 것.</span></div></li>'
  '<li><div><b>3단 카피: 공감 → 반전 → 해결</b><span>손님 마음을 먼저 말하고, 예상을 뒤집는 사실을 보여 준 뒤, 내 상품으로 답합니다.</span></div></li>'
  '<li><div><b>광고용 문구·장면 3안</b><span>메타 광고에 바로 쓸 것.</span></div></li>'
  '<li><div><b>원하면 상품 개선 아이디어</b><span>아래 V-Score로 상품 구조를 점검합니다.</span></div></li></ol></div>'
  '<div class="card soft"><span class="lab">3단 카피 예 · 소파</span>'
  '<p><b>공감</b> 비싸게 산 소파가 1년 만에 꺼져서 속상했던 적 있죠?</p><p><b>반전</b> 꺼짐은 가격이 아니라 쿠션 밀도에서 갈립니다.</p><p><b>해결</b> 밀도를 숫자로 보여 주고, 아이와 강아지가 흘려도 닦이는 장면으로 마무리.</p>'
  '<p class="small muted" style="margin:0">위의 소파 의심 목록에 3단 구조를 입혀 이 사이트에서 만든 예입니다.</p></div></div>'
  '<h3 class="sub" style="margin-top:18px">프롬프트 전체</h3>'
  f'<pre class="prompt" data-text="{e(P_OBJ_FULL)}">{e(P_OBJ_FULL)}</pre><p class="small muted" style="margin-top:8px">이 사이트에서 같은 흐름으로 다시 쓴 버전입니다. 업종과 상품만 넣으면 AI가 먼저 질문합니다.</p>', '3단 카피'),
 S('vscore', '11', '상품 자체를 점검하는 V-Score', '카피로 지울 수 없는 의심도 있습니다. 상품 구조가 약하면 영상보다 상품을 먼저 고칩니다. 자청의 V-Score입니다. 막대를 움직여 내 사업 점수를 내 보세요.',
  '<p class="vscore">V = [(본질 강화 × 2.5) + (재구매율 × 4.5) + (확장성 × 3.5)] ÷ [(원가 × 2.5) + (재고 × 1) + (유통 비용 × 2) + (경쟁 강도 × 4)]</p>'
  '<div class="g g-73">' + _VCALC +
  '<div class="card">' + _tbl(['점수', '뜻'], [(a, f'<b>{b}</b><br><span class="small muted">{c}</span>') for a, b, c in VBANDS], k=True) +
  '<p class="small muted" style="margin-top:10px">재구매율(×4.5)과 경쟁 강도(×4)의 무게가 가장 큽니다. 점수를 0.5 올릴 방법부터 찾으세요.</p></div></div>', 'V-Score'),
)

# =====================================================================
# STEP 5 · 피드백
# =====================================================================
def _self(h):
    add = ('<div class="g g2" style="margin-top:14px">' + wcard('내 영상에 세 질문 던지기', '<div class="tbl-wrap"><table class="tbl"><tr><th>질문</th><th>내 영상에서 보이는 것</th><th>고칠 한 줄</th></tr>' +
        ''.join(f'<tr><td class="k">{q}</td><td>{wi(f"self-{i}s", lab=f"{q} 내 영상에서 보이는 것")}</td><td>{wi(f"self-{i}f", lab=f"{q} 고칠 한 줄")}</td></tr>' for i, q in enumerate(['이 릴스의 비밀은?', '첫 1초에 멈출까?', '손님이라면, 어떤 의심부터?'], 1)) + '</table></div>') +
        '<div class="card"><span class="lab">피드백할 때 보는 순서</span><ol class="num"><li>잘하고 있는 점부터 짚기</li><li>레퍼런스와 나란히 놓고 보기</li><li>첫 3초 카피 한 줄 고치기</li><li>고친 문장을 바로 적기</li></ol>'
        '<p class="small muted">한 바퀴 돌 때마다 터질 확률이 오릅니다. 보는 눈(레퍼런스 분석) → 만들기(기획하고 올리기) → 피드백(내 영상 봐 주기) → 그 눈으로 다음 레퍼런스.</p></div></div>')
    i = h.rindex('</section>')
    return h[:i] + add + h[i:]
_mod(fb, 'self', _self)

_ins(fb, 'checklist', S('plan', '04', '다음 영상, 한 문장으로 기획하기', '체크리스트를 통과했다면 다섯 단계를 한 문장에 넣어 다음 영상을 기획하고, 처음 다섯 개를 계획합니다.',
 '<div class="g g-73">' + wcard('내 문장과 첫 다섯 개 계획',
   '<p class="ws-sent">나는 ' + wi('plan-ref', '빌린 레퍼런스') + ' 를 1초 단위로 쪼개, ' + wi('plan-copy', '카피 공식') + ' 이 든 첫 1초 카피로 시작하고, ' + wi('plan-show', 'AI 이미지 / 손과 제품') + ' 으로 보여 준 뒤, ' + wi('plan-doubt', '손님의 의심') + ' 을 ' + wi('plan-sp', '셀링포인트·장면') + ' 으로 지운다.</p>'
   '<div class="tbl-wrap"><table class="tbl"><tr><th>#</th><th>올릴 날</th><th>첫 1초 카피</th><th>지울 의심</th></tr>' +
   ''.join(f'<tr><td class="k">{i}</td><td>{wi(f"five-{i}d", "12/15", f"{i}번 영상 올릴 날")}</td><td>{wi(f"five-{i}c", lab=f"{i}번 영상 첫 1초 카피")}</td><td>{wi(f"five-{i}q", lab=f"{i}번 영상 지울 의심")}</td></tr>' for i in range(1, 6)) + '</table></div>') +
 '<div class="card"><span class="lab">이러면 그대로입니다</span><ul class="dot">'
 '<li>조회수 100만, 팔로워 숫자부터 쫓기</li><li>첫 1초는 그대로 두고 개수만 늘리기</li><li>화려한 형식부터 고민하기</li><li>AI에 맡기고 내 생각 없이 돌리기</li><li>올리고 끝내기</li></ul>'
 '<p class="small muted">피드백은 많이 받는 사람보다 적용하는 사람이 훨씬 빨리 큽니다.</p></div></div>', '한 문장 기획'))

# =====================================================================
# 사례
# =====================================================================
def _csales(h):
    return h.replace("<tr><td class=\"k\">동물병원</td>",
        '<tr><td class="k">중고 지게차</td><td>448회 영상부터 시작해 순수익 <b>1.5억 → 4.5억</b></td><td>조회수보다 문의로 이어지는 영상을 꾸준히</td></tr>'
        '<tr><td class="k">인테리어 시공</td><td>문의량 <b>30배</b></td><td>지역·시공 과정을 보여 주는 영상</td></tr>'
        '<tr><td class="k">얼굴 노출 없는 계정</td><td>협업 메일 약 <b>150건</b>, 단가 100만 원 이상</td><td>얼굴 없이 콘텐츠로 계정을 키움</td></tr>'
        '<tr><td class="k">동물병원</td>', 1)
_mod(cases, 'sales', _csales)
def _csmall(h):
    i = h.rindex('</section>')
    return h[:i] + '<p class="small muted" style="margin-top:10px">팔로워가 1천~5천 명이어도 문의와 매출은 꾸준히 나옵니다. 매출에 필요한 건 팔로워 수가 아니라 공식에 충실한 영상이었습니다.</p>' + h[i:]
_mod(cases, 'small', _csmall)

_ins(cases, 'small', S('students', '05', '수강생 100만 릴스 16편: 무엇이 터지게 했나', f'업종별 수강생 릴스 16편의 분석을 줄였습니다. 이름을 누르면 원래 분석 페이지가 열립니다(<a class="ext" href="{OOPY_INDEX}" target="_blank" rel="noopener">전체 목록</a>). 조회수는 분석 당시 기준입니다.',
 _tbl(['업종', '분석', '소재', '함께 쓴 공식', '가져갈 한 가지'], [(a, olink(nm, v, pid), so, fo, tk) for a, v, nm, pid, so, fr, fo, tk in STUDENTS], k=True)
 + '<div class="g g3" style="margin-top:14px">'
 '<div class="card"><span class="lab">패턴 1</span><h3>첫 1초에 공식 두세 개</h3><p class="small">"숫자 + 권위 + 의외의 조합"처럼 겹쳐 씁니다. 틀은 <a href="copy.html#patterns">STEP 1</a>에.</p></div>'
 '<div class="card"><span class="lab">패턴 2</span><h3>권위는 보여 준다</h3><p class="small">약사 가운, "경력 ○년", 세계적인 선수의 동작처럼 1초 안에 눈에 보이는 권위.</p></div>'
 '<div class="card"><span class="lab">패턴 3</span><h3>의심은 영상 안에서 지운다</h3><p class="small">경락 사례는 의심 여덟 개에 대사로 하나씩 답했습니다. 반박 제거는 끝까지 보게 하는 데도 통합니다.</p></div>'
 '<div class="card"><span class="lab">패턴 4</span><h3>논란 → 댓글 → 노출</h3><p class="small">곱셈 풀이, 명품 등급, 쓰지 말라는 기름처럼 의견이 갈리는 주제에서 댓글이 쌓였습니다.</p></div>'
 '<div class="card"><span class="lab">패턴 5</span><h3>화려함은 필수가 아니다</h3><p class="small">검은 배경에 글자만 537만, 한 장면에 자막만 149만. 긴 설명은 캡션으로.</p></div>'
 '<div class="card"><span class="lab">패턴 6</span><h3>경고는 해결책까지</h3><p class="small">"위험해요"로 끝내지 않고 해결책과 "댓글 달면 보내 드려요"까지. 내가 겪은 이야기는 반박당하지 않습니다.</p></div>'
 '</div>', '수강생 16편'))

# =====================================================================
# 프롬프트 모음: 직접 쓴 전체 프롬프트 2개
# =====================================================================
_pi = [x[0] for x in PR]
PR.insert(_pi.index('p-step2') + 1, ('p-clone', '레퍼런스 분석 · 내 업종 대본 기획', '레퍼런스', P_REF_FULL, '같은 흐름으로 다시 쓴 버전. 내 정보 칸은 <a href="reference.html#builder">대본 기획 폼</a>에서 채우면 편합니다.'))
_pi = [x[0] for x in PR]
PR.insert(_pi.index('p-objection') + 1, ('p-doubt', '반박 제거: 의심 뽑고 3단 카피', '매출', P_OBJ_FULL, '업종과 상품만 넣으면 AI가 먼저 질문합니다. 같은 흐름으로 다시 쓴 버전.'))
for i, x in enumerate(PR):
    if x[2] in ('레퍼런스 STEP 1', '레퍼런스 STEP 2'):
        PR[i] = (x[0], x[1], '레퍼런스', x[3], x[4])
_USED = {'p-step1': ('reference.html#step1', 2, '릴스 1개 쪼개기'), 'p-step2': ('reference.html#step2', 2, '계정 통째로 분석'),
         'p-clone': ('reference.html#step3', 2, '내 업종 대본으로 옮기기'), 'p-card': ('reference.html#card', 2, '카드뉴스 계정 분석'),
         'p-topic': ('reference.html#flag', 2, '깃발 꽂기'), 'p-cardmake': ('ai.html#cardnews', 3, '카드뉴스 만들기'),
         'p-objection': ('sales.html#ai-diag', 4, 'AI 진단'), 'p-doubt': ('sales.html#copy3', 4, '3단 카피'),
         'p-editor': ('ai.html#editor', 3, '편집기 만들기'), 'p-edit': ('ai.html#edit', 3, '편집을 몰라도 되는 이유'),
         'p-char': ('ai.html#shorts', 3, "'만약에' AI 쇼츠"), 'p-score': ('ai.html#role', 3, '70점 규칙')}
def _where(pid):
    u = _USED.get(pid)
    return f'<p class="small" style="margin:8px 0 0"><a href="{u[0]}">쓰는 자리: STEP {u[1]} › {u[2]} →</a></p>' if u else ''
pr_secs = []
_groups = {}
for pid, title, grp_, text, note in PR:
    _groups.setdefault(grp_, []).append((pid, title, text, note))
for gi_, (grp_, items) in enumerate(_groups.items(), 1):
    inner = '<div class="g g2">' + ''.join(
        f'<div class="card prompt-wrap" id="{pid}"><h3>{title}</h3>{prompt(text, note)}{_where(pid)}</div>' for pid, title, text, note in items) + '</div>'
    pr_secs.append(S(f'pg{gi_}', f'{gi_:02d}', grp_, '', inner))

# 순서 조정: 이론 요약은 레퍼런스 페이지 맨 끝(참고용), 첫 영상 계획은 방법을 다 본 뒤
ref.append(ref.pop(_idx(ref, 'theory')))
_f15 = ai.pop(_idx(ai, 'format15')); ai.insert(_idx(ai, 'edit') + 1, _f15)

# 프롬프트 모음에만 있던 프롬프트를 쓰이는 자리에 배치 (모음과 같은 원본 PR에서 가져옴)
_PRD = {x[0]: x for x in PR}
def _pblock(pid, head):
    _, title, grp_, text, note = _PRD[pid]
    return f'<div class="card prompt-wrap" style="margin-top:14px"><h3>{head}</h3>{prompt(text, note)}</div>'
def _end(block):
    def f(h):
        i = h.rindex('</section>'); return h[:i] + block + h[i:]
    return f
_mod(ref, 'flag', _end(_pblock('p-topic', '프롬프트 · 정한 공식으로 주제 10개 뽑기')))
def _role_p(h):
    a = '완벽을 기다리다 안 올리는 것보다 낫습니다.</p>'
    assert h.count(a) == 1
    _, title, grp_, text, note = _PRD['p-score']
    return h.replace(a, a + '<h4>프롬프트 · 공식 기준으로 점수 매기기</h4>' + prompt(text, note), 1)
_mod(ai, 'role', _role_p)
def _editor_p(h):
    a = '</ol>'
    i = h.index(a) + len(a)
    _, title, grp_, text, note = _PRD['p-editor']
    return h[:i] + '<h4>프롬프트 · 편집기 만들기</h4>' + prompt(text, note) + h[i:]
_mod(ai, 'editor', _editor_p)
