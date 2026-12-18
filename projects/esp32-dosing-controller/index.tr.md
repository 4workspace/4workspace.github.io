---
title: ESP32 Dozaj Kontrolcüsü
summary: >-
  İki sıvıyı dozlayıp karışımı suyla tam hacme tamamlayan karışım kontrolcüsü; hacimler ESP32
  üzerinde üç akış sensörüyle ölçülüyor.
category: Gömülü yazılım
role: Gömülü yazılım
tags: [ESP32, C++, Akış ölçümü, Kesmeler]
specs:
  MCU: ESP32
  Sensörler: 3 × darbe çıkışlı akış ölçer (sıvı 1, sıvı 2, su)
  Çözünürlük: ≈ 49.162 darbe/litre (darbe başına 0,02 ml)
  Reçete: 50 ml + 75 ml, suyla 250 ml'ye tamamlanıyor
  Geçerli akış aralığı: 40–327 Hz darbe frekansı
  Kullanıcı arayüzü: Durum LED'li başlat, sıfırla ve sensör seçme butonları
---

## Genel bakış

İki sıvı ve sudan karışım hazırlayan bir dozaj kontrolcüsü. Her hattın kendi akış ölçeri var;
ESP32 üçünden gelen darbeleri sayıyor ve her aşamayı hedef hacimde durduruyor, böylece son
karışım her seferinde tam 250 ml oluyor.

## Neler yaptım

- **Yeniden kullanılabilir `FlowSensor` sınıfı**: yükselen kenar kesmeleri darbeleri sayıyor;
  hacim ve akış frekansı saniyede bir yeniden hesaplanıyor.
- **Gürültü bastırma**: sensörün geçerli 40–327 Hz aralığı (3,06–25 ms) dışındaki darbe
  periyotları reddediliyor; akış durumu "akış yok", "düşük" veya "normal" olarak raporlanıyor.
- **Operatör arayüzü**: durum LED'li seçme, başlatma ve sıfırlama butonları; sıfırlama butonunu
  3 saniye basılı tutmak mevcut partiyi siliyor.
