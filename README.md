# eQuakeDamage Deprem Hasar Tahmini Projesi

## Projenin Amacı

Bu çalışmada, bir binanın deprem sonrası hasar seviyesini makine öğrenmesi yöntemleri kullanarak tahmin edebilen bir web tabanlı karar destek sistemi geliştirmek amaçlanmıştır.

Sistem, makine öğrenmesi ile basitleştirilmiş fizik tabanlı bir yaklaşımı birleştiren hibrit bir model yapısına sahiptir.

Bu proje, yalnızca deprem öncesi bina bilgilerine dayanarak makine öğrenmesi modeli kullanarak hasar derecesini (0-4) tahmin etmektedir.

Bu GitHub deposu yalnızca 
- kod yapısını
- model eğitim sürecini
- uygulamanın çalıştırılabilir hâlini

içermektedir.

Aşağıdaki içerikler **ayrı bir proje raporunda** sunulmaktadır:
- veri analizi
- literatür incelemesi
- deneysel sonuçlar
- değerlendirmeler

---

## Veri Seti

**Kaynak:** [Kaggle – Earthquake Magnitude, Damage and Impact](https://www.kaggle.com/datasets/arashnic/earthquake-magnitude-damage-and-impact)

**Kullanılan Ana Dosyalar:**
- 'csv_building_structure.csv'
- 'csv_building_ownership_and_use.csv'

---

## Kurulum ve Çalıştırma

### 1. Depoyu Klonlayın

```
git clone https://github.com/hkubra00/earthquake-damage-prediction.git
cd earthquake-damage-prediction
```

### 2. Sanal Ortam Oluşturun (önerilen)

**Windows için**

```
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux için**

```
python3 -m venv venv
source venv/bin/activate
```

### 3. Gerekli Kütüphaneleri Kurun

Tüm gerekli kütüphaneler, requirements.txt'de yer almaktadır:
- pandas
- numpy
- scikit-learn
- lightgbm
- streamlit
- altair

Bu nedenle aşağıdaki adımları izlemeniz yeterli olacaktır:

```
pip install -r requirements.txt
```


**macOS Kullanıcıları için (ÖNEMLİ)**

macOS için LightGBM OpenMP (libomp) gerektirir.

Projeyi çalıştırmadan önce kurmanız gerekir:

```
brew install libomp
```

Sonrasında gerekirse LightGBM'i tekrar kurun:

```
pip install lightgbm
```

### 4. Modeli Çalıştırın

```
streamlit run app/app.py
```

veya

```
cd app
python app.py
```

## Kurulum ve Çalıştırma (Visual Studio Code için)

### 1. Projeyi Bilgisayara Klonlama

Visual Studio Code açılır ve Welcome ekranından:

Clone Git Repository seçilir ve repo linki girilir:

[earthquake-damage-prediction](https://github.com/hkubra00/earthquake-damage-prediction)

Git, proje klasörünü otomatik olarak oluşturacaktır.

### 2. Python Ortamının Seçilmesi

Visual Studio Code’da:

Ctrl + Shift + P

Python: Select Interpreter

Python 3.9 veya üzeri bir sürüm seçilir.

Aynı interpreter, paket kurulumunda da kullanılmalıdır.

### 3. Gerekli Kütüphanelerin Kurulması

Proje klasöründe terminal açılır:

Terminal → New Terminal

ve aşağıdaki komut çalıştırılır:

```
pip install -r requirements.txt
```

Bu komut, projede kullanılan tüm kütüphaneleri otomatik olarak yükler.

**macOS Kullanıcıları için Ek Adım (ÖNEMLİ)**

macOS üzerinde LightGBM kullanımı için ek olarak libomp kütüphanesi gereklidir:

```
brew install libomp
```

Windows kullanıcıları için ek bir işlem gerekmez.

### 4. Modelin Çalıştırılması

Model eğitimi veya uygulama dosyası şu şekilde çalıştırılabilir:

```
cd app
python app.py
```

veya Streamlit arayüzü varsa:

```
streamlit run app/app.py
```

## Kullanılan Yöntem

Machine Learning Modeli: LightGBM (Gradient Boosting Decision Trees)

Problem Türü: Çok sınıflı sınıflandırma (5 sınıf)

Kullanılan Temel Teknikler:
- Feature engineering
- Coğrafi risk temsili için target encoding
- Data leakage (veri sızıntısı) önleme (deprem sonrası değişkenlerin kaldırılması)
- Katmanlı eğitim-test ayrımı
- Overfitting önlenmesi için erken durdurma

## Eğitsel Sorumluluk Bildirimi

Bu proje tamamen akademik ve eğitsel amaçlıdır.

Gerçek dünyadaki afet yönetimi veya risk analizleri için kullanılmamalıdır.

## Proje Raporu

Detaylı açıklamalar, analizler ve sonuçlar ders kapsamında hazırlanan ayrı bir proje raporunda sunulmuştur.

## Lisans

Özel proje — tüm hakları saklıdır.

## İletişim

Sorularınız veya destek talepleriniz için iletişime geçin: 
- emineylmz5149@gmail.com
- hkubra@gmail.com
- rmysdemirelli@gmail.com