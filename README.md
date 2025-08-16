# Juego de Quarto con Agente Inteligente

Implementación del clásico juego de mesa Quarto con un agente inteligente que utiliza búsqueda y evaluación heurística para tomar decisiones.

## Requisitos

- Python 3.8 o superior
- Pygame 2.5.2

## Instalación

1. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```

## Cómo jugar

1. Ejecuta el juego:
   ```bash
   python main.py
   ```

2. **Inicio del juego**:
   - La computadora selecciona la primera pieza para el jugador humano.
   - El jugador humano coloca la pieza en el tablero.
   - Luego, el jugador humano selecciona una pieza para la computadora.
   - La computadora coloca la pieza en el tablero.
   - El juego continúa alternando turnos hasta que haya un ganador o empate.

3. **Objetivo**:
   - Formar una línea horizontal, vertical o diagonal de 4 piezas que compartan al menos un atributo en común.
   - Los atributos son: altura (alta/baja), color (claro/oscuro), forma (circular/cuadrada) y relleno (lleno/hueco).

## Estructura del Código

### Clases Principales

#### `Pieza`
- Representa una pieza del juego con sus 4 atributos binarios.
- Métodos:
  - `__str__`: Representación en cadena de la pieza.
  - `compartir_atributo`: Verifica si dos piezas comparten al menos un atributo.

#### `AgenteQuarto`
- Implementa la IA que juega contra el usuario.
- Métodos principales:
  - `seleccionar_pieza`: Elige la pieza que el oponente debe jugar.
  - `seleccionar_posicion`: Selecciona la mejor posición para colocar una pieza.
  - `_evaluar_posicion`: Evalúa qué tan buena es una posición para colocar una pieza.
  - `_verificar_victoria`: Verifica si hay una condición de victoria en el tablero.

#### `JuegoQuarto`
- Clase principal que maneja la lógica del juego y la interfaz gráfica.
- Métodos principales:
  - `manejar_eventos`: Procesa los eventos de Pygame.
  - `actualizar_logica`: Actualiza el estado del juego.
  - `dibujar`: Dibuja la interfaz del juego.
  - `_verificar_victoria`: Verifica si hay un ganador.
  - `_iniciar_turno_computadora`: Inicia el turno de la computadora.

## Salida de Consola

### 1. Inicio del Juego

Al iniciar, se muestra la cabecera con las instrucciones básicas:

```
=== JUEGO QUARTO - AGENTE INTELIGENTE ===
Objetivo: Crear una línea de 4 piezas que compartan al menos un atributo
Atributos: Altura (Alta/Baja), Color (Oscuro/Claro), Forma (Circular/Cuadrada), Relleno (Lleno/Hueco)
Mecánica: El oponente elige la pieza que debes jugar
------------------------------------------------------------
```

### 2. Definición Ontológica

El juego incluye una definición ontológica detallada:

```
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
```

### 3. Análisis del Agente

```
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
```

### 4. Estadísticas en Tiempo Real

Durante la partida, se muestran actualizaciones de estado:

```
=== Turno del Agente ===
Analizando posibles jugadas...
Pieza seleccionada: Amarillo Circular Llena Baja
Posición seleccionada: (2, 3)

=== Análisis Ontológico ===
Atributos compartidos en la fila 2:
- Todas las piezas son de color Amarillo
- 3/4 piezas son Circulares
- 3/4 piezas son Llenas
- 3/4 piezas son Bajas
```

### 5. Estadísticas Finales

Al finalizar la partida, se muestra un resumen detallado:

```
=== ESTADÍSTICAS FINALES DEL AGENTE ===
Tipo de Agente: Agente Basado en Utilidad con Estado Interno
Decisiones tomadas: 3
Victorias: 0
Derrotas: 0
Tiempo promedio de decisión: 0.003 segundos

Últimas 5 piezas seleccionadas:
  - Pieza(Baja, Clara, Cuadrada, Hueca)
  - Pieza(Baja, Clara, Circular, Hueca)

=== ANÁLISIS DEL MEDIO AMBIENTE ===
Accesibilidad: Completamente accesible (información perfecta)
Determinismo: Determinista (no hay elementos aleatorios)
Episodios: No episódico (las decisiones afectan el estado futuro)
Dinamismo: Estático durante el turno del agente
Discreto: Sí (tablero 4x4, 16 piezas específicas)

=== CARACTERÍSTICAS DEL AGENTE ===
Sensores: Percepción completa del tablero y piezas disponibles
Actuadores: Selección de piezas y posiciones en el tablero
Frecuencia de muestreo: 2 Hz (cada 0.5 segundos)
Espacio de estados: 4^16 posibles configuraciones de tablero
Estrategia: Búsqueda con evaluación heurística y minimax simplificado
```

## Personalización

Puedes ajustar los siguientes parámetros en el código:
- Tamaño de la ventana: Modifica `ANCHO_VENTANA` y `ALTO_VENTANA`.
- Tamaño de las celdas: Modifica `TAMAÑO_CELDA`.
- Colores: Modifica las constantes de color al inicio del archivo.

## Créditos

- Desarrollado como parte del curso MIA-103 Fundamentos de Inteligencia Artificial.
- Implementación del juego de mesa Quarto con Pygame.

## Autor

Kenin Ojeda
