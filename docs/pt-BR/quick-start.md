---
sidebar_position: 2
---

# Início rápido

## Instalar o HMG

[HMG CLI v1.8.2-rc.3](https://github.com/HMG-AI/HMG-public/releases/tag/v1.8.2-rc.3) · Linux x86_64 · macOS ARM64 · Windows x86_64

Instale a versão candidata mais recente da CLI em uma pasta nova com um banco de dados vazio. Essa versão não tem assinatura oficial de distribuição nem oferece suporte a atualizações ou migrações.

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

## Verificar a instalação

Confira se aparece a versão `1.8.2-rc.3`. Nos exemplos a seguir, substitua `hmg` pelo inicializador do ambiente isolado da sua plataforma.

**macOS / Linux**

```bash
"$HOME/HMG-1.8.2-rc.3/hmg" version
```

**Windows PowerShell**

```powershell
& "$env:USERPROFILE\HMG-1.8.2-rc.3\hmg.ps1" version
```

## Conectar um agente

Na pasta do projeto, use `hmg init --agent codex --dry-run` para conferir as alterações. Se você usa o Codex e aprova as mudanças, aplique-as com `hmg init --agent codex`. A automação depende do agente e da configuração escolhida.

[Integração](integration.md)

## Corrigir uma decisão

Use um projeto de teste separado. Os comandos abaixo gravam um registro persistente. Anote o ID retornado e verifique se a busca encontra a decisão sobre o formato CSV.

```bash
hmg memorize "Exportamos em CSV com codificação UTF-8." --source quick-start
hmg recall "Qual é o formato de exportação?"
```

Substitua `ATOM_ID` pelo ID do registro de teste. Execute a última consulta em uma nova sessão no mesmo projeto e na mesma branch do Git. Verifique se o formato atual passou a ser JSON Lines e a codificação continua UTF-8.

```bash
hmg correct ATOM_ID --action replace --reason "O importador lê um objeto JSON por linha" --new-content "Exportamos em JSON Lines com codificação UTF-8."
```

```bash
hmg recall "Qual é o formato de exportação?"
```

## Conta e manutenção

- Os recursos básicos funcionam sem login. `hmg login` verifica sua conta pela internet.
- Para voltar ao ambiente anterior, pare de usar este inicializador. Mantenha a pasta de instalação, pois ela contém seu banco de dados.

---

Próximo passo → [Uso diário](daily-usage.md)
