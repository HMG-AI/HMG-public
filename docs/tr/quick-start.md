---
sidebar_position: 2
---

# Hızlı başlangıç

## HMG kurulumu

[HMG CLI v1.8.2-rc.3](https://github.com/HMG-AI/HMG-public/releases/tag/v1.8.2-rc.3) · Linux x86_64 · macOS ARM64 · Windows x86_64

En son CLI sürüm adayını yeni bir dizine boş bir veritabanıyla kurun. Bu sürümün resmî dağıtım imzası yoktur. Yükseltme ve veri taşıma desteklenmez.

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

## Kurulumu doğrulama

Sürümün `1.8.2-rc.3` olduğunu doğrulayın. Sonraki örneklerde `hmg` yerine platformunuza uygun yalıtılmış ortam başlatıcısını kullanın.

**macOS / Linux**

```bash
"$HOME/HMG-1.8.2-rc.3/hmg" version
```

**Windows PowerShell**

```powershell
& "$env:USERPROFILE\HMG-1.8.2-rc.3\hmg.ps1" version
```

## Ajan bağlama

Proje klasöründe `hmg init --agent codex --dry-run` ile değişiklikleri önizleyin. Codex kullanıyorsanız ve değişiklikleri onaylıyorsanız `hmg init --agent codex` ile uygulayın. Hangi adımların otomatik gerçekleşeceği ajana ve ayarlarına bağlıdır.

[Entegrasyon](integration.md)

## Bir kararı düzeltme

Ayrı bir deneme projesi kullanın. Bu komutlar kalıcı bir kayıt oluşturur. İlk komutun döndürdüğü kimliği saklayın ve arama sonuçlarında CSV kararını kontrol edin.

```bash
hmg memorize "Verileri UTF-8 kodlamasıyla CSV olarak dışa aktarıyoruz." --source quick-start
hmg recall "Dışa aktarma biçimimiz nedir?"
```

`ATOM_ID` yerine deneme kaydının kimliğini yazın. Son sorguyu aynı projede ve aynı Git dalında yeni bir oturum açarak çalıştırın. Güncel biçimin JSON Lines olduğunu ve UTF-8 kodlamasının korunduğunu doğrulayın.

```bash
hmg correct ATOM_ID --action replace --reason "İçe aktarma aracı her satırda bir JSON nesnesi okuyor" --new-content "Verileri UTF-8 kodlamasıyla JSON Lines olarak dışa aktarıyoruz."
```

```bash
hmg recall "Dışa aktarma biçimimiz nedir?"
```

## Hesap ve bakım

- Temel işlevler için oturum açmanız gerekmez. `hmg login` hesabınızı çevrimiçi doğrular.
- Önceki ortama dönmek için bu başlatıcıyı kullanmayı bırakın. Veritabanınız kurulum dizininde saklandığından bu dizini silmeyin.

---

Sonraki adım → [Günlük kullanım](daily-usage.md)
