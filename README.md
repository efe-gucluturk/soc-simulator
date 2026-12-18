# soc-simulator

SOC L1 **alarm triyajı** alıştırması (terminal). Her alarmda karar verirsin: **yükselt (E)** veya
**yanlış alarm (F)**. Doğru kararda 2 puan, ipucu (`?`) kullanırsan 1 puan; ardından gerekçe gösterilir.
Tamamen çevrimdışı, sadece standart kütüphane.

## Çalıştırma

```
python soc.py
python soc.py --seed 7                 # sabit sıra
python soc.py --senaryo benim.json     # kendi senaryoların
```

## Kendi senaryonu ekle

`scenarios.json` içine şu alanlarla bir kayıt ekle: `id` (benzersiz), `baslik`, `alarm`, `ipucu`,
`karar` (`ESCALATE` veya `FALSE_POSITIVE`), `aciklama`. Başlangıçta 24 senaryo vardır (13 yükselt, 11 yanlış alarm).
Senaryolardaki IP/kullanıcı/alan adları uydurmadır.

## Not

Gerçek SOC'ta karar bağlama bağlıdır; buradaki cevaplar öğretici varsayımlardır.

## Test

```
python -m unittest discover -s tests
```
