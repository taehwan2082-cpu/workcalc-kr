# 일터계산소(workcalc.co.kr) 예약 자동화 실행기 (3자 상호 페일오버 준수)
$ErrorActionPreference = "Stop"
$workDir = "C:\Users\USER\.gemini\antigravity\scratch\work-calc-site"
$logDir  = Join-Path $workDir "logs"
New-Item -ItemType Directory -Force -Path $logDir | Out-Null

$promptPath = "C:\Users\USER\Desktop\자동화\공용\prompts\workcalc_schedule.txt"
$runner     = "C:\Users\USER\Desktop\자동화\공용\run_gemini.ps1"

$dateTag = Get-Date -Format "yyyy-MM-dd"
$logFile = Join-Path $logDir "workcalc-$dateTag.log"
"=== WorkCalc schedule run $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') ===" | Out-File -FilePath $logFile -Append -Encoding utf8

# 가벼운 생존 확인(토큰 0)
foreach ($u in @("https://workcalc.co.kr/", "https://workcalc.co.kr/sitemap.xml", "https://workcalc.co.kr/ads.txt")) {
    $code = (curl.exe -s -o NUL -w "%{http_code}" $u)
    "CHECK $u -> HTTP $code" | Out-File -FilePath $logFile -Append -Encoding utf8
}

& powershell.exe -NoProfile -ExecutionPolicy Bypass -File $runner -Dir $workDir -Prompt $promptPath -Name "workcalc-schedule" -Minutes 30 *>> $logFile
$rc = $LASTEXITCODE
"=== EXIT $rc ===" | Out-File -FilePath $logFile -Append -Encoding utf8
exit $rc
