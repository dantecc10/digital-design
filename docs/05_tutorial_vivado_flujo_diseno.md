# Manual Paso a Paso: Flujo de Diseño e Implementación en Xilinx Vivado
**Fuente Principal:** *vivado.docx* (Creando un proyecto en VIVADO)  
**Clasificación:** Pilar 5 — Toolchain y Metodología Práctica: Creación de Proyectos, Asignación de Pines, Síntesis y Grabado en FPGA

---

## 1. Introducción al Entorno de Desarrollo

El software **Xilinx Vivado Design Suite** es el entorno de desarrollo integrado (IDE) oficial para diseñar, simular, sintetizar e implementar sistemas digitales en las familias modernas de FPGAs de Xilinx (serie 7 en adelante: **Artix-7**, Kintex-7, Virtex-7 y Zynq-7000).

> [!NOTE]
> Para familias heredadas más antiguas (como Spartan-3, Spartan-6 o Virtex-5), se utilizaba el software clásico **Xilinx ISE**. Para la tarjeta **Nexys 4 DDR** (que incorpora un chip Artix-7), la herramienta estándar requerida es **Vivado** (versión WebPACK o superior).

---

## 2. Visión General del Flujo de Trabajo en Vivado

El ciclo de desarrollo en Vivado consta de 7 fases secuenciales:

```
[ 1. Crear Proyecto ]
         |
         v
[ 2. Archivos HDL (.vhd) ] <----+ (Corrección de sintaxis)
         |                       |
         v                       |
[ 3. Síntesis (Synthesis) ] -----+
         | (Genera Netlist RTL a nivel compuertas)
         v
[ 4. Restricciones (.xdc) ] <---+ (Asignación de Pines / I/O Std)
         |                       |
         v                       |
[ 5. Implementación (Place&Route)+
         | (Mapea a LUTs y rutea conexiones físicas)
         v
[ 6. Generar Bitstream (.bit) ]
         |
         v
[ 7. Hardware Manager ] ----(Cable USB JTAG)----> [ Tarjeta Nexys 4 DDR ]
                                                  (Verificar LED DONE)
```

---

## 3. Guía Paso a Paso Detallada (Transcripción Metodológica)

### Fase 1: Creación del Proyecto
1. **Iniciar Vivado:** Ejecutar el programa desde el menú del sistema o la terminal (`vivado &`).
2. **Crear Nuevo Proyecto:** En la pantalla de bienvenida (*Quick Start*), hacer clic en **Create Project**.
3. **Asistente de Proyecto:** Hacer clic en **Next**.
4. **Nombre y Ubicación:**
   * En el campo *Project name*, escribir el nombre del proyecto (e.g., `SW_LED` o `Practica1`).
   * En *Project location*, especificar la ruta en el disco donde se almacenará.
   * Marcar la casilla **Create project subdirectory** para mantener los archivos organizados.
5. **Tipo de Proyecto:**
   * Seleccionar **RTL Project**.
   * Dejar desmarcada la opción *Do not specify sources at this time* si se desean crear los archivos fuente de inmediato, o marcarla para agregarlos más tarde. Clic en **Next**.
6. **Agregar Fuentes (Add Sources):**
   * Hacer clic en **Create File**.
   * En el cuadro de diálogo:
     * *File type:* Seleccionar **VHDL**.
     * *File name:* Escribir `SW_LED` (o el nombre del módulo principal).
   * Clic en **OK** y luego en **Next**.
7. **Agregar IPs existentes:** Clic en **Next** (no se requieren IPs en proyectos básicos).
8. **Agregar Restricciones (Add Constraints):**
   * Clic en **Create File** para crear un nuevo archivo de restricciones de pines.
   * *File type:* **XDC**.
   * *File name:* `Pines_Nexys4` (o `Nexys4DDR_Master`).
   * Clic en **OK** y luego en **Next**.
9. **Selección del Dispositivo Físico (Default Part):**
   * Esta etapa es crítica para que Vivado genere el mapa de empaquetado correcto.
   * Seleccionar la pestaña **Parts**.
   * Aplicar los siguientes filtros:
     * *Family:* **Artix-7**
     * *Sub-Family:* **Artix-7**
     * *Package:* **csg324**
     * *Speed grade:* **-1**
   * En la tabla de resultados, seleccionar exactamente:
     $$\mathbf{xc7a100tcsg324-1}$$
   * Clic en **Next**.
10. **Finalización del Asistente:**
    * Vivado presenta una ventana de resumen con el nombre del proyecto, archivos agregados y el chip seleccionado.
    * Hacer clic en **Finish**.

---

