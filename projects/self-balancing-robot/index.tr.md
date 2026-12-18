---
title: Kamera Gimballı Kendini Dengeleyen Robot
summary: >-
  İki tekerlekli bir robot için denge kontrolü: Python, ROS 2 ve Gazebo'da temel ilkelerden
  başlanarak geliştirildi, ardından dengede dururken 3 eksenli bir kamera gimbalını hedefte tutan
  bir LimX TRON1'e aktarıldı.
category: Robotik ve kontrol
role: Modelleme, kontrol, kestirim, simülasyon
status: Simülasyon
specs:
  Robotlar: Pervane destekli iki tekerlekli robot · LimX TRON1 (tekerlekli-bacaklı, bacaklar kilitli)
  Kontrol: PID, kaskad PID, LQR / LQI, iki girişli LQR, itki dağıtımlı öngörülü stabilizasyon
  Kestirim: Tamamlayıcı filtre, Kalman filtresi, bozucu kuvvet kestirimli EKF
  Eyleyiciler: BLDC motor, ESC ve pervane modelleri, DShot
  Faydalı yük: 3 eksenli gimbal + kamera, 2,4 kg, 1920 × 1080 @ 30 Hz kamera
  Yazılım yığını: ROS 2 Jazzy · Gazebo Harmonic · ros2_control, distrobox konteynerinde
  Video koşusu: Düşme yok, en büyük eğim 12,5°, en büyük tekerlek torku 20 N·m
gallery:
  - file: 06-balance-and-tracking.mp4
    caption: >-
      Gimbal üç hedefe dönerken LQR + EKF ile denge, ardından 20. saniyedeki 150 N'luk itmeden
      toparlanma (1,5× hızda oynatılıyor)
  - file: 01-hero.webp
    caption: Üst plakasına kamera gimbalı takılmış LimX TRON1
  - file: 02-gimbal-closeup.webp
    caption: Gimbal ve kamera yükü, izleyiciye doğru çevrilmiş
  - file: 03-gimbal-forward.webp
    caption: Aynı yük, robotun önündeki bir hedefe çevrilmiş
  - file: 04-wheel-leg.webp
    caption: İki tekerlekli denge modeli için kilitlenmiş tekerlekli bacaklar
  - file: 05-profile.webp
    caption: Denge açısında yandan görünüm
links:
  - label: GitHub'da kaynak kod
    url: https://github.com/4workspace/self-balance-robot
---

## Genel bakış

Proje, iki tekerlekli ters sarkaç için denge kontrolünü adım adım geliştiriyor: sembolik model,
Python simülasyonu, PID ve LQR, Gazebo modeli, ROS 2 entegrasyonu, sensör füzyonu, eyleyici
modelleri ve son olarak tekerlek torkunun tek başına yetmediği durumlarda devreye giren yardımcı
pervanelerle öngörülü stabilizasyon.

Aynı yaklaşım daha sonra bacakları kilitlenmiş LimX TRON1 tekerlekli-bacaklı robota aktarılıyor;
robot üst plakasında 3 eksenli bir kamera gimbalı taşıyor. Gimbal kamerayı hedefte tutmak için
2,4 kg'lık yükü döndürürken robotun dik kalması gerekiyor. Uzun vadeli hedef, algoritmaları
gömülü C/C++'a taşımak.

## Öne çıkanlar

- **Önce model**: sembolik hareket denklemleri doğrusallaştırılarak kontrolcü modeline
  dönüştürülüyor; herhangi bir kontrolcü çalışmadan önce Gazebo, kontrolsüz bir düşme testiyle
  Python'a karşı doğrulanıyor.
- **Gerçekçi sensörlerle LQR + EKF**: gürültülü IMU ve 4096 CPR enkoder sinyalleri, bozucu
  kuvveti de kestiren bir EKF'yi besliyor. LQR ağırlıkları bir taramayla seçiliyor ve sensör
  gecikmesi ile tekerlek kaymasına karşı sınanıyor.
- **Yazılı şartnameden gimbal**: bağlantı kütleleri, formüllerle hesaplanan eylemsizlik
  momentleri ve eklem sınırları dahil gimbal ve kamera modeli bir teknik şartnameden üretiliyor ve
  kabul testleriyle doğrulanıyor.
- **Nokta takibi**: bir takipçi gimbal komutunu her çevrimde robotun odometrisinden hesaplıyor;
  böylece gövde hareket ederken kamera hedefte kalıyor. Altı nokta kaydedilip ROS 2 servisleriyle
  geri çağrılabiliyor.
- **Zorlama testleri**: Python ve Gazebo'da aynı kontrolcü ve kestiriciyle, 5° başlangıç eğimi
  ve 50–350 N itmelerle toplu koşular.

## Medya hakkında

Tüm medya Gazebo Harmonic'ten. Video tam bir kapalı çevrim koşusu: gürültülü sensörlerle LQR +
EKF, üç hedefi takip eden gimbal ve ardından 150 N, 0,1 s'lik bir itme. Durağan görüntüler, robot
simülatörün test fikstüründe denge açısında tutulurken render edildi.
