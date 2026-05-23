import cv2
import pyautogui
import time
import numpy as np
from captura import capturar_pantalla
from calibracion import calibrar_salto, crear_roi_obstaculos
from preprocesamiento import binarizar_roi
from visualizacion import crear_panel_vertical
from deteccion import detectar_obstaculos_roi, obstaculo_mas_cercano, clasificar_obstaculo


# ------------------------------------------------------------------
def main():
    #cv2.namedWindow("Captura", cv2.WINDOW_NORMAL)
    #cv2.resizeWindow("Captura", 700, 500)
    
    print("Tienes 2 segundos para hacer clic en la ventana del juego...")
    time.sleep(2)
    # iniciar juego
    print("Iniciando juego...")
    pyautogui.press("up")
    # esperar animacion inicial
    print("Esperando animaciom...")
    time.sleep(2.0)
    
    # ------- calibracion ---------
    
    # se toma un frame luego de las animaciones y de haber
    # comenzado el juego, se toma un frame base para comparacion
    
    # [funcion para calibrar (con salto)]
    # se realiza un salto y se ubica con mascara
    # el movimiento vertical del salto
    caja_salto, mascara_limpia, frame_base = calibrar_salto(num_frames=30,umbral=20)
    
    frame_resultado = frame_base.copy()

    if caja_salto is not None:
        x, y, w, h = caja_salto
            
        cv2.rectangle(frame_resultado,(x, y),(x + w, y + h),(255, 0, 0),2)
    
    alto_frame, ancho_frame = frame_base.shape[:2]
    
    # obtener ROI [calibracion]
    roi = crear_roi_obstaculos(caja_salto,ancho_frame,alto_frame)
    # verificar ROI
    if roi is None:
        print("No se pudo crear la ROI...")
        return
    
    # ------ [ control de salto y agache ] -------
    tiempo_ultimo_salto=0
    cooldown_salto=0.0
    # mas umbral = mas distancia
    umbral_salto=110
    
    tiempo_ultimo_agachado = 0
    cooldown_agachado = 0.1
    # distancia
    umbral_agachado = 130
    duracion_agachado = 0.25
    
    # ---------------------------------------------
    
    # definir tamaño de ventana [visualizacion]
    # ventana para mostrar el sistema
    cv2.namedWindow("dino-sistema", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("dino-sistema", 900, 650)
    
    # ciclo de juego (ya con area de dino y ROI)
    while True:
        frame_actual = capturar_pantalla()
        frame_resultado = frame_actual.copy()
            
        # dibujar caja de salto (azul)
        if caja_salto is not None:
            x,y,w,h = caja_salto
            cv2.rectangle(frame_resultado,(x,y),(x+w,y+h),(255,0,0),2)
            
        # dibujar ROI y procesarla
        if roi is not None:
            x_roi, y_roi, w_roi, h_roi = roi
                
            cv2.rectangle(frame_resultado,(x_roi,y_roi),(x_roi+w_roi, y_roi+h_roi),(0,255,0),2)
            
            roi_frame = frame_actual[y_roi:y_roi + h_roi, x_roi:x_roi + w_roi]
                
            gris_roi, binaria_roi, modo_detectado = binarizar_roi(roi_frame,umbral=100,modo="auto")
        
        # detectar obstaculos
            cajas_obstaculos = detectar_obstaculos_roi(binaria_roi, area_minima=80)
            
            obstaculo_cercano, distancia = obstaculo_mas_cercano(cajas_obstaculos, roi, caja_salto)
            
            tipo_obstaculo, distancia_base = clasificar_obstaculo(obstaculo_cercano,roi)
            
            # ---- [ definir accion ] -----
            accion = "NADA"
            tiempo_actual = time.time()
            
            if distancia is not None and tipo_obstaculo is not None:
                if tipo_obstaculo == "cactus" and distancia < umbral_salto:
                    accion = "SALTAR"
                    
                    if tiempo_actual - tiempo_ultimo_salto > cooldown_salto:
                        pyautogui.press("up")
                        tiempo_ultimo_salto = tiempo_actual
                
                elif tipo_obstaculo == "pterodactilo" and distancia < umbral_agachado:
                    accion = "AGACHARSE"
                    
                    if tiempo_actual - tiempo_ultimo_agachado > cooldown_agachado:
                        pyautogui.keyDown("down")
                        time.sleep(duracion_agachado)
                        pyautogui.keyUp("down")
                    
                    tiempo_ultimo_agachado  = tiempo_actual
                
            # visualizacion general:
            
            # ------- [ dibujar cajas obstaculos ] -------
            for x, y, w, h in cajas_obstaculos:
                x_global = x_roi + x
                y_global = y_roi + y

                cv2.rectangle(frame_resultado,(x_global, y_global),
                (x_global + w, y_global + h),
                (0, 0, 255),
                2
                )
            
            if obstaculo_cercano is not None:
                x,y,w,h = obstaculo_cercano
                
                cv2.rectangle(frame_resultado,(x,y), (x+w, y+h),(0,255,255),2)
                
                cv2.putText(frame_resultado, f"Dist: {distancia}px",(x,y-10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                            (0,255,255), 2
                            )
                cv2.putText(frame_resultado,f"Tipo: {tipo_obstaculo}",(x,y+h+20),cv2.FONT_HERSHEY_SIMPLEX,0.6,(0,255,255),2)
                
                cv2.putText(frame_resultado,f"Base: {distancia_base}",(x, y + h + 40),
                cv2.FONT_HERSHEY_SIMPLEX,0.6,(0, 255, 255),2)
                
                cv2.putText(frame_resultado,f"Accion: {accion}",(30,40),
                cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0,255,255),2)
                
                cv2.putText(frame_resultado,f"Modo: {modo_detectado}",(30, 80),
                cv2.FONT_HERSHEY_SIMPLEX,1.0,(0, 255, 255),2)
                
        # [Visualizacion]    
        # crear panel de visualizacion
        ancho_p = 900
        alto_sup = 400
        alto_inf = 250
        panel = crear_panel_vertical(frame_resultado,binaria_roi,ancho_p,alto_sup,alto_inf)

        cv2.imshow("dino-sistema", panel)
            
        tecla = cv2.waitKey(1) & 0xFF
        if tecla == ord("q"):
            break
    
    cv2.destroyAllWindows()
        
    
    """ print("frames durante el salto:", len(frames_salto))
    
    cv2.imshow("frame base", frame_base)
    indice_medio = len(frames_salto) // 2
    cv2.imshow("Frame salto", frames_salto[indice_medio]) """

if __name__ == "__main__":
    main()
# main()




          