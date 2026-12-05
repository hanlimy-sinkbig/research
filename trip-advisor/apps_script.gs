/**
 * trip-advisor 일정표 내보내기 (구글 시트 → GitHub Actions)
 *
 * 설치 (시트마다 한 번):
 *  1. 구글 시트에서 [확장 프로그램] → [Apps Script] (또는 script.google.com 에서 새 프로젝트를 만들고 아래 SHEET_ID에 시트 ID 입력)
 *  2. 편집기 내용을 지우고 이 파일 전체를 붙여넣기 → 저장
 *  3. 오른쪽 위 [배포] → [새 배포] → 유형 톱니바퀴에서 [웹 앱]
 *       - 다음 사용자 인증 정보로 실행: 나
 *       - 액세스 권한이 있는 사용자: 모든 사용자
 *     → [배포] → 권한 승인 → 나온 「웹 앱 URL」(…/exec) 복사
 *  4. GitHub research 저장소 → Settings → Secrets and variables → Actions → New repository secret
 *       이름: TRIP_SHEET_SAPPORO_2701   값: 위 웹 앱 URL
 *
 * 이 스크립트는 아래 TABS에 적은 탭의 보이는 값과 칸 색만 돌려줍니다. 예약번호 등은 GitHub 쪽에서 지운 뒤 페이지에 올립니다.
 * 웹 앱 URL을 아는 사람은 이 탭 내용을 읽을 수 있으니 URL은 GitHub Secret에만 두세요.
 * 시트 구조를 바꾼 뒤에도 같은 URL이 그대로 동작합니다(코드를 고쳤다면 [배포] → [배포 관리] → 수정 → 새 버전).
 */
const SHEET_ID = '';        // 시트에 붙인 스크립트면 비워 두고, 따로 만든 프로젝트면 시트 주소의 /d/와 /edit 사이 ID
const TABS = ['일정표'];

function doGet() {
  const ss = SHEET_ID ? SpreadsheetApp.openById(SHEET_ID) : SpreadsheetApp.getActiveSpreadsheet();
  const out = { title: ss.getName(), exported: new Date().toISOString(), sheets: {} };
  TABS.forEach(name => {
    const sh = ss.getSheetByName(name);
    if (!sh) return;
    const r = sh.getDataRange();
    out.sheets[name] = { values: r.getDisplayValues(), bg: r.getBackgrounds() };
  });
  return ContentService.createTextOutput(JSON.stringify(out)).setMimeType(ContentService.MimeType.JSON);
}
