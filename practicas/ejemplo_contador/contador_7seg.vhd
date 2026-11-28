-- ============================================================================
-- contador_7seg.vhd - Contador decimal multiplexado sobre el 7-segmentos
-- ============================================================================
--
-- Practica de referencia del curso de Diseno Digital. Reune en un solo
-- circuito los tres bloques que aparecen en el temario:
--
--   1. Un sincronizador de entrada y un detector de flanco, para que una
--      pulsacion del boton cuente exactamente una vez.
--   2. Un contador decimal (BCD) de N digitos, con acarreo entre digitos.
--   3. Un multiplexor que va pasando por los digitos, driven por un divisor
--      de reloj, mas el decodificador de 7 segmentos.
--
-- Los nombres de los puertos tienen que coincidir EXACTAMENTE con los del
-- fichero constraints/nexys4ddr-master.xdc, que es donde se asignan los pines:
--
--     CLK100MHZ   reloj de 100 MHz de la placa
--     BTN(0)      boton centro  (CPU_RESET)   -> reinicia la cuenta
--     BTN(1)      boton arriba                   -> incrementa la cuenta
--     LED(15:0)   los 4 digitos BCD en binario, 4 LEDs por digito
--     AN(3:0)     anodos del 7-segmentos, activos a nivel bajo
--     CA(6:0)     catodos (segmentos a..g), activos a nivel bajo
--     DP          punto decimal, activo a nivel bajo
--
-- Mapa de botones (ver constraints/nexys4ddr-master.xdc):
--     BTN(0) centro   BTN(1) arriba   BTN(2) izquierda
--     BTN(3) derecha   BTN(4) abajo
--
-- Los botones y el display son ACTIVOS A NIVEL BAJO: no hay que invertir las
-- señales, ya se hace dentro.
-- ============================================================================

library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

use work.util_7seg.all;

entity contador_7seg is
    generic (
        -- Ciclos de reloj entre refrescos de un digito. Con 100000 y reloj
        -- de 100 MHz sale un refresco cada 1 ms, es decir 250 Hz por digito
        -- (4 digitos), mas que suficiente para que no se vea parpadeo.
        DIVISOR : positive := 100000;
        -- Cuantos digitos decimales se muestran (1 a 4). Con 1 se puede
        -- probar en simulacion el acarreo del 9 al 0 sin 9999 pulsaciones.
        DIGITOS : positive := 4
    );
    port (
        CLK100MHZ : in  std_logic;
        BTN       : in  std_logic_vector(4 downto 0);
        LED       : out std_logic_vector(15 downto 0);
        AN        : out std_logic_vector(3 downto 0);
        CA        : out std_logic_vector(6 downto 0);
        DP        : out std_logic
    );
end entity contador_7seg;

architecture rtl of contador_7seg is

    ---------------------------------------------------------------------
    -- Tipos y señales
    ---------------------------------------------------------------------
    subtype digito_t is unsigned(3 downto 0);
    type    digitos_t is array (0 to DIGITOS - 1) of digito_t;

    signal cuenta   : digitos_t := (others => (others => '0'));
    signal digito   : unsigned(1 downto 0) := (others => '0');  -- cual se ve
    signal enable   : std_logic := '0';                        -- 1 kHz
    signal div      : unsigned(16 downto 0) := (others => '0');

    -- Sincronizador de 2 etapas para el boton de incremento, y deteccion de
    -- su flanco de bajada (el boton es activo a nivel bajo: pulsar es 1 -> 0).
    signal btn_inc_ff   : std_logic_vector(1 downto 0) := (others => '1');
    signal btn_inc_ant  : std_logic := '1';
    signal inc_pulso    : std_logic := '0';

