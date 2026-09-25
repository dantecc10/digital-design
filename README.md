# Diseño Digital

Repositorio de la asignatura **Diseño Digital**, enfocado en el diseño de circuitos lógicos combinacionales, secuenciales, lenguajes de descripción de hardware (VHDL) y su implementación física en FPGAs (Digilent Nexys 4 DDR) con Xilinx Vivado.

---

## 📚 Documentación y Síntesis de Bibliografía

Se ha estructurado y sintetizado la bibliografía oficial del curso en guías técnicas en formato Markdown dentro del directorio [`docs/`](./docs/README.md):

* 📖 [**Índice Maestro y Matriz de Prácticas**](./docs/README.md): Guía de navegación general y tabla de correspondencia entre prácticas y bibliografía.
* 🏛️ [**Pilar 1 — Teoría de Diseño Digital (Morris Mano)**](./docs/01_teoria_diseno_digital_morris_mano.md): Sistemas binarios, álgebra booleana, K-maps, bloques combinacionales/secuenciales, FSMs y familias lógicas.
* ⚡ [**Pilar 2 — Dispositivos Lógicos Programables (PLDs y FPGAs)**](./docs/02_arquitectura_plds_y_fpgas.md): Matrices AND/OR, PROM, PAL, PLA, GAL, macroceldas OLMC, tecnologías de memoria y CPLDs vs FPGAs.
* 💻 [**Pilar 3 — Guía Maestra de VHDL**](./docs/03_guia_lenguaje_vhdl.md): Concurrencia, procesos secuenciales, contadores, máquinas de estados (Moore/Mealy), metodología ASM y testbenches.
* 🛠️ [**Pilar 4 — Referencia de Hardware Nexys 4 DDR**](./docs/04_referencia_hardware_nexys4_ddr.md): Manual de pines, periféricos (switches, LEDs, displays 7-seg multiplexados, 100 MHz clock) y plantilla XDC maestra.
* 🚀 [**Pilar 5 — Tutorial de Flujo de Diseño en Vivado**](./docs/05_tutorial_vivado_flujo_diseno.md): Guía paso a paso para crear proyectos, sintetizar, implementar, generar bitstream y programar la FPGA.

---

## Temario

1. Introducción a los circuitos digitales
  1. Introducción a los circuitos integrados
  2. Dispositivos lógicos programables

2. Implementación de funciones booleanas
  1. Propiedades y teoremas del álgebra booleana
  2. Implementación y funciones del álgebra booleana
  3. Formas canónicas y estándar (Minitérminos / Maxitérminos)
  4. Minimización por mapas de Karnaugh y compuertas lógicas

3. Circuitos combinacionales y aritméticos
  1. Sumadores, restadores y comparadores
  2. Decodificadores, codificadores y multiplexores

4. Circuitos secuenciales síncronos
  1. Latches y flip-flops
  2. Análisis y diseño de máquinas de estados finitas (FSM)
  3. Registros de desplazamiento y contadores

## Exámenes
Primer examen: funciones booleanas
Segundo examen: circuitos combinacionales
Tercer examen: circuitos secuenciales

## Criterios de evaluación

| Criterio | Valor |
| --- | --- |
| Proyecto | 20% |
| Prácticas | 20% |
| Tareas | 20% |
| Exámenes | 40% |

## Equipos

4-5 integrantes

**Materiales necesarios**

Circuitos integrados TTL

- 7400 (compuerta NAND)
- 7402 (NOR)
- 7404 (inversores)
- 7408 (AND)
- 7432 (OR)
- 7486 (XOR)
- Protoboard
- LED
- Resistencias 330 $\Omega$ o 220 $\Omega$

$P = D \cdot I$

## Operaciones lógicas

- Suma lógica
- Producto lógico.

El falso se asociará con el 0, y el verdadero con un 1.

### Axiomas del álgebra booleana (Postulados de Huntington)

1. **Cierre**:
- Si $x, y \in S$, entonces $x + y \in S$ y $x \cdot y \in S$

2. **Identidad**:
- $x + 0 = x$
- $x \cdot 1 = x$

3. **Conmutatividad**:
- $x + y = y + x$
- $x \cdot y = y \cdot x$

4. **Distributiva**:
- $x \cdot (y + z) = (x \cdot y) + (x \cdot z)$
- $x + (y \cdot z) = (x + y) \cdot (x + z)$

5. **Complemento**:
- $x + x' = 1$
- $x \cdot x' = 0$ 
- donde $x'$ es la negación de $x$.

### Teoremas del álgebra booleana

1. **Idempotencia**:
- $x + x = x$
- $x = x + x$
- $x \cdot x = x$
- $x = x \cdot x$

2. **Elementos nulos (dominación)**:
- $x + 1 = 1$
- $x \cdot 0 = 0$

3. **Involución (doble negación)**:
- $(x')' = x$

4. **Absorción**:
- $x + (x \cdot y) = x$
- $x \cdot (x + y) = x$

5. **Asociatividad**:
- $x + (y + z) = (x + y) + z$
- $x \cdot (y \cdot z) = (x \cdot y) \cdot z$

6. **Leyes de De Morgan**:
- $(x + y)' = x' \cdot y'$
- $(x \cdot y)' = x' + y'$

