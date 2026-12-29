---
sidebar_position: 2
---

# Démarrage rapide

## Installer HMG

[HMG CLI v1.8.2-rc.3](https://github.com/HMG-AI/HMG-public/releases/tag/v1.8.2-rc.3) · Linux x86_64 · macOS ARM64 · Windows x86_64

Installez la dernière version candidate de la CLI dans un nouveau dossier avec une base de données vide. Elle ne porte pas de signature officielle de distribution. Les mises à niveau et les migrations ne sont pas prises en charge.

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

## Vérifier l’installation

Vérifiez que la version affichée est `1.8.2-rc.3`. Dans les exemples suivants, remplacez `hmg` par le lanceur de l’environnement isolé adapté à votre système.

**macOS / Linux**

```bash
"$HOME/HMG-1.8.2-rc.3/hmg" version
```

**Windows PowerShell**

```powershell
& "$env:USERPROFILE\HMG-1.8.2-rc.3\hmg.ps1" version
```

## Connecter un agent

Dans le répertoire du projet, lancez `hmg init --agent codex --dry-run` pour prévisualiser les changements. Si vous utilisez Codex et que ces changements vous conviennent, appliquez-les avec `hmg init --agent codex`. Les automatismes dépendent de l’agent et de sa configuration.

[Intégration](integration.md)

## Corriger une décision

Utilisez un projet de test isolé. Ces commandes créent un enregistrement persistant. Notez son identifiant et vérifiez que la recherche retrouve la décision concernant le format CSV.

```bash
hmg memorize "Nous exportons les données au format CSV en UTF-8." --source quick-start
hmg recall "Quel format utilisons-nous pour les exports ?"
```

Remplacez `ATOM_ID` par l’identifiant de cet enregistrement. Lancez la dernière requête dans une nouvelle session sur la même branche Git du même projet. Vérifiez que le format retenu est désormais JSON Lines et que le codage reste UTF-8.

```bash
hmg correct ATOM_ID --action replace --reason "Le système lit un objet JSON par ligne" --new-content "Nous exportons les données au format JSON Lines en UTF-8."
```

```bash
hmg recall "Quel format utilisons-nous pour les exports ?"
```

## Compte et maintenance

- Les fonctions de base ne nécessitent pas de compte. `hmg login` vérifie votre compte en ligne.
- Pour revenir à votre environnement précédent, cessez d’utiliser ce lanceur. Conservez le dossier d’installation, car il contient votre base de données.

---

Étape suivante → [Utilisation quotidienne](daily-usage.md)
