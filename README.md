# 🧩 Sudoku SAT Solver & Gemini AI Vision

This project is an advanced Python application that uses mathematical **Boolean Satisfiability (SAT)** logic to solve Sudoku puzzles and the **Google Gemini 2.5 Flash** AI model to read (OCR) puzzle images.

The application processes blurry or skewed Sudoku photos taken from a camera or file, digitizes them with AI, and solves them in milliseconds.

## 🚀 Features

* **⚡ SAT-Based Solver:** Instead of traditional backtracking, it solves Sudoku by converting rules into CNF (Conjunctive Normal Form) logic propositions using the `python-sat` library. It solves even the hardest puzzles instantly.
* **🤖 AI-Powered OCR:** Uses Google's **Gemini 2.5 Flash** model instead of traditional OCR methods to recognize digits in the image.
* **📷 Advanced Image Processing:** Powered by `opencv-python`:
* Perspective Warp (Correction).
* Noise cleaning and Adaptive Thresholding.
* Cell-based extraction and visual enhancement.


* **🖥️ Graphical Interface:** User-friendly interface developed with `tkinter`.

## 🛠️ Installation

Follow the steps below to run the project in your local environment.

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/sudoku-sat-gemini.git
cd sudoku-sat-gemini

```

### 2. Create a Virtual Environment (Recommended)

Create a virtual environment to avoid dependency conflicts:

```bash
python -m venv venv
# For Windows:
venv\Scripts\activate
# For Mac/Linux:
source venv/bin/activate

```

### 3. Install Libraries

All necessary packages for the project are listed in the `requirements.txt` file. To install them:

```bash
pip install -r requirements.txt

```

This command will install `google-generativeai`, `opencv-python`, `python-sat`, `numpy`, `pillow`, and other necessary dependencies.

## 🔑 API Key Configuration

This project uses the Google Gemini API to process images.

1. Get a free API key from [Google AI Studio](https://aistudio.google.com/).
2. Create a file named `.env` in the project folder.
3. Add your key as follows:

```env
GOOGLE_API_KEY=.....

```

## ▶️ Usage

Run the `gui.py` file from the terminal to start the application:

```bash
python gui.py

```

1. **Load Photo:** Click the "Fotoğraf Yükle" (Load Photo) button to select a Sudoku image.
2. **Processing:** The system cleans the image, detects the grid, and sends it to the Gemini API.
3. **Solution:** Once the digits appear on the screen, click the "ÇÖZ!" (SOLVE!) button. The SAT solver will show the result instantly.

## 📂 Project Structure

* **`main.py` (Logic Engine):** Converts Sudoku rules (row, column, 3x3 box) into mathematical SAT formulas and solves them with the `g3` solver.
* **`gui.py` (Interface):** Manages the user interface and provides the Google GenAI API connection.
* **`image_processor.py` (Image Processing):** Processes the image using OpenCV to bring it to a clarity that the AI can read.
* **`requirements.txt`:** Contains project dependencies.

## 🧠 How It Works?

1. **Image Processing:** The uploaded photo is converted to grayscale, edges are found, and perspective error is corrected to obtain a "bird's-eye" view.
2. **Cell Isolation:** 81 cells are cut and cleaned one by one.
3. **Gemini Vision:** The cleaned and reconstructed grid image is sent to the Gemini model. The model converts the image into a JSON matrix.
4. **SAT Solver:** The matrix is transmitted to `main.py`. The single combination that is logically "True" among millions of possibilities for the missing numbers is found in seconds.

---

**License:** MIT License

---

## 👥 Team / Contributors

This project was prepared by the following developers:

* **Emir Güçlü** - *Algorithm and Backend Development* - [GitHub Profile](https://github.com/emir-guclu)
* **Ömer Burak Fıstıkçı** - *Interface (GUI) and Image Processing* - [GitHub Profile](https://github.com/burakfstkc)





## Türkçe
# 🧩 Sudoku SAT Solver & Gemini AI Vision

Bu proje, Sudoku bulmacalarını çözmek için matematiksel **Boolean Satisfiability (SAT)** mantığını kullanan ve bulmaca görüntülerini **Google Gemini 2.5 Flash** yapay zeka modeli ile okuyan (OCR) gelişmiş bir Python uygulamasıdır.

Uygulama, kameradan veya dosyadan alınan bulanık/eğik Sudoku fotoğraflarını işler, yapay zeka ile dijitalleştirir ve milisaniyeler içinde çözer.

## 🚀 Özellikler

* 
**⚡ SAT Tabanlı Çözüm:** Klasik "deneme-yanılma" (backtracking) yerine, Sudoku kurallarını `python-sat`  kütüphanesi ile CNF (Conjunctive Normal Form) mantık önermelerine dönüştürerek çözer. Çok zor bulmacaları bile anında çözer.


* 
**🤖 Yapay Zeka Destekli OCR:** Görüntüdeki rakamları tanımak için geleneksel OCR yerine Google'ın **Gemini 2.5 Flash**  modelini kullanır.


* 
**📷 Gelişmiş Görüntü İşleme:** `opencv-python`  kullanılarak:


* Perspektif düzeltme (Perspective Warp).
* Gürültü temizleme ve adaptif eşikleme (Adaptive Threshold).
* Hücre bazlı ayrıştırma ve görsel iyileştirme.


* **🖥️ Grafik Arayüz:** `tkinter` ile geliştirilmiş kullanıcı dostu arayüz.

## 🛠️ Kurulum

Projeyi yerel ortamınızda çalıştırmak için aşağıdaki adımları izleyin.

### 1. Depoyu Klonlayın

```bash
git clone https://github.com/KULLANICI_ADINIZ/sudoku-sat-gemini.git
cd sudoku-sat-gemini

