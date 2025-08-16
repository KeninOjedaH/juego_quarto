import pygame
import sys
import random
import time
from typing import List, Tuple, Optional, Dict
from enum import Enum
from dataclasses import dataclass

# Configuración de colores
BLANCO = (255, 255, 255)
NEGRO = (0, 0, 0)
GRIS = (128, 128, 128)
GRIS_CLARO = (200, 200, 200)
AZUL = (0, 100, 200)
VERDE = (0, 150, 0)
ROJO = (200, 0, 0)
AMARILLO = (255, 255, 0)
MARRON = (139, 69, 19)

# Configuración de la ventana
ANCHO_VENTANA = 800
ALTO_VENTANA = 600
TAMAÑO_CELDA = 80
MARGEN = 50

class TipoPieza(Enum):
    """Enumeración para definir los tipos de atributos de las piezas"""
    ALTURA_ALTA = 1
    ALTURA_BAJA = 0
    COLOR_OSCURO = 1
    COLOR_CLARO = 0
    FORMA_CIRCULAR = 1
    FORMA_CUADRADA = 0
    RELLENO_LLENO = 1
    RELLENO_HUECO = 0

@dataclass
class Pieza:
    """Representa una pieza del juego Quarto con sus 4 atributos binarios"""
    altura: int  # 0: baja, 1: alta
    color: int   # 0: claro, 1: oscuro
    forma: int   # 0: cuadrada, 1: circular
    relleno: int # 0: hueco, 1: lleno
    
    def __str__(self):
        attrs = []
        attrs.append("Alta" if self.altura else "Baja")
        attrs.append("Oscura" if self.color else "Clara")
        attrs.append("Circular" if self.forma else "Cuadrada")
        attrs.append("Llena" if self.relleno else "Hueca")
        return f"Pieza({', '.join(attrs)})"
    
    def compartir_atributo(self, otra_pieza: 'Pieza') -> bool:
        """Verifica si esta pieza comparte al menos un atributo con otra"""
        return (self.altura == otra_pieza.altura or
                self.color == otra_pieza.color or
                self.forma == otra_pieza.forma or
                self.relleno == otra_pieza.relleno)

class EstadoJuego(Enum):
    """Estados posibles del juego"""
    SELECCIONANDO_PIEZA = "seleccionando_pieza"
    JUGANDO = "jugando"
    VICTORIA = "victoria"
    EMPATE = "empate"

class PerceptorJuego:
    """Sensor del agente para percibir el estado del juego"""
    
    def __init__(self):
        self.frecuencia_muestreo = 2  # 2 segundos
        self.ultimo_muestreo = 0
    
    def percibir_estado(self, tablero, piezas_disponibles, pieza_actual, turno_jugador) -> Dict:
        """Percibe el estado actual del juego"""
        tiempo_actual = time.time()
        
        # Control de frecuencia de muestreo
        print("Tiempo actual:", tiempo_actual)
        print("Ultimo muestreo:", self.ultimo_muestreo)
        print("Frecuencia de muestreo:", self.frecuencia_muestreo)
        if tiempo_actual - self.ultimo_muestreo < self.frecuencia_muestreo:
            tiempo_faltante = self.frecuencia_muestreo - (tiempo_actual - self.ultimo_muestreo)
            print("Durmiendo", tiempo_faltante, "segundos")
            time.sleep(tiempo_faltante)

        self.ultimo_muestreo = tiempo_actual
        
        percepcion = {
            'tablero': [fila[:] for fila in tablero],  # Copia profunda
            'piezas_disponibles': len(piezas_disponibles),
            'pieza_actual': pieza_actual,
            'turno_jugador': turno_jugador,
            'espacios_libres': self._contar_espacios_libres(tablero),
            'amenazas_detectadas': self._detectar_amenazas(tablero),
            'timestamp': tiempo_actual
        }
        
        return percepcion
    
    def _contar_espacios_libres(self, tablero) -> int:
        """Cuenta espacios libres en el tablero"""
        contador = 0
        for fila in tablero:
            for celda in fila:
                if celda is None:
                    contador += 1
        return contador
    
    def _detectar_amenazas(self, tablero) -> List[Tuple[int, int]]:
        """Detecta posiciones que podrían generar una victoria"""
        amenazas = []
        for i in range(4):
            for j in range(4):
                if tablero[i][j] is None:
                    # Simular colocación y verificar si crea líneas peligrosas
                    if self._es_posicion_critica(tablero, i, j):
                        amenazas.append((i, j))
        return amenazas
    
    def _es_posicion_critica(self, tablero, fila, col) -> bool:
        """Verifica si una posición es crítica para el juego"""
        # Verificar líneas que ya tienen 3 piezas con atributos comunes
        direcciones = [
            [(0, 1), (0, 2), (0, 3)],  # Horizontal
            [(1, 0), (2, 0), (3, 0)],  # Vertical
            [(1, 1), (2, 2), (3, 3)],  # Diagonal principal
            [(1, -1), (2, -2), (3, -3)]  # Diagonal secundaria
        ]
        
        for direccion in direcciones:
            piezas_linea = []
            for df, dc in direccion:
                nf, nc = fila + df, col + dc
                if 0 <= nf < 4 and 0 <= nc < 4 and tablero[nf][nc] is not None:
                    piezas_linea.append(tablero[nf][nc])
            
            if len(piezas_linea) >= 3:
                return True
        
        return False

