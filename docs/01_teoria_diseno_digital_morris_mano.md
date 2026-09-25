# Síntesis Teórica de Diseño Digital
**Fuente Principal:** *Diseño Digital (3ra Edición)* — M. Morris Mano  
**Clasificación:** Pilar 1 — Fundamentos Teóricos, Matemáticos y Circuitos SSI/MSI

---

## 1. Sistemas Binarios y Códigos de Información (Capítulo 1)

### 1.1 Representación Posicional y Bases Numéricas
Un número en una base arbitraria $r$ se expresa como una combinación lineal de potencias enteras de la base:

$$D = \sum_{i=-m}^{n-1} a_i \cdot r^i = a_{n-1} r^{n-1} + \dots + a_1 r^1 + a_0 r^0 + a_{-1} r^{-1} + \dots + a_{-m} r^{-m}$$

Donde los coeficientes $a_i \in \{0, 1, \dots, r-1\}$.
* **Binario ($r = 2$):** Coeficientes $\{0, 1\}$.
* **Octal ($r = 8$):** Coeficientes $\{0, 1, 2, 3, 4, 5, 6, 7\}$. Agrupa 3 bits por dígito.
* **Hexadecimal ($r = 16$):** Coeficientes $\{0, 1, \dots, 9, A, B, C, D, E, F\}$. Agrupa 4 bits por dígito.

### 1.2 Métodos de Conversión
1. **Base $r$ a Decimal:** Expansión polinomial directa evaluando la serie geométrica.
2. **Decimal a Base $r$:**
   * **Parte entera:** División sucesiva entre $r$. Los residuos leídos de abajo hacia arriba (del último al primero) forman los dígitos desde el bit más significativo (MSB) hasta el menos significativo (LSB).
   * **Parte fraccionaria:** Multiplicación sucesiva por $r$. La parte entera resultante en cada paso constituye el dígito fraccionario leído de arriba hacia abajo.

### 1.3 Complementos Aritméticos y Resta Binaria
Para un número $N$ de $n$ dígitos en base $r$:
* **Complemento a la base disminuida ($r-1$):**
  $$(r^n - 1) - N$$
  * En binario (Complemento a 1): Se invierten todos los bits ($0 \leftrightarrow 1$).
* **Complemento a la base ($r$):**
  $$r^n - N = [(r^n - 1) - N] + 1$$
  * En binario (Complemento a 2): Se calcula el complemento a 1 y se suma 1 al LSB. Regla práctica: Dejar invariantes los bits desde el LSB hasta encontrar el primer '1' inclusive; a partir de ahí, invertir todos los bits restantes hacia la izquierda.

#### Algoritmo de Resta $M - N$ con Complemento a 2:
Se efectúa la suma $M + (2^n - N) = M - N + 2^n$:
1. Si $M \ge N$, la suma genera un acarreo final ($2^n$). Este acarreo se descarta y el resultado es positivo: $M - N$.
2. Si $M < N$, no se produce acarreo final y la suma es $2^n - (N - M)$. El resultado es negativo y su magnitud absoluta es el complemento a 2 de la suma obtenida.

### 1.4 Números Binarios con Signo
En registros de $n$ bits:
* **Magnitud con signo:** Bit más significativo (MSB) representa el signo ($0 = +, 1 = -$). Magnitud en los $n-1$ bits restantes. (Presenta doble representación del cero: $+0$ y $-0$).
* **Complemento a 1:** Números negativos invertidos bit a bit. (Doble cero).
* **Complemento a 2 (Estándar en computación digital):**
  * Rango para $n$ bits: $-2^{n-1} \le X \le 2^{n-1}-1$.
  * Tiene un único cero y permite realizar restas utilizando la misma circuitería del sumador.
  * **Detección de Desbordamiento (Overflow):** Ocurre si al sumar dos números del mismo signo el resultado tiene signo opuesto. En hardware: $V = C_{in\_msb} \oplus C_{out\_msb}$.

