---
title: El Tipi Hava Kalitesi Ölçer
summary: >-
  Kanatlı çiftlikleri için pille çalışan el tipi ölçer: amonyak, CO₂, sıcaklık, nem ve 16 × 12
  termal görüntü; e-paper ekran ve Bluetooth LE ile. Hava kalitesi izleme cihazının 4. sürümü.
category: Donanım tasarımı
role: Şematik, PCB tasarımı, kutu entegrasyonu
status: PCB tasarımı tamamlandı
tags: [KiCad, STM32U0, Bluetooth LE, Düşük güç, E-paper, Analog ön uç, FreeCAD]
specs:
  MCU: STM32U083CCT6, dahili flash'a veri kaydı
  Gaz ölçümü: Amphenol SGX PS1-NH3-100 hücresi (0–100 ppm) · LMP91000 · ADS1115
  Ortam: Sensirion SCD43 (CO₂) · SHT45 (sıcaklık, nem)
  Termal görüntüleme: Melexis MLX90641, 16 × 12 piksel, 110° görüş alanı
  Kablosuz: Microchip RN4871 Bluetooth LE modülü
  Ekran ve giriş: Waveshare 3,97" e-paper, 800 × 480 · 8 tuşlu membran tuş takımı
  Güç: 4 × AAA (alkalin veya NiMH) · TPS7A2533 LDO, 2 µA boşta akım · 3 × TPS22917 yük anahtarı
  Fan: Pelonis AGB208 mikro blower fan
  Kutu: BOPLA BS 801 F-7024, kart 66,5 × 116 mm
  PCB: 2 katman, 211 via, DRC temiz
  Araçlar: KiCad 10, FreeCAD, SolidCraft
gallery:
  - file: aq4-pcba-in-enclosure.webp
    caption: >-
      PCBA, BOPLA BS 801 kutunun kapağına vidalanmış. MLX90641 termal kamera uç duvardaki taşıyıcı
      plakasında duruyor; yanındaki mikro fan havayı yan duvardaki yarıklardan dışarı üflüyor.
  - file: aq4-enclosure-open.webp
    caption: "Kutu açık: solda pil yuvalı taban, sağda kartın bulunduğu kapak"
  - file: aq4-enclosure-closed.webp
    caption: >-
      Kutu kapalı, kapak ve taban %80 saydam gösteriliyor. Kartın bileşenlerinin baktığı pil
      tarafından görünüm.
---

## Genel bakış

Kümeslerdeki havayı kontrol etmek için el tipi bir ölçer. Amonyak (NH₃), CO₂, sıcaklık ve bağıl
nemi ölçüyor, 16 × 12 termal görüntü alıyor; sonuçları e-paper ekranda gösterip Bluetooth LE
üzerinden gönderiyor. Bu cihaz, [Hava Kalitesi İzleme Cihazı](/tr/projects/air-quality-monitor/)
projesinin 4. sürümü: kabloyla beslenen RS-485 düğümü, dört AAA pille çalışan taşınabilir bir
cihaza dönüştü. Şematiği ve iki katmanlı PCB'yi KiCad'de tasarladım, kartı FreeCAD ve
SolidCraft'ta BOPLA BS 801 el tipi kutuya yerleştirdim.

## Tasarımın öne çıkanları

- **İstenince ölç, yoksa uyu**: ölçüm yalnızca tuş takımından istendiğinde yapılıyor, bu yüzden
  cihaz zamanının neredeyse tamamını uykuda geçiriyor. Bu nedenle 3,3 V hattı 2 µA boşta akımlı
  bir TPS7A2533 LDO'dan geliyor; üç TPS22917 yük anahtarı da ölçümler arasında CO₂ ve termal
  sensörlerin, ekranın ve fanın beslemesini kesiyor. Tahmini uyku akımı yaklaşık 18 µA; günde on
  ölçümle AAA pillerle kabaca bir yıl (tahmindir, henüz ölçülmedi).
- **Gaz ölçüm zinciri**: PS1-NH3-100 elektrokimyasal hücresi bir LMP91000 potansiyostatla
  kutuplanıyor ve 16 bit ADS1115 ADC ile sayısallaştırılıyor. Hücre kutuplaması hiç kesilmesin
  diye bunların filtreli analog hattı sürekli açık; hücre lehimlenmemesi gerektiği için Mill-Max
  soketlere oturuyor.
- **İki I²C hattı**: sürekli açık SHT45 ve NH₃ ön ucu 100 kHz'te (LMP91000 sınırı) bir hattı
  paylaşıyor; beslemesi anahtarlanan SCD43 ve MLX90641 ise 400 kHz'e kadar çalışan ikinci hattı
  kullanıyor.
- **Esnek kabloyla ekran ve tuş takımı**: çıplak 3,97" e-paper panel 24 pinli bir FPC ile
  bağlanıyor; panelin yüksek gerilim boost devresi ayrı bir sürücü kartı yerine bu kartın
  üzerinde. 8 membran tuşun her birinin kendi kesme hattı var, böylece herhangi bir tuş MCU'yu
  Stop modundan uyandırabiliyor.
- **Kutuya göre tasarım**: kartın dış hatları ve montaj delikleri BOPLA STEP modelinden alındı.
  Kart kapağa vidalanıyor, iki esnek kablo tek bir yarıktan geçiyor ve FreeCAD'deki çakışma
  kontrolleri kapak ya da tabanla hiçbir örtüşme göstermiyor. Termal kamera kapağın uç duvarında
  modellenen konik bir pencereden dışarı bakıyor; mikro fan da yan duvarda modellenen
  yarıklardan üflüyor.

## Durum

Şematik ve PCB tasarımı tamamlandı: ERC hata vermiyor; yönlendirmeden sonra DRC de hata ve
bağlanmamış öğe raporlamıyor (211 via, iki katmanda da toprak dolgusu). JLCPCB üretim paketi
(Gerber, BOM, pick-and-place) hazır. Sıradaki adımlar parça tedarikini doğrulamak, ardından ilk
kartları üretip test etmek. Görseller tasarım dosyalarından üretildi; henüz donanım üretilmedi.
