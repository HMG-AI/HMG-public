---
sidebar_position: 2
---

# Быстрый старт

## Установка HMG

[HMG CLI v1.8.2-rc.3](https://github.com/HMG-AI/HMG-public/releases/tag/v1.8.2-rc.3) · Linux x86_64 · macOS ARM64 · Windows x86_64

Установите последний релиз-кандидат CLI в новый каталог с пустой базой данных. Официальной подписи релиза нет. Обновление и перенос данных не поддерживаются.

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

## Проверка установки

Проверьте, что отображается версия `1.8.2-rc.3`. В следующих примерах замените `hmg` на команду запуска изолированной среды для вашей системы.

**macOS / Linux**

```bash
"$HOME/HMG-1.8.2-rc.3/hmg" version
```

**Windows PowerShell**

```powershell
& "$env:USERPROFILE\HMG-1.8.2-rc.3\hmg.ps1" version
```

## Подключение агента

В каталоге проекта выполните `hmg init --agent codex --dry-run`, чтобы увидеть предстоящие изменения. Если вы используете Codex и согласны с изменениями, примените их командой `hmg init --agent codex`. Автоматизация зависит от агента и его настроек.

[Интеграция](integration.md)

## Исправление решения

Выберите отдельный тестовый проект. Эти команды создают постоянную запись. Сохраните идентификатор, полученный после первой команды, и проверьте, что поиск находит решение об экспорте в CSV.

```bash
hmg memorize "Экспортируем данные в CSV в кодировке UTF-8." --source quick-start
hmg recall "Какой формат используется для экспорта?"
```

Замените `ATOM_ID` идентификатором тестовой записи. Последний запрос выполните в новом сеансе в том же проекте и той же ветке Git. Убедитесь, что текущий формат изменился на JSON Lines, а кодировка осталась UTF-8.

```bash
hmg correct ATOM_ID --action replace --reason "Импортёр читает по одному объекту JSON в строке" --new-content "Экспортируем данные в JSON Lines в кодировке UTF-8."
```

```bash
hmg recall "Какой формат используется для экспорта?"
```

## Учётная запись и обслуживание

- Для базовых функций вход не требуется. Команда `hmg login` проверяет учётную запись через интернет.
- Чтобы вернуться к прежней среде, прекратите использовать этот скрипт запуска. Не удаляйте каталог установки, в нём хранится база данных.

---

Дальше → [Повседневная работа](daily-usage.md)
