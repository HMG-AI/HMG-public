---
sidebar_position: 2
---

# Schnelleinstieg

## HMG installieren

Lade für die Erstinstallation in einem leeren Verzeichnis das passende Skript aus den [offiziellen Releases v1.7.8](https://github.com/HMG-AI/HMG-public/releases/tag/v1.7.8) herunter. Prüfe es vor der Ausführung. Bei einer angepassten Version solltest du zuerst klären, ob der Wechsel zur öffentlichen Version lokale Änderungen überschreiben würde.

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

## Installation prüfen

Das Skript richtet die Laufzeitumgebung ein und startet den Hintergrunddienst. Warte auch unter Windows, bis eine eventuell zurückgestellte Installation abgeschlossen ist. Öffne dann ein neues Terminal.

```bash
hmg version
hmg doctor
hmg daemon status
```

Falls die Einrichtung unvollständig ist, prüfe mit `hmg setup --dry-run` die geplanten Schritte. Führe `hmg setup` nur für die nötige Reparatur aus und wiederhole die Prüfungen.

[Fehlerbehebung](troubleshooting.md#install-failure)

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

Für die Grundfunktionen ist keine Anmeldung erforderlich. `hmg login` prüft dein Konto online. `hmg update` startet ein Update auf die öffentliche Version. Sichere vorher deine Daten. Zum Deinstallieren entfernst du das Programmverzeichnis und seinen Eintrag in `PATH`. Der lokale Speicher bleibt separat erhalten.

---

Weiter → [Tägliche Arbeit mit HMG](daily-usage.md)
