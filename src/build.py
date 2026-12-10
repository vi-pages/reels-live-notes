# -*- coding: utf-8 -*-
"""릴스 학습 노트 사이트 빌더: python src/build.py → 레포 루트의 *.html + assets/search-index.js"""
import html, json, re, os

OUT = os.environ.get('SITE_OUT', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # src/의 상위 = 레포 루트

PAGES = [  # key, file, nav label, short, css class, color var
    ('hook',    'copy.html',      '첫 1초 카피',   '카피',     'p-hook',    '#c7380f', '#fff1ec'),
    ('ref',     'reference.html', '레퍼런스 쪼개기', '레퍼런스', 'p-ref',     '#2458e6', '#edf2ff'),
    ('ai',      'ai.html',        'AI로 만들기',    'AI 제작',  'p-ai',      '#6b3ae8', '#f2edff'),
    ('sales',   'sales.html',     '매출로 바꾸기',  '매출',     'p-sales',   '#0b7a45', '#e8f6ee'),
    ('fb',      'feedback.html',  '피드백·점검',    '피드백',   'p-fb',      '#c2226a', '#fdecf3'),
    ('cases',   'cases.html',     '사례로 배우기',  '사례',     'p-cases',   '#955f00', '#fff6e0'),
    ('faq',     'faq.html',       '운영 Q&A',      'Q&A',      'p-faq',     '#06777a', '#e6f5f5'),
    ('prompts', 'prompts.html',   '프롬프트 모음',  '프롬프트', 'p-prompts', '#17171c', '#ececec'),
]
P = {p[0]: p for p in PAGES}

# 학습 단계: key -> (번호, 동사형 단계명, 이 단계를 마치면, 핵심 3가지)
STEPS = {
    'hook':  (1, '멈춰 세우기', '스크롤을 멈추게 하는 첫 줄을 쓸 수 있어요',
              ['첫 줄에 힘의 80%: 0.3초 안에 멈춰 세우기', '추상어 대신 숫자·이름·장면, 권위는 빌려 오기', '100만 릴스 첫 1초 틀 16가지로 시작']),
    'ref':   (2, '근거 찾기', '잘된 릴스를 쪼개 내 업종 대본으로 옮길 수 있어요',
              ['같은 업종·비슷한 규모의 잘된 릴스 고르기', '쪼개기 표와 AI로 왜 터졌는지 찾기', '같은 구조로 내 대본 받고 10개 올리기']),
    'ai':    (3, '빠르게 만들기', '얼굴·편집 실력 없이도 첫 영상을 만들 수 있어요',
              ['클로드 코드 20분 세팅, 지시는 네 칸', '얼굴 없이 15초 포맷으로 첫 영상', '실행은 AI, 판단은 나: 70점이면 올리기']),
    'sales': (4, '매출로 잇기', '조회수를 문의·구매로 바꾸는 장면을 설계할 수 있어요',
              ['손님의 의심 다섯 개를 손님 말투로', '의심마다 장면·셀링포인트 하나', '3단 카피와 프로필·CTA로 문의까지']),
    'fb':    (5, '점검하고 다시', '올리기 전후로 점검하고 다음 영상을 기획할 수 있어요',
              ['조회수·매출 = 공식 × 피드백', '셀프 3질문과 체크리스트로 점검', '한 문장으로 다음 영상 기획']),
}
STEP_KEYS = ['hook', 'ref', 'ai', 'sales', 'fb']
RES_KEYS = ['cases', 'faq', 'prompts']

def e(s): return html.escape(s, quote=True)

def nav(cur):
    items = []
    for k in STEP_KEYS + RES_KEYS:
        _, f, lab, short, cls, c, bg = P[k]
        on = ' class="on"' if k == cur else ''
        if k == RES_KEYS[0]:
            items.append('<i class="sep" aria-hidden="true"></i>')
        num = f'<b class="sn" style="background:{c}">{STEPS[k][0]}</b>' if k in STEPS else f'<b style="background:{c}"></b>'
        items.append(f'<a href="{f}"{on}>{num}<span>{short if k in STEPS else lab}</span></a>')
    return ('<header class="top"><div class="wrap"><a class="logo" href="index.html"><i></i>릴스 학습 노트</a>'
            f'<nav class="pnav" aria-label="학습 단계와 자료">{"".join(items)}</nav></div></header>')

def read_min(sections):
    txt = re.sub(r'<[^>]+>', '', ''.join(s for _, _, s in sections))
    return max(2, round(len(re.sub(r'\s+', '', txt)) / 550))

FOOT = ('<footer><div class="wrap">2026년 12월 10일 유튜브 라이브 「2026 올인원 릴스: 100만 조회수부터 매출까지」(진행 이상한마케팅 김지우, 자청)의 내용을 '
        '수강생 학습용으로 정리했습니다. 수치는 라이브 화면과 발언 기준이며, 같은 결과를 보장하지 않습니다. '
        '시간 표시(예: <span class="ts">01:03</span>)는 라이브 원본에서의 위치입니다. 라이브 참여자에게 함께 제공된 자료(전자책, 수강생 100만 릴스 분석, AI 지침, 세팅 매뉴얼)의 내용도 같은 기준으로 각 단계에 반영했고, 원문은 옮기지 않았습니다.</div></footer>')

def tidy(h):
    h = h.replace(' ✕</span>', '</span>').replace(' ○</span>', '</span>')
    LAB = r'<span class="lab">((?:(?!</span>).)*)</span>'
    h = re.sub(LAB + r'\s*<h3>', r'<h3><span class="tag">\1</span>', h)
    h = re.sub(LAB, r'<h3 class="lab">\1</h3>', h)
    h = re.sub(r'<h4([^>]*)>', lambda m: '<h3 class="sub"' + m.group(1) + '>', h).replace('</h4>', '</h3>')
    def nodash(m): return m.group(0).replace(' — ', ': ')
    h = re.sub(r'<(h[1-3])[^>]*>.*?</\1>', nodash, h, flags=re.S)
    h = re.sub(r'<nav class="toc".*?</nav>', nodash, h, flags=re.S)
    return h

def doc(title, body, cls='', desc=''):
    body = tidy(body)
    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="assets/bento.css">
</head>
<body class="{cls}">
{body}
{FOOT}
<script src="assets/search-index.js"></script>
<script src="assets/site.js"></script>
</body>
</html>
'''

def fig(img, cap, ts=''):
    t = f'<span class="ts">{ts}</span>' if ts else ''
    return f'<figure><img src="assets/img/{img}.jpg" alt="{e(cap)}" loading="lazy"><figcaption>{t}{cap}</figcaption></figure>'

def prompt(text, note=''):
    n = f'<p class="small muted" style="margin-top:8px">{note}</p>' if note else ''
    return f'<pre class="prompt" data-text="{e(text)}">{e(text)}</pre>{n}'

def ba(before, after, bl='BEFORE', al='AFTER'):
    return f'<div class="ba"><div class="b"><small>{bl}</small>{before}</div><div class="arrow" aria-hidden="true"></div><div class="a"><small>{al}</small>{after}</div></div>'

def sec(id, no, title, lead, inner):
    l = f'<p class="lead">{lead}</p>' if lead else ''
    return f'<section class="sec" id="{id}"><h2>{title}</h2>{l}{inner}</section>'

def page(key, h1, intro, keybox, sections, title_suffix=''):
    k, f, lab, short, cls, c, bg = P[key]
    mins = read_min(sections)
    toc = ''.join(f'<a href="#{sid}">{stitle}</a>' for sid, stitle, _ in sections)
    body = nav(key)
    if key in STEPS:
        n, verb, goal, keys = STEPS[key]
        dots = ''.join(f'<a href="{P[s][1]}" class="{"on" if s == key else ("done" if STEPS[s][0] < n else "")}" title="STEP {STEPS[s][0]} {P[s][2]}">{STEPS[s][0]}</a>' for s in STEP_KEYS)
        crumb = f'<a class="crumb" href="index.html">← 홈</a><div class="stepbar">{dots}<span>STEP {n} / 5 · 약 {mins}분</span></div>'
        chip = f'STEP {n} · {verb}'
        side = (f'<div class="key"><b>이 단계를 마치면</b><p class="goal">{goal}</p>'
                f'<b>핵심 3가지</b><ol class="key3">{"".join(f"<li>{x}</li>" for x in keys)}</ol></div>')
        i = STEP_KEYS.index(key)
        prev = (P[STEP_KEYS[i-1]][1], f'STEP {i} · {P[STEP_KEYS[i-1]][2]}', '이전 단계') if i > 0 else ('index.html', '홈', '처음으로')
        nxt = (P[STEP_KEYS[i+1]][1], f'STEP {i+2} · {P[STEP_KEYS[i+1]][2]}', '다음 단계') if i < 4 else ('index.html#tools', '만들 때 쓰는 도구', '다 배웠다면')
    else:
        crumb = f'<a class="crumb" href="index.html">← 홈</a><div class="stepbar"><span>자료 · 필요할 때 찾아보기 · 약 {mins}분</span></div>'
        chip = f'자료 · {lab}'
        side = f'<div class="key"><b>이렇게 쓰세요</b><p class="goal" style="margin:0">{keybox}</p></div>'
        prev = ('index.html', '홈', '처음으로')
        nxt = (P['hook'][1], 'STEP 1 · 첫 1초 카피', '순서대로 배우기')
    body += (f'<div class="wrap phead">{crumb}'
             f'<div class="ptitle"><div><h1>{h1}</h1><p>{intro}</p></div>{side}</div></div>')
    body += f'<nav class="toc" aria-label="이 페이지 목차"><div class="wrap">{toc}</div></nav>'
    body += '<main class="wrap">' + ''.join(s for _, _, s in sections)
    body += (f'<div class="pager"><a href="{prev[0]}"><small>{prev[2]}</small><b>{prev[1]}</b></a>'
             f'<a class="next" href="{nxt[0]}"><small>{nxt[2]}</small><b>{nxt[1]}</b></a></div></main>')
    title = f'STEP {STEPS[key][0]}. {lab}' if key in STEPS else lab
    return doc(f'{title} — 릴스 학습 노트', body, cls, intro)

def S(id, no, title, lead, inner, toc=None):
    return (id, toc or title, sec(id, no, title, lead, inner))

# =====================================================================
# 1. 첫 1초 카피
# =====================================================================
hook = [
S('why', '01', '왜 첫 1초인가', '사람들은 릴스를 자기 전, 출근길, 화장실에서 "뇌를 비우고" 봅니다. 손가락이 넘기는 데 걸리는 시간은 0.3초. 그 안에 멈춰 세우지 못하면 내용이 아무리 좋아도 보이지 않습니다.',
 '<div class="g g-73">'
 '<div class="card"><span class="lab">1,600건 피드백에서 가장 많이 막힌 곳</span>'
 '<div class="g g3" style="margin:6px 0 14px"><div><div class="num-big">38%</div><b>카피</b></div><div><div class="num-big">34%</div><b>첫 1~3초</b></div><div><div class="num-big">28%</div><b>레퍼런스</b></div></div>'
 '<p>강사가 실제로 가장 자주 반복한 피드백도 같은 순서였습니다. 그래서 규칙은 하나입니다.</p>'
 '<p class="quote">첫 1초 카피 한 줄에 힘의 80%를 쏟으세요.<cite>여기서 카피 = 영상이 시작되자마자 화면 위에 뜨는 첫 문장</cite></p></div>'
 + fig('feedback-1600-stats', '피드백 게시판 키워드 집계: 카피 38% · 첫 1~3초 34% · 레퍼런스 28%', '00:54') +
 '</div>', '왜 1초'),
S('ab', '02', '같은 그림, 첫 줄만 바꾼 실험', 'AI에게 "연애 심리 릴스 첫 줄 써 줘"라고 하면 대개 그럴듯한 "좋은 말"이 나옵니다. 그 첫 줄이 조회수 100, 사람이 고친 첫 줄이 116.4만이었습니다.',
 '<div class="g g2">'
 '<div class="card">' + ba('남자의 진심이 담긴 특별한 사랑의 신호<br><b>조회수 100</b>', '남자가 여자를 사랑하면 자주 하는 말 top 5<br><b>조회수 116.4만</b>') +
 '<h4>116만 첫 줄의 세 요소</h4><div class="tbl-wrap"><table class="tbl"><tr><th>문구</th><th>요소</th><th>효과</th></tr>'
 '<tr><td>남자가 여자를 사랑하면</td><td class="k">장면</td><td>"우리 얘기네" 하고 상황이 떠오름</td></tr>'
 '<tr><td>자주 하는 말</td><td class="k">들리는 말</td><td>머릿속에 목소리가 들림</td></tr>'
 '<tr><td>top 5</td><td class="k">숫자</td><td>"다섯 개만 보면 끝" → 끝까지 봄</td></tr></table></div>'
 '<p class="small muted" style="margin-top:10px">"진심·특별한"은 쓴 사람 눈에만 그림이 보이는 말입니다. 같은 내용을 <b>세어 볼 수 있는 말</b>(숫자·이름·장면)로 바꾸세요. AI가 쓴 첫 줄은 내가 고쳐야 합니다.</p></div>'
 '<div class="g">' + fig('first-line-100-vs-1164k', '그림은 똑같고 첫 줄만 달라요: 조회수 100 vs 116.4만', '00:57') + fig('first-line-3-elements', '116만 첫 줄에 들어간 세 가지: 장면 · 들리는 말 · 숫자', '00:59') + '</div>'
 '</div>', '첫 줄 실험'),
S('quiz', '03', '연습: 처음 보는 사람이 펜을 판다면', '어떤 말이 들려야 끝까지 들을까요?',
 '<div class="g g3">'
 '<div class="card"><span class="lab">1번</span><h3>"제가 진짜 열심히 만들었어요"</h3><p class="muted">열심히 안 만드는 사람은 없습니다. 추상적이라 아무것도 증명하지 못합니다.</p></div>'
 '<div class="card"><span class="lab">2번</span><h3>"25년 동안 제품 디자이너로 일했습니다"</h3><p class="muted">좋은 말이지만 "장인이구나"까지만 갑니다. 내게 어떤 이득인지는 검증되지 않습니다.</p></div>'
 '<div class="card soft"><span class="lab">정답 · 3번</span><h3>"10만 개 넘게 팔렸습니다"</h3><p>이미 검증된 것이라 고민할 시간을 줄여 줍니다. 남이 확인할 수 있는 숫자가 가장 강합니다.</p></div>'
 '</div>', '연습 퀴즈'),
S('seven', '04', '첫 줄 카피 공식 7가지', '손가락을 멈추게 하는 일곱 가지 문장 틀입니다. 영상 하나에 공식 하나만 제대로 넣어도 됩니다.',
 '<div class="g g-73"><div class="tbl-wrap"><table class="tbl"><tr><th>#</th><th>공식</th><th>정의</th><th>라이브 속 예</th></tr>'
 '<tr><td>01</td><td class="k">상식 파괴</td><td>모두가 믿는 상식을 뒤집기</td><td>"겉으론 무심해도 사귀면 내 사람에겐 다 해 주는 진국 MBTI 1위는 ISTP" (100만, 공유 3.6만)</td></tr>'
 '<tr><td>02</td><td class="k">추상어의 저주</td><td>막연한 말 대신 숫자와 장면</td><td>"남편없이 5년 버틴 엄마 졸업식 편지에 무너졌습니다" (100 → 288만)</td></tr>'
 '<tr><td>03</td><td class="k">자아 훔쳐내기</td><td>"이거 내 얘기인데?" 만들기</td><td>—</td></tr>'
 '<tr><td>04</td><td class="k">금지/위협</td><td>"하지 마세요"로 멈춰 세우기</td><td>"초음파세척기 제발 속지마세요", "이건 절대 하지 마세요 두피 박살 습관"</td></tr>'
 '<tr><td>05</td><td class="k">권위 부여</td><td>전문가·연구·숫자로 믿게 하기</td><td>"삼성전자를 그만두고 펜 하나 만들겠다고 나왔습니다" (95만)</td></tr>'
 '<tr><td>06</td><td class="k">마인드리딩</td><td>속마음을 먼저 말해 주기</td><td>"차가워 보여도 내 사람은 다 챙겨"를 대신 말해 줌 → 저장·공유</td></tr>'
 '<tr><td>07</td><td class="k">뭐야 이게?</td><td>결론을 숨겨 끝까지 보게 하기</td><td>"다 해 준다"가 뭔지 숨겨 뒷장·캡션을 보게 함</td></tr>'
 '</table></div>'
 '<div class="g">' + fig('copy-formula-7', '첫 줄에서 손가락을 멈추게 하는 릴스 카피 공식 7가지', '01:03') +
 '<div class="callout tip"><b>왕초보는 두 개부터.</b> 1,600건 피드백에서 가장 많이 놓친 것이 <b>추상어의 저주</b>와 <b>권위 부여</b>입니다. "추상어의 저주만 할 줄 알아도 나머지는 다 들어 있다"고 할 만큼 핵심입니다.</div></div></div>', '카피 공식 7'),
S('abstract', '05', '추상어의 저주 — 1초 만에 그림이 떠오르게', '사람마다 다르게 해석되는 말을 쓰지 마세요. 주관적인 말 대신 숫자와 구체적인 장면으로 바꿉니다.',
 '<div class="g g2"><div class="card"><span class="lab">이렇게 고치세요</span>'
 + ba('양이 많아요', '성인 남자 둘이 먹고 남는 양')
 + ba('돈 잘 버는 법', '퇴근 후 2시간으로 월 __만 원')
 + ba('제 인생에 가장 큰 실패', '2억 원을 날린 실패')
 + ba('5년은 버텼는데.. 오늘은 못 버텼습니다 <b>(100)</b>', '남편없이 5년 버틴 엄마 졸업식 편지에 무너졌습니다 <b>(288만)</b>')
 + '<h4>쓰지 말아야 할 말의 예</h4><p class="small"><span class="pill">돈 잘 버는 법</span><span class="pill">성공하는 법</span><span class="pill">요즘 인기 있는 헤어</span><span class="pill">세상에서 제일 맛있는 곳</span><span class="pill">맛이 진해요</span><span class="pill">공부 잘하는 법</span></p></div>'
 '<div class="g">' + fig('case-100-to-288', '영상은 그대로, 첫 카피만 바꿔 조회수 100 → 288만', '01:03') +
 '<div class="card"><h3>288만 카피에 들어간 것</h3><ul class="dot"><li><b>남편</b> — 구체적인 키워드</li><li><b>5년</b> — 숫자</li><li><b>졸업식 편지에 무너졌다</b> — 구체적인 장면</li></ul><p class="small muted">"사람들은 기다려 주지 않는다. 1초 만에 무슨 상황인지 카피로 알려 줘야 한다."</p></div></div></div>', '추상어의 저주'),
S('authority', '06', '권위 부여 — 내가 말하면 자랑, 남이 말하면 증거', '남의 이름·숫자·시간을 빌려 오세요. "열심히 만들었어요"는 내 말이고, "삼성전자 · 25년 · 10만 개"는 남이 확인할 수 있는 말입니다.',
 '<div class="g g-37"><div class="g">' + fig('authority-samsung', '같은 사람, 같은 이야기. 회사 이름 하나만 넣었어요', '01:19') +
 '<div class="card">' + ba('대기업 그만두고 창업했습니다', '삼성전자를 그만두고 펜 하나 만들겠다고 나왔습니다') + '<p class="small muted" style="margin-top:10px">삼성전자나 하버드가 아니어도 됩니다. "청소업체 10년 차" 같은 내 경력도 권위입니다. 단, 권위도 구체적인 키워드로 말해야 합니다.</p></div></div>'
 '<div class="card"><h3>내세울 권위가 없을 때 쓰는 3가지</h3><ol class="steps">'
 '<li><div><b>타인의 권위 빌려 오기</b><span>"하버드 졸업생이 추천하는 공부법", "조회수 300만 터진 그 제품, 제가 써 봤습니다", "30만 팔로워 ○○님이 추천한 욕실템"</span></div></li>'
 '<li><div><b>논문·연구 결과 인용</b><span>"하버드대 연구에 따르면 하루 7시간 수면이 집중력을 30% 높입니다". 실제로 쓸 때는 출처(저자·연도·학술지)를 꼭 확인하고 밝히세요.</span></div></li>'
 '<li><div><b>내 경험으로 간접 증명</b><span>"3개월 직접 해 보고 __kg 빠진 방법", "__곳 다녀 보고 정착한 한 곳", "1년 300권 읽고 뽑은 인생책 1권". 앞으로 할 경험("일주일 동안 책 10권 읽어 볼게요")도 됩니다.</span></div></li></ol>'
 '<h4>권위 카피 예시</h4><ul class="dot small"><li>하버드 심리학 박사가 매일 하는 집중력 훈련법</li><li>20만 명을 가르친 영어 강사가 말하는 문법 공부의 함정</li><li>10년차 부동산 투자자가 절대 안 사는 아파트 특징</li><li>1억 쓰고 정착한 피부과 시술 TOP 4</li></ul></div></div>'
 '<div class="g g2" style="margin-top:14px">'
 '<div class="card"><span class="lab">사례 · 하루 만에 100만</span><h3>검은 배경에 글자만: "하버드대학교 / 당신이 몰랐던 8가지 심리학 사실"</h3><ul class="dot"><li>하버드대학교 → 권위 부여</li><li>8가지 → 추상어의 저주 피하기</li><li>당신이 몰랐던 → 불안·놓칠까 봐(FOMO) 자극</li></ul><p class="small muted">직장인 부업 수강생, 총 125만.</p></div>'
 '<div class="card"><span class="lab">사례 · 80만</span><h3>"국내외 분유 22개 논문" · "최고의 분유 vs 최악의 분유"</h3><ul class="dot"><li>논문 → <b>22개</b> 논문 (숫자로 구체화)</li><li>최고 vs 최악 비교 구조 → 엄마들의 불안 자극</li><li>약사가 아니어도 <b>약사 가운</b>을 입어 권위를 더함. "내 분야 사람들이 어떤 옷을 입고 말하는지가 중요"</li></ul></div>'
 '</div>', '권위 부여'),
S('combo', '07', '한 장에 공식 여러 개 — 카드뉴스 예', '공식은 겹쳐 쓸 수 있습니다. 100만 회·공유 3.6만이 나온 카드뉴스 한 장에는 네 가지가 들어 있었습니다.',
 '<div class="g g-73">' + fig('istp-4-formulas', '"겉으론 무심해도 막상 사귀면 내 사람에겐 다 해 주는 진국 MBTI 1위는 ISTP"에 들어간 공식 4개', '01:59') +
 '<div class="card"><ol class="num"><li><b>상식 파괴</b> — "ISTP는 차갑다"는 통념을 뒤집음</li><li><b>마인드리딩</b> — "차가워 보여도 내 사람은 다 챙겨"라는 속마음을 대신 말해 줌 → 저장·공유</li><li><b>권위 부여</b> — "MBTI 1위"라는 순위 형식</li><li><b>뭐야 이게?</b> — "다 해 준다"가 뭔지 숨겨 뒷장과 캡션을 보게 함</li></ol>'
 '<h4>그 밖에 라이브에서 나온 기법</h4><ul class="dot small"><li><b>비교 구조</b>: "최고의 ○○ vs 최악의 ○○"</li><li><b>불안·FOMO</b>: "당신이 몰랐던", "이거 놓치면 ○○ 못 받습니다" (육아 계정의 치트키)</li><li><b>숫자 이득</b>: "3인분인데 1인분 더 주는 집", "가격은 절반"</li></ul></div></div>', '공식 겹쳐 쓰기'),
S('thumb', '08', '썸네일·첫 화면 이미지', '카피가 1초 만에 그려지는 이미지여야 합니다. AI 인물이든, 연예인이든, 나든 상관없습니다.',
 '<div class="g g3">'
 '<div class="card"><h3>얼굴은 정면, 감정이 보이게</h3><p>뒷모습·옆모습보다 얼굴이 잘 보이는 정면. "인물이 작게 나오거나 표정에 감정이 안 보이면 안 터진다." 카피의 감정(교활함, 쎄함, 설렘)이 얼굴에 들어 있어야 합니다.</p></div>'
 '<div class="card"><h3>글자는 한 줄, 15자 안팎</h3><p>썸네일에 글자를 9줄 넣은 계정에 대한 즉석 피드백: "카피는 15자 이하로, 한 줄만." 예: "교통사고 놓치면 안 되는 200만 원" 대신 <b>"이거 놓치면 200만 원 손해 봅니다"</b>.</p></div>'
 '<div class="card"><h3>얼굴이 싫다면</h3><p>① AI 이미지로 인물을 만들거나 ② 손·제품·장면만 찍습니다. 어느 쪽이든 첫 1초 카피가 있어야 터집니다. "카피가 좋으면 하늘만 찍어도 터진다."</p><p class="small muted">연예인 사진은 출처를 밝히거나 무료로 검증된 사이트에서. AI 이미지를 쓰면 인스타그램의 AI 라벨을 체크하세요.</p></div>'
 '</div>', '썸네일'),
S('check', '09', '첫 줄 점검 5문항', '올리기 전에 첫 줄 하나만 놓고 확인하세요.',
 '<div class="card"><ul class="chk">'
 '<li>숫자·이름·장면 중 하나 이상이 들어 있나?</li>'
 '<li>"진심, 특별한, 맛있어요, 양 많아요" 같은 추상어가 빠졌나?</li>'
 '<li>1초 만에 누가·어디서·무슨 상황인지 알 수 있나?</li>'
 '<li>남이 확인할 수 있는 권위(이름·숫자·기간·상·경력)가 있나? 없다면 타인 권위·연구·내 경험 중 하나를 썼나?</li>'
 '<li>명령형("○○하세요!")으로 끝나 궁금증 없이 넘기게 되지는 않나? 숫자는 하나만 썼나?</li>'
 '</ul></div>', '점검 5문항'),
]

# =====================================================================
# 2. 레퍼런스
# =====================================================================
REF_P1 = '''[잘된 릴스 링크]
이 영상이 잘 된 이유 분석해줘. 대본/영상/초반 후킹/댓글 반응까지 모두 파악해서 0.1초 단위로 분석해주고, 성공공식을 10가지로 공식화해서 대시보드로 보기 쉽게 정리해줘'''
REF_P2 = '''[분석할 계정 링크 1]
[분석할 계정 링크 2]

이 ○○ 채널들의 영상을 조회수 높은 순서로 모두 정리해줘
채널마다 조회수 상위 TOP10,
반대로 조회수 낮은 하위 TOP10을 골라서
카피, 썸네일, 초반3초, 대본, 내용구성, 장면(각도/구도/음식종류등), 자막, 폰트, 소리, TTS, 캡션, 고정댓글, 댓글 반응까지 모두 분석

그 다음
1. 채널마다 성공공식 10가지로 수식화 공식화 해줘. 실패 공식도
2. ○○ 채널의 공통점을 모두 합친 최종 성공공식도 같이 보여줘
3. 이 계정의 타겟과 좋아하는 포인트도 분석해줘'''
REF_P3 = '''[카드뉴스 계정 링크]
이 페이지 학습해서 → 카드뉴스 가장 공유수 많은 거 top 5개 썸네일, 본문, 마지막장, 캡션, 댓글반응 모두 분석해서 성공공식 10가지로 수식화해줘.'''

ref = [
S('what', '01', '레퍼런스 = "잘될 거라는 근거"', '"무슨 근거로 잘될 거라고 생각해요?"에 답할 수 있어야 합니다. 레퍼런스는 <b>내 분야에서 50만·100만 이상 터진 릴스</b>입니다.',
 '<div class="g g-37">'
 '<div class="card"><h3>쪼개서 볼 것</h3><p><span class="pill">첫 줄 카피</span><span class="pill">썸네일</span><span class="pill">초반 3초</span><span class="pill">대본</span><span class="pill">구성·마지막 장면</span><span class="pill">자막·폰트</span><span class="pill">소리</span><span class="pill">캡션</span><span class="pill">고정 댓글</span><span class="pill">댓글 반응</span></p>'
 '<p class="small muted">그냥 보면 "잘 터졌네"로 끝납니다. 나노 단위로 쪼개야 "왜 터졌는지"가 보입니다.</p></div>'
 '<div class="g g-73">' + fig('reference-nano', '레퍼런스를 나노 단위로 쪼갠 예: 유치원 졸업식 이모 오열 영상', '01:29') +
 '<div class="card"><ol class="num small"><li><b>첫 줄 카피</b> — 유치원 졸업식에 이모 오열</li><li><b>의외의 인물</b> — 엄마가 아니라 이모</li><li><b>감정</b> — 손으로 입을 막고 펑펑</li><li><b>대비</b> — 옆에서 멀뚱한 아기</li><li><b>댓글 부르는 자막</b> — 진짜 웃기는 이모야</li></ol></div></div>'
 '</div>', '레퍼런스란'),
S('pick', '02', '레퍼런스 고르는 기준', '아무 인기 계정이나 보면 안 됩니다. 내가 따라갈 수 있는 거리에 있는 계정을 고르세요.',
 '<div class="g g3">'
 '<div class="card"><span class="lab">기준 1</span><h3>왕초보는 같은 업종부터</h3><p>미용을 하는데 스테이크집 릴스를 보면 안 됩니다. 내 분야 사람들이 어떤 포인트를 보는지부터 익힙니다.</p></div>'
 '<div class="card"><span class="lab">기준 2</span><h3>나와 비슷한 규모</h3><p>팔로워 10만·100만 계정은 팬층과 실력 격차가 너무 큽니다. <b>팔로워 1만 이하인데 최근 100만이 몇 개 나온, 막 성장하는 계정</b>이 가장 좋은 교재입니다.</p></div>'
 '<div class="card"><span class="lab">기준 3</span><h3>같은 업종이 적으면 "구매 방식"이 비슷한 업종</h3><p>폰케이스·네일아트·커스텀 케이크는 모두 몇천~몇만 원대로 "친구 선물, 기분 전환"에 바로 사는 상품이라 영상 형식이 비슷합니다. 상품의 특징을 이해하면 레퍼런스가 넓어집니다.</p></div>'
 '</div><div class="card soft" style="margin-top:14px"><span class="lab">실패에서 배우기</span><p style="margin:0">펜 브랜드 대표는 처음에 유명 문구 브랜드를 레퍼런스로 예쁜 광고형 릴스를 만들었다가 성과가 없었습니다. 이미 신뢰가 쌓인 대형 브랜드는 맞지 않는 레퍼런스였습니다. "펜 말고 대표님을 브랜딩하세요"라는 피드백을 받고 대표의 이력을 첫 줄에 넣자 95만이 나왔습니다.</p></div>', '고르는 기준'),
S('step1', '03', 'STEP 1 · 릴스 1개를 1초 단위로 쪼개기', '잘된 릴스 하나를 AI(클로드)에 넣고 장면·자막·소리를 쪼개 달라고 합니다. 그냥 "분석해 줘"가 아니라 무엇을, 어떤 형태로 받을지까지 말하세요.',
 '<div class="g g2"><div class="card prompt-wrap"><h3>라이브 시연 프롬프트</h3>' + prompt(REF_P1, '결과는 글보다 <b>대시보드</b>로 받으세요. 글은 눈이 아파 끝까지 안 읽게 됩니다. 인스타그램 링크는 클로드 코드에서 읽을 수 있습니다.') + '</div>'
 '<div class="g">' + fig('step1-prompt', 'STEP 1: 릴스 링크 하나로 0.1초 단위 분석 요청', '01:33') +
 '<div class="card"><span class="lab">결과 예 · 42초 스테이크집 릴스</span><p class="small">"회장님 댁인 줄 → 스테이크집" 반전으로 4초 안에 붙잡고, 85,000원을 다른 집 20~30만 원 옆에 세워 "안 가면 손해"로 끝낸 가격 반전형 릴스.</p>'
 '<p class="small muted">구조: 명품 비유(0초) → 착각 반전(~4초) → 증거 → 가게 이름(8초) → 공간 체험 → 시즐 → 코스 → 가격 3.3초 정지 → 비교 계산 → "연인이랑 가세요" + 루프</p>'
 '<div class="callout warn small">이 릴스는 유명인 리포스트라는 외부 요인도 컸습니다. 공식만 따라 하면 같은 숫자가 나온다고 기대하면 안 됩니다. AI 분석에도 이런 단서를 확인하세요.</div></div></div></div>', 'STEP 1'),
S('step2', '04', 'STEP 2 · 계정 하나를 통째로 분석해 "내 분야 공식" 만들기', '잘된 계정 2~3개의 상위 10개와 하위 10개를 비교하면, 내 분야에서 무엇이 터지고 무엇이 망하는지 기준이 생깁니다.',
 '<div class="g g2"><div class="card prompt-wrap"><h3>라이브 시연 프롬프트 (맛집 계정 2곳)</h3>' + prompt(REF_P2, '○○ 자리에 내 분야(맛집, 인테리어, 책…)를 넣으세요. 공식마다 <b>예시 릴스를 붙여 달라</b>고 하면 이해가 훨씬 빠릅니다.') + '</div>'
 '<div class="g">' + fig('step2-food-formula', 'STEP 2 결과: 맛집 릴스 성공공식 수식', '01:38') +
 '<div class="card dark"><span class="lab">결과로 나온 맛집 릴스 공식</span><p style="color:#fff;font-weight:700;line-height:1.55;margin:0 0 10px">조회수 = (숫자 이득 × 시간 압박 × 비교·권위) × 첫 0.5초 군침 장면 × 고정 자막 틀 × (저장 이유 + 댓글 유도) ÷ (광고 티 + 가격 부담 + 좁은 지역)</p>'
 '<ul class="dot small"><li>첫 줄에 이득을 숫자로: "3인분인데 1인분 더 주는 집"</li><li>누구나 갈 수 있는 곳: 역 앞, 마트 앞</li><li>시간 압박: "이번 주말까지", "크리스마스 D-30"</li><li>비교·권위: "○○보다 맛있는데 가격은 절반"</li><li>댓글 키워드 유도: "\'지도\' 댓글 달면 DM으로" → 417만, 댓글 3.1만</li><li>광고 티는 숨기기: 광고 티 난 릴스는 수천 회에 그침</li></ul></div></div></div>', 'STEP 2'),
S('flag', '05', '"깃발 꽂기" — 공식 하나로 10개', '분석은 실행의 기준을 만들기 위한 것입니다.',
 '<div class="g g3">'
 '<div class="card"><span class="num-big">1</span><h3>내 분야 공식을 하나 정한다</h3><p class="muted">STEP 2에서 나온 공식 중 하나를 고릅니다. 영상 하나에 공식 하나만 적용해도 됩니다.</p></div>'
 '<div class="card"><span class="num-big">10</span><h3>그 기준으로 10개를 올린다</h3><p class="muted">한두 개 올리고 멈추면 아무것도 배울 수 없습니다. 같은 기준으로 10개를 올려야 비교가 됩니다.</p></div>'
 '<div class="card"><span class="num-big">?</span><h3>왜 됐는지, 왜 안 됐는지 적는다</h3><p class="muted">조회수 200과 2,000의 차이를 감으로라도 적으세요. "100시간 강의를 들어도 분석·피드백을 안 하면 소용없다."</p></div>'
 '</div>', '깃발 꽂기'),
S('card', '06', '카드뉴스 계정 분석법', '좋아요가 숨겨진 계정은 <b>공유 수 + 댓글 수</b>로 순위를 매깁니다.',
 '<div class="g g2"><div class="card prompt-wrap"><h3>카드뉴스 분석 프롬프트</h3>' + prompt(REF_P3) + '</div>'
 '<div class="card"><h3>분석 결과 예 (책·MBTI 카드뉴스 계정 30개)</h3><ul class="dot small"><li>상위 10개 평균 좋아요는 하위 10개의 <b>6.8배</b>, 댓글은 10배</li><li>상위 10개 중 7개가 "MBTI 1위" 표지</li><li>터지는 것: 내 유형(나)을 변호해 주는 표지, 저장할 수밖에 없는 1년 치 목록, 친구를 태그하게 만드는 문장</li><li>망하는 것: 남(연예인·부자)을 높이거나, 보는 사람을 찔러 자책하게 만드는 것</li></ul><p class="small muted">이어서 "이 공식으로 주제 10개 뽑아 줘" → 주제 하나로 제작까지 이어집니다(AI로 만들기 페이지).</p></div></div>', '카드뉴스 분석'),
]

# =====================================================================
# 3. AI
# =====================================================================
AI_CHAR = '이 인물의 캐릭터 시트지 만들 거니까 360도 회전된 표정과 다양한 모습들을 연출해줘'
AI_EDIT = '[촬영 원본] + [국내외 레퍼런스 계정]\n이 형식에 맞춰서 내가 대사한 호흡과 자료를 만들어서 편집해줘'
AI_CARD = '''[레퍼런스 카드뉴스 주제] 이 주제로 카드뉴스 만들어줘
레퍼런스처럼 카피, 썸네일, 본문내용 장수도 비슷하게 적용해줘
디자인, 폰트, 자간 등 너가 알아서 깔끔하게 적용해줘
이미지는 챗gpt로 만들거나, 핀터레스트에서 가져와줘, 감정이 돋보이는 주제는 핀터레스트에서 연예인 얼굴을 가져와주면 좋겠어'''
ai = [
S('role', '01', '역할 분담: 실행은 AI, 판단은 나', '"AI 딸깍 릴스, 어디까지 AI가 해 주나요?" 라이브의 답은 "둘 다 맞다"였습니다. AI는 릴스 100개도 금방 만들지만, 그중 잘된 것을 고르는 눈은 내가 가져야 합니다.',
 '<div class="g g-73"><div class="card"><div class="tbl-wrap"><table class="tbl"><tr><th>AI가 하는 일</th><th>내가 하는 일</th></tr>'
 '<tr><td>레퍼런스 분석, 공식 정리</td><td>어떤 레퍼런스를 볼지 고르기</td></tr>'
 '<tr><td>카피·대본·장면 초안</td><td>초안을 읽고 왜 이렇게 나왔는지 이해하기</td></tr>'
 '<tr><td>편집, 자막, 이미지</td><td>고칠 부분을 직접 요청하기</td></tr>'
 '<tr><td>점수 매기기</td><td>업로드 결정, 성과 분석</td></tr></table></div>'
 '<h4>70점 규칙</h4><p>내가 세운 공식을 100점으로 놓고 결과물이 몇 점인지 봅니다. <b>70점이 넘으면 올리세요.</b> 완벽을 기다리다 안 올리는 것보다 낫습니다.</p>'
 '<p class="quote">딸깍해서 1억 번 적은 없다. 이 과정을 거치며 양이 많아지고 속도가 빨라지는 것.<cite>라이브 02:06</cite></p></div>'
 + fig('ai-plan-score-86', '공식 기준으로 AI가 매긴 기획서 점수 86/100 — 70점이 넘으면 업로드', '01:48') + '</div>', '역할 분담'),
S('editor', '02', '나만의 편집기 만들기 — 핵심은 "학습"', '화려한 편집기는 껍데기입니다. 내 분야 계정을 먼저 학습시켰느냐가 결과를 가릅니다.',
 '<div class="g g-73"><div class="card"><ol class="steps">'
 '<li><div><b>학습시키기</b><span>내 계정에서 잘된 것 + 내 분야 계정 10개 정도를 분석시킵니다(레퍼런스 쪼개기 STEP 2).</span></div></li>'
 '<li><div><b>"그 공식으로 편집기를 만들어 줘"</b><span>클로드 코드를 열고 학습 결과를 바탕으로 만들어 달라고 하면 됩니다. 학습 없이 만들면 엉뚱한 결과물이 나옵니다.</span></div></li>'
 '<li><div><b>중간에 멈추는 단계 넣기</b><span>"대본 확정할까요?", "이 장면 어때요?"처럼 내가 판단하는 \'스스로 점검\' 칸을 둡니다. 뇌를 비우고 만들지 않기 위해서입니다.</span></div></li></ol>'
 '<h4>라이브에서 시연한 편집기</h4><div class="tbl-wrap"><table class="tbl"><tr><th>편집기</th><th>흐름</th></tr>'
 '<tr><td class="k">맛집 릴스</td><td>레퍼런스 링크 + 찍어 온 영상 → 레퍼런스 분석 → 성공공식 10 → 기획안 → 영상 제작 → 셀프 피드백 (촬영본을 음식·공간·사람 컷으로 자동 분류)</td></tr>'
 '<tr><td class="k">\'만약에\' AI 쇼츠</td><td>주제·카피 → 대본·목소리 → 장면 → 자막 → 음악·효과음 → 검수</td></tr>'
 '<tr><td class="k">카드뉴스</td><td>레퍼런스 선택 → 카피 10개 → 첫 장 이미지 10개 → 편집 → 이미지·캡션 출력</td></tr></table></div></div>'
 + fig('reel-maker', '레퍼런스와 촬영본으로 릴스를 만드는 맛집 릴스 편집기 시연', '01:44') + '</div>', '편집기 만들기'),
S('faceless', '03', '얼굴 없이 만드는 두 가지 방법', '얼굴을 드러내지 않아도 됩니다. 두 방법 모두 첫 1초 카피가 있어야 터집니다.',
 '<div class="g g3">'
 '<div class="card"><span class="lab">방법 1</span><h3>AI 이미지로 인물·장면 만들기</h3><p>AI 인물이 대신 말하고 보여 줍니다. 연애 상담 계정은 얼굴 없이 배경과 글자만으로 703.8만·589.1만·424.2만을 기록했습니다. 만드는 데 20분 걸린 AI 이미지 릴스가 73만·116만·212만이 나온 예도 있습니다.</p></div>'
 '<div class="card"><span class="lab">방법 2</span><h3>손·제품·장면만 찍기</h3><p>얼굴 대신 손, 음식, 쓰는 장면. 손과 상품만 나온 수강생 릴스가 24시간 만에 100만을 넘겨 110만 회가 됐습니다. 폰케이스 게스트도 얼굴은 단 한 번만 나왔습니다.</p></div>'
 + fig('faceless-hands-110m', '얼굴 없이 손과 상품만으로 110만 회', '02:46') + '</div>', '얼굴 없이'),
S('cardnews', '04', 'AI로 카드뉴스 만들기 (6단계 실습)', '카드뉴스는 한 장짜리도 가능해서 릴스보다 시작하기 쉽습니다.',
 '<div class="g g2"><div class="card"><ol class="steps">'
 '<li><div><b>레퍼런스 계정 링크 넣기</b><span>내 분야에서 공유가 많은 카드뉴스 계정</span></div></li>'
 '<li><div><b>공유 수 TOP 5 분석 → 공식 10가지로 수식화</b><span>프롬프트는 레퍼런스 쪼개기 페이지</span></div></li>'
 '<li><div><b>공식 기반 주제 10개 뽑기</b><span>"똑같은 거 안 만들 거야, 내 형식을 만들어 보려고"</span></div></li>'
 '<li><div><b>주제 하나로 제작 지시</b><span>오른쪽 프롬프트. 장수·카피 구조는 레퍼런스처럼</span></div></li>'
 '<li><div><b>표지 후보 여러 개 받아 고르기</b><span>한 장짜리도, 여러 장짜리도 가능</span></div></li>'
 '<li><div><b>분석 결과를 학습용 대시보드로 남기기</b><span>공식마다 예시 썸네일을 붙여 다음 제작의 기준으로</span></div></li></ol></div>'
 '<div class="card prompt-wrap"><h3>제작 지시 프롬프트 (라이브 화면)</h3>' + prompt(AI_CARD) + '<p class="small muted" style="margin-top:10px">결과 예: "연락 귀찮아하는 무심한 사람 같지만, 아플 땐 제일 먼저 약 사 오는 MBTI 1위는 ISTP"</p></div></div>', '카드뉴스 실습'),
S('shorts', '05', "'만약에' AI 쇼츠 — 유행 포맷을 1인칭으로", '해외·국내에서 유행하는 포맷의 잘되는 채널 4개를 학습시켜 공식을 뽑았습니다.',
 '<div class="g g3"><div class="card"><h3>찾은 공식</h3><p>"주인공을 나로(1인칭)". 예: "만약 세상이 1분 멈추고 <b>나만</b> 움직인다면"</p></div>'
 '<div class="card"><h3>제작</h3><p>그림은 ChatGPT, 움직임은 Grok. 강사가 약 20분, 적은 비용으로 만들었고 하루 만에 약 30만이 나왔습니다.</p></div>'
 '<div class="card"><h3>인물을 일정하게: 캐릭터 시트</h3>' + prompt(AI_CHAR, 'ChatGPT에 인물 사진과 함께 넣어 시트를 만들고, 이후 장면에서 그 시트로 인물을 고정합니다.') + '</div></div>', 'AI 쇼츠'),
S('edit', '06', '편집을 몰라도 되는 이유', '편집 실력보다 기획(카피·레퍼런스)이 결과를 가릅니다. 제작 시간은 줄이고 아낀 시간을 기획에 쓰세요.',
 '<div class="g g3"><div class="card"><h3>가장 쉬운 시작</h3><p>인스타그램 편집 앱의 <b>자막 넣기 기능</b>만 익혀도 충분합니다. 게스트 수강생은 매번 휴대폰으로만 편집했습니다.</p></div>'
 '<div class="card"><h3>조금 더 하려면</h3><p>캡컷(CapCut)이나 프리미어 프로. 맛집 편집기처럼 결과를 캡컷 프로젝트로 받아 마무리할 수도 있습니다.</p></div>'
 '<div class="card prompt-wrap"><h3>AI에게 편집 맡기기</h3>' + prompt(AI_EDIT, 'AI가 대사 호흡에 맞게 컷을 나누고 자료도 찾아 넣습니다.') + '</div></div>', '편집'),
S('tools', '07', '라이브에 나온 도구', '필수와 선택을 구분하세요. 비싼 도구는 계정이 커진 뒤에 써도 됩니다.',
 '<div class="tbl-wrap"><table class="tbl"><tr><th>도구</th><th>쓰임</th><th>비고</th></tr>'
 '<tr><td class="k">Git</td><td>클로드 코드 설치 전 필요</td><td>기본값으로 설치(위의 환경 준비)</td></tr><tr><td class="k">Claude / Claude Code</td><td>링크 분석, 대시보드, 편집기 제작, 이미지</td><td>인스타그램 링크는 Claude Code로 읽음</td></tr>'
 '<tr><td class="k">ChatGPT</td><td>인물·장면 이미지, 캐릭터 시트</td><td>이미지 퀄리티를 높이고 싶을 때 추천</td></tr>'
 '<tr><td class="k">Grok</td><td>이미지에 움직임 넣기</td><td>AI 쇼츠</td></tr>'
 '<tr><td class="k">Higgsfield</td><td>인물 학습·영상</td><td>비싼 편이라 필수 아님. 계정이 커지면</td></tr>'
 '<tr><td class="k">CapCut / 인스타 편집 앱</td><td>컷 편집, 자막</td><td>자막 기능만 알아도 시작 가능</td></tr>'
 '<tr><td class="k">Pinterest</td><td>무료 이미지 출처</td><td>출처 확인</td></tr>'
 '<tr><td class="k">인스타그램 기능</td><td>AI 라벨, 댓글 키워드 → DM 자동 전송, 보관</td><td>AI 이미지를 쓰면 AI 라벨 체크</td></tr></table></div>', '도구'),
]

# =====================================================================
# 4. 매출
# =====================================================================
SALES_P = '''[첨부: 본능분석·반박제거 기준 자료]
[내 계정 링크] [네이버 플레이스 / 상세페이지 / 내 소개 자료 링크]

○○ 계정이야.
내 계정과 링크까지 분석해서 내가 첨부한 '본능분석 반박제거' 기준으로 컨텐츠 피드백 해줘.
썸네일/대본/CTA/프로필 링크까지 봐 줘. 왜 매출로 전환이 안 될까? 뭐가 문제인지 분석해 줘.'''
sales = [
S('myth', '01', '오해부터 깨기', '사전 설문에서 70% 이상이 "조회수 안 나와도 되니 돈을 벌고 싶다"고 답했습니다. 매출에 필요한 건 큰 숫자가 아닙니다.',
 '<div class="g g2">'
 '<div class="card"><span class="lab">오해 1 ✕</span><h3>"매출을 올리려면 조회수 100만이 필요하다"</h3><ul class="dot small"><li>초음파세척기: 조회수 <b>879회</b>로 매출 2억</li><li>핸드폰 매장: 조회수 5.6만 릴스 한 편으로 순이익 <b>5천만 원</b></li><li>두피 관리샵: 평균 1~2만으로 6개월 만에 문의 <b>10배</b></li></ul></div>'
 '<div class="card"><span class="lab">오해 2 ✕</span><h3>"매출을 올리려면 팔로워가 많아야 한다"</h3><ul class="dot small"><li>폰케이스: 팔로워 <b>46명</b>에서 123만, 매출 +300만 원</li><li>부동산: 팔로워 <b>11명</b>에서 28.3만, 문의 0 → 주 5건</li><li>사주 콘텐츠 105만 회: 본 사람 <b>100%</b>가 팔로워가 아님</li></ul><p class="small muted" style="margin:0">사례 전체는 <a href="cases.html#sales">사례 페이지</a>에.</p></div>'
 '</div><p class="callout" style="margin-top:14px">공통점: 전문성을 보고 팬이 되어 저장해 두게 만드는 <b>릴스·카피 구조</b>가 있었습니다. 그 구조가 아래의 본능분석·반박제거입니다.</p>', '오해 깨기'),
S('def', '02', '본능분석 & 반박제거', '자청 대표가 만든 이론입니다. 한 문장으로 요약하면 이렇습니다.',
 '<div class="g g-73"><div class="card dark"><span class="lab">정의</span><p style="color:#fff;font-size:22px;font-weight:800;line-height:1.45;margin:0 0 14px">잠재고객이 구매를 망설이는 이유를 미리 제거하라.</p>'
 '<p>시청자가 본능적으로 떠올리는 반박을 찾아 셀링포인트로 하나씩 지우는 것이 전환 콘텐츠의 핵심입니다. 이런 영상을 찾아보는 사람은 당장 살 마음이 있는 사람이니, 듣고 싶은 말을 해 주면 됩니다.</p>'
 '<p class="small" style="margin:0">사람 마음은 다 같습니다. 학원·병원·원데이 클래스 모두 의심은 비슷합니다: <b style="color:#fff">돈만 날리지 않을까? 효과 있을까? 실력 있나? 사람들이 많이 가나? 믿을 만한가? 나 같은 경우도 될까?</b></p></div>'
 + fig('instinct-objection', '본능분석 & 반박제거: 구매를 망설이는 이유를 미리 제거하라', '02:11') + '</div>', '반박제거란'),
S('steps', '03', '반박제거 4단계', '',
 '<div class="g g4">'
 '<div class="card"><span class="num-big">1</span><h3>의심 리스트업</h3><p class="small muted">손님이 사기 전에 떠올릴 반박을 5개 이상 적습니다.</p></div>'
 '<div class="card"><span class="num-big">2</span><h3>손님 입에서 모으기</h3><p class="small muted">내 감으로 짐작하지 말고 댓글·DM·리뷰에서. 후기가 없으면 비슷한 업종의 유튜브·인스타·상세페이지 후기를 봅니다.</p></div>'
 '<div class="card"><span class="num-big">3</span><h3>의심마다 장면 하나</h3><p class="small muted">영상 속 장면 하나가 의심 하나에 답하게 대본을 짭니다.</p></div>'
 '<div class="card"><span class="num-big">4</span><h3>셀링포인트로 지우기</h3><p class="small muted">경쟁사보다 뛰어난 점, 경쟁사의 약점을 보완하는 점을 보여 줍니다.</p></div>'
 '</div><div class="card soft" style="margin-top:14px"><h3>증거가 없다면 경험도 셀링포인트</h3><div class="g g2 small"><div>' + ba('책 추천', '1년에 700권 넘게 읽은 사람의 추천 책') + '</div><div>' + ba('피부 관리법', '피부과에 1억 원 써 본 사람의 관리법') + '</div><div>' + ba('맛집 추천', '서울 맛집 100곳을 직접 먹어 본 사람의 추천') + '</div><div>' + ba('영어 공부', '30일 매일 영어 릴스, 바뀐 발음이 눈에 보여요') + '</div></div></div>', '4단계'),
S('soobuk', '04', '사례 ① 두피 관리샵 — 6개월 만에 문의 10배', '최고 조회수는 20만 정도, 나머지는 수천 회였지만 의심을 지우는 장면을 꾸준히 올려 문의가 10배가 됐습니다.',
 '<div class="g g-37"><div class="card"><div class="tbl-wrap"><table class="tbl"><tr><th>손님의 의심</th><th>답하는 장면</th></tr>'
 '<tr><td>비싸기만 하고 효과 없으면?</td><td><b>관리 전 → 후</b> 비교. 첫 장면에서 "돈 날리고 효과 없을까 걱정이시죠?"</td></tr>'
 '<tr><td>실력 있나? 부작용은?</td><td><b>약도, 색 가림도 아님</b>: 두피 환경만 바꿈</td></tr>'
 '<tr><td>사람들이 많이 가는 곳?</td><td><b>왕복 4시간</b> 걸려 오는 손님</td></tr>'
 '<tr><td>누가 관리해 주나?</td><td>대표·관리사가 <b>직접</b> 관리 ("알바가 해 주던데" 의심 제거)</td></tr>'
 '<tr><td>사후 관리는?</td><td>장면이 없으면 <b>후기 많은 네이버 페이지</b>로 검색 유도</td></tr></table></div></div>'
 + fig('soobuk-doubt-scenes', '의심마다 영상 속 장면 하나', '02:16') + '</div>', '두피샵 사례'),
S('restaurant', '05', '사례 ② 골목 식당 — 조회수 58만, 월 매출 +1,800만 원', '월 매출(매장+배달): 6,717만 원 → 8,322만 원 → 1억 608만 원.',
 '<div class="g g-73"><div class="card"><div class="tbl-wrap"><table class="tbl"><tr><th>손님의 의심</th><th>답하는 장면</th></tr>'
 '<tr><td>골목 안쪽인데 진짜 맛집 맞아?</td><td><b>13년 전통, 상 받은 집</b></td></tr>'
 '<tr><td>양 적은 거 아니야?</td><td><b>기본 반찬 7가지, 매일 다르게</b></td></tr>'
 '<tr><td>평범해 보이는데 반찬이 맛있나?</td><td><b>엄마 집밥보다 100배</b></td></tr>'
 '<tr><td>단체 모임 하기 불편하지 않나?</td><td><b>무료 주차, 아기 의자, 단체석</b></td></tr>'
 '<tr><td>굳이 거기까지 찾아갈 가치가?</td><td><b>직접 담근 장과 김치</b> + "지금 오면 볶음밥 공짜"</td></tr></table></div>'
 '<p class="small muted" style="margin-top:10px">"그 설득 과정을 릴스 대본 안에 넣어 줘야 한다."</p></div>'
 + fig('restaurant-1800', '조회수 58만 릴스 하나로 월 매출 1,800만 원 증가', '02:19') + '</div>', '골목 식당 사례'),
S('ai-diag', '06', 'AI로 내 계정 반박제거 진단하기', '반박제거 기준 자료를 함께 넣고 돌리면, 짧은 프롬프트로도 손님의 의심과 영상에 넣을 답이 한 번에 나옵니다.',
 '<div class="g g2"><div class="card prompt-wrap"><h3>진단 프롬프트 (라이브 시연을 정리)</h3>' + prompt(SALES_P, '네이버 플레이스·스마트스토어 상세페이지·내 소개 자료를 함께 주면 더 정확해집니다.') + '</div>'
 '<div class="g">' + fig('ai-objection-feedback', 'AI 진단 결과: "실력 증거는 다 있는데, 손님 걱정을 지워 주는 장면이 없어요"', '02:26') + '</div></div>'
 '<div class="card" style="margin-top:14px"><span class="lab">진단 결과 예 · 지방 도시의 눈썹 문신 샵 (20년 경력)</span>'
 '<div class="g g3 small"><div><h4 style="margin-top:4px">본능 분석</h4><p>손님은 "눈썹"이 아니라 <b>"들키지 않고 어려 보이는 얼굴"</b>을 삽니다. 두려운 것: 문신 티, 안 어울림, 변색, 통증, 리터치 추가금.</p></div>'
 '<div><h4 style="margin-top:4px">썸네일 · 대본</h4><p>원장님 얼굴 대신 <b>손님 걱정 한 줄</b>을 크게. 대본은 <b>걱정 → 증거 → 안심</b> 순서: 0~2초 "문신 티 날까 봐 무서우시죠?" / 3~15초 15cm·1m 거리 사진 비교 / 원장 한마디 / 마지막 3초 예약 방법.</p></div>'
 '<div><h4 style="margin-top:4px">예약 유도 · 프로필</h4><p>"댓글에 \'눈썹\' 남기시면 가격표랑 전후 사진 보내 드려요." 프로필 링크: "가격·리터치·예약은 프로필 링크에 있어요." 45편 중 예약·가격 안내가 0편이었습니다.</p></div></div></div>', 'AI 진단'),
S('type', '07', '업종 유형별 전략: 이미지 사업 vs 정보 비대칭 사업', '즉석 계정 진단에서 나온 기준입니다. 내 업종이 어느 쪽인지에 따라 보여 줄 것이 달라집니다.',
 '<div class="g g2">'
 '<div class="card"><span class="lab">이미지 사업</span><h3>폰케이스·다이어리·네일·커스텀 케이크</h3><ul class="dot"><li>몇천~몇만 원, 친구 선물·기분 전환으로 바로 삼</li><li>보는 순간 예쁘고 갖고 싶으면 됨 → 링크만 붙여도 팔림</li><li>단, <b>셀링 포인트</b>(예: 손님이 원하는 캐릭터로 커스텀)가 영상에서 보여야 함</li></ul></div>'
 '<div class="card"><span class="lab">정보 비대칭 사업</span><h3>자동차 수리·청소·인테리어·시공·부품 공장</h3><ul class="dot"><li>손님이 품질을 직접 판단하기 어려움 → "바가지 아닐까? 정말 고쳐 줄까?"부터 의심</li><li>예쁜 영상보다 <b>실력의 증거</b>: 작업 과정을 투명하게, 비포/애프터, "이렇게 했는데 얼마"</li><li>당장 맡겨야 하는 <b>구매 직전 손님</b>이 검색 → 조회수 1~2만이면 충분</li><li>10초짜리라도 "여기 오면 뭘 얻는지" 보이는 영상을 10~20개 깔아 두기</li><li>타깃이 분명하니 <b>유튜브 쇼츠에도</b> 같이 올리기</li></ul></div>'
 '</div>', '업종 유형'),
S('industry', '08', '업종별 처방 모음', '라이브 Q&A와 즉석 진단에서 나온 업종별 조언입니다.',
 '<div class="tbl-wrap"><table class="tbl"><tr><th>업종</th><th>처방</th></tr>'
 '<tr><td class="k">맛집·여행</td><td>가장 맛있어 보이는 장면, 하이라이트를 맨 처음에. 첫 카피와 첫 장면을 제일 센 것으로.</td></tr>'
 '<tr><td class="k">대형 카페</td><td>붐비는 장면 + 첫 장면에 "지역명 + 100평 갤러리형 카페". 오픈 이벤트는 마지막이나 캡션에. 할인·이벤트로 사람을 모아 붐빌 때 촬영.</td></tr>'
 '<tr><td class="k">출판·책</td><td>"○○출판사 문학책 소개"가 아니라 시청자의 결핍을 건드리는 첫 마디.</td></tr>'
 '<tr><td class="k">학원</td><td>학부모·학생의 선택 기준(강사 실력, 점수 상승)으로. 점수 비포/애프터. 얼굴이 어려우면 공부 모습·외관 + 결과 카피. 조회수 3천씩만 꾸준해도 OK.</td></tr>'
 '<tr><td class="k">부동산</td><td>얼마나 싼지, 뷰, 넓이, 방 개수 → 내부를 최대한. 지역 이점 카피("10억대 아파트 많은 동네에 5억짜리가 나왔다").</td></tr>'
 '<tr><td class="k">육아</td><td>불안 자극이 치트키. 돈 혜택과 아이 건강. 정부 혜택은 "나라에서"라는 말로 안심을.</td></tr>'
 '<tr><td class="k">자동차 수리</td><td>수리 비포/애프터 형식으로 먼저 10개. 카피는 차를 모르는 초보도 알게: "여기 수리 잘못 맡기면 500만 원 손해 본다". 연기·재미 콘텐츠는 팬이 생긴 뒤에.</td></tr>'
 '<tr><td class="k">제조 공장</td><td>"같은 디자인인데 결과가 다르다"(추상어) → 숫자, "더 싸진다", "매출이 달라진다"로. 일상 콘텐츠가 잘 나와도 가끔만, 손님 이득 콘텐츠를 메인으로.</td></tr>'
 '<tr><td class="k">인테리어·시공</td><td>"주방 다 바꿀 필요 없습니다"처럼 바꿀 것 하나를 콕 집기. 손님의 니즈는 "싸게, 그러나 퀄리티 좋게". 지역·경력·대표 직접 시공을 프로필에.</td></tr>'
 '<tr><td class="k">핸드메이드</td><td>셀링 포인트(커스텀 디자인)가 보이는 형식으로 10개. 스토리는 시리즈로. 조회수가 크지 않아도 꾸준히.</td></tr>'
 '</table></div>', '업종별 처방'),
S('profile', '09', '프로필 3줄 공식', '릴스도, 계정도, 프로필도 1초 만에 "뭐 하는 곳이고, 뭘 팔고, 내가 뭘 얻는지"가 보여야 합니다. 콘셉트는 릴스마다 넣지 말고 프로필에 넣으세요.',
 '<div class="g g-73"><div class="card"><ol class="steps"><li><div><b>여기가 뭐 하는 곳인지</b><span>누가, 어디서, 몇 년째</span></div></li><li><div><b>방문자가 무엇을 얻는지</b><span>손님 입장의 이득</span></div></li><li><div><b>문의·예약 방법</b><span>링크, 검색어, 댓글 키워드</span></div></li></ol></div>'
 '<div class="card soft"><span class="lab">예시</span><p><b>"대기업 그만두고 아버지의 10년차 금속 공장을 물려받은 20대 아들"</b><br><span class="small muted">제조 공장 즉석 진단</span></p><p><b>"10년 경력 · 부산 · 대표가 직접 시공"</b><br><span class="small muted">주방 리폼 계정. 지역이 보여서 부산 사람은 바로 견적을 봅니다</span></p><p style="margin:0"><b>"글쓰기 좋아하는 25년차 제품 디자이너가 만들었다"</b><br><span class="small muted">펜 브랜드. 누가 만드는지가 곧 브랜딩</span></p></div></div>', '프로필 3줄'),
S('cta', '10', 'CTA와 꾸준함', '',
 '<div class="g g3">'
 '<div class="card"><h3>CTA는 한 줄이면 됩니다</h3><p>영상 끝에 꼭 "어디서 사세요"를 넣지 않아도 캡션이나 댓글에 "이 케이스 궁금하신 분은 프로필 링크 참고 / ○○ 검색" 한 줄이면 충분합니다.</p><p class="small muted">댓글 키워드 → DM 자동 전송("\'지도\' 댓글 달면 보내 드려요")은 댓글과 저장을 함께 늘립니다.</p></div>'
 '<div class="card"><h3>터진 릴스는 적금처럼</h3><p>터진 릴스는 계속 공유되고 인스타그램도 더 노출해 줍니다. 폰케이스 게스트는 릴스 하나로 2~3개월 동안 "릴스 보고 주문합니다" 메모가 달린 주문을 받았습니다.</p></div>'
 '<div class="card"><h3>그래도 방치는 금지</h3><p>100만 하나에 기대어 몇 달을 쉬면 안 됩니다. 꾸준히 올려야 브랜딩과 팬이 생깁니다. 릴스로 만들기 어려운 일상은 <b>스토리</b>로 올려 "이 계정은 살아 있다"를 보여 주세요.</p></div>'
 '</div>', 'CTA·꾸준함'),
]

# =====================================================================
# 5. 피드백
# =====================================================================
CHECK = [
 ('조회수가 왜 이렇게 나왔는지(200 vs 2,000) 감으로라도 이유를 적었다', '분석 습관'),
 ('첫 1초 카피에 숫자·이름·장면이 있고, 추상어가 없다', '카피'),
 ('1초 만에 누가·어디서·무슨 상황인지 알 수 있다', '카피'),
 ('남이 확인할 수 있는 권위가 있다 (없으면 타인 권위·연구·경험 중 하나)', '카피'),
 ('레퍼런스가 있다 — 같은 업종, 나와 비슷한 규모, 쪼개서 봤다', '레퍼런스'),
 ('내 분야 공식 기준으로 70점이 넘는다', '기준'),
 ('썸네일 이미지가 카피를 1초 만에 그려 주고, 얼굴·표정에 감정이 보인다', '썸네일'),
 ('손님이 사기 전 떠올릴 의심을 손님 입(후기·댓글·DM)에서 모았고, 의심마다 답하는 장면이 있다', '매출'),
 ('셀링포인트(경쟁사보다 나은 점, 경쟁사 약점 보완)나 경험이 들어갔다', '매출'),
 ('캡션이나 댓글에 문의·구매로 이어지는 한 줄(CTA)이 있다', '매출'),
 ('AI가 만든 결과를 읽고, 고칠 부분을 직접 요청했다', 'AI'),
 ('한두 개로 멈추지 않고 같은 기준으로 꾸준히 올리고 있다', '꾸준함'),
]
chk_html = '<ul class="checklist" data-checklist="upload">' + ''.join(
    f'<li><label><input type="checkbox"><span>{t}<small>{tag}</small></span></label></li>' for t, tag in CHECK) + '</ul>'

fb = [
S('why', '01', '공식 × 피드백', '공식을 다 배우고도 안 터진다면 이유는 하나, 피드백이 0이기 때문입니다.',
 '<div class="g g-37"><div class="card dark"><span class="lab">핵심 프레임</span><p style="color:#fff;font-size:26px;font-weight:800;line-height:1.3;margin:0 0 12px">조회수·매출 = 공식 × 피드백</p>'
 '<p>더하기가 아니라 곱하기라서 하나라도 0이면 결과도 0입니다. "보는 눈이 5까지 올라도 피드백이 0이면 결과는 0."</p>'
 '<p style="margin:0">"안 됐네, 다음 거"가 아니라 <b style="color:#fff">"왜 안 됐을까?"</b>를 계속 물어야 합니다.</p></div>'
 + fig('eye-x-feedback', '100만 조회수는 보는 눈 × 피드백 — 곱하기라서 하나라도 0이면 0', '00:42') + '</div>', '공식 × 피드백'),
S('self', '02', '셀프 피드백 3질문', '내 영상에 똑같이 던지면 됩니다. 라이브에서 "캡처하셔도 돼요"라고 한 체크리스트입니다.',
 '<div class="g g-73"><div class="g">'
 '<div class="card"><span class="lab">질문 1 · 쪼개기</span><h3>이 릴스의 비밀은?</h3><p class="muted">잘된 레퍼런스가 왜 터졌는지 쪼개 보고, 내 영상과 무엇이 다른지 비교합니다.</p></div>'
 '<div class="card"><span class="lab">질문 2 · 카피</span><h3>첫 1초에 멈출까?</h3><p class="muted">카피 한 줄에 추상어는 없는지, 숫자·이름·장면·권위가 들어갔는지.</p></div>'
 '<div class="card"><span class="lab">질문 3 · 의심</span><h3>손님이라면, 어떤 의심부터?</h3><p class="muted">"나를 왜 팔로우하지? 이걸 왜 사지? 나라면 무슨 의심이 들까?"에 답이 있는지.</p></div></div>'
 + fig('self-feedback-3q', '셀프 피드백 3질문', '02:31') + '</div>', '셀프 3질문'),
S('checklist', '03', '업로드 전 체크리스트', '라이브 전체에서 나온 기준을 질문으로 모았습니다. 체크한 내용은 이 브라우저에 저장됩니다.',
 '<div class="card"><div style="display:flex;gap:12px;align-items:center;margin-bottom:14px;flex-wrap:wrap"><div class="progress" style="flex:1;min-width:220px"><span class="cnt">0 / 12</span><div class="bar" data-progress="upload"><i></i></div></div><button class="btn-s" type="button" data-reset="upload">새 릴스로 초기화</button></div>'
 + chk_html + '</div>', '체크리스트'),
S('examples', '04', '실제 피드백에서 배우기', '수강생 게시판에 달린 실제 피드백입니다. 단어 하나, 숫자 하나가 결과를 바꿨습니다.',
 '<div class="g g2">'
 '<div class="card"><span class="lab">정보 계정 · 레퍼런스 63만 vs 수강생 8천</span><h3>단어 하나: "나라에서"</h3>' + ba('임산부·출산맘 청소하지 마세요 / 집 청소 공짜로 해 주는 거 아셨어요?', '임산부라면 <b>나라에서</b> 집 청소 공짜로 해 주는 거 아셨어요?') +
 '<p class="small" style="margin-top:10px">"나라에서"가 있으면 안심하고, 없으면 "사기업인가? 함정 있나?" 의심합니다. "공짜"라는 말은 오히려 의심을 부릅니다. 또 첫 메시지가 혜택이 아니라 "청소하지 마세요"라는 지시라 핵심 이득이 뒤로 밀렸습니다.</p></div>'
 '<div class="card"><span class="lab">안과 계정 · 474회 → 110만 회</span><h3>명령형 대신 궁금증, 숫자는 하나</h3>' + ba('업데이트하세요!', '업뎃하면 벌어지는 일…') + ba('숫자가 두 개 들어간 제목', '시력 망치는 습관 7가지') +
 '<p class="small muted" style="margin-top:10px">명령형은 궁금증 없이 넘기게 만들고, 숫자가 두 개면 한 번에 안 읽힙니다.</p></div>'
 '<div class="card"><span class="lab">트레이너 · 343회 → 7.6만 회</span><h3>표본을 넓히세요</h3>' + ba('운동하는데 더 살찌는 사람', '살 안 빠지는 이유') + '<p class="small muted" style="margin-top:10px">"운동하는데 더 살찌는 사람"은 극소수입니다. 더 많은 사람이 "내 얘기"라고 느낄 문장으로.</p></div>'
 + fig('eye-clinic-474-to-110m', '피드백 전후: 안과 계정 474회 → 110만 회', '02:34') +
 '<div class="card"><span class="lab">비포/애프터 영상</span><h3>핵심 요소는 앞에</h3><p class="small">"시청자가 1초 만에 \'와, 달라졌다\'를 느끼기엔 설득력이 부족하고 핵심 요소가 너무 늦게 등장한다." 전후 차이가 가장 큰 장면을 맨 앞으로.</p></div>'
 '<div class="card"><span class="lab">펜 브랜드 · 95만</span><h3>"실패"도 추상어일 수 있다</h3>' + ba('제 인생에 가장 큰 실패', '2억 원을 날린 실패') + '<p class="small muted" style="margin-top:10px">95만이 나온 릴스도 이 한 단어를 바꿨다면 200만까지 갈 수 있었다는 피드백.</p></div>'
 '</div>', '실제 피드백'),
S('live-diag', '05', '라이브 즉석 계정 진단', '시청자가 채팅에 올린 계정을 그 자리에서 열어 본 진단입니다. 업종이 달라도 적용되는 원칙이 많습니다.',
 '<div class="g g3">'
 '<div class="card"><span class="lab">자동차 수리</span><h3>정보 비대칭 업종은 실력의 증거부터</h3><ul class="dot small"><li>AI로 꾸민 영상보다 수리 <b>비포/애프터</b> 형식으로 먼저 10개</li><li>썸네일 글자 9줄 → 한 줄, 15자 이하</li><li>"여기 수리 잘못 맡기면 500만 원 손해 본다"처럼 초보도 알게</li><li>"타이어 한 번 갈았는데 몇 년 갔다" 같은 10초 후기도 충분</li><li>캡션에 업체 특징·경력·"네이버에 ○○ 검색"</li></ul></div>'
 '<div class="card"><span class="lab">가방 키링 금속 공장</span><h3>콘셉트는 프로필에</h3><ul class="dot small"><li>"사장 아들" 콘셉트는 좋지만 릴스마다가 아니라 프로필에</li><li>프로필만 봐서는 무엇을 해 주는 곳인지 1초 만에 안 보임 → 3줄 공식</li><li>"같은 디자인인데 결과가 다르다"는 추상어 → 숫자로</li><li>일상 영상이 38만 나와도 그것만 반복하는 건 함정. 가끔만</li></ul></div>'
 '<div class="card"><span class="lab">공간 디자이너 (서면 피드백 예)</span><h3>잘된 동종 계정의 공식을 내 계정에 대 보기</h3><ul class="dot small"><li>참고 계정: 부산 주방 리폼(평소 3천, 28만 1회, 매출 10배)의 릴스 55편에서 공식 추출</li><li>공식 1: 바꿀 물건 하나를 콕 집어 시작 — "이 기둥 하나 없앴더니", "주방 다 바꿀 필요 없습니다"</li><li>지역·견적·온라인 상담·비포/애프터가 1초 만에 보여야</li><li>일하는 과정을 투명하게 보여 줄 때 신뢰가 생김</li></ul></div>'
 '</div><div style="margin-top:14px">' + fig('feedback-demo-kitchen', '레퍼런스 분석 + 계정 피드백: 28만 회 주방 리폼 계정의 공식으로 인테리어 디자이너 계정 고치기', '04:01') + '</div>', '즉석 진단'),
S('peer', '06', '피드백을 잘 받는 법', '',
 '<div class="g g3"><div class="card"><h3>계속 물어보기</h3><p>"제가 뭐가 아쉬웠을까요? 뭐가 문제였을까요?" 잘되는 사람들은 이유가 있습니다. 게스트 수강생은 약 10번 피드백을 받았습니다.</p></div>'
 '<div class="card"><h3>남의 피드백도 공부</h3><p>다른 사람이 받은 피드백을 보면 감을 익히기 좋습니다. 다른 사람 영상에 댓글로 피드백을 남겨 보세요. 틀려도 괜찮습니다. 그래야 실력이 늡니다.</p></div>'
 '<div class="card"><h3>제3자의 눈</h3><p>"내가 만든 건 객관적으로 안 보인다." 강사도 계속 피드백을 받습니다. 셀프 피드백과 남의 눈, 둘 다 필요합니다.</p></div></div>', '피드백 받는 법'),
]

# =====================================================================
# 6. 사례
# =====================================================================
cases = [
S('copy', '01', '카피만 바꾼 사례', '영상은 거의 그대로, 첫 줄만 바꿨습니다.',
 '<div class="tbl-wrap"><table class="tbl"><tr><th>계정</th><th>결과</th><th>무엇을 바꿨나</th><th>배울 점</th></tr>'
 '<tr><td class="k">유치원 졸업식 영상</td><td><b>100 → 288만</b></td><td>"5년은 버텼는데.. 오늘은 못 버텼습니다" → "남편없이 5년 버틴 엄마 졸업식 편지에 무너졌습니다"</td><td>구체 키워드 + 숫자 + 장면</td></tr>'
 '<tr><td class="k">AI 연애 심리 계정</td><td><b>100 → 116.4만</b></td><td>"특별한 사랑의 신호" → "자주 하는 말 top 5"</td><td>세어 볼 수 있는 말로</td></tr>'
 '<tr><td class="k">안과</td><td><b>474 → 110만</b></td><td>명령형 → 궁금증 카피 "10초 못 버티면, 눈이 보내는 신호일 수도 있어요"</td><td>명령형 금지, 숫자는 하나</td></tr>'
 '<tr><td class="k">트레이너</td><td><b>343 → 7.6만</b></td><td>"10년차 트레이너가 절대 안 먹는 이유"</td><td>표본 넓히기 + 경력 권위</td></tr>'
 '<tr><td class="k">영어 강사</td><td>첫 영상 <b>6.8만</b>, 강의 결제 2건</td><td>"바빴다는 이유로 올해도 영어 못했죠?" + 원어민과 대화하는 장면</td><td>타깃의 결핍을 건드리기</td></tr>'
 '</table></div>', '카피 교체'),
S('authority', '02', '권위로 신뢰를 만든 사례', '',
 '<div class="g g2"><div class="tbl-wrap"><table class="tbl"><tr><th>계정</th><th>결과</th><th>무엇을 했나</th></tr>'
 '<tr><td class="k">펜 브랜드 대표</td><td>릴스 <b>95만</b>, 하루 매출 84.8만 → <b>281.3만 원</b></td><td>예쁜 광고형 → 대표 이력(삼성전자·25년·10만 개·디자인상)을 첫 줄에</td></tr>'
 '<tr><td class="k">직장인 부업</td><td>하루 만에 <b>100만</b> (총 125만)</td><td>검은 배경 글자 + "하버드" + "8가지" + "당신이 몰랐던"</td></tr>'
 '<tr><td class="k">육아·분유</td><td><b>80만</b></td><td>"22개 논문", 최고 vs 최악 비교, 약사 가운</td></tr>'
 '</table></div>' + fig('harvard-1m-day', '하루 만에 100만: 권위 + 숫자 + 불안 자극', '01:24') + '</div>', '권위'),
S('sales', '03', '조회수보다 매출이 난 사례', '큰 숫자가 없어도 의심을 지우고 문의로 이어지게 만들었습니다.',
 '<div class="g g-73"><div class="tbl-wrap"><table class="tbl"><tr><th>계정</th><th>결과</th><th>무엇을 했나</th></tr>'
 '<tr><td class="k">초음파세척기</td><td>조회수 <b>879회</b>로 매출 2억</td><td>금지형 첫 줄 "초음파세척기 제발 속지마세요" + 문의 전화</td></tr>'
 '<tr><td class="k">골목 식당</td><td>58만, 월 매출 <b>+1,800만 원</b></td><td>의심 5개를 장면 5개로</td></tr>'
 '<tr><td class="k">두피 관리샵</td><td>6개월 만에 문의 <b>10배</b></td><td>반박제거 장면 + 네이버 검색 유도 + 꾸준함</td></tr>'
 '<tr><td class="k">동물병원</td><td>평균 1만 이하, 최고 매출 <b>1억 6천</b></td><td>관절 진료 콘텐츠로 전문성 → 저장·팬</td></tr>'
 '<tr><td class="k">휴대폰 매장</td><td>5만 릴스 하나로 순이익 <b>5천 증가</b></td><td>사전 예약·할인 정보를 첫 줄에</td></tr>'
 '<tr><td class="k">방문형 매장(왕초보)</td><td>3만 릴스로 방문 문의 <b>20건</b></td><td>피드백 받으며 꾸준히</td></tr>'
 '<tr><td class="k">오프라인 매장</td><td>22회 → 1만, 주말 손님 <b>2배</b></td><td>릴스를 유튜브 쇼츠에도 함께 업로드</td></tr>'
 '</table></div>' + fig('ultrasonic-879-2eok', '조회수 879회로 매출 2억', '00:49') + '</div>', '매출'),
S('small', '04', '팔로워가 적어도 된 사례', '',
 '<div class="g g4"><div class="card"><div class="num-big">11명</div><p>부동산 계정, 팔로워 11명일 때 28.3만. 팔로워 3,400명, 문의 0 → 주 5건.</p></div>'
 '<div class="card"><div class="num-big">0 → 556</div><p>새 계정이 레퍼런스 쪼개기로 하루 만에 팔로워 556명, 합계 86만.</p></div>'
 '<div class="card"><div class="num-big">20명대</div><p>호텔 계정, 팔로워 20명대에서 27.8만·16.5만, 팔로워 224명.</p></div>'
 '<div class="card"><div class="num-big">100%</div><p>사주 계정, 사람도 영상도 없이 첫 줄과 리스트만으로 105만. 본 사람 모두가 팔로워가 아니었습니다.</p></div></div>', '적은 팔로워'),
S('guest', '05', '게스트 인터뷰: 팔로워 46명에서 100만 회', '핸드메이드 폰케이스 브랜드를 운영하는 1기 수강생이 직접 들려준 과정입니다.',
 '<div class="g g-73"><div class="card"><ol class="steps">'
 '<li><div><b>1강만 듣고 바로 올렸다</b><span>공식 없이 올리던 때는 조회수 200~700. 카피 공식 "이게 뭐지?"에 유행 드라마 장면과 OST를 붙인 릴스가 터져 그날 그 케이스만 7개, 한 달간 약 35개가 팔렸고 다른 게시물도 500 → 5천으로 올랐습니다.</span></div></li>'
 '<li><div><b>스토리텔링 시리즈로 브랜드 서사를 풀었다</b><span>첫 줄을 "등록금 3천만 원 내고 자퇴했습니다"에서 "월 300만 원 준다면서 제발 와 달라더니 7일 만에 잘랐습니다"로 바꾸자 직장인·자영업자 모두 공감. 125만 회, 매출 +300만 원, 팔로워 약 1,500명.</span></div></li>'
 '<li><div><b>올릴 때마다 피드백을 받았다</b><span>약 10번. "전에는 터진 영상을 봐도 \'잘 터졌네\'였는데, 지금은 \'이게 공식이구나\'가 보인다."</span></div></li>'
 '<li><div><b>다음 과제: 셀링 포인트를 보이게</b><span>강점은 손님이 가져온 캐릭터를 디자인 전공자의 감각으로 커스텀해 주는 것. 그런데 계정에서 안 보였습니다. 비슷한 업종에서 잘된 형식(케이스를 보여 주며 디자인 과정으로 이야기를 푸는 영상)으로 "조회수가 크지 않아도 좋으니 딱 10개만".</span></div></li></ol>'
 '<p class="small muted" style="margin-top:12px">얼굴은 한 번만 나왔고 나머지는 폰케이스와 자막뿐. 편집은 매번 휴대폰으로. 릴스 하나의 효과는 2~3개월 이어졌습니다.</p></div>'
 '<div class="g">' + fig('guest-hyejin', '게스트: 피드백 전 혼자 올린 릴스와, 피드백 받은 뒤의 시리즈', '03:06') + fig('phonecase-46-123m', '팔로워 46명, 조회수 123만, 매출 300만 원 상승', '00:50') + '</div></div>', '게스트 사례'),
]

# =====================================================================
# 7. FAQ
# =====================================================================
FAQ = [
 ('시작·계정', [
  ('팔로워가 거의 없는데 가능할까요?', '가능합니다. 팔로워 46명 계정이 123만, 11명 계정이 28.3만을 기록했습니다. 팔로워가 0이라면 내 분야의 잘된 릴스에 공유·저장·댓글로 반응하세요. 인스타그램이 "이 사람은 이 분야에 관심이 많네" 하고 그 관심층에 내 릴스도 노출합니다(맞팔하라는 뜻은 아닙니다).'),
  ('몇 년 방치한 계정인데, 새로 만드는 게 나을까요?', '굳이 그럴 필요 없습니다. 수년간 방치된 약 1천 명짜리 계정에 올린 첫 영상이 270만 회를 기록한 사례가 있습니다. 결국 콘텐츠가 중요합니다. 이미 그 계정으로 브랜딩을 해 왔다면 유지하고, 완전히 새로 시작하거나 알고리즘을 새로 잡고 싶다면 새 계정도 괜찮습니다.'),
  ('팔로워를 사면 빨리 크지 않을까요?', '추천하지 않습니다. 산 팔로워는 내 영상에 관심이 없어 넘겨 버리고, 그 신호 때문에 오히려 노출이 줄어듭니다. 차라리 새 계정을 만들고 내 분야 사람들과 소통하세요.'),
  ('얼굴을 꼭 드러내야 하나요?', '아닙니다. AI 이미지로 인물을 만들거나 손·제품·장면만 찍는 두 가지 방법이 있습니다. 손과 상품만으로 110만 회가 나온 사례, 얼굴 없는 연애 상담 계정의 700만 회 사례가 있습니다. 어느 쪽이든 첫 1초 카피가 중요합니다.'),
  ('팔 상품이 없어도 되나요?', '취미나 일상을 계정 콘셉트로 잡아 꾸준히 올리면 협찬·광고가 들어옵니다. 개인 계정에 친구가 춤추는 15초 영상과 카피 한 줄만 올렸는데 약 145만 명이 봤고, 그 뒤 화장품 협찬과 모델 제안이 들어온 사례가 소개됐습니다.'),
 ]),
 ('알고리즘·운영', [
  ('인스타그램은 무엇을 보고 릴스를 띄워 주나요?', '처음 보는 사람들이 얼마나 오래 보는지(시청 시간), 얼마나 공유·저장하는지를 봅니다. 플랫폼은 광고로 돈을 벌기 때문에 사람이 오래 머물러야 합니다. 1초 만에 나가면 노출을 줄입니다. 그래서 첫 1초가 중요합니다.'),
  ('해시태그는 중요한가요?', '라이브의 답은 "하나도 안 중요하다"였습니다. 팔로워 0인 계정에서 해시태그 없이 100만이 나온 적도 많다고 합니다. 그 시간에 카피를 다듬거나 내 분야 릴스에 반응하세요.'),
  ('안 된 릴스를 삭제해도 되나요?', '정해진 규칙은 없지만, 한 번에 많이 지우면 최근 강해진 AI 검수에 걸릴 수 있어 삭제보다 <b>보관</b>을 추천했습니다.'),
  ('릴스를 유튜브 쇼츠에도 올려야 하나요?', '자동차 수리나 리본 묶는 법처럼 타깃이 분명한 업종이라면 꼭 같이 올리세요. 유튜브는 연령대가 높고 구매 니즈가 큰 사람이 많으며, 사람들은 문제가 생기면 유튜브에서 찾아봅니다. 쇼츠에서 조회수와 문의가 더 많이 나온 수강생도 있었습니다.'),
  ('광고비 없이도 되나요?', '라이브에서 다룬 내용은 모두 광고 없는 릴스 기준입니다.'),
  ('하루에 몇 개 올려야 하나요?', '1일 1릴스보다 <b>주 2편을 제대로</b> 만드는 쪽을 권했습니다. 대신 한두 개 올리고 멈추지 말고, 같은 기준으로 10개는 올려 봐야 무엇이 되는지 압니다.'),
  ('조회수가 200에서 안 늘어요. 왜 그럴까요?', '분석과 피드백이 없어서입니다. 200이 나온 이유, 2,000이 나온 이유를 감으로라도 적어 보세요. 그리고 레퍼런스와 비교해 첫 줄 카피, 초반 3초, 의심 제거를 점검하세요.'),
 ]),
 ('제작', [
  ('레퍼런스는 꼭 같은 업종이어야 하나요?', '왕초보는 같은 업종부터 보세요. 같은 업종이 적으면 가격대와 구매 방식이 비슷한 업종(폰케이스 ↔ 네일아트 ↔ 커스텀 케이크)으로 넓히면 됩니다. 나와 비슷한 규모의 계정을 고르는 것도 중요합니다.'),
  ('AI가 인스타그램 링크를 못 읽는다고 해요.', '클로드 코드(Claude Code)에서는 링크를 읽을 수 있다고 안내했습니다.'),
  ('편집을 전혀 몰라요. 하루 1시간밖에 없어요.', '인스타그램 편집 앱의 자막 기능만 익혀도 시작할 수 있습니다. 게스트 수강생은 매번 휴대폰으로만 편집했고, 강의를 1강만 듣고 바로 첫 릴스를 올렸습니다. AI로 제작 시간을 줄이고 아낀 시간을 기획에 쓰세요.'),
  ('AI로 만든 인물이 장면마다 달라져요.', 'ChatGPT에 인물 사진을 주고 "이 인물의 캐릭터 시트지 만들 거니까 360도 회전된 표정과 다양한 모습들을 연출해줘"라고 해서 캐릭터 시트를 만든 뒤, 그 시트로 인물을 고정합니다.'),
  ('연예인 사진을 써도 되나요?', '출처를 밝히거나 무료로 검증된 사이트(예: 핀터레스트)에서 가져오라고 했습니다. AI 이미지를 쓸 때는 인스타그램의 AI 라벨을 체크하세요.'),
  ('힉스필드 같은 유료 도구가 꼭 필요한가요?', '아닙니다. 비싼 편이라 계정이 커진 뒤에 써도 됩니다. 클로드에서도 이미지를 만들 수 있고, 퀄리티를 높이려면 ChatGPT를 추천했습니다.'),
 ]),
 ('매출·수익화', [
  ('조회수는 나오는데 매출이 안 나요.', '손님이 사기 전에 떠올리는 의심을 지우는 장면이 없어서일 가능성이 큽니다. 의심을 손님 입(댓글·DM·리뷰)에서 모으고, 의심마다 장면 하나로 답하세요. 반박제거 기준 자료와 내 계정 링크를 AI에 넣고 진단받는 방법도 있습니다.'),
  ('모든 영상에 "어디서 사세요" 같은 CTA를 넣어야 하나요?', '영상 끝에 꼭 넣지 않아도 됩니다. 캡션이나 댓글에 "궁금하신 분은 프로필 링크 참고 / ○○ 검색" 한 줄이면 충분합니다.'),
  ('카드뉴스로 100만이 터지면 돈은 어떻게 버나요?', '조회수 수익(인스타그램이 수익화 대상 계정을 무작위로 돌림), 광고·협업, 그리고 키운 계정을 활용하는 방법이 언급됐습니다. 잘되는 계정이 왜 광고를 받는지부터 보세요.'),
  ('숏폼 대행을 하고 싶어요.', '내 계정이나 지인 계정으로 포트폴리오가 쌓이면 크몽 같은 플랫폼에 올리거나, 릴스로 AI·릴스 팁을 주며 대행 문의를 받는 방법이 소개됐습니다. 포토샵 같은 내 강점을 브랜딩해 부업으로 시작하는 경우도 많습니다.'),
  ('릴스 하나가 터지면 효과가 얼마나 가나요?', '게스트 수강생은 2~3개월 동안 "릴스 보고 주문합니다" 메모가 달린 주문을 받았습니다. 터진 릴스는 계속 공유되고 추가 노출되지만, 그것만 믿고 쉬면 안 됩니다.'),
 ]),
]
faq_secs = []
qn = 0
for gi, (grp, items) in enumerate(FAQ, 1):
    inner = ''
    for q, a in items:
        qn += 1
        inner += f'<details class="qa" id="q{qn}"><summary>{q}</summary><div class="ans">{a}</div></details>'
    faq_secs.append(S(f'g{gi}', f'{gi:02d}', grp, '', inner))

# =====================================================================
# 8. 프롬프트 모음
# =====================================================================
PR = [
 ('p-step1', '릴스 1개 쪼개기', '레퍼런스 STEP 1', REF_P1, '결과를 대시보드로 받으세요. 인스타그램 링크는 클로드 코드에서.'),
 ('p-step2', '계정 통째로 분석해 내 분야 공식 만들기', '레퍼런스 STEP 2', REF_P2, '○○에 내 분야를 넣으세요. 공식마다 예시 릴스를 붙여 달라고 하면 좋습니다.'),
 ('p-card', '카드뉴스 계정 분석', '카드뉴스', REF_P3, '좋아요가 숨겨진 계정은 공유·댓글 수 기준.'),
 ('p-topic', '공식으로 주제 뽑기', '카드뉴스', '이 공식으로 주제 10개 뽑아줘. 똑같은 거 안 만들 거야, 내 형식을 만들어 보려고.', '라이브에서 말로 한 지시를 문장으로 옮겼습니다.'),
 ('p-cardmake', '카드뉴스 제작 지시', '카드뉴스', AI_CARD, '[ ] 부분을 내 주제로 바꾸세요.'),
 ('p-objection', '반박제거 계정 진단', '매출', SALES_P, '기준 자료 + 계정 링크 + 플레이스·상세페이지 링크를 함께.'),
 ('p-editor', '나만의 편집기 만들기', 'AI 제작', '[내 계정에서 잘된 릴스 + 내 분야 계정 10개 분석 결과]\n이걸 학습해서, 분석한 공식을 기반으로 릴스 편집기로 만들어줘.\n중간중간 내가 대본과 장면을 확인하고 판단할 수 있게 멈추는 단계를 넣어줘.', '라이브의 설명("학습해 줘, 분석해서 그걸 기반으로 편집기로 만들어 줘")을 정리했습니다.'),
 ('p-edit', '촬영본 편집 맡기기', 'AI 제작', AI_EDIT, ''),
 ('p-char', '캐릭터 시트 (인물 고정)', 'AI 제작', AI_CHAR, 'ChatGPT에 인물 사진과 함께.'),
 ('p-score', '공식 기준으로 점수 매기기', '점검', '내 분야 성공공식 10가지를 기준으로 이 기획서(대본)가 몇 점인지 100점 만점으로 매겨줘.\n충족한 공식과 빠진 공식을 나눠 보여주고, 70점을 넘기려면 무엇을 고치면 되는지 알려줘.', '라이브의 "70점 규칙"과 점수 시연을 바탕으로 정리했습니다.'),
]
pr_secs = []
groups = {}
for pid, title, grp, text, note in PR:
    groups.setdefault(grp, []).append((pid, title, text, note))
gi = 0
for grp, items in groups.items():
    gi += 1
    inner = '<div class="g g2">' + ''.join(
        f'<div class="card prompt-wrap" id="{pid}"><h3>{title}</h3>{prompt(text, note)}</div>' for pid, title, text, note in items) + '</div>'
    pr_secs.append(S(f'pg{gi}', f'{gi:02d}', grp, '', inner))

# =====================================================================
# 9. 참여자 자료를 각 페이지의 알맞은 자리에 배치 (extras.py)
# =====================================================================
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'extras.py'), encoding='utf-8').read())

# =====================================================================
# write topic pages
# =====================================================================
topic = {
 'hook': ('첫 1초 카피로 손가락 멈추게 하기', '조회수의 첫 번째 비밀. 같은 영상도 첫 줄 한 문장에 따라 100이 되기도 116만이 되기도 합니다.', '추상어를 숫자·이름·장면으로 바꾸고, 남이 확인할 수 있는 권위를 빌려 오세요.', hook),
 'ref': ('레퍼런스를 나노 단위로 쪼개기', '조회수의 두 번째 비밀. 감이 아니라 근거로 만듭니다. AI로 잘된 릴스와 계정을 분석해 내 분야 공식을 뽑는 법.', '잘된 릴스 1개 → 계정 통째로 → 내 분야 공식 하나 → 그 기준으로 10개.', ref),
 'ai': ('AI로 만들고, 판단은 내가', '얼굴 없이, 편집을 몰라도 릴스와 카드뉴스를 만드는 방법. 단, 결과를 고르는 눈은 내가 가져야 합니다.', 'AI에 내 분야 공식을 학습시키고, 결과가 70점을 넘으면 올리세요.', ai),
 'sales': ('조회수를 매출로 바꾸기', '100만이 터져도 돈이 안 되는 이유는 손님의 의심을 지우지 않았기 때문입니다. 본능분석·반박제거와 업종별 처방.', '손님이 사기 전에 떠올리는 의심을 모아, 의심마다 장면 하나로 지우세요.', sales),
 'fb': ('피드백과 셀프 점검', '공식을 배워도 안 터진다면 피드백이 0이기 때문입니다. 셀프 점검 도구와 실제 피드백 사례.', '"안 됐네, 다음 거"가 아니라 "왜 안 됐을까?"를 묻고, 제3자의 눈을 빌리세요.', fb),
 'cases': ('사례로 배우기: 무엇을 바꿨나', '라이브에 나온 Before → After 사례를 "무엇을 바꿨는지" 중심으로 모았습니다.', '숫자보다 "바꾼 한 가지"를 보세요. 대부분 첫 줄(STEP 1), 권위(STEP 1), 의심 제거(STEP 4) 중 하나입니다.', cases),
 'faq': ('운영 Q&A', '라이브 채팅에서 나온 실전 질문과 답을 주제별로 모았습니다.', '질문을 눌러 답을 펼치세요. 홈의 검색창에서도 바로 찾을 수 있어요.', faq_secs),
 'prompts': ('프롬프트 모음', '단계별 페이지에 나온 프롬프트를 한곳에 모았습니다. 카드 아래 "쓰는 자리"를 누르면 설명이 있는 위치로 갑니다. [ ]와 ○○ 부분만 내 것으로 바꾸세요.', '복사 버튼을 누르고 [ ] 부분만 바꿔서 클로드나 ChatGPT에 붙여 넣으세요.', pr_secs),
}
os.makedirs(OUT, exist_ok=True)
for key, (h1, intro, keyb, secs) in topic.items():
    with open(os.path.join(OUT, P[key][1]), 'w', encoding='utf-8') as fp:
        fp.write(page(key, h1, intro, keyb, secs))

# =====================================================================
# home (bento)
# =====================================================================
def tile(key, span, inner, extra='', href=None):
    k, f, lab, short, cls, c, bg = P[key]
    return f'<a class="tile {cls} {span} {extra}" href="{href or f}">{inner}</a>'

MINS = {k: read_min(v[3]) for k, v in topic.items()}
TOTAL = sum(MINS[k] for k in STEP_KEYS)

def grp(title, sub, id_=''):
    i = f' id="{id_}"' if id_ else ''
    return f'<header class="grp"{i}><h2>{title}</h2><p>{sub}</p></header>'

def sn(k):
    return f'<b class="sn" style="background:{P[k][5]}">{STEPS[k][0]}</b>'

home = nav('') + '<main class="wrap home-head">'
# --- hero
home += ('<section class="hero">'
         '<div class="hero-main">'
         '<h1>릴스 조회수부터 매출까지,<br><mark>이 순서대로 보세요</mark></h1>'
         f'<p class="sub">4시간 라이브와 참여자 자료를 다섯 단계로 나눴습니다. 처음이라면 STEP 1부터 차례로 읽고, 단계마다 있는 "내 답" 칸을 내 업종으로 채우세요. 다섯 단계를 다 읽는 데 약 {TOTAL}분 걸립니다. 막힌 곳이 있다면 아래 "지금 내 상황은?"에서 바로 찾아가면 됩니다.</p>'
         '<div class="cta-row"><a class="btn pri" href="copy.html">STEP 1부터 시작하기</a><a class="btn" href="#summary">1분 요약 먼저 보기</a></div>'
         '<p class="src">2026년 12월 10일 유튜브 라이브와 참여자 자료를 정리했습니다. 홍보 내용은 뺐습니다.</p></div>'
         '<div class="hero-side"><div class="search"><input id="q" type="search" placeholder="찾는 게 있다면 검색: 썸네일, 해시태그, 프로필" autocomplete="off" aria-label="사이트 검색"><div class="results" id="results"></div></div>'
         '<div class="qchips" aria-label="자주 찾는 말"><button type="button">추상어</button><button type="button">레퍼런스</button><button type="button">얼굴 없이</button><button type="button">반박제거</button><button type="button">프로필</button><button type="button">해시태그</button></div>'
         '<div class="formula"><b>조회수·매출 = 공식 × 피드백</b><span>STEP 1~4에서 공식을, STEP 5에서 피드백을 배웁니다. 곱셈이라 어느 한쪽이 0이면 결과도 0입니다.</span></div></div>'
         '</section>')

# --- 1. learning path
home += grp('순서대로 배우기', '앞 단계에서 만든 것이 다음 단계의 재료가 됩니다. 단계마다 5~12분이면 읽습니다.', 'path')
home += ('<div class="phases" aria-hidden="true"><span style="grid-column:1/4">조회수 만들기</span>'
         '<span style="grid-column:4/5">매출로 바꾸기</span><span style="grid-column:5/6">반복하기</span></div>')
home += '<ol class="path">'
for k in STEP_KEYS:
    n, verb, goal, keys = STEPS[k]
    _, f, lab, short, cls, c, bg = P[k]
    home += (f'<li><a class="step {cls}" href="{f}"><h3>{sn(k)}{verb}</h3><p>{goal}</p>'
             f'<ul>{"".join(f"<li>{x}</li>" for x in keys)}</ul>'
             f'<span class="foot"><span>{lab} · 약 {MINS[k]}분</span><i class="go" aria-hidden="true"></i></span></a></li>')
home += '</ol>'

# --- 2. situation index (one list, not six cards)
SIT = [
 ('hook',  '조회수가 100~200에서 멈춰 있어요', '첫 줄 하나만 바꿔도 100이 116.4만이 됐습니다. 첫 줄부터 고치세요.', 'copy.html#ab'),
 ('hook',  '첫 줄이 떠오르지 않아요', '100만 릴스 16편의 첫 1초를 [ ] 틀로 바꿔 뒀습니다. 하나 골라 채우세요.', 'copy.html#patterns'),
 ('ref',   '무엇을 만들어야 할지 모르겠어요', '같은 업종에서 비슷한 규모로 잘된 릴스를 고르는 기준부터 보세요.', 'reference.html#pick'),
 ('ref',   '잘된 영상을 내 업종으로 바꾸고 싶어요', '다섯 칸만 채우면 AI에게 보낼 메시지가 만들어지는 대본 기획 폼이 있습니다.', 'reference.html#builder'),
 ('ai',    '얼굴 공개도, 편집도, AI 도구도 처음이에요', '20분 세팅 후 15초 포맷 네 칸을 채우면 첫 대본이 됩니다.', 'ai.html#format15'),
 ('sales', '조회수는 나오는데 문의가 없어요', '손님의 의심을 지우는 장면이 빠졌을 가능성이 큽니다. 의심 다섯 개부터 적으세요.', 'sales.html#doubts'),
 ('fb',    '곧 올릴 영상이 있어요', '올리기 전에 12문항 체크리스트로 점검하세요.', 'feedback.html#checklist'),
 ('faq',   '계정을 오래 방치했어요', '새 계정을 만들 필요는 없습니다. 이유와 방법은 Q&amp;A에 있습니다.', 'faq.html#q2'),
]
home += grp('지금 내 상황은?', '급한 문제가 있다면 그 문제를 다루는 부분으로 바로 갑니다.', 'situation')
home += '<ul class="sit">'
for k, q, a, href in SIT:
    _, f, lab, short, cls, c, bg = P[k]
    where = f'{sn(k)}{lab}' if k in STEPS else f'<b class="sn dot" style="background:{c}"></b>{lab}'
    home += f'<li><a class="{cls}" href="{href}"><strong>{q}</strong><span class="ans">{a}</span><span class="where">{where}<i class="go" aria-hidden="true"></i></span></a></li>'
home += '</ul>'

# --- 3. tools (bento with real previews)
PR_NAMES = [x[1] for x in PR][:6]
home += grp('만들 때 옆에 두는 도구', '단계를 한 번 읽은 뒤, 실제로 릴스를 만들 때 꺼내 쓰는 도구와 자료입니다. 단계 안의 "내 답" 칸도 브라우저에 저장됩니다.', 'tools')
home += '<div class="bento">'
home += tile('ref', 's7', '<h3>대본 기획 폼</h3><p>잘된 릴스 내용과 내 정보 다섯 가지(업종·제품·타깃·차별점·CTA)를 채우면 AI에게 보낼 메시지가 완성됩니다. 프롬프트와 한 번에 복사하세요.</p>'
             '<ul class="cprev"><li>레퍼런스 내용 + 조회수·저장·공유</li><li>내 정보 다섯 칸</li></ul><span class="go">폼 열기</span>', 'tint', href='reference.html#builder')
home += tile('prompts', 's5', f'<h3>프롬프트 {len(PR)}개</h3><p>복사 버튼을 누르고 [ ] 부분만 내 것으로 바꿔 붙여 넣으세요.</p>'
             f'<ul class="plist">{"".join(f"<li>{x}</li>" for x in PR_NAMES)}<li class="more">외 {len(PR) - 6}개</li></ul><span class="go">프롬프트 모음</span>', 'dark')
home += tile('fb', 's4', f'<h3>올리기 전 체크리스트</h3><ul class="cprev">{"".join(f"<li>{CHECK[i][0]}</li>" for i in (1, 7))}</ul>'
             f'<p>{len(CHECK)}문항. 체크한 내용은 브라우저에 저장됩니다.</p><span class="go">체크하러 가기</span>', 'tint', href='feedback.html#checklist')
home += tile('sales', 's4', '<h3>V-Score 계산기</h3><p>막대 일곱 개를 움직여 내 사업 구조 점수를 냅니다. 카피로 지울 수 없는 의심은 상품에서 고칩니다.</p><span class="go">점수 내 보기</span>', href='sales.html#vscore')
home += tile('cases', 's4', '<h3>사례: 무엇을 바꿨나</h3><dl class="cmini"><dt>유치원 졸업식</dt><dd>100 → 288만</dd><dt>안과</dt><dd>474 → 110만</dd><dt>수강생 16편</dt><dd>60만~537만</dd></dl><span class="go">사례 보기</span>')
home += tile('faq', 's12', '<div class="faq-row"><div><h3>운영 Q&amp;A 23개</h3><p>라이브 채팅에서 나온 질문과 답입니다.</p></div>'
             '<ul class="qlist"><li>해시태그는 중요한가요?</li><li>안 된 릴스를 삭제해도 되나요?</li><li>하루에 몇 개 올려야 하나요?</li><li>릴스를 쇼츠에도 올려야 하나요?</li><li>팔로워를 사면 빨리 크지 않을까요?</li><li>팔 상품이 없어도 되나요?</li></ul>'
             '<span class="go">Q&amp;A 보기</span></div>')
home += '</div>'

# --- summary
SUMM = [
 ('hook', '첫 1초 카피에 힘의 80%를 쓰세요.', '같은 그림도 첫 줄에 따라 100과 116만으로 갈렸습니다.'),
 ('hook', '추상어 대신 숫자·이름·장면, 권위는 빌려 오세요.', '100만 릴스 16편 중 14편에 숫자가 있었습니다.'),
 ('ref', '잘된 릴스를 쪼개 같은 구조로 옮기세요.', '성과 숫자를 확인하고, 쪼개기 표와 대본 기획 폼으로 내 대본을 받습니다.'),
 ('ai', '첫 영상은 15초 네 칸으로.', '카피 → 보여 주기 → 의심 지우기. 실행은 AI, 판단은 나. 70점이면 올리세요.'),
 ('sales', '매출은 의심을 지울 때 납니다.', '879회로 2억. 의심 다섯 개마다 장면 하나, 프로필은 3줄로.'),
 ('fb', '조회수·매출 = 공식 × 피드백입니다.', '곱셈이라 어느 한쪽이 0이면 결과도 0입니다.'),
 ('fb', '혼자 돌면 제자리입니다.', '셀프 3질문으로 점검하고, 한 문장으로 다음 영상을 기획해 다섯 개부터 올리세요.'),
]
home += grp('1분 요약', '시작 전에 전체 그림을 보거나, 다 읽은 뒤 복습할 때 보세요. 앞의 숫자는 해당 단계입니다.', 'summary')
home += '<ol class="sum">' + ''.join(f'<li><a href="{P[k][1]}">{sn(k)}<span><b>{t}</b> {d}</span></a></li>' for k, t, d in SUMM) + '</ol>'
home += '</main>'
with open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8') as fp:
    fp.write(doc('릴스 학습 노트 — 100만 조회수부터 매출까지', home, 'home', '라이브 「2026 올인원 릴스」를 수강생 관점에서 정리한 학습 노트: 첫 1초 카피, 레퍼런스 쪼개기, AI 제작, 반박제거, 피드백, 사례, Q&A, 프롬프트.'))

# =====================================================================
# search index
# =====================================================================
def strip(s):
    s = re.sub(r'<pre[^>]*data-text="[^"]*"[^>]*>', ' ', s)
    s = re.sub(r'<[^>]+>', ' ', s)
    return re.sub(r'\s+', ' ', html.unescape(s)).strip()

idx = []
for key, (h1, intro, keyb, secs) in topic.items():
    k, f, lab, short, cls, c, bg = P[key]
    if key in STEPS: short = f'STEP {STEPS[key][0]}'
    idx.append({'t': lab + ' — ' + h1, 'd': strip(intro)[:70], 'u': f, 'p': short, 'c': c, 'bg': bg, 'k': strip(keyb) + ' ' + ' '.join([STEPS[key][1], STEPS[key][2]] + STEPS[key][3] if key in STEPS else [])})
    for sid, stitle, shtml in secs:
        m = re.search(r'<h2>(.*?)</h2>', shtml)
        title = strip(m.group(1)) if m else stitle
        lead = re.search(r'<p class="lead">(.*?)</p>', shtml)
        if key != 'faq':
            idx.append({'t': title.replace(' — ', ': '), 'd': strip(lead.group(1))[:70] if lead else lab, 'u': f'{f}#{sid}', 'p': short, 'c': c, 'bg': bg, 'k': strip(shtml)[:1800]})
        for cm in re.finditer(r'<details class="qa" id="(q\d+)"><summary>(.*?)</summary><div class="ans">(.*?)</div></details>', shtml):
            idx.append({'t': strip(cm.group(2)), 'd': strip(cm.group(3))[:70] + '…', 'u': f'{f}#{cm.group(1)}', 'p': short, 'c': c, 'bg': bg, 'k': strip(cm.group(3))})
        for cm in re.finditer(r'<div class="card prompt-wrap" id="(p-[a-z0-9]+)"><h3>(.*?)</h3>', shtml):
            idx.append({'t': '프롬프트: ' + strip(cm.group(2)), 'd': '복사해서 바로 쓰기', 'u': f'{f}#{cm.group(1)}', 'p': short, 'c': c, 'bg': bg, 'k': ''})
with open(os.path.join(OUT, 'assets', 'search-index.js'), 'w', encoding='utf-8') as fp:
    fp.write('window.SEARCH_INDEX=' + json.dumps(idx, ensure_ascii=False) + ';')
print('pages', len(topic) + 1, 'index entries', len(idx))
