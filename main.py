# Dosya: main.py
# Gerekli kütüphane: pip install python-sat
from pysat.solvers import Solver
from pysat.formula import CNF
import time

# --- ÇEVİRMEN FONKSİYONLARI (Bunlar lazım) ---
def çevirmen(i, j, n):
    """(satır, sütun, rakam) 3'lüsünü 1-729 arası tek bir sayıya çevirir."""
    # i, j, n (1-9 arası olmalı)
    return (i - 1) * 81 + (j - 1) * 9 + (n - 1) + 1

def ters_çevirmen(sayi):
    """1-729 arası bir sayıyı (satır, sütun, rakam) 3'lüsüne geri çevirir."""
    sayi -= 1
    i = (sayi // 81) + 1
    j = ((sayi % 81) // 9) + 1
    n = (sayi % 9) + 1
    return (i, j, n)

# --- ANA BEYİN KODUNU FONKSİYON İÇİNE ALIYORUZ ---
def sudoku_çözücü(bulmaca_matrisi):
    """
    Verilen bir 9x9 matrisi alır, SAT ile çözer
    ve ÇÖZÜM TAHTASINI (veya None) döndürür.
    """
    
    print("Sudoku mantık (CNF) formüllerine dönüştürülüyor...")
    formuller = CNF()

    # --- KURAL 1, 2, 3, 4, 5 ---
    
    # KURAL 1: Her hücrede TAM OLARAK BİR sayı olmalı.
    for i in range(1, 10): # 1'den 9'a satırlar
        for j in range(1, 10): # 1'den 9'a sütunlar
            
            # 1a: En az bir sayı olmalı (p(i,j,1) VEYA p(i,j,2) ... VEYA p(i,j,9))
            en_az_bir_kuralı = [çevirmen(i, j, n) for n in range(1, 10)]
            formuller.append(en_az_bir_kuralı)
            
            # 1b: En fazla bir sayı olmalı (¬p(i,j,n1) VEYA ¬p(i,j,n2))
            for n1 in range(1, 10):
                for n2 in range(n1 + 1, 10):
                    formuller.append([ -çevirmen(i, j, n1), -çevirmen(i, j, n2) ])

    # KURAL 2: Her satırda her sayı TAM OLARAK BİR kez olmalı.
    for i in range(1, 10): # Her satır
        for n in range(1, 10): # Her rakam
            
            # 2a: En az bir kez olmalı (p(i,1,n) VEYA p(i,2,n) ... VEYA p(i,9,n))
            en_az_bir_kuralı = [çevirmen(i, j, n) for j in range(1, 10)]
            formuller.append(en_az_bir_kuralı)
            
            # 2b: En fazla bir kez olmalı (¬p(i,j1,n) VEYA ¬p(i,j2,n))
            for j1 in range(1, 10):
                for j2 in range(j1 + 1, 10):
                    formuller.append([ -çevirmen(i, j1, n), -çevirmen(i, j2, n) ])

    # KURAL 3: Her sütunda her sayı TAM OLARAK BİR kez olmalı.
    for j in range(1, 10): # Her sütun
        for n in range(1, 10): # Her rakam
            
            # 3a: En az bir kez olmalı (p(1,j,n) VEYA p(2,j,n) ... VEYA p(9,j,n))
            en_az_bir_kuralı = [çevirmen(i, j, n) for i in range(1, 10)]
            formuller.append(en_az_bir_kuralı)
            
            # 3b: En fazla bir kez olmalı (¬p(i1,j,n) VEYA ¬p(i2,j,n))
            for i1 in range(1, 10):
                for i2 in range(i1 + 1, 10):
                    formuller.append([ -çevirmen(i1, j, n), -çevirmen(i2, j, n) ])

    # KURAL 4: Her 3x3 kutuda her sayı TAM OLARAK BİR kez olmalı.
    for n in range(1, 10): # Her rakam
        for kutu_satir in range(0, 9, 3): # 0, 3, 6 (Kutu başlangıç satırları)
            for kutu_sutun in range(0, 9, 3): # 0, 3, 6 (Kutu başlangıç sütunları)
                
                hucreler = []
                for i_offset in range(3):
                    for j_offset in range(3):
                        i = kutu_satir + i_offset + 1
                        j = kutu_sutun + j_offset + 1
                        hucreler.append((i, j))
                
                # 4a: En az bir kez olmalı
                en_az_bir_kuralı = [çevirmen(i, j, n) for (i, j) in hucreler]
                formuller.append(en_az_bir_kuralı)
                
                # 4b: En fazla bir kez olmalı
                for c1 in range(len(hucreler)):
                    for c2 in range(c1 + 1, len(hucreler)):
                        i1, j1 = hucreler[c1]
                        i2, j2 = hucreler[c2]
                        formuller.append([ -çevirmen(i1, j1, n), -çevirmen(i2, j2, n) ])

    # KURAL 5: Başlangıçtaki bulmacayı kurallara ekle.
    for i in range(1, 10):
        for j in range(1, 10):
            rakam = bulmaca_matrisi[i-1][j-1] # matris 0-indexli
            if rakam != 0: # Boş değilse
                formuller.append([ çevirmen(i, j, rakam) ])

    print(f"Toplam {len(formuller.clauses)} adet mantık kuralı oluşturuldu.")
    print("SAT Çözücü başlatılıyor...")
    
    çözümler_listesi = []
    with Solver(name='g3', bootstrap_with=formuller.clauses) as solver:
        # Hoca tüm çözümleri istedi ama GUI için sadece 1 tane yeterli.
        # Biz de 'break' koyarak sadece ilkini bulup hızlanıyoruz.
        for model in solver.enum_models():
            çözümler_listesi.append(model)
            break 

    if len(çözümler_listesi) == 0:
        print("Çözüm bulunamadı.")
        return None # Çözüm yoksa None döndür
    else:
        print(f"Toplam 1 adet çözüm bulundu! (GUI için ilk çözüm alındı)")
        
        # Çözümü 9x9 tahtaya dönüştürüp onu döndürelim
        çözülmüş_tahta = [[0 for _ in range(9)] for _ in range(9)]
        model = çözümler_listesi[0]
        for literal in model:
            if literal > 0:
                i, j, n = ters_çevirmen(literal)
                çözülmüş_tahta[i-1][j-1] = n
        
        return çözülmüş_tahta # Çözülmüş tahtayı GUI'ye yolluyoruz


# --- BU KISIM TEST İÇİN ---
# Bu dosya 'main.py' olarak TEK BAŞINA çalıştırılırsa,
# aşağıdaki kodu çalıştır (GUI'den çağrılmazsa)
if __name__ == "__main__":
    
    print("main.py dosyası test amaçlı direkt çalıştırıldı...")
    
    # Test bulmacası
    test_bulmaca = [
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9]
    ]
    
    başlangıç_zamanı = time.time()
    çözüm = sudoku_çözücü(test_bulmaca)
    bitiş_zamanı = time.time()
    
    print(f"Test çözümü {bitiş_zamanı - başlangıç_zamanı:.4f} saniye sürdü.")
    
    if çözüm:
        print("Test Çözümü:")
        for satir in çözüm:
            print(satir)
    else:
        print("Test bulmacası çözülemedi.")