---
sidebar_position: 2
---

# 빠른 시작

## HMG 설치

처음 설치할 때는 [공식 릴리스 v1.7.8](https://github.com/HMG-AI/HMG-public/releases/tag/v1.7.8)에서 운영체제에 맞는 스크립트를 빈 폴더에 다운로드하세요. 실행하기 전에 내용을 확인하세요. 직접 수정한 버전을 사용 중이라면 공개 버전이 기존 변경 사항을 덮어쓸 수 있는지 먼저 확인하세요.

### macOS / Linux

```bash
HMG_RELEASE_BASE_URL=https://github.com/HMG-AI/HMG-public/releases/download/v1.7.8 sh ./install.sh v1.7.8
```

### Windows PowerShell

```powershell
powershell.exe -NoProfile -Command {
    $env:HMG_RELEASE_BASE_URL = 'https://github.com/HMG-AI/HMG-public/releases/download/v1.7.8'
    .\install.ps1
}
```

## 설치 확인

설치 스크립트가 실행 환경을 준비하고 백그라운드 서비스를 시작합니다. Windows에서는 보류된 작업까지 모두 끝난 뒤 새 터미널을 여세요.

```bash
hmg version
hmg doctor
hmg daemon status
```

설정이 완료되지 않았다면 `hmg setup --dry-run`으로 변경 사항을 미리 확인하세요. 복구가 필요한 경우에만 `hmg setup`을 실행한 뒤 위 명령으로 다시 확인하세요.

[문제 해결](troubleshooting.md#install-failure)

## 에이전트 연결

프로젝트 폴더에서 `hmg init --agent codex --dry-run`으로 변경할 내용을 확인하세요. Codex를 사용하고 변경 사항에 동의한다면 `hmg init --agent codex`로 적용하세요. 자동화되는 작업은 에이전트와 설정에 따라 다릅니다.

[연동](integration.md)

## 결정 수정

별도의 테스트 프로젝트를 사용하세요. 아래 명령은 실제로 기록을 저장합니다. 첫 번째 명령이 반환한 ID를 적어 두고 검색 결과에서 CSV로 결정한 내용을 확인하세요.

```bash
hmg memorize "내보내기 형식은 CSV이고 인코딩은 UTF-8입니다." --source quick-start
hmg recall "내보내기 형식은 무엇인가요?"
```

`ATOM_ID`를 방금 저장한 기록의 ID로 바꾸세요. 마지막 검색은 같은 프로젝트와 Git 브랜치에서 새 세션을 열고 실행하세요. 현재 형식이 JSON Lines로 바뀌고 인코딩은 UTF-8로 유지되는지 확인하세요.

```bash
hmg correct ATOM_ID --action replace --reason "가져오기 도구에서 한 줄에 JSON 객체 하나씩 읽음" --new-content "내보내기 형식은 JSON Lines이고 인코딩은 UTF-8입니다."
```

```bash
hmg recall "내보내기 형식은 무엇인가요?"
```

## 계정 및 유지 관리

기본 기능은 로그인 없이 사용할 수 있습니다. `hmg login`은 온라인으로 계정을 확인합니다. `hmg update`는 공개 버전으로 업데이트를 시작하므로 먼저 데이터를 백업하세요. 제거하려면 설치 폴더와 `PATH`의 해당 항목을 삭제하세요. 별도로 저장된 로컬 데이터는 유지됩니다.

---

다음 단계 → [일상적인 사용법](daily-usage.md)
