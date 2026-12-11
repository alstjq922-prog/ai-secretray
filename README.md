# AI 비서실 — 설치 안내

1시간마다 비서들이 새 소식을 확인하고, 내가 원할 때 웹페이지에서 봅니다.
보고서와 인간관계 명단은 비밀번호로 암호화되므로 주소가 알려져도 내용은 보이지 않습니다.

| 비서 | 하는 일 | 데이터 | 확인 주기 |
|---|---|---|---|
| SNS | 정치인 SNS 발언 중 쟁점만 | 네이버 뉴스(SNS 인용 기사) + 네이버 블로그 | 1·2등급 1시간 · 3등급 하루 3번(브리핑 직전) |
| 정보 | 텔레그램 단체방의 중요한 글, 반응 좋은 글 | 텔레그램 | 1시간 |
| 언론 | 전국 지자체 '최초'·우수 정책 | 네이버 뉴스 | 1시간 |
| 정책 | 화성시 적용 정책안 | 언론 비서 결과 | 주 1회 |
| 국회·의회 | 상임위 통과 이상 법안 + 도·시의회 | 열린국회정보 + 네이버 뉴스 | 6시간 |
| 여론·민원 | 진영별 커뮤니티 여론 + 화성 맘카페 민원 (종합·변화·전망 포함) | 커뮤니티 인기글 + 네이버 카페 | 하루 3번(07:30·12:30·19:30) |
| 인간관계 | 상 1주 · 중 1달 · 하 3개월 연락 알림 | 내가 입력한 명단 | 화면에서 바로 계산 |
| 기사 알림 | 화성투데이 새 기사 제목·링크를 텔레그램으로 | 언론사 홈페이지 | 5분 |
| 헬스케어 공부 | 오늘의 개념 + 소식 + 논문 + 질문을 AI 비서실 봇으로 | 네이버 뉴스 + PubMed | 하루 1번(18시) |

---

## 1. 키 발급 (Claude만 유료)

### ① 네이버 검색 API — 무료
1. https://developers.naver.com 로그인 → 상단 **Application > 애플리케이션 등록**
2. 이름: 아무거나 / 사용 API: **검색** / 환경: **WEB 설정**, URL: `http://localhost`
3. 등록 후 나오는 **Client ID**, **Client Secret** 복사

### ② 열린국회정보 API — 무료
1. https://open.assembly.go.kr 회원가입 → 로그인
2. **마이페이지 > 인증키 발급** → 용도 간단히 적고 발급 → 인증키 복사

### ③ Claude API — 유료(소액)
1. https://console.anthropic.com 가입 → **Billing**에서 카드 등록 후 소액 충전(예: $5)
2. **API Keys > Create Key** → 키 복사 (한 번만 보이니 바로 저장)
3. 과금 폭주 방지: **Limits**에서 월 사용 한도 설정 권장

---

## 2. GitHub에 올리기 — 무료

1. https://github.com 가입 → 오른쪽 위 **+ > New repository**
   - 이름: `ai-secretary` / **Public** 선택 → Create
2. **uploading an existing file** 클릭 → `ai-secretary` 폴더 **안의 내용 전부**를 끌어다 놓기 → Commit
   - `.github` 폴더가 빠지기 쉽습니다. 저장소에 `.github/workflows/run.yml`이 없으면
     **+ > Create new file**에서 파일 이름에 `.github/workflows/run.yml`을 입력하고 내용을 붙여 넣으세요.

## 3. 비밀값 등록

저장소 **Settings > Secrets and variables > Actions > New repository secret**

| 이름 | 값 |
|---|---|
| `ANTHROPIC_API_KEY` | ③ Claude 키 |
| `NAVER_CLIENT_ID` | ① Client ID |
| `NAVER_CLIENT_SECRET` | ① Client Secret |
| `ASSEMBLY_API_KEY` | ② 국회 인증키 |
| `DASHBOARD_PASSWORD` | 보고서 비밀번호 (직접 정하기, 길게) |

## 4. 웹페이지 켜기

1. **Settings > Pages** → Source: **GitHub Actions** 선택
2. 맨 위 **Actions** 탭 → **AI 비서실 보고** → **Run workflow**
3. 완료 후 `https://<내 GitHub 아이디>.github.io/ai-secretary/` 접속 → 비밀번호 입력
4. 휴대폰에서 열고 **홈 화면에 추가**하면 앱처럼 쓸 수 있습니다.

---

## 5. 정보 비서 연결 (텔레그램)

단체방에 봇을 넣지 않고 **내 계정으로 읽기만** 합니다. 다른 사람에게 보이지 않고, 반응 수도 읽을 수 있습니다.

