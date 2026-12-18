---
title: Hava Kalitesi İzleme Cihazı
summary: >-
  Amonyak, CO₂, sıcaklık ve nemi ölçüp RS-485 üzerinden raporlayan ESP32-C3 tabanlı sensör kartı;
  dizginin tamamını üretici yapabilsin diye tek yüzlü tasarlandı.
category: Donanım tasarımı
role: Şematik, PCB tasarımı, DFM
status: Prototip
tags: [KiCad, ESP32-C3, RS-485, I²C, Analog ön uç, PCBA]
specs:
  MCU: ESP32-C3 modülü
  Gaz ölçümü: SGX-4NH3 elektrokimyasal hücre · LMP91000 · ADS1115
  Ortam: Sensirion SCD43 (CO₂) · SHT45 (sıcaklık, nem)
  Arayüz: RS-485 (SN65HVD75), jumper ile seçilen 120 Ω sonlandırma
  Güç: Korumalı 5 V kablo girişi · TPS63060 buck-boost · ayrı analog besleme hattı
  Fan: TPS22917 yük anahtarıyla anahtarlanır
  Dizgi: Tek yüzlü, tamamen makineyle dizgi
  Araçlar: KiCad 10
gallery:
  - file: aq-iso.webp
    caption: Dizgisi tamamlanmış kartın 3B render'ı
  - file: aq-top.webp
    caption: Üstten görünüm. Otomatik dizgi için tüm bileşenler tek yüzde.
  - file: aq-angle.webp
    caption: SGX-4NH3 gaz hücresi, SCD43 CO₂ sensörü ve ESP32-C3 modülü
  - file: aq-v1-board-in-base.webp
    caption: Kart, BOPLA BL 855530 L kutunun tabanında, kapak çıkarılmış
  - file: aq-v1-enclosure-open.webp
    caption: "Kutu açık: solda kartın bulunduğu taban, sağda ters çevrilmiş kapak"
  - file: aq-v1-enclosure-closed.webp
    caption: >-
      Kutu kapalı, kapak %80 saydam gösteriliyor. En yüksek parçalar olan pin header'lar ile
      kapağın iç yüzü arasında yaklaşık 8 mm boşluk var.
---

## Genel bakış

Amonyak (NH₃), CO₂, sıcaklık ve bağıl nemi ölçüp okumaları RS-485 hattı üzerinden raporlayan,
ağa bağlı bir sensör düğümü. Şematiği ve PCB'yi KiCad'de en baştan üretimi düşünerek
tasarladım: kart tek yüzlü, böylece dizginin tamamı elle lehim gerekmeden üretici tarafından
yapılabiliyor.

## Tasarımın öne çıkanları

- **Gaz ölçüm zinciri**: elektrokimyasal NH₃ hücresi bir LMP91000 potansiyostatla kutuplanıp
  okunuyor, 16 bit ADS1115 ADC ile sayısallaştırılıyor ve kendi düşük gürültülü 3,3 V analog
  hattından besleniyor.
- **Ortak sensör hattı**: SCD43 CO₂ sensörü, SHT45 ve analog ön uç, 100 kHz'te çalışan tek bir
  I²C hattını paylaşıyor.
- **Güç**: güç / RS-485 konnektöründeki giriş korumasının arkasındaki TPS63060 buck-boost
  dönüştürücü, 5 V kablo beslemesinden kararlı 3,3 V üretiyor.
- **Saha arayüzü**: jumper ile seçilen 120 Ω sonlandırmalı bir SN65HVD75 RS-485 alıcı-vericisi
  ve TPS22917 yük anahtarıyla anahtarlanan bir fan çıkışı.
- **Üretime uygun**: tam otomatik PCBA için tüm parçalar üst yüzde; gaz hücresi, dizgiden sonra
  takılabilmesi için üreticinin lehimlediği soketlere oturuyor ve her besleme hattının ve veri
  yolunun bir test noktası var. EN/BOOT pinli bir UART konnektörü programlama ve servis testleri
  için kullanılıyor.

## Durum

Tasarım ERC ve DRC'den hatasız ve bağlanmamış öğe olmadan geçiyor. Sıradaki adım donanımın
işlevsel testleri.
