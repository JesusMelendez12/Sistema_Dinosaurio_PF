import cv2
import numpy as np

# ------------------------------------------------------------------

def obstaculo_mas_cercano(cajas_obstaculos, roi, caja_salto):
    
    if caja_salto is None or roi is None:
        return None, None
    
    x_dino, y_dino, w_dino, h_dino = caja_salto
    frente_dino = x_dino + w_dino
    
    x_roi, y_roi, w_roi, h_roi = roi
    
    obstaculo_cercano = None
    distancia_minima = None
    
    for x,y,w,h in cajas_obstaculos:
        x_global = x_roi + x
        y_global = y_roi + y
        
        distancia = x_global - frente_dino
        
        # ignorar objetos por detras o encima de dino
        if distancia <= 0:
            continue
        
        if distancia_minima is None or distancia < distancia_minima:
            distancia_minima = distancia
            obstaculo_cercano = (x_global, y_global, w, h)
            
    return obstaculo_cercano, distancia_minima
        

# ------------------------------------------------------------------

def clasificar_obstaculo(obstaculo_global, roi):

    # clasifica el obstaculo segun su distancia vertical
    # respecto a la ROI (base)

    if obstaculo_global is None or roi is None:
        return None, None

    x_obs, y_obs, w_obs, h_obs = obstaculo_global
    x_roi, y_roi, w_roi, h_roi = roi

    # base de la ROI en coordenadas globales
    base_roi = y_roi + h_roi

    # base del obstáculo en coordenadas globales
    base_obstaculo = y_obs + h_obs

    distancia_base = base_roi - base_obstaculo

    # umbral adaptable al tamaño de la ROI
    umbral_base = int(h_roi * 0.18)

    if distancia_base < umbral_base:
        tipo = "cactus"
    else:
        tipo = "pterodactilo"

    return tipo, distancia_base

# ------------------------------------------------------------------
def detectar_obstaculos_roi(binaria_roi, area_minima=80):
    
    if len(binaria_roi.shape) == 3:
        binaria_roi = cv2.cvtColor(binaria_roi, cv2.COLOR_BGR2GRAY)

    binaria_roi = binaria_roi.astype(np.uint8)
    
    contornos, _ = cv2.findContours(binaria_roi, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    cajas = []
    
    for contorno in contornos:
        area = cv2.contourArea(contorno)
        
        if area < area_minima:
            continue
        
        x,y,w,h = cv2.boundingRect(contorno)
        
        # filtros basicos para ruido
        if w < 5 or h < 10:
            continue
        if w > 120 or h > 120:
            continue
        cajas.append((x,y,w,h))
    
    return cajas
# ------------------------------------------------------------------
        