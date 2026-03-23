import cv2
import mediapipe as mp
import time
from playsound import playsound
import threading

# ---------------- MEDIA PIPE ---------------- #

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

# ---------------- RECURSOS ---------------- #

img_lula = cv2.imread("lula.png")
img_mito = cv2.imread("mito.png")
img_rock = cv2.imread("rock.png")

# Redimensiona para evitar problemas de tela
if img_lula is not None:
    img_lula = cv2.resize(img_lula, (300, 300))
if img_mito is not None:
    img_mito = cv2.resize(img_mito, (300, 300))
if img_rock is not None:
    img_rock = cv2.resize(img_rock, (300, 300))
# ---------------- FUNÇÕES ---------------- #

def estado_dedos(landmarks):
    dedos = []

    # Polegar (assumindo mão direita)
    dedos.append(1 if landmarks[4].x < landmarks[3].x else 0)

    # Dedos restantes
    dedos.append(1 if landmarks[8].y < landmarks[6].y else 0)   # indicador
    dedos.append(1 if landmarks[12].y < landmarks[10].y else 0) # médio
    dedos.append(1 if landmarks[16].y < landmarks[14].y else 0) # anelar
    dedos.append(1 if landmarks[20].y < landmarks[18].y else 0) # mindinho

    return dedos


def reconhecer_gesto(dedos):
    if dedos == [1, 1, 0, 0, 0]:
        return "L"
    elif dedos == [0, 1, 1, 0, 0]:
        return "Paz"
    elif dedos == [0, 1, 0, 0, 0]:
        return "arminha"
    elif dedos == [0, 1, 0, 0, 1]:
        return "rock"
    elif sum(dedos) == 0:
        return "Fechado"
    elif sum(dedos) == 5:
        return "Aberto"
    else:
        return "Outro"


# ---------------- CÂMERA ---------------- #

camera = cv2.VideoCapture(0)

ultimo_gesto = None
ultimo_tempo_som = 0
cooldown = 2  # segundos

print("Pressione 'q' para sair.")

while True:
    sucesso, frame = camera.read()
    if not sucesso:
        print("Erro ao acessar a câmera")
        break

    frame = cv2.flip(frame, 1)
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    resultado = hands.process(frame_rgb)

    gesto = "Nenhum"

    if resultado.multi_hand_landmarks:
        for hand_landmarks in resultado.multi_hand_landmarks:

            mp_draw.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

            dedos = estado_dedos(hand_landmarks.landmark)
            gesto = reconhecer_gesto(dedos)
            print(dedos, gesto)

    # Mostrar texto
    cv2.putText(frame, f"Gesto: {gesto}", (5, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    
    


    # ---------------- AÇÃO DO GESTO ---------------- #

    tempo_atual = time.time()

    if gesto == "L" and img_lula is not None:

        h, w, _ = img_lula.shape
        frame[50:50+h, 50:50+w] = img_lula
        print(frame.shape)
        # Garantir que cabe na tela
        

        # Tocar som com cooldown
        if ultimo_gesto != "L" or (tempo_atual - ultimo_tempo_som > cooldown):
            ultimo_tempo_som = tempo_atual
    
    if gesto == "arminha" and img_mito is not None:

        h, w, _ = img_mito.shape
        frame[50:50+h, 50:50+w] = img_mito
        print(frame.shape)
        # Garantir que cabe na tela
        

        # Tocar som com cooldown
        if ultimo_gesto != "L" or (tempo_atual - ultimo_tempo_som > cooldown):
            ultimo_tempo_som = tempo_atual

    if gesto == "rock" and img_mito is not None:

        h, w, _ = img_rock.shape
        frame[50:50+h, 50:50+w] = img_rock
        print(frame.shape)
        # Garantir que cabe na tela
        

        # Tocar som com cooldown
        if ultimo_gesto != "L" or (tempo_atual - ultimo_tempo_som > cooldown):
            ultimo_tempo_som = tempo_atual

    ultimo_gesto = gesto

    # ---------------- DISPLAY ---------------- #

    cv2.imshow("Reconhecimento de Gestos", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

camera.release()
cv2.destroyAllWindows()