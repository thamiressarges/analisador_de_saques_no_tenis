import cv2
import numpy as np
import os
import pickle

os.makedirs('landmarks', exist_ok=True)

filename = "kyrgios_1"
cap = cv2.VideoCapture(f'serves/{filename}.mp4')

intervalo_baixo = np.array([30, 50, 166])
intervalo_alto = np.array([40, 200, 255])
list_balls = []

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    mascara = cv2.inRange(hsv, intervalo_baixo, intervalo_alto)
    contornos, _ = cv2.findContours(mascara, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

    counts = []

    for contorno in contornos:
        (x, y), raio = cv2.minEnclosingCircle(contorno)
        centro = (int(x), int(y))
        raio = int(raio)

        if raio > 5 and y < 0.5 * frame.shape[0]:
            cv2.circle(frame, centro, raio, (0, 255, 0), 2)
            counts.append(centro)

    list_balls.append(counts)

    cv2.imshow('Detecção da Bolinha de Tênis', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

with open(f'landmarks/ball_{filename}.pickle', 'wb') as f:
    pickle.dump(list_balls, f)

cap.release()
cv2.destroyAllWindows()