### Fase 2: Definición de la Entidad y Código VHDL
11. **Asistente de Puertos (Define Module):**
    * Al crearse el proyecto, se abre la ventana *Define Module* para declarar la entidad:
      * *Entity name:* `SW_LED`
      * *Architecture name:* `Behavioral`
    * Declarar los puertos de E/S en la tabla:
      * Puerto 1: Name = `SW`, Direction = `in`, Bus = marcado, MSB = `15`, LSB = `0`.
      * Puerto 2: Name = `LED`, Direction = `out`, Bus = marcado, MSB = `15`, LSB = `0`.
    * Clic en **OK**. Vivado generará la plantilla del archivo `.vhd`.
12. **Edición del Código Fuente:**
    * En el panel lateral izquierdo (*Flow Navigator* o panel *Sources*), desplegar:
      `Design Sources -> SW_LED (SW_LED.vhd)`.
    * Hacer doble clic para abrir el editor de código integrado.
    * En el cuerpo de la arquitectura (entre `begin` y `end`), escribir la lógica deseada.
    * *Ejemplo (Conexión directa de 16 interruptores a 16 LEDs):*
      ```vhdl
      library IEEE;
      use IEEE.STD_LOGIC_1164.ALL;

      entity SW_LED is
          Port (
              SW  : in  STD_LOGIC_VECTOR (15 downto 0);
              LED : out STD_LOGIC_VECTOR (15 downto 0)
          );
      end SW_LED;

      architecture Behavioral of SW_LED is
      begin
          -- Conexión concurrente directa
          LED <= SW;
      end Behavioral;
      ```
    * Guardar el archivo (`Ctrl + S`).

---

### Fase 3: Síntesis del Diseño
13. **Ejecutar Síntesis:**
    * En el *Flow Navigator* (panel izquierdo), hacer clic en **Run Synthesis**.
    * En la ventana emergente, seleccionar el número de núcleos de CPU para acelerar la compilación y hacer clic en **OK**.
    * En la esquina superior derecha de Vivado aparecerá un círculo giratorio verde con el mensaje *Running synth_design...*.
14. **Resultado de la Síntesis:**
    * Al completarse sin errores de sintaxis, se abrirá la ventana emergente **Synthesis Completed**.
    * Seleccionar la opción **Open Synthesized Design** (o proceder directamente a *Run Implementation*) y hacer clic en **OK**.

---

### Fase 4: Asignación de Restricciones Físicas (Pines y Voltajes)
Existen dos métodos equivalentes para asignar los puertos a los pines físicos de la FPGA:

#### Método A: Mediante el Entorno Gráfico (I/O Planning)
15. Con el diseño sintetizado o implementado abierto, ir al menú superior:
    `Window -> I/O Ports`.
16. En la parte inferior se abrirá la pestaña **I/O Ports**, mostrando un árbol con todos los puertos de la entidad (`SW` y `LED`).
17. Desplegar los buses `SW` y `LED` para visualizar cada línea individual (`SW[0]`..`SW[15]` y `LED[0]`..`LED[15]`).
18. Asignar los siguientes parámetros para cada puerto consultando el manual de la Nexys 4 DDR:
    * **Package Pin:** Escribir la coordenada física del pin en la FPGA (ejemplos: `SW[0]` $\to$ `J15`, `LED[0]` $\to$ `H17`).
    * **I/O Std (Norma eléctrica):** Seleccionar obligatoriamente **`LVCMOS33`** (3.3V) para todos los periféricos estándar. *(Nota: SW8 y SW9 en el banco 34 pueden admitir LVCMOS18 o LVCMOS33 según la versión de la placa; configurar LVCMOS33)*.
19. Guardar los cambios (`Ctrl + S` o icono de disquete). Vivado solicitará confirmar el archivo de restricciones de destino (`Pines_Nexys4.xdc`). Clic en **OK**.

#### Método B: Mediante Edición Directa del Archivo `.xdc` (Recomendado)
20. En el panel *Sources*, abrir directamente `Constraints -> constrs_1 -> Pines_Nexys4.xdc` y pegar las líneas correspondientes:
    ```xdc
    ## Interruptores (Switches)
    set_property -dict { PACKAGE_PIN J15   IOSTANDARD LVCMOS33 } [get_ports { SW[0] }];
    set_property -dict { PACKAGE_PIN L16   IOSTANDARD LVCMOS33 } [get_ports { SW[1] }];
    ## ...
    ## LEDs
    set_property -dict { PACKAGE_PIN H17   IOSTANDARD LVCMOS33 } [get_ports { LED[0] }];
    set_property -dict { PACKAGE_PIN K15   IOSTANDARD LVCMOS33 } [get_ports { LED[1] }];
    ## ...
    ```
    *Guardar el archivo `.xdc`.*

---

