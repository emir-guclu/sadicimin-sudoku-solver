import cv2
import numpy as np
from PIL import Image
from pathlib import Path

# --- 1. PREPROCESSING & PERSPECTIVE WARP ---
def order_points(pts):
    rect = np.zeros((4, 2), dtype="float32")
    s = pts.sum(axis=1)
    rect[0] = pts[np.argmin(s)]
    rect[2] = pts[np.argmax(s)]
    diff = np.diff(pts, axis=1)
    rect[1] = pts[np.argmin(diff)]
    rect[3] = pts[np.argmax(diff)]
    return rect

def four_point_transform(image, pts):
    rect = order_points(pts)
    (tl, tr, br, bl) = rect
    widthA = np.sqrt(((br[0] - bl[0]) ** 2) + ((br[1] - bl[1]) ** 2))
    widthB = np.sqrt(((tr[0] - tl[0]) ** 2) + ((tr[1] - tl[1]) ** 2))
    maxWidth = max(int(widthA), int(widthB))
    heightA = np.sqrt(((tr[0] - br[0]) ** 2) + ((tr[1] - br[1]) ** 2))
    heightB = np.sqrt(((tl[0] - bl[0]) ** 2) + ((tl[1] - bl[1]) ** 2))
    maxHeight = max(int(heightA), int(heightB))
    dst = np.array([[0, 0], [maxWidth - 1, 0], [maxWidth - 1, maxHeight - 1], [0, maxHeight - 1]], dtype="float32")
    M = cv2.getPerspectiveTransform(rect, dst)
    return cv2.warpPerspective(image, M, (maxWidth, maxHeight))

def preprocess_sudoku_image(image_path):
    try:
        img = cv2.imread(image_path)
        if img is None: return None
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Çok hafif blur, sadece gürültü için. Sayıları eritmemek için kernel küçük (3,3)
        blur = cv2.GaussianBlur(gray, (3, 3), 0)
        thresh = cv2.adaptiveThreshold(blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 11, 2)
        
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        contours = sorted(contours, key=cv2.contourArea, reverse=True)
        puzzle_contour = None
        for c in contours:
            peri = cv2.arcLength(c, True)
            approx = cv2.approxPolyDP(c, 0.02 * peri, True)
            if len(approx) == 4:
                puzzle_contour = approx
                break
        
        if puzzle_contour is None: return img 
        warped = four_point_transform(img, puzzle_contour.reshape(4, 2))
        return warped
    except Exception as e:
        print(f"Hata: {e}")
        return None

# --- 2. HÜCRE BAZLI RAKAM ÇIKARMA (LOCAL CELL EXTRACTION) ---
def extract_digit_from_cell(cell_img):
    """
    Tek bir hücre görüntüsünü (örn: 50x50px) alır.
    Kenarlardaki çizgileri temizler.
    Ortadaki rakamı bulur ve döndürür.
    """
    h, w = cell_img.shape
    
    # 1. Kenar Temizliği (Maskeleme)
    # Hücrenin kenarlarında ızgara çizgileri kalmış olabilir.
    # Çizgileri silmek yerine, kenarlardan 5-6 piksel içeriye kadar SİYAH boyuyoruz.
    # Bu işlem rakamı çizgiye yapışık olmaktan kurtarır.
    crop_margin = int(min(h, w) * 0.12) # %12 kenar payı bırak
    
    # Siyah bir maske oluştur, sadece ortası beyaz olsun
    mask = np.zeros_like(cell_img)
    mask[crop_margin:h-crop_margin, crop_margin:w-crop_margin] = 255
    
    # Maskeyi uygula (Kenarlar siyah oldu, çizgi kaldıysa silindi)
    masked_cell = cv2.bitwise_and(cell_img, cell_img, mask=mask)
    
    # 2. Kontur Bul (Sadece bu hücrenin içindekiler)
    contours, _ = cv2.findContours(masked_cell, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    if not contours:
        return None # Boş hücre

    # En büyük nesneyi bul (Bu bizim rakamımızdır)
    c = max(contours, key=cv2.contourArea)
    area = cv2.contourArea(c)
    x, y, cw, ch = cv2.boundingRect(c)
    
    # --- MİNİMUM FİLTRELER ---
    # Sadece tozları elemek için çok küçük bir limit. "1"leri silmez.
    if area < 15: # Çok küçük noktalar gürültüdür
        return None

    # Rakamı al
    digit_roi = masked_cell[y:y+ch, x:x+cw]
    
    return digit_roi

def process_grid_cell_by_cell(warped_image):
    if len(warped_image.shape) == 3:
        gray = cv2.cvtColor(warped_image, cv2.COLOR_BGR2GRAY)
    else:
        gray = warped_image

    # Threshold (Siyah Zemin, Beyaz Yazı)
    thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 11, 2)
    
    H, W = thresh.shape
    step_y = H // 9
    step_x = W // 9
    
    # 9x9 Sonuç Matrisi
    grid_cells = [[np.ones((100, 100), dtype="uint8") * 255 for _ in range(9)] for _ in range(9)]
    
    for row in range(9):
        for col in range(9):
            # Hücre koordinatlarını belirle
            y1 = row * step_y
            y2 = (row + 1) * step_y
            x1 = col * step_x
            x2 = (col + 1) * step_x
            
            # Hücreyi kes
            cell_crop = thresh[y1:y2, x1:x2]
            
            # Hücre içindeki rakamı ayıkla
            digit_roi = extract_digit_from_cell(cell_crop)
            
            if digit_roi is not None:
                # Rakamı Siyah Yap (Bizim çıktımız siyah yazı, beyaz zemin olmalı)
                digit_roi = cv2.bitwise_not(digit_roi)
                
                # --- BOYUTLANDIRMA VE ORTALAMA ---
                h_digit, w_digit = digit_roi.shape
                
                # Maksimum boyut 70px olsun (100px kutuya sığsın)
                max_dim = 70
                if h_digit > max_dim or w_digit > max_dim:
                    scale = max_dim / max(h_digit, w_digit)
                    new_w = int(w_digit * scale)
                    new_h = int(h_digit * scale)
                    # Kaliteli küçültme
                    if new_w > 0 and new_h > 0:
                        digit_roi = cv2.resize(digit_roi, (new_w, new_h), interpolation=cv2.INTER_AREA)
                
                h_final, w_final = digit_roi.shape
                
                # Temiz kutuya yerleştir
                new_cell = np.ones((100, 100), dtype="uint8") * 255
                off_x = (100 - w_final) // 2
                off_y = (100 - h_final) // 2
                
                # Sınır kontrolü
                end_y = min(100, off_y + h_final)
                end_x = min(100, off_x + w_final)
                h_paste = end_y - off_y
                w_paste = end_x - off_x

                if h_paste > 0 and w_paste > 0:
                    new_cell[off_y:end_y, off_x:end_x] = digit_roi[:h_paste, :w_paste]
                    
                    grid_cells[row][col] = new_cell

    return grid_cells

