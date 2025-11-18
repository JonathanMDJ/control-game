import serial
import serial.tools.list_ports
import pygame
import sys
import time

# --- Buscar automáticamente el puerto del ESP32 ---
def find_esp32_port():
    ports = serial.tools.list_ports.comports()
    for port in ports:
        if "USB" in port.device or "COM" in port.device:
            print(f"Encontrado ESP32 en: {port.device}")
            return port.device
    print("No se encontró automáticamente el ESP32.")
    sys.exit(1)

port_name = find_esp32_port()

# --- Configurar conexión serial ---
ser = serial.Serial(port_name, 115200, timeout=0.1)
time.sleep(2)

# --- Inicializar juego ---
pygame.init()
WIDTH, HEIGHT = 400, 300
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Juego de salto con ESP32 TouchPad")
clock = pygame.time.Clock()

# --- Variables del personaje ---
player = pygame.Rect(50, HEIGHT - 50, 30, 30)
velocity_y = 0
gravity = 1
jump_strength = -15
is_jumping = False

# --- Bucle principal ---
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            ser.close()
            pygame.quit()
            sys.exit()

    # --- Leer señal del ESP32 ---
    try:
        line = ser.readline().decode().strip()
        if line == "TOUCH" and not is_jumping:
            velocity_y = jump_strength
            is_jumping = True
            print("Salto detectado")
    except Exception as e:
        print(f"Error leyendo serial: {e}")

    # --- Física del salto ---
    velocity_y += gravity
    player.y += velocity_y
    if player.y >= HEIGHT - 50:
        player.y = HEIGHT - 50
        velocity_y = 0
        is_jumping = False

    # --- Dibujar en pantalla ---
    screen.fill((0, 0, 0))
    pygame.draw.rect(screen, (0, 200, 255), player)
    pygame.display.flip()
    clock.tick(60)
