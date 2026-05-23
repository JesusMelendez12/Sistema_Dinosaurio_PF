import cv2
import numpy as np
import time
import pyautogui
from captura import capturar_pantalla
# ------------------------------------------------------------------  
def crear_roi_obstaculos(caja_salto, ancho_frame, alto_frame):
    if caja_salto is None:
        return None
    
    x,y,w,h = caja_salto
    
    # ... a la derecha del dino
    margen_x = 10
    #margen_arriba = 10
    #margen_abajo = 20
    
    # recortar ROI de arriba y de abaho
    recorte_arriba = int(h * 0.25)
    recorte_abajo = int(h * 0.10)
    
    roi_x = x + w + margen_x
    roi_y = y + recorte_arriba
    
    roi_w = 450
    roi_h = h - recorte_arriba - recorte_abajo
    
    if roi_x + roi_w > ancho_frame:
        roi_w = ancho_frame - roi_x
    
    if roi_y + roi_h > alto_frame:
        roi_h = alto_frame - roi_y
    
    return roi_x, roi_y, roi_w, roi_h

# ------------------------------------------------------------------  
def obtener_caja_salto(mascara_limpia):
    contornos, _ = cv2.findContours(mascara_limpia, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    candidatos = []
    
    for contorno in contornos:
        area = cv2.contourArea(contorno)
        
        if area < 500:
            continue
        x, y, w, h = cv2.boundingRect(contorno)
    
    # descartar lineas horizontales largas
        if h == 0:
            continue
        
        if w > 4 * h:
            continue
        
        # descartar objetos muy pequeños
        if w < 20 or h < 30:
            continue

        candidatos.append((x,y,w,h,area))
    
    if len(candidatos) == 0:
        return None

    # elegimos candidato con mayor area
    x, y, w, h, area = max(candidatos,key=lambda c: c[4])
    
    # reducir un poco el acnho de la caja
    recorte_lateral = int(w * 0.05) # 10% de cada lado
    
    x = x + recorte_lateral
    w = w - 2 * recorte_lateral
    
    return(x,y,w,h)
# ------------------------------------------------------------------ 

def calibrar_salto(num_frames = 30, umbral = 20):
    
    # capturar frame base
    frame_base = capturar_pantalla()
    
    # presiona up
    print("Saltando...")
    pyautogui.press("up")
    
    # [] para capturar algunos frames del salto
    # y ubicar al dino
    frames_salto = []
    
    for i in range(num_frames):
        frame = capturar_pantalla()
        frames_salto.append(frame)
        time.sleep(0.001)
        
    gris_base = cv2.cvtColor(frame_base, cv2.COLOR_BGR2GRAY)
    mascara_acumulada = None
    
    # acumular movimiento
    for frame in frames_salto:
        gris_salto = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        diferencia = cv2.absdiff(gris_base, gris_salto)  
        _, mascara = cv2.threshold(diferencia, umbral, 255, cv2.THRESH_BINARY)
        if mascara_acumulada is None:
            mascara_acumulada = mascara.copy()
        else:
            mascara_acumulada = cv2.bitwise_or(mascara_acumulada, mascara)
            
# limpieza morfologica de la mmascara acumulada
    kernel = np.ones((5, 5), np.uint8)
    mascara_limpia = cv2.morphologyEx(mascara_acumulada, cv2.MORPH_OPEN, kernel)
    mascara_limpia = cv2.dilate(mascara_limpia, kernel, iterations=2)
        
    # funcion para detectar caja de salto
    caja_salto = obtener_caja_salto(mascara_limpia)
    
    return caja_salto, mascara_limpia, frame_base

# ------------------------------------------------------------------ 
