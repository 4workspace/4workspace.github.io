---
title: STM32 için LoRa P2P Bağlantısı
summary: >-
  Bir RAK3172 / RAK3272S modülünü STM32 için noktadan noktaya LoRa bağlantısına dönüştüren AT
  komut sürücüsü; bağlantının PC tarafı için bir Python aracıyla birlikte.
category: Gömülü yazılım
role: Gömülü yazılım ve test araçları
specs:
  MCU: STM32F407VG (ARM Cortex-M4)
  Radyo: RUI3 AT firmware'li RAK3272S / RAK3172
  Bağlantı: UART, kesme tabanlı, satır bazlı ayrıştırma
  Mod: LoRa noktadan noktaya (P2P)
  Hata ayıklama: SWO / ITM üzerinden printf
  PC aracı: USB-TTL dönüştürücü üzerinden Python + pyserial
---

## Genel bakış

Bir RAK3272S (RAK3172) LoRa modülünü AT komut seti üzerinden süren, STM32 için bir firmware
kütüphanesi. Firmware modülü P2P moduna alıyor, RF ayarlarını uyguluyor, gelen paketleri
dinliyor ve periyodik olarak test mesajları gönderiyor. USB-TTL dönüştürücüye bağlı ikinci bir
modül ve bir Python betiği, bağlantının PC tarafını tamamlıyor.

## Neler yaptım

- STM32 HAL üzerine kurulu, RUI3 komut biçimini izleyen **AT komut kütüphanesi**.
- Satır bazlı yanıt ve olay ayrıştırmalı **kesme tabanlı UART** alımı; böylece uygulama radyoyu
  beklerken hiç bloklanmıyor.
- **P2P yapılandırması**: modül açılışta P2P moduna alınıyor ve RF ayarları uygulanıyor.
- **Sürekli RX** başlatma/durdurma, ayrıca hex veri gönderme ve alma.
- Uçtan uca testler için ikinci bir RAK modülüyle konuşan Python (pyserial) **PC test aracı**.
- UART kullanmadan izleme yapmak için **SWO/ITM hata ayıklama çıktısı**.
