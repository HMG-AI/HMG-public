---
sidebar_position: 2
---

# Inicio rápido

## Instalar HMG

Para una instalación nueva, descarga el script de tu plataforma desde las [versiones oficiales v1.7.8](https://github.com/HMG-AI/HMG-public/releases/tag/v1.7.8) en una carpeta vacía. Revísalo antes de ejecutarlo. Si usas una compilación personalizada, comprueba primero si la versión pública sobrescribiría tus cambios.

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

## Comprobar la instalación

El instalador prepara el entorno e inicia el servicio en segundo plano. En Windows, espera a que termine cualquier operación pendiente. Abre una terminal nueva.

```bash
hmg version
hmg doctor
hmg daemon status
```

Si la configuración quedó incompleta, revisa los cambios con `hmg setup --dry-run`. Ejecuta `hmg setup` solo si hace falta reparar la instalación y repite las comprobaciones.

[Solución de problemas](troubleshooting.md#install-failure)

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

Las funciones básicas no requieren una cuenta. `hmg login` verifica la cuenta en línea. `hmg update` inicia la actualización a la versión pública. Haz una copia de seguridad antes. Para desinstalar, elimina la carpeta del programa y su entrada en `PATH`. Los datos locales se conservan por separado.

---

Siguiente paso → [Uso diario](daily-usage.md)