### 1.5 Códigos Binarios Clave
* **BCD 8421:** Cada dígito decimal ($0-9$) se codifica en 4 bits binarios. Las combinaciones $1010$ a $1111$ (10 al 15) son ilegales. Al sumar, si el resultado supera 9 o produce acarreo, se debe sumar $6$ ($0110_2$) para corregir el dígito.
* **Exceso-3:** BCD + $0011_2$. Es un código autocomplementario (el complemento a 9 decimal se obtiene invirtiendo los bits).
* **Código Gray:** Código no ponderado donde números adyacentes difieren en exactamente 1 solo bit. Crítico en codificadores de posición angular y transiciones de reloj asíncronas para evitar fallos por rebote (*glitches*).
  * Conversión Binario a Gray: $G_{n-1} = B_{n-1}$; $G_i = B_{i+1} \oplus B_i$.
* **ASCII:** 7 bits (128 caracteres) para representación alfanumérica y control.

---

## 2. Álgebra Booleana y Compuertas Lógicas (Capítulo 2)

### 2.1 Postulados de Huntington
Un conjunto $B$ con dos operaciones binarias $(+)$ y $(\cdot)$ y un elemento de inversión $(')$ forma un álgebra booleana si cumple:
1. **Cierre:** $\forall x, y \in B \implies x + y \in B$ y $x \cdot y \in B$.
2. **Elemento Neutro (Identidad):**
   * $x + 0 = x$ (Neutro de la suma es 0).
   * $x \cdot 1 = x$ (Neutro del producto es 1).
3. **Conmutatividad:**
   * $x + y = y + x$
   * $x \cdot y = y \cdot x$
4. **Distributividad:**
   * $x \cdot (y + z) = (x \cdot y) + (x \cdot z)$
   * $x + (y \cdot z) = (x + y) \cdot (x + z)$  *(Dual de la distributiva aritmética clásica)*
5. **Complemento:**
   * $x + x' = 1$
   * $x \cdot x' = 0$
6. **Existencia de al menos dos elementos distintos:** Existen $x, y$ tales que $x \ne y$.

### 2.2 Principio de Dualidad
Cualquier identidad booleana verdadera sigue siendo válida si los operadores $(+)$ y $(\cdot)$ y los elementos neutros $0$ y $1$ se intercambian mutuamente.

### 2.3 Teoremas Fundamentales

| Teorema | Forma Primal | Forma Dual |
| :--- | :--- | :--- |
| **Idempotencia** | $x + x = x$ | $x \cdot x = x$ |
| **Elementos Nulos (Dominación)** | $x + 1 = 1$ | $x \cdot 0 = 0$ |
| **Involución (Doble Negación)** | $(x')' = x$ | — |
| **Asociatividad** | $x + (y + z) = (x + y) + z$ | $x \cdot (y \cdot z) = (x \cdot y) \cdot z$ |
| **Leyes de De Morgan** | $(x + y)' = x' \cdot y'$ | $(x \cdot y)' = x' + y'$ |
| **Absorción 1** | $x + (x \cdot y) = x$ | $x \cdot (x + y) = x$ |
| **Absorción 2 (Simplificación)** | $x + x'y = x + y$ | $x(x' + y) = xy$ |
| **Consenso** | $xy + x'z + yz = xy + x'z$ | $(x+y)(x'+z)(y+z) = (x+y)(x'+z)$ |

### 2.4 Formas Canónicas y Estándar
* **Minitérmino ($m_i$):** Término producto que contiene todas las variables del sistema (complementadas o sin complementar). Vale 1 para exactamente una fila de la tabla de verdad.
* **Maxitérmino ($M_i$):** Término suma que contiene todas las variables del sistema. Vale 0 para exactamente una fila de la tabla de verdad.
* **Relación:** $m_i' = M_i$ y $M_i' = m_i$.
* **Forma Canónica Suma de Productos (SOP):**
  $$F(A,B,C) = \sum m(1, 4, 5, 6, 7)$$
* **Forma Canónica Producto de Sumas (POS):**
  $$F(A,B,C) = \prod M(0, 2, 3)$$
* **Conversión canónica:** $\sum m(d_1, \dots) = \prod M(d_k, \dots)$ donde los índices $d_k$ son los complementarios en la tabla de verdad.

### 2.5 Compuertas Lógicas y Universalidad
* **Compuertas básicas:** NOT (7404), AND (7408), OR (7432).
* **Compuertas universales:**
  * **NAND (7400):** $F = (A \cdot B)'$. Cualquier circuito lógico puede implementarse exclusivamente con compuertas NAND.
  * **NOR (7402):** $F = (A + B)'$. Universal bajo el principio dual de De Morgan.
* **Compuertas de paridad y aritmética:**
  * **XOR (7486):** $A \oplus B = A'B + AB'$. Actúa como detector de diferencia, generador de paridad impar y suma sin acarreo.
  * **XNOR:** $(A \oplus B)' = AB + A'B'$. Detector de igualdad o equivalencia.

---

## 3. Minimización en el Nivel de Compuertas (Capítulo 3)

### 3.1 Mapas de Karnaugh (K-Maps)
Representación gráfica bidimensional de la tabla de verdad en un arreglo ordenado por **código Gray** (las celdas contiguas horizontal y verticalmente difieren en un único bit).

#### Dimensiones y Agrupamientos:
* Mapa de 2 variables: $2 \times 2 = 4$ celdas.
* Mapa de 3 variables: $2 \times 4 = 8$ celdas ($BC$ en Gray: $00, 01, 11, 10$).
* Mapa de 4 variables: $4 \times 4 = 16$ celdas ($AB$ y $CD$ en Gray: $00, 01, 11, 10$).
* Mapa de 5 variables: 2 submallas de 16 celdas superpuestas tridimensionalmente ($A=0$ y $A=1$).

#### Reglas de Agrupamiento:
1. Los grupos deben ser de tamaño potencia de dos: $1, 2, 4, 8, 16, \dots$ celdas contiguas.
2. Los bordes de la cuadrícula son adyacentes (topología toroidal).
3. **Implicante Primo:** Grupo maximal que no puede ser contenido dentro de otro grupo más grande.
4. **Implicante Primo Esencial:** Implicante primo que cubre al menos un minitérmino '1' que no está cubierto por ningún otro implicante primo. Debe ser incluido obligatoriamente en la función mínima.

### 3.2 Condiciones de Indiferencia (Don't Cares, $d$)
Términos correspondientes a combinaciones de entrada que nunca ocurrirán físicamente o cuyas salidas no importan al sistema (e.g., estados no válidos $1010-1111$ en BCD).
* En el mapa se denotan con $X$ o $d$.
* Se pueden considerar como '1' si ayudan a formar un grupo más grande de potencia de 2, o como '0' si no aportan a la simplificación.
* Notación: $F = \sum m(\dots) + \sum d(\dots)$.

### 3.3 Implementaciones Multinivel y Redes NAND/NOR
* **Regla de conversión AND-OR a NAND-NAND:**
  1. Dibujar el diagrama AND-OR mínimo de dos niveles.
  2. Sustituir todas las compuertas AND por compuertas NAND convencionales.
  3. Sustituir la compuerta OR de salida por una compuerta NAND con entradas negadas (representación gráfica alternativa por De Morgan).
  4. Cancelar las inversiones pareadas en las líneas de interconexión.
* **Regla de conversión OR-AND a NOR-NOR:** Principio dual empleando compuertas NOR con entradas negadas.

---

## 4. Lógica Combinacional: Análisis y Diseño (Capítulo 4)

### 4.1 Metodología Formal de Diseño
1. **Definición del problema:** Identificar el número exacto de entradas y salidas y asignar nombres simbólicos.
2. **Tabla de Verdad:** Delinear la relación funcional lógica completa entre entradas y salidas.
3. **Minimización:** Obtener las expresiones algebraicas simplificadas para cada salida (vía Mapas de Karnaugh o álgebra booleana).
4. **Esquemático / Código HDL:** Dibujar el diagrama con compuertas SSI/MSI o describir el comportamiento en VHDL/Verilog.
5. **Verificación:** Comprobar la respuesta lógica ante todos los casos de prueba posibles.

### 4.2 Bloques Combinacionales Estándar (MSI)

#### 1. Sumadores y Restadores
* **Semisumador (Half Adder - HA):**
  $$S = x \oplus y, \quad C = x \cdot y$$
* **Sumador Completo (Full Adder - FA):**
  $$S = x \oplus y \oplus C_{in}$$
  $$C_{out} = xy + C_{in}(x \oplus y) = xy + x C_{in} + y C_{in}$$
* **Sumador Paralelo con Acarreo Propagado (Ripple Carry Adder):** Conexión en cascada de $n$ celdas FA ($C_{out, i} \to C_{in, i+1}$). Presenta un retardo de propagación crítico proporcional a $n \cdot t_{gate}$.
* **Sumador con Acarreo Anticipado (Carry-Lookahead Adder - CLA):** Reduce el retardo a $O(1)$ calculando el acarreo en paralelo mediante:
  * Generación de acarreo: $G_i = A_i B_i$
  * Propagación de acarreo: $P_i = A_i \oplus B_i$
  * Ecuación: $C_{i+1} = G_i + P_i C_i$
* **Sumador/Restador en Complemento a 2:** Un único circuito controlado por la señal $M$ (Modo: $0 = \text{Suma}, 1 = \text{Resta}$).
  * Las entradas $B_i$ se pasan por compuertas XOR: $B_i \oplus M$. Si $M=1$, $B_i$ se invierte.
  * Se conecta $C_{in\_0} = M$. Si $M=1$, se suma el $+1$ requerido por el complemento a 2.

```
       B3        B2        B1        B0
       |         |         |         |
 M ----+---XOR   +---XOR   +---XOR   +---XOR
       |    |    |    |    |    |    |    |
       |  +-v-+  |  +-v-+  |  +-v-+  |  +-v-+
 A3 ---+->|   |--+->|   |--+->|   |--+->|   |
          |FA3|     |FA2|     |FA1|     |FA0|<--- Cin = M
       +->|   |--+->|   |--+->|   |--+->|   |
       |  +---+  |  +---+  |  +---+  |  +---+
      Cout  |   C3    |   C2    |   C1    |
            S3        S2        S1        S0
```

#### 2. Comparador de Magnitud
Compara dos palabras de $n$ bits $A$ y $B$. Para palabras de 4 bits ($A_3..A_0$ y $B_3..B_0$):
* Igualdad: $x_i = A_i B_i + A_i' B_i' = (A_i \oplus B_i)'$. Se cumple $A = B$ si $x_3 x_2 x_1 x_0 = 1$.
* Mayor que: $(A > B) = A_3 B_3' + x_3 A_2 B_2' + x_3 x_2 A_1 B_1' + x_3 x_2 x_1 A_0 B_0'$.
* Menor que: $(A < B) = A_3' B_3 + x_3 A_2' B_2 + x_3 x_2 A_1' B_1 + x_3 x_2 x_1 A_0' B_0$.

#### 3. Decodificadores
Circuito combinacional con $n$ entradas y hasta $2^n$ salidas únicas. Para cada combinación de entrada se activa exactamente una salida.
* Decodificador 3 a 8 con entrada Enable ($E$): Si $E=0$, todas las salidas están inactivas. Si $E=1$, la salida $D_i$ es '1' donde $i$ es el valor binario de la entrada.
* **Implementación de funciones booleanas:** Un decodificador genera todos los minitérminos de sus entradas. Una función expresada como $\sum m(1, 3, 5)$ se implementa simplemente conectando las salidas $1, 3, 5$ a una compuerta OR (o compuerta NAND si las salidas son activas en bajo, como en el 74138).

#### 4. Codificadores y Codificadores con Prioridad
Operación inversa al decodificador ($2^n$ entradas, $n$ salidas).
* **Codificador con Prioridad:** Si se activan dos o más entradas simultáneamente, la salida genera el código binario de la entrada con el subíndice más alto. Produce además una salida de validez $V$ ($V=0$ si ninguna entrada está activa).

#### 5. Multiplexores (MUX)
Selector de datos de $2^n$ líneas de entrada a 1 línea de salida, controlado por $n$ líneas de selección.
* **Ecuación MUX 4 a 1:**
  $$Y = S_1' S_0' I_0 + S_1' S_0 I_1 + S_1 S_0' I_2 + S_1 S_0 I_3$$
* **Implementación universal de funciones lógicas con MUX:**
  Cualquier función booleana de $n$ variables puede implementarse directamente con un multiplexor de $n-1$ líneas de selección:
  * Las primeras $n-1$ variables se conectan a las entradas de selección ($S_{n-2}..S_0$).
  * La variable restante se asigna a las entradas de datos $I_k$ en alguna de las 4 formas posibles: $0$, $1$, la variable directa ($Z$), o la variable negada ($Z'$).

---

## 5. Lógica Secuencial Sincrónica (Capítulos 5 y 6)

### 5.1 Elementos de Almacenamiento: Latches vs Flip-Flops

| Dispositivo | Disparo / Control | Ecuación Característica | Comportamiento / Restricciones |
| :--- | :--- | :--- | :--- |
| **Latch SR** | Nivel (Asíncrono) | $Q^+ = S + R'Q$ | Condición prohibida: $S = R = 1$ produce estado indefinido y oscilación. Sensible a nivel. |
| **Latch D** | Nivel ($E$ o $Clk$) | $Q^+ = D$ cuando $E=1$ | Evita condición indeterminada. Mientras $E=1$, el dispositivo es transparente. |
| **Flip-Flop D** | Flanco (Edge-triggered) | $Q^+ = D$ | Toma la muestra de $D$ exclusivamente en el flanco (subida o bajada) del reloj. Elimina la transparencia. |
| **Flip-Flop JK** | Flanco | $Q^+ = J Q' + K' Q$ | Si $J=1, K=1$, conmuta la salida ($Q^+ = Q'$). Elimina el estado prohibido del SR. |
| **Flip-Flop T** | Flanco | $Q^+ = T \oplus Q$ | Si $T=0 \implies Q^+ = Q$; Si $T=1 \implies Q^+ = Q'$ (Toggle). Ideal para contadores. |

### 5.2 Tablas de Excitación
Indican las entradas requeridas para forzar una transición específica de estado presente ($Q$) a estado siguiente ($Q^+$):

| Transición ($Q \to Q^+$) | Flip-Flop D ($D$) | Flip-Flop JK ($J, K$) | Flip-Flop T ($T$) | Flip-Flop SR ($S, R$) |
| :---: | :---: | :---: | :---: | :---: |
| $0 \to 0$ | 0 | $0, X$ | 0 | $0, X$ |
| $0 \to 1$ | 1 | $1, X$ | 1 | $1, 0$ |
| $1 \to 0$ | 0 | $X, 1$ | 1 | $0, 1$ |
| $1 \to 1$ | 1 | $X, 0$ | 0 | $X, 0$ |

### 5.3 Máquinas de Estados Finitas (FSM): Modelos Mealy y Moore
* **Modelo Moore:** Las salidas del circuito dependen **únicamente** del estado presente en los biestables:
  $$Salida(t) = g(Q(t))$$
  * *Ventaja:* Salidas síncronas y estables ante variaciones espurias en las entradas durante el ciclo de reloj.
* **Modelo Mealy:** Las salidas dependen del estado presente **y** de las entradas presentes en ese instante:
  $$Salida(t) = h(Q(t), Entradas(t))$$
  * *Ventaja:* A menudo requiere menos estados que una máquina Moore equivalente.
  * *Riesgo:* Ruido o transiciones asíncronas en las entradas se propagan directamente a las salidas dentro del mismo ciclo de reloj.

### 5.4 Procedimiento Formal de Diseño Secuencial
1. **Especificación verbal:** Deducir el diagrama de estados y la tabla de estados.
2. **Reducción de estados:** Identificar estados equivalentes (mismas salidas y mismos estados siguientes ante entradas idénticas) para minimizar el número de flip-flops requeridos.
3. **Asignación de estados:** Asignar códigos binarios a cada estado simbólico (Binario directo, Gray, o One-Hot).
4. **Determinación de flip-flops:** Seleccionar el tipo de flip-flop (típicamente D en FPGAs).
5. **Deducción de ecuaciones de excitación:** Obtener mapas de Karnaugh para las entradas de control de los biestables y para las salidas.
6. **Implementación y verificación.**

### 5.5 Registros y Contadores (Capítulo 6)
* **Registro de Desplazamiento Universal de 4 bits (e.g., 74194):**
  * Controlado por 2 bits de modo ($S_1, S_0$):
    * $00$: Retención (No cambio).
    * $01$: Desplazamiento a la derecha ($Shift\_Right$).
    * $10$: Desplazamiento a la izquierda ($Shift\_Left$).
    * $11$: Carga en paralelo ($Parallel\_Load$).
* **Contadores Asíncronos (Ripple Counters):** El reloj de cada biestable es activado por la salida del biestable anterior. Simple pero genera retrasos acumulativos y estados transitorios espurios.
* **Contadores Síncronos:** Todos los biestables comparten exactamente la misma línea de reloj global. La secuencia se define mediante lógica combinacional en las entradas $T$ o $D$:
  * Para contador ascendente binario con FF T: $T_0 = 1$; $T_1 = Q_0$; $T_2 = Q_0 Q_1$; $T_i = \prod_{j=0}^{i-1} Q_j$.

---

## 6. Memorias y Familias Lógicas Integradas (Capítulos 7 y 10)

### 6.1 Memoria RAM y ROM
* **Organización:** $2^k \times n$, donde $k$ es el número de líneas de dirección y $n$ el ancho de palabra en bits. Capacidad total: $2^k \cdot n$ bits.
* **Lógica de Decodificación:** Una matriz decodificadora activa la fila seleccionada (Word Line).
* **Hamming Code:** Detección de errores y corrección de un solo bit (SEC-DED) añadiendo $p$ bits de paridad colocados en posiciones potencia de $2$ ($1, 2, 4, 8, \dots$).

### 6.2 Parámetros Eléctricos de Circuitos Integrados (Capítulo 10)
* **Margen de Ruido (Noise Margin):** Tolerancia máxima a señales espurias antes de interpretar erróneamente un nivel lógico:
  $$NM_H = V_{OH, min} - V_{IH, min}$$
  $$NM_L = V_{IL, max} - V_{OL, max}$$
* **Fan-Out (Factor de Carga de Salida):** Número máximo de compuertas estándar que la salida de una compuerta puede alimentar sin degradar sus niveles de voltaje:
  $$\text{Fan-Out} = \min \left( \left\lfloor \frac{I_{OH}}{I_{IH}} \right\rfloor, \left\lfloor \frac{I_{OL}}{I_{IL}} \right\rfloor \right)$$
* **Retardo de Propagación:** $t_{PLH}$ (transición bajo a alto) y $t_{PHL}$ (alto a bajo). El retardo promedio es $t_{pd} = \frac{t_{PLH} + t_{PHL}}{2}$.
* **Consumo de Potencia:** Disipación estática vs dinámica ($P = C \cdot V_{DD}^2 \cdot f$). En CMOS la potencia estática es casi nula y predomina la conmutación de reloj y carga de capacitancias parásitas.