1. https://my.telegram.org 로그인 → **API development tools** → 앱 생성 → `api_id`, `api_hash` 복사
2. PC에 Python 설치(https://www.python.org, 설치 시 **Add python.exe to PATH** 체크)
3. 이 프로그램 폴더에서 터미널을 열고 아래 실행 → 전화번호와 인증코드 입력

   ```bash
   pip install telethon
   ```

   ```bash
   python tools/telegram_login.py
   ```

4. 화면에 나온 값을 비밀값으로 등록

| 이름 | 값 |
|---|---|
| `TELEGRAM_API_ID` | api_id |
| `TELEGRAM_API_HASH` | api_hash |
| `TELEGRAM_SESSION` | 출력된 긴 문자열 |
| `TELEGRAM_CHATS` | 방 이름을 쉼표로 연결 (예: `방이름1,방이름2`) |

**주의**
- `TELEGRAM_SESSION`은 내 계정 로그인과 같습니다. 비밀값 외에는 어디에도 저장·공유하지 마세요.
  유출이 의심되면 텔레그램 **설정 > 기기**에서 해당 세션을 종료하세요.
- 텔레그램이 해외 서버 접속을 이상하게 보면 세션을 끊을 수 있습니다. 그 경우 3번부터 다시 하면 됩니다.
- 단체방 메시지는 요약을 위해 Claude API로 전달됩니다. 대화 내용이 민감한 방은 넣지 마세요.

## 6. 인간관계 비서

대시보드 **인간관계** 탭에서 이름과 등급을 입력합니다. 첫 연락일은 한꺼번에 몰리지 않게 자동으로 나눕니다. 연락 후 **연락함**을 누르세요.

휴대폰과 PC의 명단을 같게 하려면 토큰이 필요합니다. 한 기기만 쓰면 건너뛰어도 됩니다.
1. GitHub **Settings > Developer settings > Personal access tokens > Fine-grained tokens > Generate new token**
2. Repository access: **Only select repositories** → `ai-secretary`
3. Permissions: **Contents** → **Read and write** → 생성 후 토큰 복사
4. 각 기기의 인간관계 탭 **기기 간 동기화**에 붙여 넣고 저장

## 7. 텔레그램 브리핑 (08:00 · 13:00 · 20:00)

정해진 시각에 지난 브리핑 이후 새 보고를 텔레그램으로 받습니다. 알림이 울리도록 **봇**이 보냅니다.

1. 텔레그램에서 **@BotFather** 검색 → 대화 시작 → `/newbot` 입력
2. 봇 이름(아무거나)과 아이디(`_bot`으로 끝나야 함)를 입력 → 나오는 **토큰**(`123456:ABC...`) 복사
3. 방금 만든 봇을 검색해 들어가서 **시작(/start)** 누르기 ← 이걸 해야 봇이 나에게 보낼 수 있습니다
4. 저장소 비밀값에 등록

| 이름 | 값 |
|---|---|
| `TELEGRAM_BOT_TOKEN` | 2번의 토큰 |

5. Actions > AI 비서실 보고 > Run workflow 에 `briefing` 입력 → 시험 브리핑이 오면 완료

**참고**
- 각 시각 25분 전에 미리 실행해 정시까지 기다렸다 보냅니다. GitHub 사정으로 실행이 더 늦으면 그만큼 늦게 옵니다.
- 시각은 `config.yaml`의 `briefing.times`, 실행 시작 시각은 `.github/workflows/run.yml`의 브리핑용 cron에서 바꿉니다.
- 봇 토큰이 유출되면 @BotFather에서 `/revoke`로 바로 바꾸세요.

## 8. 기사 알림 봇 (화성투데이 새 기사 → 5분 안에 텔레그램)

새 기사가 올라오면 **제목 · 링크**를 보냅니다(요약이 필요하면 `config.yaml`의 `newswatch.summarize: true`). 감시할 언론사는 `config.yaml`의 `newswatch.sites`에 이름과 홈페이지 주소(`home`)만 적으면 됩니다. 기사 링크 규칙은 홈페이지에서 스스로 찾습니다.

### ① 알림 봇 만들기
1. 텔레그램 **@BotFather**(파란 체크) → `/newbot` → 이름·아이디(`_bot`으로 끝) 입력 → **토큰** 복사
2. BotFather 답장의 `t.me/...` 링크로 새 봇에 들어가 **시작** 누르기
3. 저장소 비밀값 `NEWS_BOT_TOKEN` = 토큰
4. Actions > **기사 알림** > Run workflow 에 `test` 입력 → 최근 기사 1건이 오면 성공

### ② 5분마다 실행 (따로 할 일 없음)
한 번 시작된 실행이 약 5시간 30분 동안 5분마다 확인하고, 끝날 때 스스로 다음 실행을 시작합니다. 이어달리기가 끊기면 1시간마다 예약 실행이 다시 시작합니다.
- **처음 켜기**: Actions > **기사 알림** > Run workflow (입력칸은 비워 두기)
- **멈추기**: Actions > **기사 알림** > 오른쪽 위 `…` > **Disable workflow** (돌고 있는 실행은 Cancel)
- 사이트가 GitHub 접속을 막으면 구글 뉴스에서 그 사이트 기사를 찾아 보냅니다(링크는 구글 뉴스를 거쳐 원문으로 이동).
- 예전에 쓰던 cron-job.org 설정이 있다면 지워도 됩니다.

**참고**
- 처음 실행 때는 이미 올라와 있는 기사는 기록만 하고, 그다음 새 기사부터 알립니다.
- 사이트를 잠깐 못 읽어도 알림은 보내지 않고, 회복되면 밀린 새 기사를 이어서 보냅니다(장애 알림을 받으려면 `config.yaml`의 `newswatch.status_alerts: true`).
- 위 토큰은 이 저장소의 Actions 실행만 할 수 있습니다. 유출되면 GitHub에서 토큰을 삭제하세요.

## 9. 헬스케어 공부 비서 (매일 18시 → AI 비서실 봇)

퇴근길 1분 동안 읽을 '오늘의 헬스케어'를 **AI 비서실 봇**(브리핑 봇, `TELEGRAM_BOT_TOKEN`)으로 매일 18시에 보냅니다. 화성투데이 기사 알림 봇과는 별개입니다.
- **오늘의 개념**: 사업 일정에 맞춰 지금 알아야 할 개념 하나(이미 다룬 개념은 빼고)
- **소식**: 최근 48시간 기사 중 사업에 도움 되는 것 최대 2건 + "우리 사업에는 ~"
- **논문**: 해외 논문(PubMed) 중 쓸 만한 것 1건(초록 기준)
- **생각해 볼 질문**: 회의·연구용역·자문단에 던져 볼 질문 1개

모든 링크는 실제로 모은 자료의 것만 붙입니다. AI 정리는 틀릴 수 있으니 인용할 때는 원문을 확인하세요.

**내 사업 내용 넣기(비밀값)** — 이 저장소는 공개이므로 사업 개요·일정은 저장소 파일에 적지 않습니다.
Settings > Secrets and variables > Actions > New repository secret, 이름 `HEALTHCARE_PLAN`, 값은 아래 형식:
```yaml
context: 사업 개요를 몇 줄로
roadmap:
  - {from: "2026-12-01", name: 단계 이름, learn: 이 단계에 알아야 할 것}
  - {from: "2027-01-01", name: 다음 단계, learn: ...}
```
없으면 일반적인 지자체 디지털 헬스케어 기준으로 기초부터 보냅니다.

- **켜기**: 따로 할 일 없음(기사 알림이 돌고 있으면 매일 18시 이후 첫 확인 때 보냄). 끄려면 `healthcare.enabled: false`
- **시간 바꾸기**: `healthcare.time`
- **지금 바로 시험**: Actions > **헬스케어 시험** > Run workflow

---

## 운영

- **감시 대상 수정**: 저장소에서 `config.yaml` 열기 → 연필 아이콘으로 수정 → Commit
- **주기 변경**: `config.yaml`의 `intervals` (여론 비서는 `opinion.times`, SNS 등급별 주기는 `sns.tier_minutes`)
- **보고 순서**: 화면은 최신순이 아니라 중요도 → 관련 보도 수(텔레그램은 반응 수) → 최신순입니다. 비서별로 `max_keep`건까지만 남깁니다.
- **지금 바로 갱신**: Actions > AI 비서실 보고 > Run workflow (특정 비서만: `sns press`처럼 입력)
- **실패 확인**: 대시보드에 빨간 안내가 뜨면 Actions 탭의 해당 실행 기록 확인
- **비용**: 새 글이 있을 때만 Claude를 호출합니다. 실제 사용량은 console.anthropic.com에서 확인하세요.

## 한계

- **완전한 실시간은 아닙니다.** 1시간 간격입니다. 평소에는 '기사 알림'이 매시 35분에 비서실을 깨우고, 기사 알림이 멈추면 3시간마다 GitHub 예약 실행(늦어질 수 있음)이 대신합니다.
- GitHub는 저장소에 60일간 활동이 없으면 자동 실행을 멈춥니다. 멈추면 Actions 탭에서 다시 켜거나 `config.yaml`을 한 번 수정하세요.
- 페이스북·인스타그램은 외부 수집이 막혀 있어, **언론이 인용한 SNS 발언**과 네이버 블로그로 대신합니다.
- 커뮤니티 사이트가 해외 서버(GitHub) 접속을 막으면 그 사이트만 건너뜁니다.
- 국회 법안 요약은 법안명 기준이라, 세부 내용은 링크(의안정보시스템)에서 확인하세요.