begin

    ---------------------------------------------------------------------
    -- AVISO DE SINCRONIZACION (el problema clasico del laboratorio)
    ---------------------------------------------------------------------
    -- Los botones de la placa son asincronos al reloj de 100 MHz. Sin el
    -- sincronizador de abajo, un pulso electrico que cruza la zona de
    -- metastabilidad puede hacer que el contador suba dos veces, o que el
    -- hardware se quede en un estado que no se puede deducir del software.
    --
    -- Ademas, sin detectar flancos, mientras el boton este pulsado el
    -- contador avanzaria en cada ciclo de reloj (100 millones por segundo).
    process (CLK100MHZ)
    begin
        if rising_edge(CLK100MHZ) then
            btn_inc_ff  <= btn_inc_ff(0) & BTN(1);
            btn_inc_ant <= btn_inc_ff(1);
            inc_pulso   <= not btn_inc_ff(1) and btn_inc_ant;
        end if;
    end process;

    ---------------------------------------------------------------------
    -- Divisor de reloj: un enable cada DIVISOR ciclos de 100 MHz
    ---------------------------------------------------------------------
    process (CLK100MHZ)
    begin
        if rising_edge(CLK100MHZ) then
            if BTN(0) = '0' then            -- boton centro: reset
                div    <= (others => '0');
                enable <= '0';
            else
                enable <= '0';
                if div = to_unsigned(DIVISOR - 1, div'length) then
                    div    <= (others => '0');
                    enable <= '1';
                else
                    div <= div + 1;
                end if;
            end if;
        end if;
    end process;

    ---------------------------------------------------------------------
    -- Multiplexor: va recorriendo los digitos
    ---------------------------------------------------------------------
    process (CLK100MHZ)
    begin
        if rising_edge(CLK100MHZ) then
            if BTN(0) = '0' then
                digito <= (others => '0');
            elsif enable = '1' then
                digito <= digito + 1;       -- 3 -> 0, es un contador mod 4
            end if;
        end if;
    end process;

    ---------------------------------------------------------------------
    -- Contador decimal con acarreo entre digitos
    ---------------------------------------------------------------------
    -- En lugar de una suma en base 10, cada digito es un contador modulo 10
    -- independiente y el acarreo lo habilita el siguiente. Es la forma de
    -- hacer un contador BCD en hardware, y da juego al ejercicio tipico de
    -- "contador de 0 a 99" o "de 0 a 9999".
    process (CLK100MHZ)
        variable tmp      : digitos_t := (others => (others => '0'));
        variable acarreo  : std_logic;
    begin
        if rising_edge(CLK100MHZ) then
            if BTN(0) = '0' then
                cuenta <= (others => (others => '0'));
            elsif inc_pulso = '1' then
                tmp     := cuenta;
                acarreo := '1';
                for i in 0 to DIGITOS - 1 loop
                    if acarreo = '1' then
                        if tmp(i) = to_unsigned(9, tmp(i)'length) then
                            tmp(i) := (others => '0');   -- 9 -> 0, sigue
                        else
                            tmp(i) := tmp(i) + 1;        -- n -> n+1, paro
                            acarreo := '0';
                        end if;
                    end if;
                end loop;
                cuenta <= tmp;
            end if;
        end if;
    end process;

    ---------------------------------------------------------------------
    -- Anodos: se enciende solo el del digito visible (activo a nivel bajo)
    ---------------------------------------------------------------------
    -- OJO con el orden: primero se asigna el vector ENTERO y despues se
    -- pisan los bits concretos. Si se hiciera al reves (solo los bits que
    -- tocan), los demas se quedarian "sin asignar" y el sintetizador
    -- deduciria un latch, que es justo lo que no queremos aqui:
    --     ERROR: latch infered for net ... (use --latches)
    process (digito)
    begin
        an <= (others => '1');
        for i in 0 to DIGITOS - 1 loop
            if to_integer(digito) = i then
                an(i) <= '0';
            end if;
        end loop;
    end process;

    ---------------------------------------------------------------------
    -- Segmentos: solo se codifica el digito visible; los demas, apagados
    ---------------------------------------------------------------------
    -- Como los anodos no seleccionados están a 1, sus catodos pueden
    -- quedar como esten sin que se vea nada, pero se apagan igualmente para
    -- no depender de ese efecto.
    process (digito, cuenta)
        variable seg : std_logic_vector(6 downto 0);
    begin
        seg := (others => '1');
        for i in 0 to DIGITOS - 1 loop
            if to_integer(digito) = i then
                seg := bcd7seg(cuenta(i));
            end if;
        end loop;
        ca <= seg;
    end process;

    -- El punto decimal se queda apagado. Para encenderlo con un digito
    -- concreto, en vez de esto:
    --   dp <= (anodos_ancho(0) and cuenta(0) = to_unsigned(7, 4));
    dp <= '1';

    ---------------------------------------------------------------------
    -- LEDs: la cuenta en binario, 4 LEDs por digito
    ---------------------------------------------------------------------
    process (cuenta)
        variable vis : std_logic_vector(15 downto 0) := (others => '0');
    begin
        for i in 0 to DIGITOS - 1 loop
            vis(4 * i + 3 downto 4 * i) := std_logic_vector(cuenta(i));
        end loop;
        led <= vis;
    end process;

end architecture rtl;