```

### 2. Sanal Ortam Oluşturun (Önerilen)

Bağımlılıkların karışmaması için bir sanal ortam oluşturun:

```bash
python -m venv venv
# Windows için:
venv\Scripts\activate
# Mac/Linux için:
source venv/bin/activate

```

### 3. Kütüphaneleri Yükleyin

Projenin çalışması için gerekli tüm paketler `requirements.txt` dosyasında listelenmiştir. Yüklemek için:

```bash
pip install -r requirements.txt

```

Bu komut `google-generativeai`, `opencv-python`, `python-sat`, `numpy`, `pillow` ve diğer gerekli bağımlılıkları yükleyecektir.

## 🔑 API Anahtarı Konfigürasyonu

Bu proje görselleri işlemek için Google Gemini API kullanır.

1. [Google AI Studio](https://aistudio.google.com/) adresinden ücretsiz bir API anahtarı alın.
2. Proje klasöründe `.env` adında bir dosya oluşturun.
3. Anahtarınızı aşağıdaki gibi ekleyin:

```env
GOOGLE_API_KEY=.....

```

## ▶️ Kullanım

Uygulamayı başlatmak için terminalden `gui.py` dosyasını çalıştırın:

```bash
python gui.py

```

1. **Fotoğraf Yükle:** "Fotoğraf Yükle" butonuna basarak bir Sudoku görseli seçin.
2. **İşleme:** Sistem görüntüyü temizler, ızgarayı bulur ve Gemini API'ye gönderir.
3. **Çözüm:** Rakamlar ekrana geldikten sonra "ÇÖZ!" butonuna basın. SAT çözücü sonucu anında gösterecektir.

## 📂 Proje Yapısı

* **`main.py` (Mantık Motoru):** Sudoku kurallarını (satır, sütun, 3x3 kutu) matematiksel SAT formüllerine çevirir ve `g3` solver'ı ile çözer.
* **`gui.py` (Arayüz):** Kullanıcı arayüzünü yönetir ve Google GenAI API bağlantısını sağlar.
* **`image_processor.py` (Görüntü İşleme):** OpenCV ile görüntüyü işleyip yapay zekanın okuyabileceği netliğe getirir.
* 
**`requirements.txt`:** Proje bağımlılıklarını içerir.



## 🧠 Nasıl Çalışır?

1. **Görüntü İşleme:** Yüklenen fotoğraf gri tona çevrilir, kenarları bulunur ve perspektif hatası düzeltilerek "kuş bakışı" bir görüntü elde edilir.
2. **Hücre İzolasyonu:** 81 adet hücre tek tek kesilip temizlenir.
3. **Gemini Vision:** Temizlenmiş ve yeniden oluşturulmuş ızgara görüntüsü Gemini modeline gönderilir. Model, görseli JSON matrisine dönüştürür.
4. **SAT Solver:** Matris `main.py`'ye iletilir. Eksik sayılar için milyonlarca olasılık arasından mantıksal olarak "doğru" (True) olan tek kombinasyon saniyeler içinde bulunur.

---

**Lisans:** MIT License

---

## 👥 Ekip / Katkıda Bulunanlar

Bu proje aşağıdaki geliştiriciler tarafından hazırlanmıştır:

* **Emir Güçlü** - *Algoritma ve Backend Geliştirme* - [GitHub Profilin](https://github.com/emir-guclu)
* **Ömer Burak Fıstıkçı** - *Arayüz (GUI) ve Görüntü İşleme* - [GitHub Profili](https://github.com/burakfstkc)