# --- 3. GÖRSELİ OLUŞTURMA ---
def reconstruct_grid_visual(grid_cells):
    board_size = 900
    final_board = np.zeros((board_size, board_size), dtype="uint8")
    
    for r in range(9):
        for c in range(9):
            cell_content = grid_cells[r][c]
            
            # --- ÖZELLİK: BOŞ HÜCRELERE GRİ NOKTA ---
            # Eğer hücre çok beyazsa (boşsa), ortaya silik gri nokta koy.
            # Bu, Gemini'nin boşlukları atlamasını engeller.
            if np.mean(cell_content) > 250: 
                cv2.circle(cell_content, (50, 50), 4, 200, -1)
            
            final_board[r*100:(r+1)*100, c*100:(c+1)*100] = cell_content

    # Renkli Izgara
    final_color = cv2.cvtColor(final_board, cv2.COLOR_GRAY2BGR)
    BLOCK_COLOR = (255, 0, 0) # MAVİ
    CELL_COLOR = (0, 0, 255)  # KIRMIZI
    
    for i in range(10):
        pos = i * 100
        if i % 3 == 0:
            cv2.line(final_color, (0, pos), (900, pos), BLOCK_COLOR, 5)
            cv2.line(final_color, (pos, 0), (pos, 900), BLOCK_COLOR, 5)
        else:
            cv2.line(final_color, (0, pos), (900, pos), CELL_COLOR, 2)
            cv2.line(final_color, (pos, 0), (pos, 900), CELL_COLOR, 2)

    # --- ÖZELLİK: DIŞ ÇERÇEVE VE KOORDİNATLAR ---
    border_size = 60
    new_size = board_size + (border_size * 2)
    canvas = np.ones((new_size, new_size, 3), dtype="uint8") * 255
    
    # Tahtayı ortaya koy
    canvas[border_size:border_size+board_size, border_size:border_size+board_size] = final_color
    
    # Numaraları Yaz (1-9)
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 1.0
    font_color = (0, 0, 0)
    thickness = 2
    
    for i in range(9):
        offset = border_size + (i * 100) + 40
        # Üst Sütun Numaraları
        cv2.putText(canvas, str(i+1), (offset, border_size - 15), font, font_scale, font_color, thickness)
        # Sol Satır Numaraları
        cv2.putText(canvas, str(i+1), (15, offset + 10), font, font_scale, font_color, thickness)

    return Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))

def save_processed_sudoku_image(image_path, final_image):
    try:
        img_name = Path(image_path).name
        main_dir = Path(__file__).resolve().parent
        target_dir = main_dir / "preprocessed_images"
        target_dir.mkdir(exist_ok=True)
        save_path = target_dir / img_name

        final_image.save(save_path)
        print(f"İşlenmiş görüntü bu konuma kaydedildi: {save_path}")
    except Exception as e:
        print(f"Kaydedilirken bir hata oluştu: {e}")

# --- ANA FONKSİYON ---
def get_gemini_ready_image(image_path):
    print(f"İşleniyor: {image_path}")
    warped_cv2 = preprocess_sudoku_image(image_path)
    if warped_cv2 is None: return None
    
    # Yeni Yöntem: Hücre bazlı temizlik
    grid_cells = process_grid_cell_by_cell(warped_cv2)
    final_image = reconstruct_grid_visual(grid_cells)

    save_processed_sudoku_image(image_path,final_image)
    
    return final_image