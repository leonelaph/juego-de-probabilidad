import pygame
import sys
import random
from collections import Counter

# Inicializar Pygame
pygame.init()

# Configuración ventana
ANCHO, ALTO = 900, 650
ventana = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Juego de Probabilidades Dinámico")

# Colores
BLANCO = (255, 255, 255)
NEGRO = (0, 0, 0)
ROJO = (220, 40, 40)
AZUL = (40, 80, 220)
VERDE = (40, 200, 80)
GRIS = (200, 200, 200)
FONDO = (245, 245, 250)
GRIS_OSCURO = (120, 120, 120)

# Fuente
fuente_peq = pygame.font.SysFont(None, 22)
fuente_med = pygame.font.SysFont(None, 28)
fuente_big = pygame.font.SysFont(None, 34)

# Variables del juego
bolas_inicial = ["roja", "roja", "azul", "verde", "verde", "verde"]
bolas = list(bolas_inicial)
historial = []
subjetiva = None
resultado = None
con_reemplazo = True
aciertos_subjetivos = 0

# Posiciones
pos_urna = (ANCHO // 2 - 150, 150)
botones = {
    "roja": pygame.Rect(ANCHO // 2 - 100, 400, 200, 50),
    "azul": pygame.Rect(ANCHO // 2 - 100, 470, 200, 50),
    "verde": pygame.Rect(ANCHO // 2 - 100, 540, 200, 50),
}
btn_toggle_rempl = pygame.Rect(50, 400, 200, 40)
btn_reiniciar = pygame.Rect(50, 460, 200, 40)

# Panel de información
panel_prob = pygame.Rect(650, 150, 200, 150)
panel_aciertos = pygame.Rect(650, 320, 200, 100)
panel_historial = pygame.Rect(650, 440, 200, 150)

# Animación
animando = False
bola_anim = {"color": None, "x": 0, "y": 0, "vx": 0, "vy": 0, "frame": 0}

clock = pygame.time.Clock()

# Funciones auxiliares
def dibujar_texto(s, x, y, fuente=fuente_peq, color=NEGRO, centrado=False):
    texto = fuente.render(s, True, color)
    if centrado:
        ventana.blit(texto, (x - texto.get_width() // 2, y))
    else:
        ventana.blit(texto, (x, y))

def calcular_probabilidades(lista_bolas):
    total = len(lista_bolas)
    if total == 0:
        return {"roja": 0.0, "azul": 0.0, "verde": 0.0}
    counter = Counter(lista_bolas)
    return {"roja": counter["roja"]/total,
            "azul": counter["azul"]/total,
            "verde": counter["verde"]/total}

def dibujar_urna():
    x, y = pos_urna
    # Cuerpo de la urna
    pygame.draw.rect(ventana, GRIS, (x, y, 300, 200), border_radius=10)
    # Abertura superior
    pygame.draw.ellipse(ventana, GRIS_OSCURO, (x + 50, y - 20, 200, 40))
    # Sombra
    pygame.draw.rect(ventana, GRIS_OSCURO, (x, y, 300, 200), 2, border_radius=10)

def dibujar_bola(color, cx, cy, size=30):
    col = ROJO if color=="roja" else (AZUL if color=="azul" else VERDE)
    pygame.draw.circle(ventana, col, (cx, cy), size//2)
    pygame.draw.circle(ventana, NEGRO, (cx, cy), size//2, 2)

def sacar_bola():
    global resultado, animando, bola_anim, bolas, historial, aciertos_subjetivos
    if len(bolas) == 0:
        resultado = None
        return
    color = random.choice(bolas)
    resultado = color
    historial.append(color)
    if not con_reemplazo:
        bolas.remove(color)
    # Animación
    animando = True
    bola_anim["color"] = color
    bola_anim["x"] = pos_urna[0] + 150
    bola_anim["y"] = pos_urna[1] + 100
    bola_anim["vx"] = 6 + random.uniform(-2, 2)
    bola_anim["vy"] = -12 + random.uniform(-3, 1)
    bola_anim["frame"] = 0
    # Verificar acierto subjetivo
    if subjetiva is not None:
        if subjetiva == resultado:
            global aciertos_subjetivos
            aciertos_subjetivos += 1

def reiniciar():
    global bolas, historial, resultado, subjetiva, aciertos_subjetivos
    bolas = list(bolas_inicial)
    historial = []
    resultado = None
    subjetiva = None
    aciertos_subjetivos = 0

# Bucle principal
running = True
while running:
    dt = clock.tick(60) / 1000.0
    for ev in pygame.event.get():
        if ev.type == pygame.QUIT:
            running = False
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            mx,my = ev.pos
            # Botones subjetiva
            for name, rect in botones.items():
                if rect.collidepoint(mx,my):
                    subjetiva = name
            # Toggle reemplazo
            if btn_toggle_rempl.collidepoint(mx,my):
                con_reemplazo = not con_reemplazo
            # Reiniciar juego
            if btn_reiniciar.collidepoint(mx,my):
                reiniciar()
            # Sacar bola haciendo click en urna
            urna_rect = pygame.Rect(pos_urna[0], pos_urna[1], 300, 200)
            if urna_rect.collidepoint(mx,my) and not animando:
                if len(bolas) > 0:
                    sacar_bola()
        elif ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_SPACE and not animando:
                if len(bolas) > 0:
                    sacar_bola()
            elif ev.key == pygame.K_r:
                reiniciar()

    # Animación de bola
    if animando and bola_anim["frame"] < 60:
        bola_anim["x"] += bola_anim["vx"]
        bola_anim["y"] += bola_anim["vy"]
        bola_anim["vy"] += 0.8
        bola_anim["frame"] += 1
        if bola_anim["y"] > pos_urna[1] + 300:
            animando = False
    elif animando and bola_anim["frame"] >= 60:
        animando = False

    # Dibujar todo
    ventana.fill(FONDO)
    
    # Título
    dibujar_texto("Juego de Probabilidades", ANCHO // 2, 30, fuente_big, NEGRO, centrado=True)
    
    # Dibujar urna
    dibujar_urna()
    
    # Dibujar bolas dentro de urna
    x_off = pos_urna[0] + 60
    y_off = pos_urna[1] + 80
    copia = list(bolas) if len(bolas) <= 9 else random.sample(bolas, 9)
    for i, color in enumerate(copia):
        cx = x_off + (i % 3) * 60
        cy = y_off + (i // 3) * 45
        dibujar_bola(color, cx, cy, size=34)
        
    if animando:
        dibujar_bola(bola_anim["color"], int(bola_anim["x"]), int(bola_anim["y"]), size=36)

    # Panel de probabilidades
    pygame.draw.rect(ventana, BLANCO, panel_prob)
    pygame.draw.rect(ventana, GRIS_OSCURO, panel_prob, 2)
    dibujar_texto("Probabilidades actuales:", panel_prob.x + 10, panel_prob.y + 10, fuente_med)
    
    probs = calcular_probabilidades(bolas)
    dibujar_texto(f"Roja: {probs['roja']:.2f}", panel_prob.x + 20, panel_prob.y + 45)
    dibujar_texto(f"Azul: {probs['azul']:.2f}", panel_prob.x + 20, panel_prob.y + 75)
    dibujar_texto(f"Verde: {probs['verde']:.2f}", panel_prob.x + 20, panel_prob.y + 105)
    
    # Panel de aciertos
    pygame.draw.rect(ventana, BLANCO, panel_aciertos)
    pygame.draw.rect(ventana, GRIS_OSCURO, panel_aciertos, 2)
    dibujar_texto("Aciertos subjetivos", panel_aciertos.x + 10, panel_aciertos.y + 10, fuente_med)
    dibujar_texto(f"{aciertos_subjetivos}", panel_aciertos.x + panel_aciertos.width // 2, 
                  panel_aciertos.y + 50, fuente_big, NEGRO, centrado=True)
    
    # Panel de historial
    pygame.draw.rect(ventana, BLANCO, panel_historial)
    pygame.draw.rect(ventana, GRIS_OSCURO, panel_historial, 2)
    dibujar_texto("Últimas 5 extracciones:", panel_historial.x + 10, panel_historial.y + 10, fuente_med)
    
    # Mostrar últimas 5 extracciones
    ultimas = historial[-5:] if len(historial) > 0 else []
    for i, color in enumerate(ultimas):
        dibujar_texto(f"{i+1}. {color.capitalize()}", panel_historial.x + 20, panel_historial.y + 40 + i*25)
    
    # Instrucciones
    dibujar_texto("Haz clic en la urna o presiona ESPACIO para sacar una bola", 
                  ANCHO // 2, 120, fuente_peq, NEGRO, centrado=True)
    
    # Botones de predicción
    dibujar_texto("Selecciona tu predicción:", ANCHO // 2, 370, fuente_med, NEGRO, centrado=True)
    
    for name, rect in botones.items():
        color_btn = ROJO if name=="roja" else AZUL if name=="azul" else VERDE
        # Resaltar si está seleccionado
        if subjetiva == name:
            pygame.draw.rect(ventana, color_btn, rect, border_radius=8)
            pygame.draw.rect(ventana, NEGRO, rect, 3, border_radius=8)
        else:
            pygame.draw.rect(ventana, color_btn, rect, border_radius=8)
        dibujar_texto(name.capitalize(), rect.x + rect.width // 2, rect.y + 15, fuente_med, BLANCO, centrado=True)

    # Botones de control
    pygame.draw.rect(ventana, GRIS, btn_toggle_rempl, border_radius=6)
    dibujar_texto("Cambiar reemplazo", btn_toggle_rempl.x + btn_toggle_rempl.width // 2, 
                  btn_toggle_rempl.y + 12, fuente_med, NEGRO, centrado=True)
    
    # Indicador de modo de reemplazo
    modo_texto = "Con reemplazo" if con_reemplazo else "Sin reemplazo"
    dibujar_texto(modo_texto, btn_toggle_rempl.x + btn_toggle_rempl.width // 2, 
                  btn_toggle_rempl.y + 35, fuente_peq, NEGRO, centrado=True)
    
    pygame.draw.rect(ventana, GRIS, btn_reiniciar, border_radius=6)
    dibujar_texto("Reiniciar juego", btn_reiniciar.x + btn_reiniciar.width // 2, 
                  btn_reiniciar.y + 12, fuente_med, NEGRO, centrado=True)

    pygame.display.flip()

pygame.quit()
sys.exit()