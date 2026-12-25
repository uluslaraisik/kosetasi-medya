# Köşetaşı — Instagram medya

Instagram (@kosetasi_isamesih) gönderilerinin görsel ve videoları. **Görsel ve videolar git'e eklenmez**, Releases'te saklanır.

## Dosya ekleme
```
python3 .yayin/yayin.py ekle ETIKET YYYY-MM-DD KLASOR dosya.mp4
git add .yayin/liste.txt && git commit -m "..." && git pull --rebase && git push
```
- `ETIKET`: sürüm adı, her seri ya da ay için bir tane (en çok 1000 dosya). `YYYY-MM-DD`: paylaşım günü.
- Adres: `https://uluslaraisik.github.io/kosetasi-medya/KLASOR/dosya.mp4`
- Site yalnızca geçmiş 7 gün ile önümüzdeki 4-6 haftayı yayınlar; daha ileri tarihli dosyanın 404 vermesi normaldir.
- Paylaşım tarihi değişirse `.yayin/liste.txt` içindeki tarihi de değiştirin.
- Paylaşımı bekleyen dosyaların sürümünü silmeyin. Zorla itme (force-push) yapmayın.
- Seçim her itmede ve pazartesi/perşembe günleri yenilenir (`.github/workflows/yayin.yml`).
