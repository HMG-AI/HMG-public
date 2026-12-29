---
sidebar_position: 2
---

# आरंभिक मार्गदर्शिका

## HMG इंस्टॉल करें

[HMG CLI v1.8.2-rc.3](https://github.com/HMG-AI/HMG-public/releases/tag/v1.8.2-rc.3) · Linux x86_64 · macOS ARM64 · Windows x86_64

CLI का नवीनतम रिलीज़ कैंडिडेट खाली डेटाबेस के साथ नए फ़ोल्डर में ही इंस्टॉल करें। इस पर आधिकारिक रिलीज़ के हस्ताक्षर नहीं हैं। अपग्रेड और डेटा माइग्रेशन का समर्थन नहीं है।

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

## इंस्टॉलेशन जाँचें

पुष्टि करें कि संस्करण `1.8.2-rc.3` है। आगे के उदाहरणों में `hmg` की जगह अपने प्लेटफ़ॉर्म के लिए नीचे दिया गया अलग परिवेश का लॉन्चर इस्तेमाल करें।

**macOS / Linux**

```bash
"$HOME/HMG-1.8.2-rc.3/hmg" version
```

**Windows PowerShell**

```powershell
& "$env:USERPROFILE\HMG-1.8.2-rc.3\hmg.ps1" version
```

## एजेंट जोड़ें

प्रोजेक्ट के फ़ोल्डर में `hmg init --agent codex --dry-run` से बदलाव देखें। अगर आप Codex इस्तेमाल करते हैं और बदलाव सही हैं तो `hmg init --agent codex` चलाएँ। कौन से काम अपने आप होंगे, यह एजेंट और उसकी सेटिंग पर निर्भर करता है।

[एकीकरण](integration.md)

## किसी निर्णय को सुधारें

इसके लिए एक अलग परीक्षण प्रोजेक्ट चुनें। इन कमांड से एक रिकॉर्ड स्थायी रूप से सहेजा जाएगा। पहले कमांड से मिला आईडी लिख लें और जाँचें कि खोज में CSV का निर्णय मिलता है।

```bash
hmg memorize "हम UTF-8 में CSV निर्यात करते हैं।" --source quick-start
hmg recall "निर्यात के लिए कौन सा फ़ॉर्मैट है?"
```

`ATOM_ID` की जगह परीक्षण रिकॉर्ड का आईडी भरें। आखिरी खोज उसी प्रोजेक्ट और Git ब्रांच में नया सत्र खोलकर करें। जाँचें कि अब फ़ॉर्मैट JSON Lines है और एन्कोडिंग UTF-8 बनी हुई है।

```bash
hmg correct ATOM_ID --action replace --reason "इम्पोर्टर हर पंक्ति में एक JSON ऑब्जेक्ट पढ़ता है" --new-content "हम UTF-8 में JSON Lines निर्यात करते हैं।"
```

```bash
hmg recall "निर्यात के लिए कौन सा फ़ॉर्मैट है?"
```

## खाता और रखरखाव

- बुनियादी सुविधाओं के लिए लॉगिन ज़रूरी नहीं है। `hmg login` खाते की ऑनलाइन जाँच करता है।
- पुराने परिवेश में लौटने के लिए इस लॉन्चर का इस्तेमाल बंद करें। डेटाबेस इंस्टॉलेशन फ़ोल्डर में है, इसलिए वह फ़ोल्डर न मिटाएँ।

---

अगला चरण → [रोज़मर्रा का उपयोग](daily-usage.md)
