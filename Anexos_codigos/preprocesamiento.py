import cv2

# ------------------------------------------------------------------
def binarizar_roi(roi, umbral=100, modo="auto"):
    gris = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)

    # determinar escena
    if modo == "auto":
        promedio = gris.mean()

        if promedio > 127:
            tipo = cv2.THRESH_BINARY_INV
            modo_detectado = "dia"
        else:
            tipo = cv2.THRESH_BINARY
            modo_detectado = "noche"

    elif modo == "dia":
        tipo = cv2.THRESH_BINARY_INV
        modo_detectado = "dia"

    else:
        tipo = cv2.THRESH_BINARY
        modo_detectado = "noche"

    _, binaria = cv2.threshold(gris, umbral, 255, tipo)

    return gris, binaria, modo_detectado

# ------------------------------------------------------------------