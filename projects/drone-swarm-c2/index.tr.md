---
title: Drone Sürüsü Komuta ve Kontrol
summary: >-
  Drone filoları için araçtan bağımsız komuta-kontrol yazılımı; önce bir Blender simülasyonuna
  karşı geliştirildi: sürü formasyonları, optimal hedef atama ve takip. Sıradaki adım fiziksel
  drone altyapısı.
category: Robotik yazılım
role: Mimari, kontrol yazılımı, simülasyon, operatör arayüzü
status: Simülasyon
tags: [Python, Blender 5.2, PySide6, Altıgen mimari, Macar algoritması, Sürü kontrolü]
specs:
  Filo: Videoda 10 dost + 10 düşman drone; filo boyutu config'ten ya da arayüzden canlı ayarlanır
  Simülasyon: Blender 5.2 adaptörü, hız, ivme, frenleme, yönelme hızı ve eğim sınırlı kinematik uçuş
  Komutlar: Kalkış, iniş, konuma git, yol izle, hız, yön, yörünge, hedef takip, bekle, dur
  Sürü: Macar atamasıyla çember, çizgi, ızgara, piramit, V ve küre formasyonları
  Hedefleme: Optimal dost-düşman ataması, hedef hızı ileri beslemeli adım adım takip
  Güvenlik: Güvenli bekleme bölgeli uçuş hacmi, çitleme belirteçli süreli kontrol kiralamaları
  Operatör arayüzü: Taktik haritalı, aşamalı atamalı ve görev kayıtlı PySide6 konsolu
  Video koşusu: 2× hızda 37 s simülasyon, 10 hedefin 10'u da yakalandı
gallery:
  - file: 01-swarm-formation-and-intercept.mp4
    caption: >-
      Kalkış, çember ve V formasyonları, optimal hedef ataması, takip ve yakalama, ardından
      yeniden toplanma. Projenin kendi kontrol kodunun Blender'da betiklenmiş koşusu, 2× hızda
  - file: 02-v-formation.webp
    caption: V formasyonundaki dost dronelar, düşman grubuna doğru yönelmiş
  - file: 03-pursuit.webp
    caption: Optimal hedef atamasından sonra takip; her dost drone kendi hedefinde
  - file: 04-regroup.webp
    caption: Dost droneların, inen hedeflerin üzerinde yeniden çember formasyonuna geçişi
---

## Genel bakış

Bir drone filosu için komuta-kontrol yazılımı. Çekirdek, bir aracın simüle mi yoksa fiziksel mi
olduğunu ya da hangi uçuş kontrolcüsünü, protokolü veya radyo bağlantısını kullandığını
bilmeden filoyu planlıyor ve koordine ediyor. Yazılım önce bir Blender simülasyonunda
geliştirilip test ediliyor; aynı çekirdeğin ilerde, aynı arayüzlerin arkasındaki bir sürücü
sözleşmesi üzerinden fiziksel droneları sürmesi hedefleniyor.

## Öne çıkanlar

- **Droneden bağımsız çekirdek**: komutlar, onaylar, sonuçlar ve telemetri, araç komut ve
  telemetri portlarının arkasında sade Python tipleri. Blender adaptörü bu portları uyguluyor;
  çekirdek Blender'ı hiç import etmediği için bellek içi bir ağ geçidiyle sade Python'da test
  ediliyor.
- **Kinematik uçuş modeli**: konuma git, yol izleme, hız ve yön komutları, kalkış, iniş ve
  sürekli yörünge; hepsi hız, ivme, frenleme ve yönelme hızı sınırları içinde. Model, eğim ve
  yalpalama sınırları içinde ivme ve frenlemeyle eğiliyor; birbirine ters dönen iki eğik rotoru
  var.
- **Sürü formasyonları**: desen üreticileri çember, çizgi, ızgara, piramit, V ve küre
  formasyonları için noktalar yerleştiriyor; Macar algoritması da droneları noktalara, toplam
  uçulan mesafe olabildiğince az olacak şekilde atıyor.
- **Hedef atama ve takip**: dost dronelar, tüm çiftler üzerinde optimal atamayla düşman
  dronelarla eşleştiriliyor. Takip, her adımda hedefin konumunu ve hızını yeniden çözüyor,
  yaklaşma hızını kalan mesafede frenlenebilecek değerle sınırlıyor ve hedefin hızını ileri
  besliyor; böylece drone hareketli bir hedefin gerisinde kalmıyor.
- **Komut güvenliği**: kontrol, araç başına çitleme belirteçli ve süreli bir kiralama olarak
  veriliyor; kabul edilen bir komut, sonraki telemetri doğrulayana kadar tamamlanmış
  sayılmıyor; uçuş hacminin kenarına ulaşan her drone güvenli beklemeye geçiyor.
- **Operatör konsolu**: bir PySide6 masaüstü arayüzü, Blender'ı alt süreç olarak başlatıp yerel
  bir köprü üzerinden onunla konuşuyor: taktik harita, filo ve telemetri panelleri, otomatik
  atamalı aşamalı atamalar, formasyon komutları ve görev kaydı.

## Video hakkında

Video, projenin kendi kodunun Blender 5.2'de betiklenmiş bir koşusu. Betik, operatör konsoluyla
aynı komutları gönderiyor: kalkış, çember ve V formasyonları, otomatik hedef atama ve hedef
takibi. Düşman dronelar konsolun rastgele uçuş modunu kullanıyor. Simülasyonda silah modeli
olmadığı için, bir önleyici hedefine 1 m'ye kadar yaklaştığında betik hedefe inmesini,
önleyiciye de konumunu korumasını komutluyor. Başlangıç konumları ve hız sınırları (dost
4,5 m/s, düşman 2,5 m/s) bu koşu için config'ten ayarlandı. Bindirme (takım işaretleri, atama
çizgileri ve aşama etiketleri) simülasyonun durum kaydından çiziliyor.

## Durum

Simülasyon, sürü formasyonları, hedef atama ve operatör konsolu bugün çalışıyor. Sıradaki
adımlar fiziksel altyapı ve drone sürücü sözleşmesi, tezgahta doğrulanmış ilk sürücü ve ardından
aynı komuta-kontrol çekirdeğini çalıştıran iki fiziksel drone prototipi.
