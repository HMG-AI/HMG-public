---
sidebar_position: 2
---

# Panduan mulai cepat

## Memasang HMG

[HMG CLI v1.8.2-rc.3](https://github.com/HMG-AI/HMG-public/releases/tag/v1.8.2-rc.3) · Linux x86_64 · macOS ARM64 · Windows x86_64

Pasang kandidat rilis CLI terbaru di direktori baru dengan basis data kosong. Versi ini tidak memiliki tanda tangan rilis resmi dan tidak mendukung peningkatan versi atau migrasi.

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

## Memeriksa instalasi

Pastikan versi yang muncul adalah `1.8.2-rc.3`. Dalam contoh berikutnya, ganti `hmg` dengan peluncur lingkungan terisolasi sesuai platform Anda.

**macOS / Linux**

```bash
"$HOME/HMG-1.8.2-rc.3/hmg" version
```

**Windows PowerShell**

```powershell
& "$env:USERPROFILE\HMG-1.8.2-rc.3\hmg.ps1" version
```

## Menghubungkan agen

Di direktori proyek, tinjau perubahan dengan `hmg init --agent codex --dry-run`. Jika Anda memakai Codex dan menyetujui perubahan tersebut, terapkan dengan `hmg init --agent codex`. Otomatisasi bergantung pada agen dan konfigurasinya.

[Integrasi](integration.md)

## Mengoreksi keputusan

Gunakan proyek uji terpisah. Perintah ini menyimpan catatan yang akan tetap ada setelah sesi berakhir. Simpan ID yang dikembalikan dan periksa apakah pencarian menemukan keputusan tentang CSV.

```bash
hmg memorize "Kami mengekspor CSV dengan pengodean UTF-8." --source quick-start
hmg recall "Format apa yang dipakai untuk ekspor?"
```

Ganti `ATOM_ID` dengan ID catatan uji tadi. Jalankan pencarian terakhir dalam sesi baru di proyek dan cabang Git yang sama. Pastikan format yang berlaku menjadi JSON Lines dan pengodeannya tetap UTF-8.

```bash
hmg correct ATOM_ID --action replace --reason "Pengimpor membaca satu objek JSON per baris" --new-content "Kami mengekspor JSON Lines dengan pengodean UTF-8."
```

```bash
hmg recall "Format apa yang dipakai untuk ekspor?"
```

## Akun dan pemeliharaan

- Fitur dasar dapat digunakan tanpa masuk ke akun. `hmg login` memverifikasi akun secara daring.
- Untuk kembali ke lingkungan semula, hentikan penggunaan peluncur ini. Jangan hapus direktori instalasi karena basis data Anda tersimpan di dalamnya.

---

Langkah berikutnya → [Penggunaan sehari-hari](daily-usage.md)
