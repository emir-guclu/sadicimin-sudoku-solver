# Dosya: gui.py (YENİ KÜTÜPHANE 'google-genai' İÇİN GÜNCELLENDİ)

import tkinter as tk
from tkinter import messagebox, filedialog
from main import sudoku_çözücü # main.py'deki 'beyin'

### --- YENİ EKLENEN KÜTÜPHANELER --- ###
import google.generativeai as genai
from image_processor import get_gemini_ready_image
import json
from dotenv import load_dotenv
import os
### ------------------------------------ ###

load_dotenv("C:\Projects\sudoku\.env")
### --- BURAYA KENDİ API ANAHTARINI YAPIŞTIR --- ###
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GOOGLE_API_KEY_2 = os.getenv("GOOGLE_API_KEY_2")

### --------------------------------------------- ###

# API Konfigürasyonu (artık 'configure' yok, 'Client' var)
try:
    genai.configure(api_key=GOOGLE_API_KEY)
except Exception as e:
    print(f"API Key hatası: {e}")


# --- ANA PENCEREYİ OLUŞTUR (Aynı kaldı) ---
window = tk.Tk()
window.title("SADICIMIN SUDOKU ÇÖZÜCÜSÜ (SAT) v3.0 - YENİ API")
kutu_girdileri = []

