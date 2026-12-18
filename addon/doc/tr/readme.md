# Notepad Markdown Tarama Kipi

Microsoft Notepadda düzenlenen Markdown belgeleri içinde standart Tarama Kipini (sanal arabellek) ve hızlı dolaşımı etkinleştiren NVDA ekran okuyucu eklentisi.

## Uyumluluk

* NVDA Sürümü: 2019.3 ve üzeri
* Windows Notepad: Hem eski sürümlerle (`Edit` denetim sınıfını kullanan) hem de modern Windows 11 sürümleriyle (`RichEditD2DPT` denetim sınıfını kullanan) uyumludur.

## Modern Notepad İçin Ön Koşul (Windows 11)

Yerleşik Markdown desteğine sahip güncel Windows 11 Notepad derlemelerini çalıştıran kullanıcılar için:
Tarama Kipi komutlarının düzgün çalışması için görünüm kipini Syntax olarak ayarlamanız gerekir.

1. .md uzantılı bir belge açın (Markdown menü seçeneği yalnızca `.md` dosyası açıkken görünür).
2. Menü çubuğuna gidin: View > Markdown.
3. Syntax seçeneğini seçin ve işaretleyin.

### Önemli

Güncel Windows 11 Notepad derlemelerinde, Notepad biçimlendirilmiş görünümde veya standart ham metin görünümünde kalırsa Tarama kipi öğeleri ayrıştırılamaz veya dolaşılamaz.

## Özellikler ve Dolaşım Kısayolları

Tarama Kipi etkinleştirildiğinde, tek tuşla hızlı Dolaşımı kullanarak belgeyle etkileşim kurabilirsiniz:

* H / Shift+H | Sonraki / önceki başlığa git (herhangi bir düzey);
* 1 ila 6 / Shift+1 ila 6 | Belirtilen seviyedeki sonraki / önceki başlığa git (1 ile 6 arası);
* K / Shift+K | Sonraki / önceki bağlantıya git;
* Q / Shift+Q | Sonraki / önceki blok alıntıya git;
* L / Shift+L | Sonraki / önceki listeye git;
* I / Shift+I | Sonraki / önceki liste öğesine git.

### Öğeler Listesi İletişim Kutusu

Tarama Kipindeyken Öğeler Listesi iletişim kutusunu açmak için NVDA+F7 tuşlarına basın. Bu, şu öğeleri incelemenize ve doğrudan bunlara atlamanıza olanak tanır:
- Başlıklar
- Bağlantılar
- Blok alıntılar
- Listeler
