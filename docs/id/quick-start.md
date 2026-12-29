---
sidebar_position: 2
---

# Panduan mulai cepat

## Memasang HMG

Untuk pemasangan baru, unduh skrip yang sesuai dengan sistem Anda dari [rilis resmi v1.7.8](https://github.com/HMG-AI/HMG-public/releases/tag/v1.7.8) ke direktori kosong. Periksa isinya sebelum menjalankannya. Jika Anda memakai versi khusus, pastikan terlebih dahulu apakah versi publik akan menimpa perubahan lokal.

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

## Memeriksa instalasi

Skrip menyiapkan lingkungan eksekusi dan memulai layanan latar belakang. Di Windows, tunggu hingga semua langkah yang tertunda selesai. Kemudian buka terminal baru.

```bash
hmg version
hmg doctor
hmg daemon status
```

Jika penyiapan belum lengkap, lihat rencana perubahan dengan `hmg setup --dry-run`. Jalankan `hmg setup` hanya jika perlu perbaikan, lalu ulangi pemeriksaan.

[Pemecahan masalah](troubleshooting.md#install-failure)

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

Fitur dasar dapat digunakan tanpa masuk ke akun. `hmg login` memverifikasi akun secara daring. `hmg update` memulai pembaruan ke versi publik. Cadangkan data terlebih dahulu. Untuk menghapus program, hapus direktori instalasi dan entri terkait dari `PATH`. Data lokal tetap tersimpan secara terpisah.

---

Langkah berikutnya → [Penggunaan sehari-hari](daily-usage.md)
