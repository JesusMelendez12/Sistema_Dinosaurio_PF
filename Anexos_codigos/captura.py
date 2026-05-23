import cv2
import numpy as np
import mss

sct = mss.mss()

def capturar_pantalla():
       
    monitor = sct.monitors[1]
    captura = sct.grab(monitor)
    
    frame = np.array(captura)
    
    # mss entrega en BGRA, opencv usa BGR
    frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
    
    # devuelve el frame de la pantalla [BGR]
    return frame
    
    