# --- 81 KUTUCUĞU YARAT VE EKLE (Aynı kaldı) ---
grid_frame = tk.Frame(window)
grid_frame.pack(pady=10, padx=10)
for i in range(9):
    satir_listesi = []
    for j in range(9):
        relief_tipi = "solid"
        kalinlik = 1
        if (i // 3 in [0, 2] and j // 3 in [0, 2]) or (i // 3 == 1 and j // 3 == 1):
             arka_plan = "#DDDDDD"
        else:
             arka_plan = "#FFFFFF"
        kutu = tk.Entry(
            grid_frame, width=3, font=('Arial', 20, 'bold'), justify='center',
            relief=relief_tipi, bd=kalinlik, bg=arka_plan
        )
        kutu.grid(row=i, column=j, ipady=5, ipadx=5)
        satir_listesi.append(kutu)
    kutu_girdileri.append(satir_listesi)

# --- BUTON FONKSİYONLARI (çöz ve temizle aynı kaldı) ---

def çöz_butonuna_basildi():
    # ... (Bu fonksiyonun içi aynı, elleme) ...
    print("Çöz butonuna basıldı...")
    bulmaca_matrisi = []
    try:
        for i in range(9):
            satir = []
            for j in range(9):
                deger = kutu_girdileri[i][j].get()
                if deger == "":
                    satir.append(0)
                elif not deger.isdigit() or len(deger) > 1 or deger == '0':
                    raise ValueError("Geçersiz giriş!")
                else:
                    satir.append(int(deger))
            bulmaca_matrisi.append(satir)
    except ValueError:
        messagebox.showerror("Hata", "Lütfen kutulara sadece 1-9 arası rakamlar girin veya boş bırakın.")
        return

    print("Çözücüye yollanıyor...")
    çözülmüş_tahta = sudoku_çözücü(bulmaca_matrisi)
    
    if çözülmüş_tahta:
        print("Çözüm bulundu, arayüze yazdırılıyor.")
        for i in range(9):
            for j in range(9):
                kutu_girdileri[i][j].delete(0, tk.END)
                kutu_girdileri[i][j].insert(0, str(çözülmüş_tahta[i][j]))
        messagebox.showinfo("Başarılı", "Bulmaca çözüldü!")
    else:
        messagebox.showerror("Başarısız", "Bu bulmacanın bir çözümü bulunamadı!")


def temizle_butonuna_basildi():
    # ... (Bu fonksiyonun içi aynı, elleme) ...x
    print("Temizle butonuna basıldı...")
    for i in range(9):
        for j in range(9):
            kutu_girdileri[i][j].delete(0, tk.END)

### --- YENİ API FONKSİYONU (YENİ KÜTÜPHANEYE GÖRE GÜNCELLENDİ) --- ###
def fotograf_yukle_basildi():
    print("Fotoğraf Yükle butonuna basıldı...")
    dosya_yolu = filedialog.askopenfilename(
        title="Sudoku fotoğrafı seç",
        filetypes=[("Resim Dosyaları", "*.png *.jpg *.jpeg *.bmp *.webp")]
    )
    
    if not dosya_yolu:
        print("Dosya seçilmedi.")
        return
        
    print(f"Fotoğraf seçildi: {dosya_yolu}")
    messagebox.showinfo("Lütfen Bekleyin", "Fotoğraf API'ye yükleniyor... Bu 10-15 saniye sürebilir.")
    window.update_idletasks() 
    
    try:
        # 1. API'ye yollanacak resmi hazırla
        img = get_gemini_ready_image(dosya_yolu)
        
        # 2. Modeli hazırla (Artık 'GenerativeModel' kullanıyoruz)
        # Hata veren 'gemini-1.5-flash-latest' yerine stabil 'gemini-1.5-flash' kullanalım
        
        # 3. Gemini'ye ne yapacağını söyleyen komut (prompt)
        prompt = """
        Sen dünyanın en iyi Sudoku okuyucu yapay zekasısın. 
        Görevin, sana verilen ve üzerinde özel bir renkli ızgara bulunan Sudoku görselini analiz etmek ve 81 hücrenin tamamını hatasız bir şekilde JSON matrisine dönüştürmektir.

        Hata payı yok. "Kayma", "atlama" veya hücreleri karıştırma KESİNLİKLE kabul edilemez.

        ---
        !!! ÖNEMLİ: GÖRSEL REFERANS VE RENK KILAVUZU !!!
        Görüntü üzerindeki siyah çizgiler yerine, hizalama için üzerine sonradan çizilmiş olan RENKLİ IZGARAYI temel almalısın:
        1. **KALIN MAVİ ÇİZGİLER**: Bunlar 9 adet 3x3'lük ana bloğu (Box) çevreler. Tahtanın iskeletini bu mavi çizgiler oluşturur.
        2. **İNCE KIRMIZI ÇİZGİLER**: Bunlar her bir rakamın bulunduğu tekil hücreleri sınırlar.
        ---

        İŞLEM ADIMLARI:
        1.  **Mavi Çizgileri Tara:** Önce kalın mavi çizgileri tespit ederek tahtayı 9 ana bloğa (3x3'lük bölgelere) ayır.
        2.  **Kırmızı Çizgileri Tara:** Her mavi bloğun içindeki ince kırmızı çizgileri takip ederek tam hücre sınırlarını belirle. Rakamları sadece bu kırmızı karelerin içinde ara.
        3.  **Hücre Analizi:** (R1,C1)'den başlayıp (R9,C9)'a kadar satır satır ilerle.
        4.  **Değer Tespiti:**
            - Kırmızı karelerin içinde bir sayı varsa onu tanı.
            - Kırmızı kare boşsa değerini 0 (sıfır) olarak ata.
            - Leke veya gölgeyi sayı sanma, sadece net siyah rakamları al.
        5.  **Kontrol Mekanizması:**
            - Her satırda (iki mavi veya kırmızı çizgi arasında) tam 9 hücre olduğundan emin ol.
            - Bir satır bittikten sonra, mavi blok sınırlarını referans alarak kayma olmadığını teyit et.
            - Tüm 81 hücre dolduğunda, her 3x3 bloğun (Mavi sınırların içi) doğru dolduğunu kontrol et.

        ÇIKTI KURALLARI:
        -   Çıktı, 9 elemanlı bir ana liste olmalı ve her eleman 9 rakam (integer) içeren bir alt liste olmalı.
        -   Boş hücreler için 0 (sıfır) kullan.
        -   Cevabında SADECE ve SADECE bu JSON dizisi olmalıdır.
        -   'json' etiketleri, markdown blokları (```), "İşte JSON:" gibi açıklamalar veya herhangi bir metin KESİNLİKLE KULLANMA. Sadece ham data ver.

        Örnek Çıktı Formatı:
        [[5, 3, 0, 0, 7, 0, 0, 0, 0], [6, 0, 0, 1, 9, 5, 0, 0, 0], [0, 9, 8, 0, 0, 0, 0, 6, 0], [8, 0, 0, 0, 6, 0, 0, 0, 3], [4, 0, 0, 8, 0, 3, 0, 0, 1], [7, 0, 0, 0, 2, 0, 0, 0, 6], [0, 6, 0, 0, 0, 0, 2, 8, 0], [0, 0, 0, 4, 1, 9, 0, 0, 5], [0, 0, 0, 0, 8, 0, 0, 7, 9]]
        """

        prompt2 = """
        Sen dünyanın en hassas Sudoku Optik Karakter Tanıma (OCR) motorusun.
        Görevin, sana verilen ve dijital olarak yeniden oluşturulmuş Sudoku ızgarasını analiz edip 9x9'luk JSON matrisini çıkarmaktır.

        GÖRSEL KILAVUZ VE KOORDİNAT SİSTEMİ:
        Bu görüntü, hatasız okuma yapman için özel renk kodlarıyla hazırlanmıştır. Hizalama için sadece bu renkleri referans al:

        1. KALIN MAVİ ÇİZGİLER (Blue Lines): Bunlar tahtayı 9 adet "3x3 Ana Blok" bölgesine ayırır. Tahtanın ana iskeleti budur.
        2. İNCE KIRMIZI ÇİZGİLER (Red Lines): Bunlar her satır ve sütundaki tekil hücreleri ayırır.
        3. RAKAMLAR: Hücrelerin tam ortasına yerleştirilmiş SİYAH renkteki karakterlerdir.

        ANALİZ ADIMLARI:
        1.  Sol üstten başla, sağ alta doğru satır satır ilerle (R1'den R9'a).
        2.  Her satırda, KALIN MAVİ ve İNCE KIRMIZI çizgilerin oluşturduğu kutucukları say.
        3.  Her kutucuğun TAM ORTASINA bak:
            - Siyah bir rakam görüyorsan, o değeri al.
            - Hücre boşsa veya sadece beyazlık varsa, değeri 0 (sıfır) olarak al.
        4.  "1" rakamı bazen ince bir çizgi gibi görünebilir, "7" rakamı eğik olabilir; karakterleri şekillerine göre dikkatlice tanı.
        5.  Konumlandırma Hatası (Shift) yapma. Mavi çizgiler senin emniyet kilidindir; her 3 hücrede bir mavi çizgi geçtiğini teyit et ve ayrıca kırmızı çizgileri de kontrol et.

        ÇIKTI FORMATI:
        - Sadece ve sadece 9x9'luk bir JSON listesi (array of arrays) döndür.
        - Markdown (```json ... ```) kullanma.
        - Başka hiçbir açıklama, giriş veya sonuç cümlesi yazma. Sadece ham veri.

        ÖRNEK ÇIKTI:
        [[5, 3, 0, 0, 7, 0, 0, 0, 0], [6, 0, 0, 1, 9, 5, 0, 0, 0], ... , [0, 0, 0, 0, 8, 0, 0, 7, 9]]        
        """

        prompt_english = """
        You are a high-precision Sudoku OCR (Optical Character Recognition) engine.
        Your task is to analyze the provided Sudoku image and convert it into a 9x9 JSON matrix.

        ### VISUAL GUIDE (STRICT ALIGNMENT RULES)
        The image has been digitally reconstructed with a specific color-coded grid to help you align numbers perfectly. You MUST use these colors as your coordinate system:
        1. **THICK BLUE LINES:** These define the boundaries of the nine 3x3 sub-grids (blocks). Use them as "anchors" to verify you are in the correct sector.
        2. **THIN RED LINES:** These define the individual cells within rows and columns.
        3. **BLACK DIGITS:** The numbers are centered within these red/blue boxes.

        ### CRITICAL INSTRUCTIONS
        - **Scanning Order:** Read from Top-Left (Row 1, Col 1) to Bottom-Right (Row 9, Col 9).
        - **Empty Cells:** If a cell defined by red/blue lines contains no black number, represent it as `0` (integer zero).
        - **Alignment Check:** Do not guess. Trust the red/blue grid lines absolutely. If a number is slightly off-center but inside a box, it belongs to that box.
        - **Digit '1' vs Line:** Be careful not to confuse the vertical red grid lines with the digit "1". Only recognize clearly distinct black digits.

        ### OUTPUT FORMAT
        - Return ONLY a raw JSON array of arrays (9x9).
        - No markdown formatting (no ```json blocks).
        - No introductory text or explanations.

        ### EXAMPLE OUTPUT
        [[5, 3, 0, 0, 7, 0, 0, 0, 0], [6, 0, 0, 1, 9, 5, 0, 0, 0], ... ]
        """
                # 4. API'ye isteği gönder (Yeni kütüphane formatı)
        # --- AYARLAR (THE GAME CHANGER) ---
        generation_config = {
            "temperature": 0.0,      # Yaratıcılığı kısıp kesinliği artırıyoruz (0.0 - 0.1 ideal)
            "top_p": 0.1,
            "top_k": 64,
            "max_output_tokens": 8192,
            "response_mime_type": "application/json",  # <--- İŞTE BU! Modeli JSON vermeye zorlar.
        }
        model = genai.GenerativeModel(model_name="gemini-2.5-flash")
        response = model.generate_content(contents=[prompt_english,img], generation_config=generation_config) # type: ignore

        # 5. Cevabı oku
        cevap_text = response.text.strip().replace("```json", "").replace("```", "")
        
        print("API Cevabı alındı:")
        print(cevap_text)
        
        bulmaca_matrisi = json.loads(cevap_text) 

        # 6. Gelen matrisi arayüzdeki kutulara doldur
        temizle_butonuna_basildi() 
        for i in range(9):
            for j in range(9):
                rakam = bulmaca_matrisi[i][j]
                if rakam != 0:
                    kutu_girdileri[i][j].insert(0, str(rakam))
        
        messagebox.showinfo("Başarılı", "Fotoğraf okundu ve tahtaya yüklendi!")

    except Exception as e:
        print(f"API Hatası: {e}")
        messagebox.showerror("API Hatası", f"Fotoğraf işlenemedi. Hata: {e}\n\nAPI anahtarınızı kontrol edin veya internet bağlantınızı doğrulayın.")


# --- BUTONLARI EKLE (Aynı kaldı) ---
buton_frame = tk.Frame(window)
buton_frame.pack(pady=10)

foto_butonu = tk.Button(buton_frame, text="Fotoğraf Yükle", font=('Arial', 14), bg="blue", fg="white", command=fotograf_yukle_basildi)
foto_butonu.pack(side=tk.LEFT, padx=10)

çöz_butonu = tk.Button(buton_frame, text="ÇÖZ!", font=('Arial', 14), bg="green", fg="white", command=çöz_butonuna_basildi)
çöz_butonu.pack(side=tk.LEFT, padx=10)

temizle_butonu = tk.Button(buton_frame, text="Temizle", font=('Arial', 14), bg="red", fg="white", command=temizle_butonuna_basildi)
temizle_butonu.pack(side=tk.LEFT, padx=10)


# --- PENCEREYİ AÇ VE BEKLET (Aynı kaldı) ---
window.mainloop()