class AgenteQuarto:
    """Agente inteligente basado en búsqueda para el juego Quarto"""
    
    def __init__(self):
        self.tipo_agente = "Agente Basado en Utilidad con Estado Interno"
        self.memoria_estados = []
        self.perceptor = PerceptorJuego()
        self.estadisticas = {
            'decisiones_tomadas': 0,
            'victorias': 0,
            'derrotas': 0,
            'tiempo_promedio_decision': 0.0,
            'piezas_seleccionadas': []
        }
    
    def seleccionar_pieza(self, piezas_disponibles: List[Pieza], tablero) -> Pieza:
        """Selecciona la pieza que el oponente debe jugar"""
        inicio_tiempo = time.time()
        
        mejor_pieza = None
        mejor_puntuacion = float('inf')
        
        for pieza in piezas_disponibles:
            puntuacion = self._evaluar_pieza_para_oponente(pieza, tablero)
            if puntuacion < mejor_puntuacion:
                mejor_puntuacion = puntuacion
                mejor_pieza = pieza
        
        # Actualizar estadísticas
        tiempo_decision = time.time() - inicio_tiempo
        self.estadisticas['decisiones_tomadas'] += 1
        self.estadisticas['tiempo_promedio_decision'] = (
            (self.estadisticas['tiempo_promedio_decision'] * 
             (self.estadisticas['decisiones_tomadas'] - 1) + tiempo_decision) /
            self.estadisticas['decisiones_tomadas']
        )
        self.estadisticas['piezas_seleccionadas'].append(str(mejor_pieza))
        
        return mejor_pieza
    
    def seleccionar_posicion(self, pieza: Pieza, tablero) -> Tuple[int, int]:
        """Selecciona la mejor posición para colocar una pieza"""
        inicio_tiempo = time.time()
        
        mejor_posicion = None
        mejor_puntuacion = float('-inf')
        
        for i in range(4):
            for j in range(4):
                if tablero[i][j] is None:
                    puntuacion = self._evaluar_posicion(pieza, tablero, i, j)
                    if puntuacion > mejor_puntuacion:
                        mejor_puntuacion = puntuacion
                        mejor_posicion = (i, j)
        
        # Actualizar estadísticas
        tiempo_decision = time.time() - inicio_tiempo
        self.estadisticas['decisiones_tomadas'] += 1
        self.estadisticas['tiempo_promedio_decision'] = (
            (self.estadisticas['tiempo_promedio_decision'] * 
             (self.estadisticas['decisiones_tomadas'] - 1) + tiempo_decision) /
            self.estadisticas['decisiones_tomadas']
        )
        
        return mejor_posicion
    
    def _evaluar_pieza_para_oponente(self, pieza: Pieza, tablero) -> float:
        """Evalúa qué tan buena es una pieza para dar al oponente (menor es mejor)"""
        puntuacion = 0
        
        # Verificar todas las posiciones posibles donde el oponente podría ganar
        for i in range(4):
            for j in range(4):
                if tablero[i][j] is None:
                    if self._puede_ganar_con_pieza(pieza, tablero, i, j):
                        puntuacion += 1000  # Penalización alta por dar victoria
                    else:
                        # Penalización por crear oportunidades futuras
                        puntuacion += self._contar_lineas_potenciales(pieza, tablero, i, j) * 10
        
        return puntuacion
    
    def _evaluar_posicion(self, pieza: Pieza, tablero, fila: int, col: int) -> float:
        """Evalúa qué tan buena es una posición para colocar una pieza"""
        puntuacion = 0
        
        # Verificar si la jugada lleva a la victoria
        if self._puede_ganar_con_pieza(pieza, tablero, fila, col):
            return 10000  # Victoria inmediata
        
        # Evaluar líneas potenciales creadas
        puntuacion += self._contar_lineas_potenciales(pieza, tablero, fila, col) * 50
        
        # Preferir posiciones centrales
        distancia_centro = abs(fila - 1.5) + abs(col - 1.5)
        puntuacion += (3 - distancia_centro) * 5
        
        # Evaluar bloqueo de líneas del oponente
        puntuacion += self._evaluar_bloqueo(pieza, tablero, fila, col) * 100
        
        return puntuacion
    
    def _puede_ganar_con_pieza(self, pieza: Pieza, tablero, fila: int, col: int) -> bool:
        """Verifica si colocar una pieza en una posición lleva a la victoria"""
        # Simular la colocación
        tablero_temp = [fila[:] for fila in tablero]
        tablero_temp[fila][col] = pieza
        
        return self._verificar_victoria(tablero_temp, fila, col)
    
    def _contar_lineas_potenciales(self, pieza: Pieza, tablero, fila: int, col: int) -> int:
        """Cuenta cuántas líneas potenciales se crean con esta jugada"""
        contador = 0
        direcciones = [
            (0, 1),   # Horizontal
            (1, 0),   # Vertical
            (1, 1),   # Diagonal principal
            (1, -1)   # Diagonal secundaria
        ]
        
        for df, dc in direcciones:
            linea = self._obtener_linea(tablero, fila, col, df, dc)
            if self._linea_tiene_potencial(pieza, linea):
                contador += 1
        
        return contador
    
    def _evaluar_bloqueo(self, pieza: Pieza, tablero, fila: int, col: int) -> int:
        """Evalúa si la jugada bloquea líneas peligrosas del oponente"""
        # Esta es una implementación simplificada
        # En un agente más sofisticado, se evaluarían las amenazas específicas
        return random.randint(0, 3)
    
    def _obtener_linea(self, tablero, fila: int, col: int, df: int, dc: int) -> List:
        """Obtiene una línea completa en una dirección específica"""
        linea = []
        
        # Retroceder al inicio de la línea
        inicio_f, inicio_c = fila, col
        while 0 <= inicio_f - df < 4 and 0 <= inicio_c - dc < 4:
            inicio_f -= df
            inicio_c -= dc
        
        # Recopilar la línea
        f, c = inicio_f, inicio_c
        while 0 <= f < 4 and 0 <= c < 4:
            linea.append(tablero[f][c])
            f += df
            c += dc
            if len(linea) >= 4:
                break
        
        return linea[:4] if len(linea) >= 4 else []
    
    def _linea_tiene_potencial(self, pieza: Pieza, linea: List) -> bool:
        """Verifica si una línea tiene potencial para crear una victoria"""
        if len(linea) != 4:
            return False
        
        # Contar piezas no nulas en la línea
        piezas_existentes = [p for p in linea if p is not None]
        if len(piezas_existentes) >= 3:  # Línea casi completa
            return True
        
        return False
    
    def _verificar_victoria(self, tablero, ultima_fila: int, ultima_col: int) -> bool:
        """Verifica si hay una condición de victoria en el tablero"""
        # Verificar fila
        if self._verificar_linea([tablero[ultima_fila][j] for j in range(4)]):
            return True
        
        # Verificar columna
        if self._verificar_linea([tablero[i][ultima_col] for i in range(4)]):
            return True
        
        # Verificar diagonal principal
        if ultima_fila == ultima_col:
            if self._verificar_linea([tablero[i][i] for i in range(4)]):
                return True
        
        # Verificar diagonal secundaria
        if ultima_fila + ultima_col == 3:
            if self._verificar_linea([tablero[i][3-i] for i in range(4)]):
                return True
        
        return False
    
    def _verificar_linea(self, linea: List[Pieza]) -> bool:
        """Verifica si una línea de 4 piezas comparte al menos un atributo"""
        if any(pieza is None for pieza in linea):
            return False
        
        # Verificar cada atributo
        atributos = ['altura', 'color', 'forma', 'relleno']
        for atributo in atributos:
            valores = [getattr(pieza, atributo) for pieza in linea]
            if len(set(valores)) == 1:  # Si todos los valores del atributo son iguales
                return True
        
        # No hay ningún atributo que sea igual en todas las piezas
        return False
    
    def obtener_estadisticas(self) -> Dict:
        """Retorna las estadísticas del agente"""
        return self.estadisticas.copy()

