(function () {
  const RATES = {
    minWage: 10320,
    unempUpper: 68100,
    unempLower: 66048,
    npRate: 0.0475,
    hiRate: 0.03595,
    ltcRatioOfHi: 0.1314,
    eiRate: 0.009,
    freelanceTax: 0.033
  };

  function won(n) {
    return Math.round(n).toLocaleString("ko-KR") + "원";
  }

  function numVal(id, fallback) {
    const el = document.getElementById(id);
    if (!el) return fallback;
    const v = parseFloat(String(el.value).replace(/,/g, ""));
    return Number.isFinite(v) ? v : fallback;
  }

  // 1) 주휴수당 계산기
  window.calcWeeklyHoliday = function () {
    const wage = Math.max(0, numVal("wh-wage", RATES.minWage));
    const hours = Math.max(0, numVal("wh-hours", 15));
    const weeks = 4.345;
    const out = document.getElementById("wh-result");
    if (!out) return;

    const eligible = hours >= 15;
    const cappedHours = Math.min(hours, 40);
    const holidayHours = eligible ? (cappedHours / 40) * 8 : 0;
    const weeklyHolidayPay = holidayHours * wage;
    const weeklyBase = hours * wage;
    const monthlyBase = weeklyBase * weeks;
    const monthlyHoliday = weeklyHolidayPay * weeks;
    const monthlyTotal = monthlyBase + monthlyHoliday;

    if (!eligible) {
      out.innerHTML =
        `<div class="calc-result-main">주휴수당 대상 아님 (0원)</div>` +
        `<ul class="calc-result-detail">` +
        `<li>1주 소정근로시간이 <strong>15시간 미만</strong>이면 주휴수당이 발생하지 않습니다.</li>` +
        `<li>예상 주급(기본급): <strong>${won(weeklyBase)}</strong> / 예상 월급(4.345주 기준): <strong>${won(monthlyBase)}</strong></li>` +
        `</ul>`;
      return;
    }

    out.innerHTML =
      `<div class="calc-result-main">주휴수당 주 ${won(weeklyHolidayPay)}</div>` +
      `<ul class="calc-result-detail">` +
      `<li>주휴시간: <strong>${holidayHours.toFixed(1)}시간</strong> (최대 8시간 기준)</li>` +
      `<li>주급 합계(기본+주휴): <strong>${won(weeklyBase + weeklyHolidayPay)}</strong></li>` +
      `<li>월 예상 합계(4.345주 기준): <strong>${won(monthlyTotal)}</strong> (기본 ${won(monthlyBase)} + 주휴 ${won(monthlyHoliday)})</li>` +
      (wage < RATES.minWage
        ? `<li>※ 입력 시급이 2026년 최저시급(${won(RATES.minWage)})보다 낮습니다.</li>`
        : "") +
      `</ul>`;
  };

  // 2) 퇴직금 계산기
  window.calcSeverance = function () {
    const monthlyPay = Math.max(0, numVal("sv-monthly", 2500000));
    const days = Math.max(0, numVal("sv-days", 365));
    const weeklyHours = Math.max(0, numVal("sv-hours", 40));
    const out = document.getElementById("sv-result");
    if (!out) return;

    if (days < 365 || weeklyHours < 15) {
      out.innerHTML =
        `<div class="calc-result-main">지급 요건 미충족 (예상 0원)</div>` +
        `<ul class="calc-result-detail">` +
        `<li>계속근로기간 <strong>1년(365일) 이상</strong>, 4주 평균 주 <strong>15시간 이상</strong> 근무 시 발생합니다.</li>` +
        `</ul>`;
      return;
    }

    const avgDailyWage = monthlyPay / 30;
    const severance = avgDailyWage * 30 * (days / 365);

    out.innerHTML =
      `<div class="calc-result-main">예상 퇴직금 ${won(severance)} (세전)</div>` +
      `<ul class="calc-result-detail">` +
      `<li>간편 산정 기준: 1일 평균임금 <strong>${won(avgDailyWage)}</strong> × 30일 × (${Math.round(days)}일 ÷ 365일)</li>` +
      `<li>실제 퇴직금은 퇴직 직전 3개월 실제 총임금(상여금·연차수당 포함) 및 퇴직소득세 공제 후 달라질 수 있습니다.</li>` +
      `</ul>`;
  };

  // 3) 실업급여 계산기
  function getUnempDays(ageGroup, tenureGroup) {
    const table = {
      under50: { under1: 120, y1_3: 150, y3_5: 180, y5_10: 210, over10: 240 },
      over50: { under1: 120, y1_3: 180, y3_5: 210, y5_10: 240, over10: 270 }
    };
    return table[ageGroup][tenureGroup] || 120;
  }

  window.calcUnemployment = function () {
    const monthlyPay = Math.max(0, numVal("ue-monthly", 2600000));
    const age = document.getElementById("ue-age")?.value || "under50";
    const tenure = document.getElementById("ue-tenure")?.value || "y1_3";
    const hours = Math.min(8, Math.max(1, numVal("ue-hours", 8)));
    const out = document.getElementById("ue-result");
    if (!out) return;

    const avgDaily = monthlyPay / 30;
    const rawDaily = avgDaily * 0.6;
    const lower = Math.round(RATES.minWage * 0.8 * hours);
    const upper = RATES.unempUpper;
    const appliedDaily = Math.min(upper, Math.max(lower, rawDaily));
    const days = getUnempDays(age, tenure);
    const total = appliedDaily * days;

    let capNote = "산정액(평균임금의 60%) 그대로 적용";
    if (rawDaily > upper) capNote = `2026년 상한액(${won(upper)}) 적용`;
    else if (rawDaily < lower) capNote = `하한액(${won(lower)}, 1일 ${hours}시간 기준) 적용`;

    out.innerHTML =
      `<div class="calc-result-main">총 예상 수령액 ${won(total)}</div>` +
      `<ul class="calc-result-detail">` +
      `<li>1일 지급액: <strong>${won(appliedDaily)}</strong> (${capNote})</li>` +
      `<li>월(30일 기준) 예상액: <strong>${won(appliedDaily * 30)}</strong></li>` +
      `<li>소정급여일수: <strong>${days}일</strong></li>` +
      `<li>※ 최종 지급액은 고용센터의 실제 이직 전 3개월 평균임금·피보험기간 산정 기준을 따릅니다.</li>` +
      `</ul>`;
  };

  // 4) 프리랜서 3.3% vs 4대보험 비교 계산기
  window.calcFreelance = function () {
    const gross = Math.max(0, numVal("ft-monthly", 2000000));
    const out = document.getElementById("ft-result");
    if (!out) return;

    const tax33 = gross * RATES.freelanceTax;
    const net33 = gross - tax33;

    const np = gross * RATES.npRate;
    const hi = gross * RATES.hiRate;
    const ltc = hi * RATES.ltcRatioOfHi;
    const ei = gross * RATES.eiRate;
    const insTotal = np + hi + ltc + ei;
    const netIns = gross - insTotal;

    out.innerHTML =
      `<div class="calc-result-main">3.3% 실수령 ${won(net33)} / 4대보험 실수령 ${won(netIns)}</div>` +
      `<ul class="calc-result-detail">` +
      `<li><strong>프리랜서 3.3% 공제:</strong> ${won(tax33)} (소득세 3% + 지방소득세 0.3%)</li>` +
      `<li><strong>2026년 4대보험(근로자 부담, 소득세 별도):</strong> 합계 ${won(insTotal)} (국민연금 ${won(np)}, 건강보험 ${won(hi)}, 장기요양 ${won(ltc)}, 고용보험 ${won(ei)})</li>` +
      `<li>월 공제 차액(4대보험 − 3.3%): <strong>${won(insTotal - tax33)}</strong> (단, 4대보험은 퇴직금·실업급여·연금 적립 등 혜택이 다릅니다.)</li>` +
      `</ul>`;
  };

  document.addEventListener("DOMContentLoaded", function () {
    if (document.getElementById("wh-result")) window.calcWeeklyHoliday();
    if (document.getElementById("sv-result")) window.calcSeverance();
    if (document.getElementById("ue-result")) window.calcUnemployment();
    if (document.getElementById("ft-result")) window.calcFreelance();
  });
})();
