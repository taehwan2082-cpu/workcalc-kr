# -*- coding: utf-8 -*-
"""
일터계산소 (2026 기준) — 무료 정적 사이트(Cloudflare Pages용) 생성기
실행: python -X utf8 build.py
출력: dist/ (그대로 Cloudflare Pages에 업로드하면 월 0원 운영)
"""
from __future__ import annotations

import html
import json
import shutil
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent
DIST = ROOT / "dist"
ASSETS = ROOT / "assets"

# =====================================================================
# 여기만 바꾸고 `python -X utf8 build.py` 실행하면 전체 페이지가 갱신됩니다.
# =====================================================================
SITE = {
    "name": "일터계산소",
    "tagline": "2026년 근로·급여·수당·세금 계산기와 상황별 기준표",
    "url": "https://workcalc.co.kr",
    "base_path": "",
    "email": "taehwan2082@gmail.com",
    "year": 2026,
    "updated": str(date.today()),
}

RATES = {
    "min_wage": 10320,
    "min_monthly_209": 2156880,
    "unemp_upper": 68100,
    "unemp_lower": 66048,
    "np_rate": 0.0475,
    "hi_rate": 0.03595,
    "ltc_ratio_of_hi": 0.1314,
    "ei_rate": 0.009,
    "freelance_tax": 0.033,
}

WEEKS_PER_MONTH = 4.345


def won(value: float) -> str:
    return f"{round(value):,}원"


def e(text: str) -> str:
    return html.escape(str(text), quote=True)


def faq_html_and_schema(faqs: list[tuple[str, str]]) -> tuple[str, str]:
    items_html = "\n".join(
        f'<div class="faq-item"><h3>{e(q)}</h3><p>{e(a)}</p></div>'
        for q, a in faqs
    )
    schema = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in faqs
        ],
    }
    schema_tag = f'<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>'
    return f'<section class="section"><h2>자주 묻는 질문</h2><div class="card">{items_html}</div></section>', schema_tag


def layout(
    *,
    path: str,
    title: str,
    description: str,
    active_nav: str,
    body: str,
    extra_head: str = "",
) -> str:
    canonical = f"{SITE['url'].rstrip('/')}{path}"
    full_title = f"{title} | {SITE['name']}" if title else f"{SITE['name']} — {SITE['tagline']}"

    nav_items = [
        ("home", "/", "홈"),
        ("wh", "/weekly-holiday/", "주휴수당"),
        ("sv", "/severance/", "퇴직금"),
        ("ue", "/unemployment/", "실업급여"),
        ("ft", "/freelancer-tax/", "3.3%"),
        ("al", "/annual-leave/", "연차수당"),
        ("ns", "/net-salary/", "실수령액"),
        ("br", "/brokerage/", "중개보수"),
    ]
    nav_html = "".join(
        f'<a href="{href}" class="{"active" if key == active_nav else ""}">{label}</a>'
        for key, href, label in nav_items
    )

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{e(full_title)}</title>
  <meta name="description" content="{e(description)}" />
  <meta name="robots" content="index,follow" />
  <link rel="canonical" href="{e(canonical)}" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="{e(SITE['name'])}" />
  <meta property="og:title" content="{e(full_title)}" />
  <meta property="og:description" content="{e(description)}" />
  <meta property="og:url" content="{e(canonical)}" />
  <link rel="stylesheet" href="/assets/style.css" />
  <meta name="naver-site-verification" content="2d41f7faa5e1f8c04302e9bfbd6e63b75023262b" />
  <meta name="naver-site-verification" content="91f5e03cc925e0ea0c8c077a98b7240b248d8d5b" />
  <meta name="google-site-verification" content="3LmpPuRUX9mgmj9xzq5DsVJu1Qj28d9Sp5U9CudaKcI" />
  <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-2289474393341453"
     crossorigin="anonymous"></script>
  {extra_head}
</head>
<body>
  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="/">
        <span class="brand-badge">계</span>
        <span>{e(SITE['name'])}</span>
      </a>
      <nav class="nav" aria-label="주요 메뉴">{nav_html}</nav>
    </div>
  </header>

  <main class="container">
    {body}
    <div class="ad-note" aria-hidden="true">광고 영역 (애드센스 승인 후 활성화)</div>
  </main>

  <footer class="site-footer">
    <div class="container footer-inner">
      <div>
        <strong>{e(SITE['name'])}</strong> · {SITE['year']}년 고용노동부·보건복지부 공개 기준 반영 · 최종 업데이트 {SITE['updated']}<br />
        본 사이트의 계산 결과는 참고용 모의 산정치이며, 실제 지급·공제액은 사업장·고용센터·국세청 기준을 따릅니다.
      </div>
      <div class="footer-links">
        <a href="/about/">사이트 소개</a>
        <a href="/privacy/">개인정보처리방침</a>
        <a href="/contact/">문의하기</a>
      </div>
    </div>
  </footer>
  <script src="/assets/calc.js" defer></script>
