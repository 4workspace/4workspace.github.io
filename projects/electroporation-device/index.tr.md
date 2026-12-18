---
title: Elektroporasyon Cihazı
summary: >-
  Bitirme projem: hücrelere kısa, yüksek gerilimli darbeler uygulayan, seçilebilir gerilim
  seviyeleri ve ayarlanabilir darbe sayısı ve genişliğine sahip bir gen aktarım cihazı.
category: Bitirme projesi
role: Donanım tasarımı ve gömülü yazılım
tags: [STM32F4, C, StdPeriph, Güç elektroniği, MOSFET]
specs:
  MCU: STM32F4 (ARM Cortex-M4)
  Gömülü yazılım: C, STM32 Standard Peripheral Library
  Çıkış: MOSFET anahtarlamalı, seçilebilir üç gerilim seviyesi
  Darbe kontrolü: Ayarlanabilir darbe sayısı ve darbe genişliği
  Kullanıcı arayüzü: Ön panel butonları
links:
  - label: GitHub'da kaynak kod
    url: https://github.com/4workspace/Electroporation_device_design-Updated-
---

## Genel bakış

Elektroporasyon (elektropermeabilizasyon), hücrelere çok kısa, düşük akımlı ve yüksek gerilimli
bir darbe uygular. Darbe hücre zarını geçici olarak daha geçirgen hale getirir; böylece DNA
materyali hücreye girebilir. Bu cihazı, Erciyes Üniversitesi Elektrik-Elektronik Mühendisliği
bitirme projem olarak baştan sona tasarladım.

## Neler yaptım

- **Çıkış katı**: üç gerilim seviyesinden birini çıkışa veren MOSFET anahtarlama.
- **Darbe üretimi**: darbe genişliğini timer görev döngüsüyle (duty cycle) ayarlayan ve darbeyi
  ayarlanabilir sayıda tekrarlayan STM32F4 firmware'i.
- **Kontroller**: gerilim seviyesini, darbe sayısını ve darbe genişliğini seçmek için ön panel
  butonları.
