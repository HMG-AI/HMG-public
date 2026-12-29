---
sidebar_position: 2
---

# Hızlı başlangıç

## HMG kurulumu

İlk kurulum için [resmî sürümler v1.7.8](https://github.com/HMG-AI/HMG-public/releases/tag/v1.7.8) sayfasından sisteminize uygun betiği boş bir klasöre indirin. Çalıştırmadan önce içeriğini inceleyin. Özel bir derleme kullanıyorsanız herkese açık sürümün yerel değişikliklerinizin üzerine yazıp yazmayacağını önce kontrol edin.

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

## Kurulumu doğrulama

Kurulum betiği çalışma ortamını hazırlar ve arka plan hizmetini başlatır. Windows’ta ertelenen işlemlerin de tamamlanmasını bekleyin. Ardından yeni bir terminal açın.

```bash
hmg version
hmg doctor
hmg daemon status
```

Kurulum yarım kaldıysa `hmg setup --dry-run` ile planlanan değişiklikleri inceleyin. Yalnızca onarım gerekiyorsa `hmg setup` komutunu çalıştırıp kontrolleri tekrarlayın.

[Sorun giderme](troubleshooting.md#install-failure)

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

Temel işlevler için oturum açmanız gerekmez. `hmg login` hesabınızı çevrimiçi doğrular. `hmg update` herkese açık sürüme güncellemeyi başlatır. Önce verilerinizi yedekleyin. HMG’yi kaldırmak için kurulum klasörünü ve `PATH` içindeki ilgili girdiyi silin. Ayrı tutulan yerel veriler korunur.

---

Sonraki adım → [Günlük kullanım](daily-usage.md)
