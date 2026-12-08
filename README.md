# YÖKDİL • YDS • TOEFL Hazırlık

YÖKDİL (öncelikli olarak Fen Bilimleri), YDS ve TOEFL sınavlarına hazırlık için tamamen **offline** çalışan bir Windows masaüstü uygulaması. Tüm ilerleme yerel bir SQLite veritabanında (`exam_prep.db`) saklanır.

## İndir ve çalıştır

[Releases](../../releases) sayfasından `SinavHazirlik.exe` dosyasını indirip çift tıklaman yeterli; kurulum gerekmez. Veritabanı exe'nin bulunduğu klasörde oluşturulur, bu yüzden exe'yi kalıcı bir klasöre (ör. `Belgeler\SinavHazirlik`) koy.

> Windows SmartScreen imzasız uygulamalar için uyarı gösterebilir: **Ek bilgi → Yine de çalıştır**.

## Özellikler

- **Akademik kelime & SM-2 aralıklı tekrar** — kelime türü, Türkçe anlam, eş anlamlılar, örnek cümle ve sınav etiketi (YÖKDİL-Fen / Sosyal / Sağlık, YDS, TOEFL). Kısayollar: `Space` anlamı göster, `1–4` puanla. Etiket, tür ve arama filtresi.
- **Soru çözümü & deneme sınavı** — Kelime, Dilbilgisi/Zamanlar, Bağlaçlar, Cümle Tamamlama, Cloze Test, Paragraf. YÖKDİL/YDS 5 şıklı, TOEFL 4 şıklı.
  - *Alıştırma modu:* anında geri bildirim ve Türkçe çözüm; yanlışlar otomatik olarak "Yanlışlarım" havuzuna eklenir.
  - *Süreli deneme:* geri sayım, net ve kategori bazlı başarı analizi.
  - *Yanlışlarım / Tekrar çöz:* doğru çözülen soru havuzdan çıkar.
- **Akademik okuma** — parça + sorular yan yana; metinden kelime seçip (veya sağ tıklayıp) içinde geçtiği cümleyle kelime havuzuna ekleme.
- **TOEFL Writing** — Integrated (20 dk) ve Academic Discussion (10 dk) kronometresi, canlı kelime sayacı, yazı geçmişi.
- **Veri yönetimi** — formla tek tek ekleme, CSV/JSON toplu içe aktarma ve örnek şablon dışa aktarma.
- **İstatistik paneli** — öğrenilen kelime, günlük hedef, çalışma serisi, sınav türü ve kategoriye göre başarı, son denemeler.

İlk açılışta veritabanı boşsa örnek kelimeler, sorular ve okuma parçalarıyla doldurulur. Sıfırlamak için `exam_prep.db` dosyasını silmen yeterli.

## Kaynaktan çalıştırma

Python 3.10+ gerekir.

```bash
pip install -r requirements.txt
python main.py
```

### Exe derleme

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name SinavHazirlik main.py
```

Çıktı `dist/SinavHazirlik.exe` olur.

## Dosya yapısı

| Dosya | Açıklama |
|---|---|
| `main.py` | PyQt6 arayüzü |
| `database.py` | SQLite şeması ve sorgular |
| `srs_engine.py` | SM-2 aralıklı tekrar algoritması |
| `seed_data.py` | İlk açılış örnek verileri |
| `importers.py` | CSV/JSON içe/dışa aktarma |

## Lisans ve not

[MIT](LICENSE) lisansı ile dağıtılır.

Bu bağımsız bir çalışma uygulamasıdır; ETS, ÖSYM veya YÖK ile bir bağlantısı yoktur ve onlar tarafından onaylanmamıştır. TOEFL, ETS'nin tescilli markasıdır; YDS ve YÖKDİL ÖSYM tarafından düzenlenen sınavlardır. Uygulamadaki örnek kelime, soru ve okuma parçaları bu proje için özgün olarak hazırlanmıştır ve gerçek sınav sorularını içermez.
