---
sidebar_position: 2
---

# 빠른 시작

## HMG 설치

[HMG CLI v1.8.2-rc.3](https://github.com/HMG-AI/HMG-public/releases/tag/v1.8.2-rc.3) · Linux x86_64 · macOS ARM64 · Windows x86_64

최신 CLI 출시 후보는 새 디렉터리에 빈 데이터베이스로만 설치할 수 있습니다. 정식 배포 서명은 없으며 업그레이드와 데이터 이전은 지원하지 않습니다.

### macOS / Linux

```bash
(
  set -eu
  f=$(mktemp)
  trap 'rm -f "$f"' EXIT
  curl -qfsSL --proto '=https' -o "$f" https://raw.githubusercontent.com/HMG-AI/HMG-public/5b5757a5a1ada2861f82cfc9188e4f9bb327982a/scripts/install.sh
  if command -v sha256sum >/dev/null; then sum=$(sha256sum <"$f"); else sum=$(shasum -a 256 <"$f"); fi
  [ "${sum%% *}" = d6717f7111a4c2b6deeb6bd88f517461d400a1ab4a781dc8637f00d921724c22 ] || exit 1
  sh "$f"
)
```

### Windows PowerShell

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $f = Join-Path ([IO.Path]::GetTempPath()) ("hmg-" + [guid]::NewGuid() + ".ps1")
    try {
        Invoke-WebRequest -UseBasicParsing -Uri 'https://raw.githubusercontent.com/HMG-AI/HMG-public/5b5757a5a1ada2861f82cfc9188e4f9bb327982a/scripts/install.ps1' -OutFile $f
        if ((Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash -ne '8e565c1524dcba04dc5c129f422ce496272eac0941ae9278a70b75fe552fa864') { throw 'SHA-256 mismatch' }
        & $f
    } finally {
        if (Test-Path -LiteralPath $f) { Remove-Item -LiteralPath $f }
    }
}
```

## 설치 확인

버전이 `1.8.2-rc.3`인지 확인하세요. 이후 예제의 `hmg`는 아래에서 운영체제에 맞는 격리 실행 명령으로 바꿔 사용하세요.

**macOS / Linux**

```bash
"$HOME/HMG-1.8.2-rc.3/hmg" version
```

**Windows PowerShell**

```powershell
& "$env:USERPROFILE\HMG-1.8.2-rc.3\hmg.ps1" version
```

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

- 기본 기능은 로그인 없이 사용할 수 있습니다. `hmg login`은 온라인으로 계정을 확인합니다.
- 이전 환경으로 돌아가려면 이 실행기 사용을 중단하세요. 설치 디렉터리에 데이터베이스가 있으므로 삭제하지 마세요.

---

다음 단계 → [일상적인 사용법](daily-usage.md)