</body>
</html>
"""


def breadcrumb(items: list[tuple[str, str]]) -> str:
    parts = []
    for idx, (label, href) in enumerate(items):
        if idx == len(items) - 1:
            parts.append(f"<span>{e(label)}</span>")
        else:
            parts.append(f'<a href="{href}">{e(label)}</a><span>›</span>')
    return f'<nav class="breadcrumb" aria-label="경로">{"".join(parts)}</nav>'


def pill_links(links: list[tuple[str, str, str]]) -> str:
    cards = "".join(
        f'<a class="pill-link" href="{href}">{e(title)}<span>{e(sub)}</span></a>'
        for title, sub, href in links
    )
    return f'<div class="pill-grid">{cards}</div>'


# =====================================================================
# 계산기 위젯 HTML
# =====================================================================
def wh_calc_widget(default_wage: int = 10320, default_hours: int = 15) -> str:
    return f"""
    <div class="card">
      <div class="calc-grid">
        <div class="field">
          <label for="wh-wage">시급 (원)</label>
          <input id="wh-wage" type="number" min="0" step="10" value="{default_wage}" />
        </div>
        <div class="field">
          <label for="wh-hours">1주 소정근로시간 (시간)</label>
          <input id="wh-hours" type="number" min="1" max="60" step="0.5" value="{default_hours}" />
        </div>
      </div>
      <button type="button" class="btn" onclick="calcWeeklyHoliday()">주휴수당 계산하기</button>
      <div id="wh-result" class="calc-result"></div>
    </div>"""


def sv_calc_widget(default_monthly: int = 2500000, default_days: int = 365) -> str:
    return f"""
    <div class="card">
      <div class="calc-grid">
        <div class="field">
          <label for="sv-monthly">퇴직 전 월 평균 세전 급여 (원)</label>
          <input id="sv-monthly" type="number" min="0" step="10000" value="{default_monthly}" />
        </div>
        <div class="field">
          <label for="sv-days">계속근로일수 (일)</label>
          <input id="sv-days" type="number" min="1" step="1" value="{default_days}" />
        </div>
        <div class="field">
          <label for="sv-hours">주 평균 근로시간 (시간)</label>
          <input id="sv-hours" type="number" min="1" max="60" step="0.5" value="40" />
        </div>
      </div>
      <button type="button" class="btn" onclick="calcSeverance()">퇴직금 계산하기</button>
      <div id="sv-result" class="calc-result"></div>
    </div>"""


def ue_calc_widget(default_monthly: int = 2600000, default_age: str = "under50", default_tenure: str = "y1_3") -> str:
    def sel(val: str, cur: str) -> str:
        return " selected" if val == cur else ""

    return f"""
    <div class="card">
      <div class="calc-grid">
        <div class="field">
          <label for="ue-monthly">퇴직 전 월 평균 세전 급여 (원)</label>
          <input id="ue-monthly" type="number" min="0" step="10000" value="{default_monthly}" />
        </div>
        <div class="field">
          <label for="ue-age">퇴직 당시 만 나이</label>
          <select id="ue-age">
            <option value="under50"{sel('under50', default_age)}>만 50세 미만</option>
            <option value="over50"{sel('over50', default_age)}>만 50세 이상 / 장애인</option>
          </select>
        </div>
        <div class="field">
          <label for="ue-tenure">고용보험 가입기간</label>
          <select id="ue-tenure">
            <option value="under1"{sel('under1', default_tenure)}>1년 미만</option>
            <option value="y1_3"{sel('y1_3', default_tenure)}>1년 이상 ~ 3년 미만</option>
            <option value="y3_5"{sel('y3_5', default_tenure)}>3년 이상 ~ 5년 미만</option>
            <option value="y5_10"{sel('y5_10', default_tenure)}>5년 이상 ~ 10년 미만</option>
            <option value="over10"{sel('over10', default_tenure)}>10년 이상</option>
          </select>
        </div>
        <div class="field">
          <label for="ue-hours">1일 소정근로시간 (시간)</label>
          <input id="ue-hours" type="number" min="1" max="8" step="1" value="8" />
        </div>
      </div>
      <button type="button" class="btn" onclick="calcUnemployment()">실업급여 계산하기</button>
      <div id="ue-result" class="calc-result"></div>
    </div>"""


def ft_calc_widget(default_monthly: int = 2000000) -> str:
    return f"""
    <div class="card">
      <div class="calc-grid">
        <div class="field">
          <label for="ft-monthly">월 지급액 / 세전 급여 (원)</label>
          <input id="ft-monthly" type="number" min="0" step="10000" value="{default_monthly}" />
        </div>
      </div>
      <button type="button" class="btn" onclick="calcFreelance()">공제액·실수령액 비교하기</button>
      <div id="ft-result" class="calc-result"></div>
    </div>"""


def al_calc_widget(default_monthly: int = 2500000, default_days: int = 5) -> str:
    return f"""
    <div class="card">
      <div class="calc-grid">
        <div class="field">
          <label for="al-monthly">월 통상임금 (원)</label>
          <input id="al-monthly" type="number" min="0" step="10000" value="{default_monthly}" />
        </div>
        <div class="field">
          <label for="al-days">미사용 연차 일수 (일)</label>
          <input id="al-days" type="number" min="0" step="0.5" value="{default_days}" />
        </div>
        <div class="field">
          <label for="al-hours">1일 소정근로시간 (시간)</label>
          <input id="al-hours" type="number" min="1" max="8" step="1" value="8" />
        </div>
      </div>
      <button type="button" class="btn" onclick="calcAnnualLeave()">연차수당 계산하기</button>
      <div id="al-result" class="calc-result"></div>
    </div>"""


def ns_calc_widget(default_annual: int = 40000000, default_nontax: int = 200000) -> str:
    return f"""
    <div class="card">
      <div class="calc-grid">
        <div class="field">
          <label for="ns-annual">연봉 (세전, 원)</label>
          <input id="ns-annual" type="number" min="0" step="1000000" value="{default_annual}" />
        </div>
        <div class="field">
          <label for="ns-nontax">월 비과세액 (식대 등, 원)</label>
          <input id="ns-nontax" type="number" min="0" step="10000" value="{default_nontax}" />
        </div>
      </div>
      <button type="button" class="btn" onclick="calcNetSalary()">월 실수령액 계산하기</button>
      <div id="ns-result" class="calc-result"></div>
    </div>"""


def br_calc_widget(default_type: str = "lease", default_price: int = 200000000, default_monthly: int = 0) -> str:
    def sel(val: str) -> str:
        return " selected" if val == default_type else ""
    return f"""
    <div class="card">
      <div class="calc-grid">
        <div class="field">
          <label for="br-type">거래 유형</label>
          <select id="br-type">
            <option value="lease"{sel("lease")}>전세 · 월세 (임대차)</option>
            <option value="sale"{sel("sale")}>매매 · 교환</option>
          </select>
        </div>
        <div class="field">
          <label for="br-price">매매가 또는 보증금 (원)</label>
          <input id="br-price" type="number" min="0" step="10000000" value="{default_price}" />
        </div>
        <div class="field">
          <label for="br-monthly">월세 (전세·매매는 0, 원)</label>
          <input id="br-monthly" type="number" min="0" step="50000" value="{default_monthly}" />
        </div>
      </div>
      <button type="button" class="btn" onclick="calcBrokerage()">중개보수 상한 계산하기</button>
      <div id="br-result" class="calc-result"></div>
    </div>"""


# =====================================================================
# 페이지 데이터 정의 (허브 + 상황별 스포크 + 신뢰 페이지)
# =====================================================================
WH_HOURS_CASES = [
    (15, "15h", "최소 주휴 기준", "알바 주휴수당이 처음 발생하는 최소 기준 시간입니다. 한 주라도 소정근로일을 결근하면 해당 주 주휴수당이 제외될 수 있습니다."),
    (20, "20h", "주 4일·5일 단시간", "주 20시간은 단시간 근로자·카페·편의점 파트타임에서 가장 흔한 구간입니다. 월 60시간을 넘기면 국민연금·건강보험 가입 대상이 될 수 있습니다."),
    (25, "25h", "파트타임 중상 구간", "주 25시간 근무 시 월 환산 소정근로시간이 약 108.6시간이며, 유급 주휴시간(월 약 21.7시간)까지 더해 총 약 130.4시간 기준으로 급여를 계산합니다."),
    (30, "30h", "준상근 근로 구간", "주 30시간은 학업·육아 병행 근로자가 많이 선택하는 구간입니다. 주 15시간 이상이므로 1년 이상 근무하면 퇴직금, 연차휴가도 비례 발생합니다."),
    (40, "40h", "풀타임 법정 기준", "주 40시간은 법정 근로시간 상한이며 월 209시간(유급 주휴 포함) 기준입니다. 2026년 최저시급 적용 시 월 환산 최저임금은 2,156,880원입니다."),
]

SV_TENURE_CASES = [
    (1, 365, "1y", "퇴직금 발생 최소 기준인 1년(365일) 근속 사례입니다. 하루라도 모자라면 지급 의무가 없으므로 입사일과 퇴사일을 계약서·4대보험 취득일로 정확히 확인해야 합니다."),
    (2, 730, "2y", "근속 2년(730일)은 2년 계약직 만료 또는 이직이 가장 많이 일어나는 시점입니다. 월 급여 2년치가 아니라 '퇴직 직전 3개월 평균임금 × 2'로 산정합니다."),
    (3, 1095, "3y", "근속 3년(1,095일)부터는 퇴직금 규모가 수백만 원 단위로 커지기 때문에 상여금·연차미사용수당의 평균임금 포함 여부를 꼼꼼히 따져봐야 합니다."),
    (5, 1825, "5y", "근속 5년(1,825일)은 퇴직소득세가 실질적으로 체감되기 시작하는 구간이며, IRP 계좌 이체 여부와 퇴직금 지급 기한(퇴사 후 14일 이내)을 확인해야 합니다."),
]

UE_CASES = [
    ("under50", "y1_3", "under50-1to3y", "50세 미만 · 1~3년 가입", 150, "20~40대 직장인이 첫 이직이나 계약 만료로 가장 많이 조회하는 구간입니다. 소정급여일수는 150일(약 5개월)입니다."),
    ("under50", "y3_5", "under50-3to5y", "50세 미만 · 3~5년 가입", 180, "만 50세 미만 근로자가 3년 이상 5년 미만 가입한 경우 소정급여일수는 180일(약 6개월)이며, 2026년 1일 상한액 68,100원이 적용됩니다."),
    ("over50", "y5_10", "over50-5to10y", "50세 이상 · 5~10년 가입", 240, "만 50세 이상 또는 장애인 근로자가 5~10년 가입 후 비자발적 이직을 한 경우 240일(약 8개월) 동안 구직급여를 받을 수 있습니다."),
    ("over50", "over10", "over50-10plus", "50세 이상 · 10년 이상 가입", 270, "구직급여 최장 수급 구간인 270일(약 9개월)입니다. 2026년 상한액(일 68,100원) 기준 총 수령액은 최대 약 1,838만 7천 원입니다."),
]

FT_CASES = [
    (1000000, "100m", "월 100만 원", "부업·단기 외주·초기 프리랜서 구간입니다. 3.3% 원천징수 시 33,000원이 공제되며, 5월 종합소득세 신고를 통해 기납부세액 일부를 환급받는 경우가 많습니다."),
    (2000000, "200m", "월 200만 원", "최저임금 전후 월 소득 구간입니다. 3.3%와 4대보험의 월 공제 차이는 약 13만 원 수준이지만, 장기적으로는 퇴직금·실업급여·건강보험 피부양자/지역가입 차이를 함께 봐야 합니다."),
    (3000000, "300m", "월 300만 원", "직장인 초중반 및 전업 프리랜서 소득 구간입니다. 3.3% 공제는 99,000원, 2026년 4대보험(근로자 부담, 소득세 별도)은 약 29만 원대로 차이가 커집니다."),
]

AL_CASES = [
    (3, "3d", "미사용 연차 3일", "퇴사 전이나 연말 정산 시 가장 자주 남는 소량 연차 구간입니다. 1일 8시간 근무 기준 통상시급 × 8 × 3일로 계산합니다."),
    (5, "5d", "미사용 연차 5일", "근로기준법상 1년 미만 신입 또는 반년 이상 잔여 연차가 남았을 때 자주 조회하는 5일 정산 구간입니다."),
    (10, "10d", "미사용 연차 10일", "1년 근속 후 발생하는 연차 15일 중 5일만 쓰고 10일이 남았을 때의 예상 수당입니다. 수당 금액이 월급의 1/3을 넘는 경우도 많습니다."),
    (15, "15d", "미사용 연차 15일", "연차를 전혀 사용하지 않았을 때의 법정 기본 15일치 수당입니다. 다만 회사가 적법하게 연차사용촉진제도를 시행한 경우 지급 의무가 달라집니다."),
]

NS_CASES = [
    (30000000, "3000", "연봉 3,000만 원", "사회초년생·신입 구간에서 가장 많이 찾는 연봉입니다. 비과세 식대(월 20만 원) 적용 시 세금과 4대보험 부담이 소폭 줄어듭니다."),
    (40000000, "4000", "연봉 4,000만 원", "직장인 평균 초중반 연봉 구간입니다. 월 세전 333만 원대에서 2026년 4대보험(국민연금 4.75% 등)과 간이 소득세가 공제됩니다."),
    (50000000, "5000", "연봉 5,000만 원", "대리~과장급 또는 경력 이직 시 가장 많이 비교하는 연봉 구간입니다. 과세표준 구간에 따라 근로소득세 체감이 커집니다."),
    (60000000, "6000", "연봉 6,000만 원", "월 세전 500만 원 기준 연봉입니다. 비과세 식대·차량유지비 유무에 따라 실수령액이 월 수만 원 이상 차이 날 수 있습니다."),
    (80000000, "8000", "연봉 8,000만 원", "고연봉·시니어 구간으로 소득세 비중이 크게 올라갑니다. 연말정산 세액공제(연금저축·IRP 등) 활용 효과가 큽니다."),
]

BR_CASES = [
    ("lease", 100000000, "lease-100m", "전세 1억 원", "주택 임대차 1억~6억 미만 구간 상한요율 0.3%가 적용되는 대표 기준입니다. 상한 중개보수는 30만 원(부가세 별도)입니다."),
    ("lease", 200000000, "lease-200m", "전세 2억 원", "신혼부부·1~2인 가구 전세에서 가장 흔한 금액대입니다. 상한요율 0.3% 기준 60만 원(부가세 별도) 이내에서 협의합니다."),
    ("lease", 300000000, "lease-300m", "전세 3억 원", "수도권 중소형 아파트 전세 주요 구간입니다. 상한요율 0.3% 기준 최대 90만 원(부가세 별도)입니다."),
    ("sale", 300000000, "sale-300m", "매매 3억 원", "주택 매매 2억~9억 미만 구간 상한요율 0.4%가 적용됩니다. 최대 중개보수는 120만 원(부가세 별도)입니다."),
    ("sale", 500000000, "sale-500m", "매매 5억 원", "실수요 아파트 매매에서 가장 많이 검색하는 구간입니다. 상한요율 0.4% 기준 최대 200만 원(부가세 별도)입니다."),
]


def est_monthly_tax_py(taxable: float) -> float:
    annual = max(0.0, taxable * 12)
    if annual <= 5000000:
        emp = annual * 0.7
    elif annual <= 15000000:
        emp = 3500000 + (annual - 5000000) * 0.4
    elif annual <= 45000000:
        emp = 7500000 + (annual - 15000000) * 0.15
    elif annual <= 100000000:
        emp = 12000000 + (annual - 45000000) * 0.05
    else:
        emp = min(20000000.0, 14750000 + (annual - 100000000) * 0.02)
    base = max(0.0, annual - emp - 1500000)
    if base <= 14000000:
        tax = base * 0.06
    elif base <= 50000000:
        tax = 840000 + (base - 14000000) * 0.15
    elif base <= 88000000:
        tax = 6240000 + (base - 50000000) * 0.24
    elif base <= 150000000:
        tax = 15360000 + (base - 88000000) * 0.35
    else:
        tax = 37060000 + (base - 150000000) * 0.38
    credit = tax * 0.55 if tax <= 1300000 else 715000 + (tax - 1300000) * 0.3
    cap = 740000 if annual <= 33000000 else (660000 if annual <= 70000000 else 500000)
    return max(0.0, tax - min(credit, cap)) / 12


def brokerage_fee_py(btype: str, amount: int) -> tuple[float, float, int | None]:
    if btype == "sale":
        if amount < 50000000:
            r, lim = 0.006, 250000
        elif amount < 200000000:
            r, lim = 0.005, 800000
        elif amount < 900000000:
            r, lim = 0.004, None
        elif amount < 1200000000:
            r, lim = 0.005, None
        elif amount < 1500000000:
            r, lim = 0.006, None
        else:
            r, lim = 0.007, None
    else:
        if amount < 50000000:
            r, lim = 0.005, 200000
        elif amount < 100000000:
            r, lim = 0.004, 300000
        elif amount < 600000000:
            r, lim = 0.003, None
        elif amount < 1200000000:
            r, lim = 0.004, None
        elif amount < 1500000000:
            r, lim = 0.005, None
        else:
            r, lim = 0.006, None
    raw = amount * r
    return (min(raw, lim) if lim else raw), r, lim


def build_all() -> list[str]:
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)
    shutil.copytree(ASSETS, DIST / "assets")

    urls: list[str] = []

    def with_base(text: str) -> str:
        bp = SITE.get("base_path", "").rstrip("/")
        if not bp:
            return text
        text = text.replace('href="/', f'href="{bp}/')
        text = text.replace('src="/', f'src="{bp}/')
        return text

    def save(path: str, html_text: str) -> None:
        out_dir = DIST / path.strip("/")
        if path == "/":
            out_dir = DIST
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "index.html").write_text(with_base(html_text), encoding="utf-8")
        urls.append(f"{SITE['url'].rstrip('/')}{path}")

    # ---------------- 1) 홈 ----------------
    home_body = f"""
    <section class="hero">
      <span class="hero-tag">2026년 최신 고시 반영 · 무료 계산기</span>
      <h1>일터계산소 — 급여·수당·세금 계산기와 상황별 기준표</h1>
      <p>주휴수당, 퇴직금, 실업급여, 프리랜서 3.3%·4대보험 공제를 2026년 공식 요율로 바로 계산하고, 내 근무 조건에 맞는 금액을 미리 표로 확인하세요.</p>
    </section>

    <section class="section">
      <h2>2026년 핵심 기준 한눈에 보기</h2>
      <div class="grid-4">
        <div class="stat-card">
          <div class="stat-label">2026 최저시급</div>
          <div class="stat-value">{won(RATES['min_wage'])}</div>
          <div class="stat-sub">월 209시간 {won(RATES['min_monthly_209'])}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">실업급여 1일 하한</div>
          <div class="stat-value">{won(RATES['unemp_lower'])}</div>
          <div class="stat-sub">최저시급 80% × 8시간</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">실업급여 1일 상한</div>
          <div class="stat-value">{won(RATES['unemp_upper'])}</div>
          <div class="stat-sub">2026년 인상 반영</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">4대보험 근로자 합계</div>
          <div class="stat-value">약 9.72%</div>
          <div class="stat-sub">연금4.75·건강3.595·고용0.9</div>
        </div>
      </div>
    </section>

    <section class="section">
      <h2>7대 핵심 계산기</h2>
      <div class="grid-2">
        <a class="link-card" href="/weekly-holiday/">
          <span class="kicker">알바·단시간</span>
          <h3>주휴수당 계산기 & 시간별 기준표</h3>
          <p>주 15·20·25·30·40시간 근무 시 2026 최저시급 기준 주휴수당과 예상 월급을 비교합니다.</p>
        </a>
        <a class="link-card" href="/severance/">
          <span class="kicker">직장인·퇴사</span>
          <h3>퇴직금 계산기 & 근속기간별 기준표</h3>
          <p>근속 1·2·3·5년 차 예상 세전 퇴직금과 평균임금 산정 시 주의할 점을 정리했습니다.</p>
        </a>
        <a class="link-card" href="/unemployment/">
          <span class="kicker">이직·구직</span>
          <h3>실업급여 계산기 & 수급기간 기준표</h3>
          <p>2026년 상·하한액(68,100원 / 66,048원)을 반영해 나이·가입기간별 총 수령액을 계산합니다.</p>
        </a>
        <a class="link-card" href="/freelancer-tax/">
          <span class="kicker">세금·공제</span>
          <h3>프리랜서 3.3% vs 4대보험 비교</h3>
          <p>월 100·200·300만 원 소득 구간별 3.3% 원천징수와 4대보험 실수령액을 나란히 비교합니다.</p>
        </a>
        <a class="link-card" href="/annual-leave/">
          <span class="kicker">직장인·연차</span>
          <h3>연차수당 계산기 & 일수별 기준표</h3>
          <p>미사용 연차 3·5·10·15일 정산 시 월 통상임금 구간별 예상 수당을 바로 확인합니다.</p>
        </a>
        <a class="link-card" href="/net-salary/">
          <span class="kicker">급여·실수령</span>
          <h3>연봉·월급 실수령액 계산기 (2026)</h3>
          <p>연봉 3,000만~8,000만 원 구간별 2026년 4대보험과 간이 소득세 공제 후 실수령액을 계산합니다.</p>
        </a>
        <a class="link-card" href="/brokerage/">
          <span class="kicker">부동산·주거</span>
          <h3>주택 부동산 중개보수(복비) 계산기</h3>
          <p>전세 1~3억, 매매 3~5억 등 거래금액별 법정 상한요율·한도액·부가세 포함 금액을 확인합니다.</p>
        </a>
      </div>
    </section>

    <section class="section">
      <h2>자주 찾는 상황별 기준표 바로가기</h2>
      {pill_links([
          ("주 15시간 알바 주휴수당", "최저시급 월급·주휴 합계표", "/weekly-holiday/15h/"),
          ("근속 2년 퇴직금 표", "계약 만료·이직자 확인용", "/severance/2y/"),
          ("50세 미만 1~3년 실업급여", "150일 수급 예상액", "/unemployment/under50-1to3y/"),
          ("월 200만 원 3.3% vs 4대보험", "실수령액 차이 정밀 비교", "/freelancer-tax/200m/"),
          ("미사용 연차 10일 수당", "월급별 세전 정산액", "/annual-leave/10d/"),
          ("연봉 4,000만 원 실수령액", "2026 4대보험 반영", "/net-salary/4000/"),
          ("연봉 5,000만 원 실수령액", "공제 항목별 상세표", "/net-salary/5000/"),
          ("전세 2억 중개보수(복비)", "상한 0.3% · 60만 원", "/brokerage/lease-200m/"),
          ("매매 5억 중개보수(복비)", "상한 0.4% · 200만 원", "/brokerage/sale-500m/"),
      ])}
    </section>
    """
    save("/", layout(
        path="/",
        title="",
        description="2026년 최저시급 10,320원 기준 주휴수당, 퇴직금, 실업급여, 프리랜서 3.3% 및 4대보험을 바로 계산하고 상황별 기준표를 확인할 수 있는 무료 계산기 사이트입니다.",
        active_nav="home",
        body=home_body,
    ))

    # ---------------- 2) 주휴수당 허브 + 5개 스포크 ----------------
    wh_summary_rows = ""
    for h, slug, tag, _ in WH_HOURS_CASES:
        hh = (min(h, 40) / 40) * 8
        wh_pay = hh * RATES["min_wage"]
        m_total = (h * RATES["min_wage"] + wh_pay) * WEEKS_PER_MONTH
        wh_summary_rows += (
            f'<tr><td><a href="/weekly-holiday/{slug}/"><strong>주 {h}시간</strong></a> ({e(tag)})</td>'
            f'<td class="num">{hh:.1f}시간</td>'
            f'<td class="num">{won(wh_pay)}</td>'
            f'<td class="num">{won(m_total)}</td></tr>'
        )
    wh_faqs = [
        ("2026년 주휴수당 계산 공식은 어떻게 되나요?", "주 15시간 이상 근무하고 소정근로일을 개근하면 (1주 소정근로시간 ÷ 40) × 8 × 시급으로 계산합니다. 주 40시간 이상이라도 최대 8시간까지만 주휴시간으로 인정됩니다."),
        ("지각·조퇴를 하면 주휴수당이 깎이나요?", "지각이나 조퇴는 출근 자체는 한 것이므로 원칙적으로 주휴수당이 발생합니다. 다만 1일 소정근로일 전체를 결근한 주에는 해당 주 주휴수당이 발생하지 않습니다."),
    ]
    wh_faq_html, wh_faq_schema = faq_html_and_schema(wh_faqs)
    wh_hub_body = f"""
    {breadcrumb([("홈", "/"), ("주휴수당 계산기", "/weekly-holiday/")])}
    <div class="page-head">
      <h1>2026 주휴수당 계산기 & 근무시간별 기준표</h1>
      <p>2026년 최저시급 <strong>{won(RATES['min_wage'])}</strong> 기준으로 시급·근무시간별 주휴수당과 예상 월급(4.345주 환산)을 바로 계산하세요.</p>
      <div class="meta-line">기준: 고용노동부 2026년 최저임금 고시 · 업데이트 {SITE['updated']}</div>
    </div>
    {wh_calc_widget(RATES['min_wage'], 15)}
    <section class="section">
      <h2>근무시간별 2026 최저시급 주휴수당 요약표</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>주 근무시간</th><th class="num">주휴시간</th><th class="num">주휴수당(주)</th><th class="num">예상 월급 합계</th></tr></thead>
          <tbody>{wh_summary_rows}</tbody>
        </table>
      </div>
    </section>
    <section class="section">
      <h2>시간대별 상세 기준표 보기</h2>
      {pill_links([(f"주 {h}시간 주휴수당·월급표", tag, f"/weekly-holiday/{slug}/") for h, slug, tag, _ in WH_HOURS_CASES])}
    </section>
    {wh_faq_html}
    """
    save("/weekly-holiday/", layout(
        path="/weekly-holiday/",
        title="2026 주휴수당 계산기 & 근무시간별 기준표",
        description="2026년 최저시급 10,320원 기준 주 15시간, 20시간, 25시간, 30시간, 40시간 주휴수당과 예상 월급을 계산하고 표로 비교합니다.",
        active_nav="wh",
        body=wh_hub_body,
        extra_head=wh_faq_schema,
    ))

    for h, slug, tag, desc_note in WH_HOURS_CASES:
        hh = (min(h, 40) / 40) * 8
        min_wh = hh * RATES["min_wage"]
        min_mo = (h * RATES["min_wage"] + min_wh) * WEEKS_PER_MONTH
        rows = ""
        for w in [10320, 10500, 11000, 12000, 13000, 15000]:
            wp = hh * w
            wb = h * w
            mt = (wb + wp) * WEEKS_PER_MONTH
            cls = ' class="row-accent"' if w == 10320 else ""
            rows += (
                f'<tr{cls}><td>{won(w)}{" (최저)" if w == 10320 else ""}</td>'
                f'<td class="num">{won(wb)}</td>'
                f'<td class="num">{won(wp)}</td>'
                f'<td class="num">{won(mt)}</td></tr>'
            )
        faqs = [
            (f"주 {h}시간 알바도 2026년에 주휴수당을 받나요?", f"네. 1주 소정근로시간이 {h}시간으로 15시간 이상이므로 개근 조건을 충족하면 매주 {hh:.1f}시간분의 주휴수당(최저시급 기준 {won(min_wh)})이 발생합니다."),
            (f"주 {h}시간 근무 시 월급은 얼마인가요?", f"2026년 최저시급 10,320원 기준 월 4.345주로 환산하면 기본급과 주휴수당을 합쳐 약 {won(min_mo)}(세전)입니다."),
            (f"주 {h}시간 근무 시 4대보험 가입 대상인가요?", "월 소정근로시간이 60시간 이상이면 국민연금·건강보험 가입 대상이 되는 경우가 많고, 고용보험은 요건 충족 시 적용됩니다. 실제 적용 여부는 근로계약 형태에 따라 확인하세요."),
        ]
        faq_h, faq_s = faq_html_and_schema(faqs)
        others = [(f"주 {oh}시간 기준표", ot, f"/weekly-holiday/{oslug}/") for oh, oslug, ot, _ in WH_HOURS_CASES if oslug != slug]
        body = f"""
        {breadcrumb([("홈", "/"), ("주휴수당", "/weekly-holiday/"), (f"주 {h}시간", f"/weekly-holiday/{slug}/")])}
        <div class="page-head">
          <h1>주 {h}시간 주휴수당·월급 기준표 (2026 최저시급 {won(RATES['min_wage'])})</h1>
          <p>{e(desc_note)}</p>
        </div>
        <div class="highlight-box">
          <strong>핵심 결론:</strong> 주 {h}시간 · 2026년 최저시급({won(RATES['min_wage'])}) 기준 주휴시간은 <strong>{hh:.1f}시간</strong>,
          주휴수당은 <strong>주 {won(min_wh)}</strong>, 예상 월급 합계는 <strong>약 {won(min_mo)} (세전)</strong>입니다.
        </div>
        {wh_calc_widget(RATES['min_wage'], h)}
        <section class="section">
          <h2>주 {h}시간 시급 구간별 주급·주휴수당·월급 비교표</h2>
          <div class="table-wrap">
            <table>
              <thead><tr><th>시급</th><th class="num">주 기본급</th><th class="num">주휴수당(주)</th><th class="num">월 예상 합계(세전)</th></tr></thead>
              <tbody>{rows}</tbody>
            </table>
          </div>
        </section>
        <section class="section">
          <h2>주 {h}시간 근로자 체크리스트</h2>
          <div class="card">
            <ul class="checklist">
              <li><strong>근로계약서 확인:</strong> 1주 소정근로시간이 정확히 {h}시간으로 명시되어 있는지 확인하세요.</li>
              <li><strong>개근 조건:</strong> 해당 주의 소정근로일을 모두 출근해야 주휴수당이 발생합니다.</li>
              <li><strong>월 환산 기준:</strong> 위 표는 연평균 주 수(4.345주) 기준이며, 4주(28일)만 지급하는 사업장과 소폭 차이가 날 수 있습니다.</li>
            </ul>
          </div>
        </section>
        {faq_h}
        <section class="section">
          <h2>다른 근무시간 기준표 비교</h2>
          {pill_links(others)}
        </section>
        """
        save(f"/weekly-holiday/{slug}/", layout(
            path=f"/weekly-holiday/{slug}/",
            title=f"주 {h}시간 주휴수당·월급 계산표 (2026년 기준)",
            description=f"2026년 최저시급 10,320원 기준 주 {h}시간 근무 시 주휴수당 {won(min_wh)}, 월 예상 합계 {won(min_mo)}와 시급별 비교표, 조건 체크리스트를 제공합니다.",
            active_nav="wh",
            body=body,
            extra_head=faq_s,
        ))

    # ---------------- 3) 퇴직금 허브 + 4개 스포크 ----------------
    sv_rows = ""
    for yrs, days, slug, _ in SV_TENURE_CASES:
        sv_rows += (
            f'<tr><td><a href="/severance/{slug}/"><strong>근속 {yrs}년 ({days:,}일)</strong></a></td>'
            f'<td class="num">{won(RATES["min_monthly_209"] * yrs)}</td>'
            f'<td class="num">{won(3000000 * yrs)}</td>'
            f'<td class="num">{won(4000000 * yrs)}</td></tr>'
        )
    sv_faq_h, sv_faq_s = faq_html_and_schema([
        ("퇴직금은 며칠 이상 일해야 받을 수 있나요?", "계속근로기간이 1년(365일) 이상이고 4주 평균 1주 소정근로시간이 15시간 이상이어야 합니다."),
        ("퇴직금은 퇴사 후 언제까지 지급되어야 하나요?", "근로자퇴직급여 보장법상 지급 사유가 발생한 날(퇴사일)로부터 14일 이내에 지급하는 것이 원칙입니다. 특별한 사정이 있으면 당사자 합의로 연장할 수 있습니다."),
    ])
    sv_hub_body = f"""
    {breadcrumb([("홈", "/"), ("퇴직금 계산기", "/severance/")])}
    <div class="page-head">
      <h1>2026 퇴직금 계산기 & 근속기간별 예상 금액표</h1>
      <p>월 평균 급여와 근속일수만 입력하면 예상 세전 퇴직금을 바로 확인할 수 있습니다.</p>
      <div class="meta-line">기준: 근로자퇴직급여 보장법 간편 산식 · 업데이트 {SITE['updated']}</div>
    </div>
    {sv_calc_widget(2500000, 365)}
    <section class="section">
      <h2>근속기간별 예상 퇴직금 요약표 (세전 간편 산정)</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>근속기간</th><th class="num">월 215.7만(최저)</th><th class="num">월 300만</th><th class="num">월 400만</th></tr></thead>
          <tbody>{sv_rows}</tbody>
        </table>
      </div>
    </section>
    <section class="section">
      <h2>근속기간별 상세 기준표</h2>
      {pill_links([(f"근속 {yrs}년 퇴직금 표", f"{days:,}일 기준 월급별 금액", f"/severance/{slug}/") for yrs, days, slug, _ in SV_TENURE_CASES])}
    </section>
    {sv_faq_h}
    """
    save("/severance/", layout(
        path="/severance/",
        title="2026 퇴직금 계산기 & 근속기간별 예상 금액표",
        description="근속 1년, 2년, 3년, 5년 기준 월급별 예상 퇴직금을 계산하고 2026년 최저월급 기준 퇴직금 표와 지급기한을 확인하세요.",
        active_nav="sv",
        body=sv_hub_body,
        extra_head=sv_faq_s,
    ))

    for yrs, days, slug, note in SV_TENURE_CASES:
        rows = ""
        for pay in [2156880, 2500000, 3000000, 3500000, 4000000, 5000000]:
            est = (pay / 30) * 30 * (days / 365)
            cls = ' class="row-accent"' if pay == 3000000 else ""
            rows += (
                f'<tr{cls}><td>{won(pay)}{" (2026 최저)" if pay == 2156880 else ""}</td>'
                f'<td class="num">{won(pay / 30)}</td>'
                f'<td class="num">{won(est)}</td></tr>'
            )
        faq_h, faq_s = faq_html_and_schema([
            (f"근속 {yrs}년이면 퇴직금이 대략 월급의 몇 배인가요?", f"단순 간편 산식 기준으로는 월 평균 세전 급여의 약 {yrs}배 수준입니다. 실제 금액은 퇴직 직전 3개월간 총임금과 상여금·연차수당 반영 여부에 따라 달라집니다."),
            (f"{yrs}년 근무 후 받은 퇴직금에도 세금이 붙나요?", "네, 퇴직소득세가 발생합니다. 다만 근속연수 공제 등이 적용되어 일반 근로소득세보다 세율이 낮은 편이며, IRP 계좌로 이전하면 당장 과세를 이연할 수 있습니다."),
        ])
        others = [(f"근속 {oy}년 퇴직금 표", f"{od:,}일 기준", f"/severance/{os}/") for oy, od, os, _ in SV_TENURE_CASES if os != slug]
        body = f"""
        {breadcrumb([("홈", "/"), ("퇴직금", "/severance/"), (f"근속 {yrs}년", f"/severance/{slug}/")])}
        <div class="page-head">
          <h1>근속 {yrs}년({days:,}일) 퇴직금 계산표 & 체크리스트</h1>
          <p>{e(note)}</p>
        </div>
        <div class="highlight-box">
          <strong>핵심 기준:</strong> 2026년 최저월급({won(RATES['min_monthly_209'])}) 기준 근속 {yrs}년 예상 퇴직금은
          <strong>{won(RATES['min_monthly_209'] * yrs)}</strong>, 월 300만 원 기준은 <strong>{won(3000000 * yrs)} (세전)</strong>입니다.
        </div>
        {sv_calc_widget(3000000, days)}
        <section class="section">
          <h2>월 급여별 근속 {yrs}년 예상 퇴직금 표 (세전)</h2>
          <div class="table-wrap">
            <table>
              <thead><tr><th>월 평균 세전 급여</th><th class="num">1일 평균임금(간편)</th><th class="num">예상 퇴직금(세전)</th></tr></thead>
              <tbody>{rows}</tbody>
            </table>
          </div>
        </section>
        {faq_h}
        <section class="section">
          <h2>다른 근속기간 퇴직금 비교</h2>
          {pill_links(others)}
        </section>
        """
        save(f"/severance/{slug}/", layout(
            path=f"/severance/{slug}/",
            title=f"근속 {yrs}년 퇴직금 계산표 ({days:,}일 월급별 예상액)",
            description=f"근속 {yrs}년({days:,}일) 기준 월 215.7만 원~500만 원 구간의 예상 세전 퇴직금 표와 계산기, 퇴직소득세 유의사항을 정리했습니다.",
            active_nav="sv",
            body=body,
            extra_head=faq_s,
        ))

    # ---------------- 4) 실업급여 허브 + 4개 스포크 ----------------
    ue_rows = ""
    for age, ten, slug, label, udays, _ in UE_CASES:
        ue_rows += (
            f'<tr><td><a href="/unemployment/{slug}/"><strong>{e(label)}</strong></a></td>'
            f'<td class="num">{udays}일</td>'
            f'<td class="num">{won(RATES["unemp_lower"] * udays)}</td>'
            f'<td class="num">{won(RATES["unemp_upper"] * udays)}</td></tr>'
        )
    ue_faq_h, ue_faq_s = faq_html_and_schema([
        ("2026년 실업급여 1일 상한액과 하한액은 얼마인가요?", "2026년 1월 1일 이후 이직자 기준 1일 상한액은 68,100원(30일 2,043,000원), 1일 하한액은 66,048원(30일 1,981,440원, 1일 8시간 기준)입니다."),
        ("자발적 퇴사도 실업급여를 받을 수 있나요?", "원칙적으로는 비자발적 이직(권고사직·계약만료·정년 등)이 대상입니다. 다만 임금체불 등 법정 정당한 이직 사유가 인정되는 예외는 고용센터 심사 후 가능합니다."),
    ])
    ue_hub_body = f"""
    {breadcrumb([("홈", "/"), ("실업급여 계산기", "/unemployment/")])}
    <div class="page-head">
      <h1>2026 실업급여(구직급여) 계산기 & 수급기간 기준표</h1>
      <p>2026년 인상된 1일 상한액 <strong>{won(RATES['unemp_upper'])}</strong>과 하한액 <strong>{won(RATES['unemp_lower'])}</strong>을 반영한 예상 수령액 계산기입니다.</p>
      <div class="meta-line">기준: 고용노동부 2026년 구직급여 상·하한액 고시 · 업데이트 {SITE['updated']}</div>
    </div>
    {ue_calc_widget(2600000, "under50", "y1_3")}
    <section class="section">
      <h2>주요 연령·가입기간별 2026년 총 수령액 범위</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>대상 구간</th><th class="num">소정급여일수</th><th class="num">하한액 총액</th><th class="num">상한액 총액</th></tr></thead>
          <tbody>{ue_rows}</tbody>
        </table>
      </div>
    </section>
    <section class="section">
      <h2>상황별 상세 수령액 표 보기</h2>
      {pill_links([(label, f"{udays}일 수급 예상액", f"/unemployment/{slug}/") for _, _, slug, label, udays, _ in UE_CASES])}
    </section>
    {ue_faq_h}
    """
    save("/unemployment/", layout(
        path="/unemployment/",
        title="2026 실업급여 계산기 & 상·하한액 총 수령액 표",
        description="2026년 실업급여 상한액 68,100원, 하한액 66,048원 기준으로 나이·고용보험 가입기간별 소정급여일수와 총 예상 수령액을 계산합니다.",
        active_nav="ue",
        body=ue_hub_body,
        extra_head=ue_faq_s,
    ))

    for age, ten, slug, label, udays, note in UE_CASES:
        rows = ""
        for pay in [2156880, 2600000, 3000000, 3500000, 4000000]:
            raw = (pay / 30) * 0.6
            applied = min(RATES["unemp_upper"], max(RATES["unemp_lower"], raw))
            cap = "하한액" if raw < RATES["unemp_lower"] else ("상한액" if raw > RATES["unemp_upper"] else "60% 산정")
            rows += (
                f'<tr><td>{won(pay)}</td>'
                f'<td class="num">{won(applied)} ({cap})</td>'
                f'<td class="num">{won(applied * 30)}</td>'
                f'<td class="num">{won(applied * udays)}</td></tr>'
            )
        faq_h, faq_s = faq_html_and_schema([
            (f"{label} 구간의 실업급여는 총 며칠 동안 나오나요?", f"소정급여일수는 {udays}일이며, 30일 기준으로 약 {udays/30:.1f}개월치입니다."),
            ("2026년 월 급여가 350만 원 넘으면 실업급여도 더 많이 받나요?", f"아닙니다. 2026년 1일 상한액이 {won(RATES['unemp_upper'])}으로 정해져 있어, 이직 전 3개월 평균 월급이 약 340만 원 이상이면 동일한 상한액이 적용됩니다."),
        ])
        others = [(ol, f"{od}일 수급", f"/unemployment/{os}/") for _, _, os, ol, od, _ in UE_CASES if os != slug]
        body = f"""
        {breadcrumb([("홈", "/"), ("실업급여", "/unemployment/"), (label, f"/unemployment/{slug}/")])}
        <div class="page-head">
          <h1>{e(label)} 실업급여 예상 수령액 (2026 기준)</h1>
          <p>{e(note)}</p>
        </div>
        <div class="highlight-box">
          <strong>핵심 요약:</strong> 소정급여일수 <strong>{udays}일</strong> 기준, 2026년 총 수령액은
          <strong>{won(RATES['unemp_lower'] * udays)} ~ {won(RATES['unemp_upper'] * udays)}</strong> 범위(1일 8시간 근무 기준)입니다.
        </div>
        {ue_calc_widget(3000000, age, ten)}
        <section class="section">
          <h2>퇴직 전 월급별 {e(label)} 수령액 비교표</h2>
          <div class="table-wrap">
            <table>
              <thead><tr><th>퇴직 전 월급</th><th class="num">적용 1일액</th><th class="num">30일 환산</th><th class="num">{udays}일 총액</th></tr></thead>
              <tbody>{rows}</tbody>
            </table>
          </div>
        </section>
        {faq_h}
        <section class="section">
          <h2>다른 연령·가입기간 기준표</h2>
          {pill_links(others)}
        </section>
        """
        save(f"/unemployment/{slug}/", layout(
            path=f"/unemployment/{slug}/",
            title=f"{label} 실업급여 {udays}일 예상 수령액 (2026년)",
            description=f"{label} 구간의 소정급여일수 {udays}일 기준 2026년 실업급여 월 환산액 및 총 수령액({won(RATES['unemp_lower']*udays)}~{won(RATES['unemp_upper']*udays)}) 비교표입니다.",
            active_nav="ue",
            body=body,
            extra_head=faq_s,
        ))

    # ---------------- 5) 3.3% vs 4대보험 허브 + 3개 스포크 ----------------
    def ins_calc(gross: int) -> tuple[float, float, float, float, float]:
        np_ = gross * RATES["np_rate"]
        hi = gross * RATES["hi_rate"]
        ltc = hi * RATES["ltc_ratio_of_hi"]
        ei = gross * RATES["ei_rate"]
        return np_, hi, ltc, ei, np_ + hi + ltc + ei

    ft_rows = ""
    for gross, slug, label, _ in FT_CASES:
        t33 = gross * RATES["freelance_tax"]
        _, _, _, _, ins_tot = ins_calc(gross)
        ft_rows += (
            f'<tr><td><a href="/freelancer-tax/{slug}/"><strong>{e(label)}</strong></a></td>'
            f'<td class="num">{won(t33)}</td>'
            f'<td class="num">{won(ins_tot)}</td>'
            f'<td class="num">{won(ins_tot - t33)}</td></tr>'
        )
    ft_faq_h, ft_faq_s = faq_html_and_schema([
        ("2026년 4대보험 근로자 부담 요율은 어떻게 되나요?", "국민연금 4.75%, 건강보험 3.595%, 장기요양보험(건강보험료의 13.14%), 고용보험(실업급여) 0.9%로 합산 약 9.72% 수준입니다. 산재보험은 사업주 전액 부담이며 근로소득세는 별도입니다."),
        ("3.3% 프리랜서로 받으면 무조건 유리한가요?", "당장 통장에 들어오는 월 실수령액은 3.3% 쪽이 크지만, 4대보험 근로자는 퇴직금·실업급여·연금 사업주 절반 부담 등의 혜택이 있습니다. 또한 5월 종합소득세 및 지역건강보험료 부담을 함께 비교해야 합니다."),
    ])
    ft_hub_body = f"""
    {breadcrumb([("홈", "/"), ("3.3%·4대보험 비교", "/freelancer-tax/")])}
    <div class="page-head">
      <h1>2026 프리랜서 3.3% vs 4대보험 실수령액 비교 계산기</h1>
      <p>2026년 국민연금(4.75%)·건강보험(3.595%)·장기요양(13.14%)·고용보험(0.9%) 요율을 반영해 3.3% 원천징수와 나란히 비교합니다.</p>
      <div class="meta-line">기준: 2026년 4대보험 근로자 부담률 · 소득세/지방소득세 별도 · 업데이트 {SITE['updated']}</div>
    </div>
    {ft_calc_widget(2000000)}
    <section class="section">
      <h2>소득 구간별 3.3% vs 4대보험 공제 요약표</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>월 소득(세전)</th><th class="num">3.3% 원천징수</th><th class="num">4대보험 합계</th><th class="num">월 공제 차액</th></tr></thead>
          <tbody>{ft_rows}</tbody>
        </table>
      </div>
    </section>
    <section class="section">
      <h2>소득 구간별 상세 비교표</h2>
      {pill_links([(f"{label} 3.3% vs 4대보험", "항목별 공제 내역·연간 차이", f"/freelancer-tax/{slug}/") for _, slug, label, _ in FT_CASES])}
    </section>
    {ft_faq_h}
    """
    save("/freelancer-tax/", layout(
        path="/freelancer-tax/",
        title="2026 프리랜서 3.3% vs 4대보험 실수령액 비교 계산기",
        description="2026년 국민연금 4.75%, 건강보험 3.595% 등 최신 요율로 월 100·200·300만 원 소득의 3.3% 원천징수와 4대보험 실수령액을 비교합니다.",
        active_nav="ft",
        body=ft_hub_body,
        extra_head=ft_faq_s,
    ))

    for gross, slug, label, note in FT_CASES:
        t33 = gross * RATES["freelance_tax"]
        np_, hi, ltc, ei, ins_tot = ins_calc(gross)
        faq_h, faq_s = faq_html_and_schema([
            (f"{label}을 3.3%로 받으면 실수령액이 얼마인가요?", f"소득세 3%와 지방소득세 0.3% 합계 {won(t33)}이 공제되어 통장 실수령액은 {won(gross - t33)}입니다."),
            (f"{label}의 2026년 4대보험 근로자 부담액은 얼마인가요?", f"국민연금 {won(np_)}, 건강보험 {won(hi)}, 장기요양보험 {won(ltc)}, 고용보험 {won(ei)}을 합쳐 약 {won(ins_tot)}입니다(근로소득세 별도)."),
        ])
        others = [(f"{ol} 비교표", "항목별 공제 내역", f"/freelancer-tax/{os}/") for _, os, ol, _ in FT_CASES if os != slug]
        body = f"""
        {breadcrumb([("홈", "/"), ("3.3%·4대보험", "/freelancer-tax/"), (label, f"/freelancer-tax/{slug}/")])}
        <div class="page-head">
          <h1>{e(label)} 3.3% vs 4대보험 실수령액 비교 (2026년)</h1>
          <p>{e(note)}</p>
        </div>
        <div class="highlight-box">
          <strong>핵심 비교:</strong> 3.3% 실수령액은 <strong>{won(gross - t33)}</strong>, 4대보험(소득세 별도) 차감 후 금액은
          <strong>{won(gross - ins_tot)}</strong>으로 월 <strong>{won(ins_tot - t33)}</strong>(연 <strong>{won((ins_tot - t33) * 12)}</strong>) 차이가 납니다.
        </div>
        {ft_calc_widget(gross)}
        <section class="section">
          <h2>{e(label)} 공제 항목별 상세 비교표</h2>
          <div class="table-wrap">
            <table>
              <thead><tr><th>항목</th><th class="num">요율(근로자)</th><th class="num">3.3% 프리랜서</th><th class="num">4대보험 근로자</th></tr></thead>
              <tbody>
                <tr><td>원천징수 (소득세+지방세)</td><td class="num">3.3%</td><td class="num">{won(t33)}</td><td class="num">별도 산정</td></tr>
                <tr><td>국민연금</td><td class="num">4.75%</td><td class="num">-</td><td class="num">{won(np_)}</td></tr>
                <tr><td>건강보험</td><td class="num">3.595%</td><td class="num">-</td><td class="num">{won(hi)}</td></tr>
                <tr><td>장기요양보험</td><td class="num">건보의 13.14%</td><td class="num">-</td><td class="num">{won(ltc)}</td></tr>
                <tr><td>고용보험 (실업급여)</td><td class="num">0.9%</td><td class="num">-</td><td class="num">{won(ei)}</td></tr>
                <tr class="row-accent"><td>월 공제 합계</td><td class="num">-</td><td class="num">{won(t33)}</td><td class="num">{won(ins_tot)}</td></tr>
              </tbody>
            </table>
          </div>
        </section>
        {faq_h}
        <section class="section">
          <h2>다른 소득 구간 비교하기</h2>
          {pill_links(others)}
        </section>
        """
        save(f"/freelancer-tax/{slug}/", layout(
            path=f"/freelancer-tax/{slug}/",
            title=f"{label} 3.3% vs 4대보험 실수령액 비교 (2026년)",
            description=f"{label} 소득의 프리랜서 3.3% 공제({won(t33)})와 2026년 4대보험 근로자 부담액({won(ins_tot)})을 항목별로 비교합니다.",
            active_nav="ft",
            body=body,
            extra_head=faq_s,
        ))

    # ---------------- 6) 연차수당 허브 + 4개 스포크 ----------------
    al_rows = ""
    for d, slug, label, _ in AL_CASES:
        al_rows += (
            f'<tr><td><a href="/annual-leave/{slug}/"><strong>{e(label)}</strong></a></td>'
            f'<td class="num">{won((RATES["min_monthly_209"]/209)*8*d)}</td>'
            f'<td class="num">{won((3000000/209)*8*d)}</td>'
            f'<td class="num">{won((4000000/209)*8*d)}</td></tr>'
        )
    al_faq_h, al_faq_s = faq_html_and_schema([
        ("연차수당 계산 기준 시급은 어떻게 구하나요?", "기본급과 고정수당을 합친 월 통상임금을 209시간(주 40시간 기준)으로 나눈 통상시급에 1일 소정근로시간(보통 8시간)과 미사용 연차일수를 곱합니다."),
        ("회사가 연차사용촉진제도를 쓰면 수당을 못 받나요?", "근로기준법상 절차를 모두 지켜 서면으로 사용을 촉진했다면 미사용 연차수당 지급 의무가 면제될 수 있습니다. 다만 구두 안내만 한 경우는 인정되지 않습니다."),
    ])
    save("/annual-leave/", layout(
        path="/annual-leave/",
        title="2026 연차수당 계산기 & 미사용 일수별 정산표",
        description="2026년 통상임금(월 209시간 기준)으로 미사용 연차 3일, 5일, 10일, 15일 수당을 계산하고 월급별 비교표를 제공합니다.",
        active_nav="al",
        body=f"""
        {breadcrumb([("홈", "/"), ("연차수당 계산기", "/annual-leave/")])}
        <div class="page-head">
          <h1>2026 연차수당 계산기 & 미사용 일수별 정산표</h1>
          <p>월 통상임금과 미사용 연차일수를 입력하면 세전 예상 연차수당을 바로 계산합니다.</p>
          <div class="meta-line">기준: 주 40시간 · 월 209시간 통상시급 간편 산식 · 업데이트 {SITE['updated']}</div>
        </div>
        {al_calc_widget(2500000, 5)}
        <section class="section">
          <h2>미사용 연차일수별 예상 수당 요약표 (1일 8시간 기준)</h2>
          <div class="table-wrap">
            <table>
              <thead><tr><th>미사용 일수</th><th class="num">월 215.7만(최저)</th><th class="num">월 300만</th><th class="num">월 400만</th></tr></thead>
              <tbody>{al_rows}</tbody>
            </table>
          </div>
        </section>
        <section class="section">
          <h2>일수별 상세 정산표 보기</h2>
          {pill_links([(label, "월급 구간별 세전 연차수당", f"/annual-leave/{slug}/") for _, slug, label, _ in AL_CASES])}
        </section>
        {al_faq_h}
        """,
        extra_head=al_faq_s,
    ))

    for d, slug, label, note in AL_CASES:
        rows = ""
        for pay in [2156880, 2500000, 3000000, 3500000, 4000000, 5000000]:
            hourly = pay / 209
            daily = hourly * 8
            tot = daily * d
            cls = ' class="row-accent"' if pay == 3000000 else ""
            rows += (
                f'<tr{cls}><td>{won(pay)}{" (2026 최저)" if pay == 2156880 else ""}</td>'
                f'<td class="num">{won(hourly)}</td>'
                f'<td class="num">{won(daily)}</td>'
                f'<td class="num">{won(tot)}</td></tr>'
            )
        faq_h, faq_s = faq_html_and_schema([
            (f"{label}을 돈으로 받으면 대략 얼마인가요?", f"2026년 최저월급({won(RATES['min_monthly_209'])}) 기준 {won((RATES['min_monthly_209']/209)*8*d)}, 월 300만 원 기준 약 {won((3000000/209)*8*d)}(세전)입니다."),
            ("퇴사 시 남은 연차수당도 14일 이내에 받아야 하나요?", "네. 퇴직으로 인해 사용하지 못한 연차는 퇴직일로부터 14일 이내에 퇴직금·미지급 임금과 함께 정산하는 것이 원칙입니다."),
        ])
        others = [(ol, "월급 구간별 수당표", f"/annual-leave/{os}/") for _, os, ol, _ in AL_CASES if os != slug]
        save(f"/annual-leave/{slug}/", layout(
            path=f"/annual-leave/{slug}/",
            title=f"{label} 수당 계산표 (2026년 월급별)",
            description=f"{label} 기준 2026년 최저월급~500만 원 구간의 통상시급, 1일치 연차수당, 총 세전 수당 비교표입니다.",
            active_nav="al",
            body=f"""
            {breadcrumb([("홈", "/"), ("연차수당", "/annual-leave/"), (label, f"/annual-leave/{slug}/")])}
            <div class="page-head"><h1>{e(label)} 수당 계산표 (2026년 기준)</h1><p>{e(note)}</p></div>
            <div class="highlight-box"><strong>핵심 요약:</strong> 월 300만 원(1일 8시간) 기준 <strong>{e(label)}</strong> 예상 세전 수당은 <strong>{won((3000000/209)*8*d)}</strong>입니다.</div>
            {al_calc_widget(3000000, d)}
            <section class="section">
              <h2>월 통상임금별 {e(label)} 예상 수당표 (세전)</h2>
              <div class="table-wrap">
                <table>
                  <thead><tr><th>월 통상임금</th><th class="num">통상시급(÷209)</th><th class="num">1일 연차수당</th><th class="num">{d}일 총액</th></tr></thead>
                  <tbody>{rows}</tbody>
                </table>
              </div>
            </section>
            {faq_h}
            <section class="section"><h2>다른 미사용 일수 비교</h2>{pill_links(others)}</section>
            """,
            extra_head=faq_s,
        ))

    # ---------------- 7) 연봉·월급 실수령액 허브 + 5개 스포크 ----------------
    ns_rows = ""
    for ann, slug, label, _ in NS_CASES:
        gr = ann / 12
        tx = max(0.0, gr - 200000)
        ins = tx * (RATES["np_rate"] + RATES["hi_rate"] + RATES["hi_rate"] * RATES["ltc_ratio_of_hi"] + RATES["ei_rate"])
        it = est_monthly_tax_py(tx) * 1.1
        net = gr - ins - it
        ns_rows += (
            f'<tr><td><a href="/net-salary/{slug}/"><strong>{e(label)}</strong></a></td>'
            f'<td class="num">{won(gr)}</td>'
            f'<td class="num">{won(ins + it)}</td>'
            f'<td class="num"><strong>{won(net)}</strong></td></tr>'
        )
    ns_faq_h, ns_faq_s = faq_html_and_schema([
        ("2026년 월급 실수령액에서 무엇이 공제되나요?", "국민연금(4.75%), 건강보험(3.595%), 장기요양보험(건강보험료의 13.14%), 고용보험(0.9%), 그리고 근로소득세·지방소득세가 공제됩니다."),
        ("비과세 식대 20만 원이 있으면 실수령액이 왜 늘어나나요?", "비과세 식대는 세금과 4대보험 계산 대상(과세 급여)에서 제외되므로, 같은 연봉이라도 공제액이 줄어 통장에 들어오는 돈이 늘어납니다."),
    ])
    save("/net-salary/", layout(
        path="/net-salary/",
        title="2026 연봉·월급 실수령액 계산기 (4대보험 최신 요율)",
        description="2026년 국민연금 4.75%, 건강보험 3.595% 등 최신 요율로 연봉 3,000만~8,000만 원 월 실수령액을 계산하고 비교합니다.",
        active_nav="ns",
        body=f"""
        {breadcrumb([("홈", "/"), ("연봉·월급 실수령액", "/net-salary/")])}
        <div class="page-head">
          <h1>2026 연봉·월급 실수령액 계산기 & 연봉별 요약표</h1>
          <p>2026년 4대보험 근로자 부담 요율과 간이 소득세(본인 1인·월 비과세 식대 20만 원 기본) 기준으로 월 실수령액을 추정합니다.</p>
          <div class="meta-line">업데이트 {SITE['updated']} · 부양가족·상여·비과세 항목에 따라 실제 급여명세서와 소폭 차이가 있습니다.</div>
        </div>
        {ns_calc_widget(40000000, 200000)}
        <section class="section">
          <h2>주요 연봉별 2026년 월 실수령액 요약표 (비과세 20만 원 기준)</h2>
          <div class="table-wrap">
            <table>
              <thead><tr><th>연봉(세전)</th><th class="num">월 세전</th><th class="num">월 공제 합계</th><th class="num">월 예상 실수령</th></tr></thead>
              <tbody>{ns_rows}</tbody>
            </table>
          </div>
        </section>
        <section class="section">
          <h2>연봉별 공제 내역 상세 보기</h2>
          {pill_links([(label, "4대보험·소득세 항목별 표", f"/net-salary/{slug}/") for _, slug, label, _ in NS_CASES])}
        </section>
        {ns_faq_h}
        """,
        extra_head=ns_faq_s,
    ))

    for ann, slug, label, note in NS_CASES:
        gr = ann / 12
        tx = max(0.0, gr - 200000)
        np_ = tx * RATES["np_rate"]
        hi = tx * RATES["hi_rate"]
        ltc = hi * RATES["ltc_ratio_of_hi"]
        ei = tx * RATES["ei_rate"]
        inc = est_monthly_tax_py(tx)
        loc = inc * 0.1
        tot = np_ + hi + ltc + ei + inc + loc
        net = gr - tot
        faq_h, faq_s = faq_html_and_schema([
            (f"{label}의 2026년 월 예상 실수령액은 얼마인가요?", f"월 비과세 식대 20만 원, 본인 1인 기준 세전 {won(gr)}에서 총 {won(tot)}이 공제되어 약 {won(net)} 수준입니다."),
            ("국민연금과 건강보험은 매년 바뀌나요?", "네. 2026년 기준 국민연금 근로자 부담률은 4.75%, 건강보험 3.595%, 장기요양보험은 건강보험료의 13.14%가 적용됩니다."),
        ])
        others = [(ol, "실수령액 상세표", f"/net-salary/{os}/") for _, os, ol, _ in NS_CASES if os != slug]
        save(f"/net-salary/{slug}/", layout(
            path=f"/net-salary/{slug}/",
            title=f"{label} 실수령액·공제 내역표 (2026년 기준)",
            description=f"{label} 세전 월 {won(gr)}에서 2026년 4대보험과 간이 소득세를 제외한 월 실수령액 {won(net)} 항목별 내역표입니다.",
            active_nav="ns",
            body=f"""
            {breadcrumb([("홈", "/"), ("실수령액", "/net-salary/"), (label, f"/net-salary/{slug}/")])}
            <div class="page-head"><h1>{e(label)} 실수령액 및 공제 내역 (2026년)</h1><p>{e(note)}</p></div>
            <div class="highlight-box"><strong>핵심 결론:</strong> 월 세전 <strong>{won(gr)}</strong> → 월 공제 합계 <strong>{won(tot)}</strong> → 예상 실수령액 <strong>{won(net)}</strong> (비과세 20만 원·본인 1인 기준)</div>
            {ns_calc_widget(ann, 200000)}
            <section class="section">
              <h2>{e(label)} 월 공제 항목 상세표</h2>
              <div class="table-wrap">
                <table>
                  <thead><tr><th>공제 항목</th><th class="num">적용 기준</th><th class="num">월 예상 금액</th></tr></thead>
                  <tbody>
                    <tr><td>국민연금</td><td class="num">4.75%</td><td class="num">{won(np_)}</td></tr>
                    <tr><td>건강보험</td><td class="num">3.595%</td><td class="num">{won(hi)}</td></tr>
                    <tr><td>장기요양보험</td><td class="num">건보의 13.14%</td><td class="num">{won(ltc)}</td></tr>
                    <tr><td>고용보험</td><td class="num">0.9%</td><td class="num">{won(ei)}</td></tr>
                    <tr><td>근로소득세 (간편)</td><td class="num">본인 1인</td><td class="num">{won(inc)}</td></tr>
                    <tr><td>지방소득세</td><td class="num">소득세의 10%</td><td class="num">{won(loc)}</td></tr>
                    <tr class="row-accent"><td>월 공제 합계</td><td class="num">-</td><td class="num">{won(tot)}</td></tr>
                  </tbody>
                </table>
              </div>
            </section>
            {faq_h}
            <section class="section"><h2>다른 연봉 구간 비교</h2>{pill_links(others)}</section>
            """,
            extra_head=faq_s,
        ))

    # ---------------- 8) 주택 부동산 중개보수 허브 + 5개 스포크 ----------------
    br_rows = ""
    for btype, amt, slug, label, _ in BR_CASES:
        fee, rate, lim = brokerage_fee_py(btype, amt)
        br_rows += (
            f'<tr><td><a href="/brokerage/{slug}/"><strong>{e(label)}</strong></a></td>'
            f'<td class="num">{rate*100:.1f}%</td>'
            f'<td class="num">{won(fee)}</td>'
            f'<td class="num">{won(fee * 1.1)}</td></tr>'
        )
    br_faq_h, br_faq_s = faq_html_and_schema([
        ("월세 중개보수 계산 시 거래금액은 어떻게 환산하나요?", "보증금 + (월세 × 100)으로 계산합니다. 다만 이 금액이 5천만 원 미만이면 보증금 + (월세 × 70)으로 다시 환산해 낮은 쪽을 적용합니다."),
        ("중개보수에 부가가치세 10%가 무조건 붙나요?", "일반과세자 공인중개사무소는 부가세 10%를 별도 청구할 수 있지만, 간이과세자 등은 적용 방식이 다르므로 계약 전 사업자 유형과 부가세 포함 여부를 확인하세요."),
    ])
    save("/brokerage/", layout(
        path="/brokerage/",
        title="2026 주택 부동산 중개보수(복비) 계산기 & 상한요율표",
        description="주택 매매·전세·월세 거래금액별 법정 상한요율, 한도액, 부가세 10% 포함 최대 중개보수(복비)를 바로 계산하세요.",
        active_nav="br",
        body=f"""
        {breadcrumb([("홈", "/"), ("부동산 중개보수", "/brokerage/")])}
        <div class="page-head">
          <h1>2026 주택 부동산 중개보수(복비) 계산기 & 요율표</h1>
          <p>매매·전세·월세 금액을 입력하면 법정 상한요율과 최대 중개보수(부가세 별도/포함)를 즉시 계산합니다.</p>
          <div class="meta-line">기준: 공인중개사법 시행규칙 주택 상한요율표 · 업데이트 {SITE['updated']}</div>
        </div>
        {br_calc_widget("lease", 200000000, 0)}
        <section class="section">
          <h2>주요 거래금액별 상한 중개보수 요약표</h2>
          <div class="table-wrap">
            <table>
              <thead><tr><th>거래 사례</th><th class="num">상한요율</th><th class="num">상한 보수(VAT 별도)</th><th class="num">VAT 10% 포함</th></tr></thead>
              <tbody>{br_rows}</tbody>
            </table>
          </div>
        </section>
        <section class="section">
          <h2>거래금액별 상세 기준표 보기</h2>
          {pill_links([(label, "인접 금액 비교표 포함", f"/brokerage/{slug}/") for _, _, slug, label, _ in BR_CASES])}
        </section>
        {br_faq_h}
        """,
        extra_head=br_faq_s,
    ))

    for btype, amt, slug, label, note in BR_CASES:
        fee, rate, lim = brokerage_fee_py(btype, amt)
        tname = "매매" if btype == "sale" else "임대차(전세)"
        offsets = [-50000000, 0, 50000000, 100000000] if amt >= 100000000 else [0, 50000000, 100000000]
        rows = ""
        for off in offsets:
            a = amt + off
            if a <= 0:
                continue
            f, r, l = brokerage_fee_py(btype, a)
            cls = ' class="row-accent"' if off == 0 else ""
            rows += (
                f'<tr{cls}><td>{tname} {a // 10000:,}만 원</td>'
                f'<td class="num">{r*100:.1f}%</td>'
                f'<td class="num">{won(f)}</td>'
                f'<td class="num">{won(f * 1.1)}</td></tr>'
            )
        faq_h, faq_s = faq_html_and_schema([
            (f"{label} 중개보수는 최대 얼마인가요?", f"법정 상한요율 {rate*100:.1f}%가 적용되어 부가세 별도 최대 {won(fee)}, 부가세 10% 포함 최대 {won(fee * 1.1)}입니다."),
            ("법정 상한요율보다 적게 낼 수도 있나요?", "네. 상한요율은 '최대치'일 뿐 고정 가격이 아니므로, 계약서를 쓰기 전에 중개사와 협의하여 요율을 낮출 수 있습니다."),
        ])
        others = [(ol, "상한요율·VAT 비교표", f"/brokerage/{os}/") for _, _, os, ol, _ in BR_CASES if os != slug]
        save(f"/brokerage/{slug}/", layout(
            path=f"/brokerage/{slug}/",
            title=f"{label} 부동산 중개보수(복비) 상한액 ({rate*100:.1f}%)",
            description=f"{label} 법정 상한요율 {rate*100:.1f}% 기준 최대 중개보수 {won(fee)}(부가세 포함 {won(fee*1.1)})와 인접 금액 비교표입니다.",
            active_nav="br",
            body=f"""
            {breadcrumb([("홈", "/"), ("중개보수", "/brokerage/"), (label, f"/brokerage/{slug}/")])}
            <div class="page-head"><h1>{e(label)} 중개보수(복비) 계산표 (2026년)</h1><p>{e(note)}</p></div>
            <div class="highlight-box"><strong>핵심 결론:</strong> 상한요율 <strong>{rate*100:.1f}%</strong> · 부가세 별도 최대 <strong>{won(fee)}</strong> · 부가세 10% 포함 <strong>{won(fee * 1.1)}</strong></div>
            {br_calc_widget(btype, amt, 0)}
            <section class="section">
              <h2>{e(label)} 인접 금액대 중개보수 비교표</h2>
              <div class="table-wrap">
                <table>
                  <thead><tr><th>거래금액</th><th class="num">상한요율</th><th class="num">상한 보수(VAT 별도)</th><th class="num">VAT 10% 포함</th></tr></thead>
                  <tbody>{rows}</tbody>
                </table>
              </div>
            </section>
            {faq_h}
            <section class="section"><h2>다른 거래금액 비교</h2>{pill_links(others)}</section>
            """,
            extra_head=faq_s,
        ))

    # ---------------- 9) 애드센스 필수 신뢰 페이지 3장 ----------------
    save("/about/", layout(
        path="/about/",
        title="사이트 소개",
        description=f"{SITE['name']}의 운영 목적과 2026년 계산 기준 출처를 안내합니다.",
        active_nav="",
        body=f"""
        {breadcrumb([("홈", "/"), ("사이트 소개", "/about/")])}
        <div class="page-head"><h1>사이트 소개</h1><p>{e(SITE['name'])}는 복잡하게 흩어져 있는 근로·급여·수당·세금 계산 기준을 한눈에 확인하고 바로 계산할 수 있도록 정리한 정보 유틸리티 사이트입니다.</p></div>
        <div class="card">
          <h2>데이터 기준 및 출처</h2>
          <ul class="checklist">
            <li><strong>최저임금 및 실업급여 상·하한액:</strong> 고용노동부 고시 기준 (2026년 최저시급 {won(RATES['min_wage'])})</li>
            <li><strong>4대보험 요율:</strong> 국민연금공단·국민건강보험공단·고용노동부 공개 요율 (2026년 근로자 부담 기준)</li>
            <li><strong>주의사항:</strong> 모든 계산 결과는 간편 모의 산정치이며, 실제 급여·세금·수당 산정 및 법적 판단은 관할 기관 또는 노무사·세무사의 확인을 받으시기 바랍니다.</li>
          </ul>
        </div>
        """,
    ))

    save("/privacy/", layout(
        path="/privacy/",
        title="개인정보처리방침",
        description=f"{SITE['name']}의 개인정보처리방침 및 쿠키·광고 게재 안내입니다.",
        active_nav="",
        body=f"""
        {breadcrumb([("홈", "/"), ("개인정보처리방침", "/privacy/")])}
        <div class="page-head"><h1>개인정보처리방침</h1><p>최종 시행일: {SITE['updated']}</p></div>
        <div class="card">
          <h2>1. 수집하는 개인정보</h2>
          <p>{e(SITE['name'])}는 회원가입을 받지 않으며, 계산기에 입력하신 시급·월급·근속일수 등 모든 값은 <strong>사용자의 브라우저 내부에서만 계산</strong>되고 서버로 전송·저장되지 않습니다.</p>
          <h2>2. 쿠키 및 제3자 광고 (Google 애드센스)</h2>
          <p>본 사이트는 운영을 위해 향후 Google 애드센스 등 제3자 광고 서비스를 게재할 수 있습니다. Google을 포함한 제3자 공급업체는 사용자의 이전 방문 기록을 바탕으로 광고를 게재하기 위해 쿠키를 사용할 수 있습니다. 사용자는 <a href="https://adssettings.google.com" rel="noopener noreferrer" target="_blank">Google 광고 설정</a>에서 맞춤 광고를 해제할 수 있습니다.</p>
          <h2>3. 문의처</h2>
          <p>개인정보 및 사이트 운영 관련 문의는 <a href="/contact/">문의하기</a> 페이지 또는 이메일(<code>{e(SITE['email'])}</code>)로 연락해 주세요.</p>
        </div>
        """,
    ))

    save("/contact/", layout(
        path="/contact/",
        title="문의하기",
        description=f"{SITE['name']}의 계산 오류 제보 및 운영 문의 안내입니다.",
        active_nav="",
        body=f"""
        {breadcrumb([("홈", "/"), ("문의하기", "/contact/")])}
        <div class="page-head"><h1>문의하기</h1><p>계산 오류 제보, 요율 업데이트 요청, 기타 운영 문의는 아래 이메일로 보내주세요.</p></div>
        <div class="card">
          <p><strong>이메일:</strong> <code>{e(SITE['email'])}</code></p>
          <p>제보 시 해당 페이지 주소(URL)와 입력하신 값을 함께 알려주시면 더 빠르게 확인해 반영할 수 있습니다.</p>
        </div>
        """,
    ))

    # ---------------- 7) SEO 기술 파일 ----------------
    sitemap_entries = "\n".join(
        f"  <url><loc>{e(u)}</loc><lastmod>{SITE['updated']}</lastmod></url>"
        for u in urls
    )
    (DIST / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sitemap_entries}\n</urlset>\n',
        encoding="utf-8",
    )
    (DIST / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {SITE['url'].rstrip('/')}/sitemap.xml\n",
        encoding="utf-8",
    )
    (DIST / "_headers").write_text(
        "/*\n"
        "  X-Content-Type-Options: nosniff\n"
        "  X-Frame-Options: DENY\n"
        "  Referrer-Policy: strict-origin-when-cross-origin\n",
        encoding="utf-8",
    )
    (DIST / ".nojekyll").write_text("", encoding="utf-8")
    (DIST / "CNAME").write_text("workcalc.co.kr\n", encoding="utf-8")
    (DIST / "ads.txt").write_text("google.com, pub-2289474393341453, DIRECT, f08c47fec0942fa0\n", encoding="utf-8")
    return urls


if __name__ == "__main__":
    built = build_all()
    print(f"Built {len(built)} pages into {DIST}")
