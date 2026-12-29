---
sidebar_position: 2
---

# البدء السريع

## تثبيت HMG

[HMG CLI v1.8.2-rc.3](https://github.com/HMG-AI/HMG-public/releases/tag/v1.8.2-rc.3) · Linux x86_64 · macOS ARM64 · Windows x86_64

ثبّت أحدث إصدار مرشّح من واجهة سطر الأوامر في مجلد جديد بقاعدة بيانات فارغة. لا يحمل هذا الإصدار توقيع نشر رسميًا ولا يدعم الترقية أو ترحيل البيانات.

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

## التحقق من التثبيت

تأكد من ظهور الإصدار `1.8.2-rc.3`. في الأمثلة التالية، استبدل `hmg` بأمر تشغيل البيئة المعزولة المناسب لنظامك أدناه.

**macOS / Linux**

```bash
"$HOME/HMG-1.8.2-rc.3/hmg" version
```

**Windows PowerShell**

```powershell
& "$env:USERPROFILE\HMG-1.8.2-rc.3\hmg.ps1" version
```

## ربط وكيل

في مجلد المشروع، استعرض التغييرات باستخدام `hmg init --agent codex --dry-run`. إذا كنت تستخدم Codex ووافقت على التغييرات، فطبّقها بالأمر `hmg init --agent codex`. تختلف الخطوات التلقائية بحسب الوكيل وإعداداته.

[التكامل](integration.md)

## تصحيح قرار

استخدم مشروعًا تجريبيًا منفصلًا. تنشئ هذه الأوامر سجلًا دائمًا. احتفظ بالمعرّف الذي يعيده الأمر الأول وتأكد من ظهور قرار التصدير بصيغة CSV في نتائج البحث.

```bash
hmg memorize "نصدّر البيانات بصيغة CSV وبترميز UTF-8." --source quick-start
hmg recall "ما صيغة تصدير البيانات التي نستخدمها؟"
```

استبدل `ATOM_ID` بمعرّف السجل التجريبي. نفّذ الاستعلام الأخير في جلسة جديدة للمشروع نفسه وعلى فرع Git نفسه. تحقق من أن الصيغة المعتمدة أصبحت JSON Lines وأن الترميز بقي UTF-8.

```bash
hmg correct ATOM_ID --action replace --reason "تقرأ أداة الاستيراد كائن JSON واحدًا في كل سطر" --new-content "نصدّر البيانات بصيغة JSON Lines وبترميز UTF-8."
```

```bash
hmg recall "ما صيغة تصدير البيانات التي نستخدمها؟"
```

## الحساب والصيانة

- لا تحتاج الوظائف الأساسية إلى تسجيل الدخول. يتحقق الأمر `hmg login` من حسابك عبر الإنترنت.
- للعودة إلى البيئة السابقة، توقّف عن استخدام هذا المشغّل. لا تحذف مجلد التثبيت فهو يحتوي على قاعدة بياناتك.

---

الخطوة التالية ← [الاستخدام اليومي](daily-usage.md)
