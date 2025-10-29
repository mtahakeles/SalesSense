# SalesSense
satış metin analizi
Süper — şimdi README.md dosyanı profesyonel hale getirme aşamasındasın 🎯
README, GitHub’da projeni gören herkesin **ne işe yaradığını, nasıl çalıştığını ve nasıl kurulacağını** anlamasını sağlar.

Aşağıda senin projen **SalesSense** için hazır, modern ve Türkçe bir README şablonu paylaşıyorum.
Bunu doğrudan GitHub’daki **README.md** dosyana yapıştırabilirsin 👇

---

````markdown
# 🧠 SalesSense

**SalesSense**, satış ve pazarlama metinlerini yapay zekâ destekli analiz eden bir araçtır.  
Metinlerdeki duygu, kıtlık, sosyal kanıt, hikâye anlatımı ve aksiyon çağrısı gibi psikolojik unsurları tespit eder, ardından metnin satış gücünü 0–100 arası puanlar.

---

## 🚀 Özellikler

- 🔍 **Satış metni analizi** — Duygu tetikleme, sosyal kanıt, CTA gibi teknikleri algılar  
- 📊 **Skor sistemi** — Metinlerin satış gücünü 0–100 arasında puanlar  
- 🎯 **Hedef kitle tahmini** — Metnin "Soğuk", "Ilık" veya "Sıcak" kitleye hitap edip etmediğini belirler  
- 💡 **Otomatik öneriler** — Metnin gücünü artırmak için akıllı tavsiyeler sunar  
- 🧩 **JSON çıktı** — Sonuçları JSON formatında kaydedip dışa aktarır  

---

## 🛠️ Kurulum

### 1. Depoyu klonla
```bash
git clone https://github.com/mtahakeles/SalesSense.git
cd SalesSense
````

### 2. Gerekli paketleri yükle

Python 3.8+ yüklü olmalıdır.

```bash
pip install -r requirements.txt
```

### 3. Çalıştır

```bash
python SalesSense.py
```

---

## 📈 Kullanım

### Etkileşimli mod:

Konsolda doğrudan metin girip analiz alabilirsiniz.

```bash
python SalesSense.py
```

### Toplu analiz modu:

Bir metin dosyasındaki tüm satırları analiz etmek için:

```bash
python SalesSense.py ornekler.txt
```

Sonuçlar otomatik olarak `report_examples` klasörüne kaydedilir.

---

## 📂 Dosya Yapısı

```
SalesSense/
 ├── SalesSense.py               # Ana analiz motoru
 ├── psychology_words.json       # Psikolojik kelime listeleri
 ├── report_examples/            # Çıktı raporları
 ├── README.md                   # Proje açıklaması
 └── requirements.txt            # Gerekli Python bağımlılıkları
```

---

## 🧠 Örnek Çıktı

```
--- ANALİZ SONUCU ---
Satış Gücü Puanı: 82 / 100
Hedef Kitle: Sıcak (Hazır Alıcı)
Amaç Tahmini: Dönüşüm (Satış / Kayıt)
Tespit Edilen Teknikler: Duygu Tetikleme, CTA, Sosyal Kanıt
```

---

## 📜 Lisans

Bu proje [MIT Lisansı](LICENSE) ile lisanslanmıştır — özgürce kullanabilir ve geliştirebilirsiniz.

---

## 💬 İletişim

📧 [emuhammedkeles@gmail.com]
🌐 [github.com/mtahakeles](https://github.com/mtahakeles)

---

> “Veriyle konuşan metinler, insanlara dokunur.” – *SalesSense AI*

```

---

İstersen bir sonraki adımda şunu da ekleyebilirim:
- ✅ `requirements.txt` dosyası (otomatik kurulum için)
- ✅ `.gitignore` dosyası (geçici raporları hariç tutmak için)
- ✅ README’nin İngilizce versiyonu (uluslararası görünüm için)

Hangisinden başlamak istersin?
```