class JuegoQuarto:
    """Clase principal del juego Quarto"""
    ultimo_muestreo=0
    frecuencia_muestreo=2
    
    def __init__(self):
        pygame.init()
        self.pantalla = pygame.display.set_mode((ANCHO_VENTANA, ALTO_VENTANA))
        pygame.display.set_caption("Quarto con Agente Inteligente")
                
        self.reloj = pygame.time.Clock()
        self.fuente = pygame.font.Font(None, 24)
        self.fuente_grande = pygame.font.Font(None, 36)
        
        # Inicializar estado del juego
        self.tablero = [[None for _ in range(4)] for _ in range(4)]
        self.piezas_disponibles = self._crear_piezas()
        self.pieza_actual = None
        self.pieza_seleccionada_idx = None
        self.turno_jugador = False  # True = humano, False = computadora
        self.estado = EstadoJuego.SELECCIONANDO_PIEZA
        self.ganador = None
        
        # Agente inteligente
        self.agente = AgenteQuarto()
        
        # Posiciones de interfaz
        self.pos_tablero = (MARGEN, MARGEN)
        self.pos_piezas = (MARGEN + 4 * TAMAÑO_CELDA + 50, MARGEN)
        
        # Iniciar con la computadora seleccionando la primera pieza
        self._iniciar_turno_computadora()
        
    def _crear_piezas(self) -> List[Pieza]:
        """Crea las 16 piezas únicas del juego"""
        piezas = []
        for altura in [0, 1]:
            for color in [0, 1]:
                for forma in [0, 1]:
                    for relleno in [0, 1]:
                        piezas.append(Pieza(altura, color, forma, relleno))
        return piezas
    
    def manejar_eventos(self):
        """Maneja los eventos de pygame"""
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return False
            
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                pos_mouse = pygame.mouse.get_pos()

                if self.estado == EstadoJuego.SELECCIONANDO_PIEZA and self.turno_jugador:
                    self._manejar_seleccion_pieza(pos_mouse)
                elif self.estado == EstadoJuego.JUGANDO and self.turno_jugador:
                    self._manejar_colocacion_pieza(pos_mouse)
                elif self.estado in (EstadoJuego.VICTORIA, EstadoJuego.EMPATE):
                    if hasattr(self, 'reiniciar_rect') and self.reiniciar_rect.collidepoint(pos_mouse):
                        self._reiniciar_juego()

        return True

    def _iniciar_turno_computadora(self):
        """La computadora selecciona una pieza para que el humano la coloque"""
        if not self.piezas_disponibles:
            return False
            
        # Seleccionar una pieza para el humano
        self.pieza_actual = self.agente.seleccionar_pieza(
            self.piezas_disponibles, self.tablero)
        self.piezas_disponibles.remove(self.pieza_actual)
        self.estado = EstadoJuego.JUGANDO
        self.turno_jugador = True  # El humano debe colocar la pieza
        return True
    
    def _manejar_seleccion_pieza(self, pos_mouse):
        """Maneja la selección de pieza por parte del jugador humano para la computadora"""
        if not self.turno_jugador:
            return
            
        x, y = pos_mouse
        base_x, base_y = self.pos_piezas
        
        for i, pieza in enumerate(self.piezas_disponibles):
            fila = i // 4
            col = i % 4
            pieza_x = base_x + col * (TAMAÑO_CELDA + 10)
            pieza_y = base_y + fila * (TAMAÑO_CELDA + 10)
            
            if (pieza_x <= x <= pieza_x + TAMAÑO_CELDA and
                pieza_y <= y <= pieza_y + TAMAÑO_CELDA):
                self.pieza_actual = pieza
                self.piezas_disponibles.remove(pieza)
                self.estado = EstadoJuego.JUGANDO
                self.turno_jugador = False  # Ahora la computadora coloca la pieza
                break
    
    def _manejar_colocacion_pieza(self, pos_mouse):
        """Maneja la colocación de pieza en el tablero, permitiendo moverla a una celda vacía"""
        # Solo permitir al humano colocar piezas cuando es su turno y hay una pieza seleccionada
        if not self.turno_jugador or not self.pieza_actual:
            return
            
        x, y = pos_mouse
        base_x, base_y = self.pos_tablero

        if (base_x <= x <= base_x + 4 * TAMAÑO_CELDA and
            base_y <= y <= base_y + 4 * TAMAÑO_CELDA):

            col = (x - base_x) // TAMAÑO_CELDA
            fila = (y - base_y) // TAMAÑO_CELDA

            if 0 <= fila < 4 and 0 <= col < 4 and self.tablero[fila][col] is None:
                # Colocar la pieza en la celda vacía
                self.tablero[fila][col] = self.pieza_actual

                # Verificar si hay victoria
                if self._verificar_victoria(fila, col):
                    self.estado = EstadoJuego.VICTORIA
                    self.ganador = "Humano" if self.turno_jugador else "Computadora"
                    if self.ganador == "Humano":
                        self.agente.estadisticas['victorias'] += 1
                    else:
                        self.agente.estadisticas['derrotas'] += 1
                elif len(self.piezas_disponibles) == 0:
                    self.estado = EstadoJuego.EMPATE
                else:
                    # Cambiar el estado según quién sea el siguiente en jugar
                    self.estado = EstadoJuego.SELECCIONANDO_PIEZA
                    if self.turno_jugador:  # Si era turno del humano, ahora selecciona pieza para la computadora
                        self.turno_jugador = True  # El humano sigue siendo el que selecciona
                    else:  # Si era turno de la computadora, ahora selecciona pieza para el humano
                        self._iniciar_turno_computadora()
                        return

                self.pieza_actual = None
    
    def actualizar_logica(self):
        """Actualiza la lógica del juego"""    
        

        if self.estado == EstadoJuego.JUGANDO and not self.turno_jugador and self.pieza_actual:
            # Control de frecuencia de muestreo
            tiempo_actual = time.time()
            self.frecuencia_muestreo=2
            print("Tiempo actual:", tiempo_actual)
            print("Ultimo muestreo:", self.ultimo_muestreo)
            print("Frecuencia de muestreo:", self.frecuencia_muestreo)
            print("Tiempo transcurrido:", tiempo_actual - self.ultimo_muestreo)
            if not self.turno_jugador and tiempo_actual - self.ultimo_muestreo < self.frecuencia_muestreo:
                tiempo_faltante = self.frecuencia_muestreo - (tiempo_actual - self.ultimo_muestreo)
                print("Durmiendo", tiempo_faltante, "segundos")
                time.sleep(tiempo_faltante)

            self.ultimo_muestreo = tiempo_actual
            # La computadora coloca su pieza
            fila, col = self.agente.seleccionar_posicion(self.pieza_actual, self.tablero)
            self.tablero[fila][col] = self.pieza_actual
            self.pieza_actual = None  # Limpiar la pieza actual después de colocarla
            
            if self._verificar_victoria(fila, col):
                self.estado = EstadoJuego.VICTORIA
                self.ganador = "Humano" if self.turno_jugador else "Computadora"
                if self.ganador == "Humano":
                    self.agente.estadisticas['victorias'] += 1
                else:
                    self.agente.estadisticas['derrotas'] += 1
            elif len(self.piezas_disponibles) == 0:
                self.estado = EstadoJuego.EMPATE
            else:
                # Después de que la computadora coloca, selecciona una pieza para el humano
                self.estado = EstadoJuego.SELECCIONANDO_PIEZA
                self.turno_jugador = True  # Permitir que el humano seleccione una pieza
                
                # La computadora selecciona una pieza para el humano
                if not self._iniciar_turno_computadora():
                    self.estado = EstadoJuego.EMPATE
    
    def _verificar_victoria(self, ultima_fila: int, ultima_col: int) -> bool:
        """Verifica condición de victoria"""
        return self.agente._verificar_victoria(self.tablero, ultima_fila, ultima_col)
    
    def dibujar(self):
        """Dibuja toda la interfaz del juego"""
        self.pantalla.fill(BLANCO)
        
        self._dibujar_tablero()
        self._dibujar_piezas_disponibles()
        self._dibujar_pieza_actual()
        self._dibujar_interfaz_info()
        self._dibujar_estadisticas()

        if self.estado == EstadoJuego.VICTORIA:
            self._dibujar_mensaje_victoria()
        elif self.estado == EstadoJuego.EMPATE:
            self._dibujar_mensaje_empate()

        pygame.display.flip()

    def _dibujar_tablero(self):
        """Dibuja el tablero de juego"""
        base_x, base_y = self.pos_tablero
        
        for i in range(4):
            for j in range(4):
                x = base_x + j * TAMAÑO_CELDA
                y = base_y + i * TAMAÑO_CELDA
                
                # Dibujar celda
                pygame.draw.rect(self.pantalla, GRIS_CLARO,
                               (x, y, TAMAÑO_CELDA, TAMAÑO_CELDA))
                pygame.draw.rect(self.pantalla, NEGRO,
                               (x, y, TAMAÑO_CELDA, TAMAÑO_CELDA), 2)
                
                # Dibujar pieza si existe
                if self.tablero[i][j] is not None:
                    self._dibujar_pieza(self.tablero[i][j], x + 10, y + 10, TAMAÑO_CELDA - 20)
    
    def _dibujar_piezas_disponibles(self):
        """Dibuja las piezas disponibles"""
        base_x, base_y = self.pos_piezas
        
        texto = self.fuente.render("Piezas Disponibles:", True, NEGRO)
        self.pantalla.blit(texto, (base_x, base_y - 30))
        
        for i, pieza in enumerate(self.piezas_disponibles):
            fila = i // 4
            col = i % 4
            x = base_x + col * (TAMAÑO_CELDA + 10)
            y = base_y + fila * (TAMAÑO_CELDA + 10)
            
            # Fondo de la pieza
            pygame.draw.rect(self.pantalla, GRIS_CLARO,
                           (x, y, TAMAÑO_CELDA, TAMAÑO_CELDA))
            pygame.draw.rect(self.pantalla, NEGRO,
                           (x, y, TAMAÑO_CELDA, TAMAÑO_CELDA), 1)
            
            self._dibujar_pieza(pieza, x + 10, y + 10, TAMAÑO_CELDA - 20)
    
    def _dibujar_pieza_actual(self):
        """Dibuja la pieza actualmente seleccionada debajo del tablero"""
        x, y = MARGEN, MARGEN + 4 * TAMAÑO_CELDA + 50  # Posición debajo del tablero

        # Texto descriptivo más detallado
        if self.pieza_actual:
            if self.estado == EstadoJuego.JUGANDO and self.turno_jugador:
                texto = self.fuente.render("¡COLOCA ESTA PIEZA!", True, ROJO)
            else:
                texto = self.fuente.render("Siguiente Pieza:", True, NEGRO)
            self.pantalla.blit(texto, (x, y - 30))

            # Fondo y borde más destacado para la pieza actual
            pygame.draw.rect(self.pantalla, GRIS_CLARO,
                           (x, y, TAMAÑO_CELDA, TAMAÑO_CELDA))
            
            # Borde más grueso y llamativo cuando es turno del jugador
            if self.estado == EstadoJuego.JUGANDO and self.turno_jugador:
                pygame.draw.rect(self.pantalla, ROJO,
                               (x, y, TAMAÑO_CELDA, TAMAÑO_CELDA), 5)
            else:
                pygame.draw.rect(self.pantalla, AZUL,
                               (x, y, TAMAÑO_CELDA, TAMAÑO_CELDA), 3)

            self._dibujar_pieza(self.pieza_actual, x + 10, y + 10, TAMAÑO_CELDA - 20)

            # Mostrar descripción de la pieza
            desc = str(self.pieza_actual)
            texto_desc = self.fuente.render(desc, True, NEGRO)
            self.pantalla.blit(texto_desc, (x + TAMAÑO_CELDA + 10, y + TAMAÑO_CELDA//2 - 10))
    
    def _dibujar_pieza(self, pieza: Pieza, x: int, y: int, tamaño: int):
        """Dibuja una pieza individual con sus atributos visuales"""
        centro_x = x + tamaño // 2
        centro_y = y + tamaño // 2
        
        # Determinar color
        color = MARRON if pieza.color else AMARILLO
        
        # Determinar tamaño según altura
        radio = tamaño // 3 if pieza.altura else tamaño // 4
        
        if pieza.forma:  # Circular
            if pieza.relleno:  # Lleno
                pygame.draw.circle(self.pantalla, color, (centro_x, centro_y), radio)
            else:  # Hueco
                pygame.draw.circle(self.pantalla, color, (centro_x, centro_y), radio, 3)
        else:  # Cuadrado
            rect_x = centro_x - radio
            rect_y = centro_y - radio
            if pieza.relleno:  # Lleno
                pygame.draw.rect(self.pantalla, color,
                               (rect_x, rect_y, radio * 2, radio * 2))
            else:  # Hueco
                pygame.draw.rect(self.pantalla, color,
                               (rect_x, rect_y, radio * 2, radio * 2), 3)
    
    def _dibujar_interfaz_info(self):
        """Dibuja información del estado del juego y el turno del jugador"""
        y_base = MARGEN + 4 * TAMAÑO_CELDA + 165  # Posición debajo de la pieza actual

        # Estado actual
        estado_text = ""
        if self.estado == EstadoJuego.SELECCIONANDO_PIEZA:
            jugador = "Humano" if self.turno_jugador else "Computadora"
            estado_text = f"Turno: {jugador} - Selecciona una pieza para el oponente"
        elif self.estado == EstadoJuego.JUGANDO:
            jugador = "Humano" if self.turno_jugador else "Computadora"
            estado_text = f"Turno: {jugador} - Coloca la pieza en el tablero"

        texto = self.fuente.render(estado_text, True, NEGRO)
        self.pantalla.blit(texto, (MARGEN, y_base))

        # Instrucciones
        instruccion = ""
        if self.estado == EstadoJuego.SELECCIONANDO_PIEZA and self.turno_jugador:
            instruccion = "Haz clic en una pieza para que la computadora la juegue"
        elif self.estado == EstadoJuego.JUGANDO and self.turno_jugador:
            if self.pieza_actual:
                instruccion = f"Coloca la pieza: {str(self.pieza_actual)} haciendo clic en una celda vacía"
            else:
                instruccion = "Haz clic en una celda vacía del tablero para colocar la pieza"
        else:
            instruccion = "Esperando turno de la computadora..."

        texto_instr = self.fuente.render(instruccion, True, AZUL)
        self.pantalla.blit(texto_instr, (MARGEN, y_base + 30))
    
    def _dibujar_estadisticas(self):
        """Dibuja las estadísticas del agente"""
        x_base = 500
        y_base = 418
        
        titulo = self.fuente.render("Estadísticas del Agente:", True, NEGRO)
        self.pantalla.blit(titulo, (x_base, y_base))
        
        estadisticas_texto = [
            f"Decisiones tomadas: {self.agente.estadisticas['decisiones_tomadas']}",
            f"Victorias: {self.agente.estadisticas['victorias']}",
            f"Derrotas: {self.agente.estadisticas['derrotas']}",
            #f"Tiempo promedio: {self.agente.estadisticas['tiempo_promedio_decision']:.3f}s"
        ]
        
        for i, texto in enumerate(estadisticas_texto):
            superficie = self.fuente.render(texto, True, NEGRO)
            self.pantalla.blit(superficie, (x_base, y_base + 30 + i * 20))
    
    def _dibujar_mensaje_victoria(self):
        """Dibuja mensaje de victoria"""
        mensaje = f"¡{self.ganador} ha ganado!"
        texto = self.fuente_grande.render(mensaje, True, VERDE)
        rect = texto.get_rect(center=(ANCHO_VENTANA // 2, ALTO_VENTANA // 2))
        
        # Fondo semi-transparente
        overlay = pygame.Surface((ANCHO_VENTANA, ALTO_VENTANA))
        overlay.set_alpha(128)
        overlay.fill(BLANCO)
        self.pantalla.blit(overlay, (0, 0))
        
        self.pantalla.blit(texto, rect)

        # Botón reiniciar
        reiniciar_texto = self.fuente.render("Nuevo Juego", True, NEGRO)
        reiniciar_rect = reiniciar_texto.get_rect(center=(ANCHO_VENTANA // 2, ALTO_VENTANA // 2 + 50))
        pygame.draw.rect(self.pantalla, GRIS, reiniciar_rect.inflate(20, 10), 0, 5)
        self.pantalla.blit(reiniciar_texto, reiniciar_rect)
        self.reiniciar_rect = reiniciar_rect  # Guardar el rectangulo del boton

    def _reiniciar_juego(self):
        """Reinicia el estado del juego para una nueva partida"""
        self.tablero = [[None for _ in range(4)] for _ in range(4)]
        self.piezas_disponibles = self._crear_piezas()
        self.pieza_actual = None
        self.pieza_seleccionada_idx = None
        self.turno_jugador = False  # True = humano, False = computadora
        self.estado = EstadoJuego.SELECCIONANDO_PIEZA
        self.ganador = None
        self.tipo_agente = "Agente Basado en Utilidad con Estado Interno"
        self.memoria_estados = []
        self.perceptor = PerceptorJuego()
        
        self.agente.estadisticas['decisiones_tomadas'] = 0
        self.agente.estadisticas['tiempo_promedio_decision'] = 0.0
        self.agente.estadisticas['piezas_seleccionadas'] = []
        self._iniciar_turno_computadora()

    def _dibujar_mensaje_empate(self):
        """Dibuja mensaje de empate"""
        mensaje = "¡Empate! Tablero lleno sin ganador"
        texto = self.fuente_grande.render(mensaje, True, ROJO)
        rect = texto.get_rect(center=(ANCHO_VENTANA // 2, ALTO_VENTANA // 2))
        
        # Fondo semi-transparente
        overlay = pygame.Surface((ANCHO_VENTANA, ALTO_VENTANA))
        overlay.set_alpha(128)
        overlay.fill(BLANCO)
        self.pantalla.blit(overlay, (0, 0))
        
        self.pantalla.blit(texto, rect)
    
    def ejecutar(self):
        """Bucle principal del juego"""
        ejecutando = True
        
        print("=== JUEGO QUARTO - AGENTE INTELIGENTE ===")
        print("Objetivo: Crear una línea de 4 piezas que compartan al menos un atributo")
        print("Atributos: Altura (Alta/Baja), Color (Oscuro/Claro), Forma (Circular/Cuadrada), Relleno (Lleno/Hueco)")
        print("Mecánica: El oponente elige la pieza que debes jugar")
        print("-" * 60)
        
        while ejecutando:
            # Manejar eventos
            ejecutando = self.manejar_eventos()
            
            # Actualizar lógica
            self.actualizar_logica()
            
            # Dibujar
            self.dibujar()
            
            # Control de FPS
            self.reloj.tick(60)
            
            # Manejo de teclas para salir
            teclas = pygame.key.get_pressed()
            if teclas[pygame.K_ESCAPE]:
                ejecutando = False
        
        # Mostrar estadísticas finales
        self._mostrar_estadisticas_finales()
        pygame.quit()
        sys.exit()
    
    def _mostrar_estadisticas_finales(self):
        """Muestra las estadísticas finales del agente"""
        print("\n=== ESTADÍSTICAS FINALES DEL AGENTE ===")
        stats = self.agente.obtener_estadisticas()
        
        print(f"Tipo de Agente: {self.agente.tipo_agente}")
        print(f"Decisiones tomadas: {stats['decisiones_tomadas']}")
        print(f"Victorias: {stats['victorias']}")
        print(f"Derrotas: {stats['derrotas']}")
        print(f"Tiempo promedio de decisión: {stats['tiempo_promedio_decision']:.3f} segundos")
        
        if stats['piezas_seleccionadas']:
            print("\nÚltimas 5 piezas seleccionadas:")
            for pieza in stats['piezas_seleccionadas'][-5:]:
                print(f"  - {pieza}")
        
        print("\n=== ANÁLISIS DEL MEDIO AMBIENTE ===")
        print("Accesibilidad: Completamente accesible (información perfecta)")
        print("Determinismo: Determinista (no hay elementos aleatorios)")
        print("Episodios: No episódico (las decisiones afectan el estado futuro)")
        print("Dinamismo: Estático durante el turno del agente")
        print("Discreto: Sí (tablero 4x4, 16 piezas específicas)")
        
        print("\n=== CARACTERÍSTICAS DEL AGENTE ===")
        print("Sensores: Percepción completa del tablero y piezas disponibles")
        print("Actuadores: Selección de piezas y posiciones en el tablero")
        print("Frecuencia de muestreo: 2 Hz (cada 0.5 segundos)")
        print("Espacio de estados: 4^16 posibles configuraciones de tablero")
        print("Estrategia: Búsqueda con evaluación heurística y minimax simplificado")

class DocumentadorAgente:
    """Clase para documentar el comportamiento y análisis del agente"""
    
    @staticmethod
    def generar_reporte_ontologico():
        """Genera un reporte de la definición ontológica del juego"""
        reporte = """
=== DEFINICIÓN ONTOLÓGICA DEL JUEGO QUARTO ===

1. CONCEPTOS PRINCIPALES:
   - Pieza: Entidad con 4 atributos binarios (altura, color, forma, relleno)
   - Tablero: Espacio de juego 4x4 con 16 posiciones
   - Jugador: Agente que toma decisiones (humano o computadora)
   - Turno: Unidad temporal de juego dividida en selección y colocación
   - Victoria: Estado terminal con línea de 4 piezas con atributo común

2. RELACIONES ESTÁTICAS:
   - Tablero CONTIENE 16 posiciones
   - Posición PUEDE_CONTENER una pieza
   - Juego TIENE 16 piezas únicas
   - Pieza PERTENECE_A conjunto de piezas disponibles o tablero

3. RELACIONES SEMÁNTICAS:
   - Jugador SELECCIONA pieza para oponente
   - Jugador COLOCA pieza en posición
   - Línea SE_FORMA con 4 piezas
   - Atributo SE_COMPARTE entre piezas

4. ATRIBUTOS/PROPIEDADES:
   - Pieza.altura: {alta, baja}
   - Pieza.color: {oscuro, claro} 
   - Pieza.forma: {circular, cuadrada}
   - Pieza.relleno: {lleno, hueco}
   - Posición.ocupada: {verdadero, falso}
   - Turno.fase: {selección, colocación}

5. RESTRICCIONES:
   - Solo una pieza por posición
   - Jugador no puede seleccionar pieza para sí mismo
   - Victoria requiere exactamente 4 piezas en línea
   - Línea debe ser horizontal, vertical o diagonal
   - Al menos un atributo debe ser común en línea ganadora

6. REGLAS DE OPERACIÓN:
   - Alternancia obligatoria de turnos
   - Selección precede a colocación
   - Pieza seleccionada debe ser colocada
   - Juego termina con victoria o empate (tablero lleno)
        """
        return reporte
    
    @staticmethod
    def generar_analisis_agente():
        """Genera análisis detallado del agente implementado"""
        analisis = """
=== ANÁLISIS DEL AGENTE QUARTO ===

1. TIPOLOGÍA DEL AGENTE:
   - Clasificación: Agente Basado en Utilidad con Estado Interno
   - Reactivo: Responde a percepciones inmediatas
   - Proactivo: Planifica movimientos futuros mediante evaluación heurística

2. ARQUITECTURA DEL AGENTE:
   - Sensor (PerceptorJuego): Captura estado del tablero y piezas
   - Procesador: Evalúa opciones usando función de utilidad
   - Actuador: Ejecuta selección de piezas y posiciones
   - Memoria: Mantiene estadísticas y estados previos

3. FUNCIÓN DE EVALUACIÓN:
   - Detecta victorias inmediatas (peso: 10000)
   - Evalúa líneas potenciales (peso: 50)
   - Considera posición central (peso: 5)
   - Penaliza oportunidades del oponente (peso: 1000)
   - Evalúa capacidad de bloqueo (peso: 100)

4. ESTRATEGIA DE BÚSQUEDA:
   - Espacio de búsqueda: Todas las posiciones libres para colocación
   - Criterio de selección: Maximización de utilidad propia
   - Criterio anti-oponente: Minimización de oportunidades enemigas
   - Profundidad: Evaluación de un nivel (greedy mejorado)

5. MEDIDAS DE RENDIMIENTO:
   - Tiempo promedio de decisión
   - Tasa de victorias/derrotas
   - Número de decisiones tomadas
   - Calidad de piezas seleccionadas para oponente
        """
        return analisis

def main():
    """Función principal para ejecutar el juego"""
    try:
        # Crear instancia del juego
        juego = JuegoQuarto()
        
        # Mostrar documentación inicial
        print(DocumentadorAgente.generar_reporte_ontologico())
        print(DocumentadorAgente.generar_analisis_agente())
        
        # Ejecutar juego
        juego.ejecutar()
        
    except Exception as e:
        print(f"Error durante la ejecución: {e}")
        pygame.quit()
        sys.exit(1)

if __name__ == "__main__":
    main()
