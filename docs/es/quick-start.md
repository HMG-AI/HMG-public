---
sidebar_position: 2
---

# Inicio rápido

## Instalar HMG

[HMG CLI v1.8.2-rc.3](https://github.com/HMG-AI/HMG-public/releases/tag/v1.8.2-rc.3) · Linux x86_64 · macOS ARM64 · Windows x86_64

Instala la última versión candidata de la CLI en un directorio nuevo con una base de datos vacía. No tiene firma oficial de distribución ni permite actualizaciones o migraciones.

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

## Comprobar la instalación

Comprueba que aparezca `1.8.2-rc.3`. En los ejemplos siguientes, sustituye `hmg` por el lanzador del entorno aislado de tu plataforma.

**macOS / Linux**

```bash
"$HOME/HMG-1.8.2-rc.3/hmg" version
```

**Windows PowerShell**

```powershell
& "$env:USERPROFILE\HMG-1.8.2-rc.3\hmg.ps1" version
```

## Conectar un agente

En la carpeta del proyecto, usa `hmg init --agent codex --dry-run` para ver los cambios previstos. Si utilizas Codex y estás de acuerdo, aplícalos con `hmg init --agent codex`. La automatización depende del agente y de su configuración.

[Integración](integration.md)

## Corregir una decisión

Usa un proyecto de prueba aislado. Estos comandos guardan un registro real. Anota el identificador que devuelve el primero y comprueba que la consulta encuentra la decisión sobre CSV.

```bash
hmg memorize "Exportamos en CSV con codificación UTF-8." --source quick-start
hmg recall "¿Qué formato de exportación usamos?"
```

Sustituye `ATOM_ID` por el identificador del registro de prueba. Haz la última consulta en otra sesión del mismo proyecto y la misma rama de Git. Comprueba que el formato vigente sea JSON Lines y se conserve UTF-8.

```bash
hmg correct ATOM_ID --action replace --reason "El importador lee un objeto JSON por línea" --new-content "Exportamos en JSON Lines con codificación UTF-8."
```

```bash
hmg recall "¿Qué formato de exportación usamos?"
```

## Cuenta y mantenimiento

- Las funciones básicas no requieren una cuenta. `hmg login` verifica la cuenta en línea.
- Para volver al entorno anterior, deja de usar este lanzador. Conserva el directorio de instalación porque contiene tu base de datos.

---

Siguiente paso → [Uso diario](daily-usage.md)
