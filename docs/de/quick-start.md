---
sidebar_position: 2
---

# Schnelleinstieg

## HMG installieren

[HMG CLI v1.8.2-rc.3](https://github.com/HMG-AI/HMG-public/releases/tag/v1.8.2-rc.3) · Linux x86_64 · macOS ARM64 · Windows x86_64

Installiere den aktuellen CLI-Releasekandidaten in einem neuen Verzeichnis mit leerer Datenbank. Die offizielle Release-Signatur fehlt. Upgrades und Migrationen werden nicht unterstützt.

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

## Installation prüfen

Prüfe, ob die Version `1.8.2-rc.3` angezeigt wird. Ersetze in den weiteren Beispielen `hmg` durch den isolierten Starter für dein System.

**macOS / Linux**

```bash
"$HOME/HMG-1.8.2-rc.3/hmg" version
```

**Windows PowerShell**

```powershell
& "$env:USERPROFILE\HMG-1.8.2-rc.3\hmg.ps1" version
```

## Einen Agenten anbinden

Prüfe im Projektverzeichnis mit `hmg init --agent codex --dry-run`, welche Dateien sich ändern würden. Für Codex wendest du die Änderungen mit `hmg init --agent codex` an. Welche Schritte automatisch ablaufen, hängt vom jeweiligen Agenten und seiner Konfiguration ab.

[Integration](integration.md)

## Eine Entscheidung korrigieren

Verwende ein separates Testprojekt. Die folgenden Befehle speichern eine echte Testnotiz. Bewahre die zurückgegebene ID auf und prüfe, ob die Suche die CSV-Entscheidung findet.

```bash
hmg memorize "Wir exportieren CSV in UTF-8." --source quick-start
hmg recall "Welches Exportformat verwenden wir?"
```

Ersetze `ATOM_ID` durch die ID der Testnotiz. Öffne für die letzte Abfrage eine neue Sitzung im selben Projekt und Git-Branch. Prüfe, ob jetzt JSON Lines gilt und UTF-8 erhalten bleibt.

```bash
hmg correct ATOM_ID --action replace --reason "Der Importer liest zeilenweise JSON" --new-content "Wir exportieren JSON Lines in UTF-8."
```

```bash
hmg recall "Welches Exportformat verwenden wir?"
```

## Konto und Wartung

- Für die Grundfunktionen ist keine Anmeldung erforderlich. `hmg login` prüft dein Konto online.
- Um zur vorherigen Umgebung zurückzukehren, verwende diesen Starter nicht mehr. Behalte das Installationsverzeichnis, da es deine Datenbank enthält.

---

Weiter → [Tägliche Arbeit mit HMG](daily-usage.md)