### Fase 5: Implementación (Place & Route)
21. Si las restricciones se modificaron después de la síntesis, el estado del proyecto se marcará como *Synthesis out-of-date*.
22. En el *Flow Navigator*, hacer clic en **Run Implementation**.
23. Vivado ejecutará las etapas de:
    * *Opt Design:* Optimización lógica combinacional.
    * *Place Design:* Ubicación óptima de compuertas en los Slices físicos de la FPGA.
    * *Route Design:* Ruteo de interconexiones metálicas entre bloques.
24. Al terminar, la ventana *Implementation Completed* ofrecerá abrir el diseño implementado o generar el archivo binario.

---

### Fase 6: Generación del Bitstream
25. En el *Flow Navigator*, hacer clic en **Generate Bitstream**.
26. Vivado toma el circuito ruteado y genera el archivo binario de configuración con extensión **`.bit`** (ubicado en `<proyecto>.runs/impl_1/SW_LED.bit`).
27. Al completarse, se mostrará la ventana *Bitstream Generation Completed*. Seleccionar **Open Hardware Manager** y hacer clic en **OK**.

---

### Fase 7: Administrador de Hardware y Grabado de la FPGA
28. **Conectar la Tarjeta:**
    * Conectar la tarjeta Nexys 4 DDR a la PC mediante el cable micro-USB en el conector **J6** (*PROG / UART*).
    * Verificar que el jumper **`JP3`** esté colocado en la posición **USB**.
    * Encender el interruptor **`SW16`** (*Power Switch*). El LED verde **`LD22`** (*Power Good*) debe encenderse inmediatamente.
29. **Abrir el Destino de Hardware (Open Target):**
    * En el *Flow Navigator*, hacer clic en **Open Hardware Manager**.
    * En la barra superior verde o en el panel izquierdo, hacer clic en **Open Target** y seleccionar **Auto Connect**.
30. **Verificación de Comunicación JTAG:**
    * Vivado se conectará con el servidor local del programador (`localhost:3121`).
    * En el panel *Hardware*, aparecerá el programador `xilinx_tcf` y dentro de él el dispositivo:
      $$\mathbf{xc7a100t\_0}$$
31. **Programar el Dispositivo:**
    * Hacer clic en el enlace verde superior **Program device** (o clic derecho sobre `xc7a100t_0 -> Program Device...`).
    * En el cuadro de diálogo:
      * *Bitstream file:* Verificar que apunte a `<ruta_del_proyecto>/SW_LED.runs/impl_1/SW_LED.bit`.
      * *Debug probes file:* Dejar vacío (no aplica para diseños sin ILA).
    * Hacer clic en **Program**.
32. **Verificación Física en la Tarjeta:**
    * Aparecerá una barra de progreso indicando la transferencia del bitstream.
    * Al llegar al 100%, **el LED amarillo DONE (LD20) de la tarjeta debe encenderse**.
    * **Prueba en Hardware:** Cambiar de posición los switches `SW0` a `SW15`; los LEDs `LD0` a `LD15` correspondientes deben encenderse y apagarse de manera instantánea.

---

## 4. Diagnóstico y Resolución de Errores Habituales en Vivado

| Mensaje de Error / Síntoma en Vivado | Causa Raíz | Solución Práctica |
| :--- | :--- | :--- |
| **`[Place 30-574] Poor placement for routing between an IO pin and BUFG...`** | Una señal externa de reloj o pulso asíncrono se asignó a un pin que no es de reloj dedicado (`MRCC` / `SRCC`). | Si es una señal de datos usada temporalmente como reloj de prueba, agregar en el archivo `.xdc`: <br>`set_property CLOCK_DEDICATED_ROUTE FALSE [get_nets clk_IBUF];` |
| **`[DRC NSTD-1] Unconstrained I/O pins`** | Uno o más puertos declarados en la entidad no tienen asignado un pin físico (`PACKAGE_PIN`) en el archivo `.xdc`. | Revisar que todos los puertos declarados en la `entity` tengan su respectiva línea `set_property PACKAGE_PIN ...` en el `.xdc`. |
| **`[DRC UCIO-1] Unconstrained I/O pins / IOSTANDARD`** | Se asignó el pin físico pero se omitió definir el estándar de voltaje (`IOSTANDARD`). | Asegurarse de incluir `IOSTANDARD LVCMOS33` en todas las restricciones de pines. |
| **`No hardware targets were found`** | El cable USB no está conectado, el interruptor `SW16` está apagado, o faltan los drivers del cable en Linux. | Verificar cable y LED de alimentación `LD22`. En Linux, instalar las reglas udev de Xilinx ejecutando como root: <br>`cd <Vivado_Path>/data/xicom/cable_drivers/lin64/install_script/install_drivers && sudo ./install_drivers` |
| **`Infered Latch: [Synth 8-327]`** | Se escribió un `process` combinacional sin cubrir todas las combinaciones o sin asignaciones por defecto. | Colocar asignaciones por defecto para todas las señales de salida al inicio del proceso combinacional antes de los `if` o `case`. |
