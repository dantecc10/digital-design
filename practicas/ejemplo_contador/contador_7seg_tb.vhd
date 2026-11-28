-- ============================================================================
-- contador_7seg_tb.vhd - Testbench del contador decimal de 4 digitos
-- ============================================================================
--
-- Comprueba el comportamiento del circuito de la practica:
--
--   * con el reset pulsado la cuenta vale 0 y el display muestra un 0
--   * cada pulsacion del boton de arriba suma exactamente uno
--   * el acarreo decimal funciona: con un solo digito, tras el 9 vuelve al 0
--
-- El DUT se instancia con DIGITOS => 1 para poder llegar al acarreo en una
-- simulacion corta, y con DIVISOR => 4 para que los refrescos ocurran cada
-- cuatro ciclos en vez de cada cien mil.
-- ============================================================================

library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity contador_7seg_tb is
end entity contador_7seg_tb;

architecture tb of contador_7seg_tb is

    constant PERIODO : time := 10 ns;   -- 100 MHz, el reloj de la placa

    signal clk : std_logic := '0';
    signal btn : std_logic_vector(4 downto 0) := "11111";  -- botones en reposo
    signal led : std_logic_vector(15 downto 0);
    signal an  : std_logic_vector(3 downto 0);
    signal ca  : std_logic_vector(6 downto 0);
    signal dp  : std_logic;

begin

    ------------------------------------------------------------------
    -- Reloj
    ------------------------------------------------------------------
    clk <= not clk after PERIODO / 2;

    ------------------------------------------------------------------
    -- Circuito bajo prueba
    ------------------------------------------------------------------
    dut : entity work.contador_7seg
        generic map (
            DIVISOR => 4,
            DIGITOS => 1
        )
        port map (
            CLK100MHZ => clk,
            BTN       => btn,
            LED       => led,
            AN        => an,
            CA        => ca,
            DP        => dp
        );

    ------------------------------------------------------------------
    -- Estimulo
    ------------------------------------------------------------------
    proceso : process

        variable encendido : natural := 0;

        -- Mantiene el boton de arriba pulsado el tiempo suficiente para que
        -- el sincronizador de dos etapas lo vea, y lo suelta.
        procedure pulsar is
        begin
            btn(1) <= '0';
            wait for 6 * PERIODO;
            btn(1) <= '1';
            wait for 6 * PERIODO;
        end procedure pulsar;

        -- Ojo: numeric_std no define "=" entre std_logic_vector y unsigned.
        -- Hay que convertir explicitamente uno de los dos (aqui el vector).
        procedure comprobar (etiqueta : string; cuenta : natural) is
        begin
            assert unsigned(led(3 downto 0)) = to_unsigned(cuenta, 4)
                report etiqueta & ": se esperaba " & integer'image(cuenta) &
                       " en los LEDs, hay " & integer'image(to_integer(unsigned(led(3 downto 0))))
                severity failure;
        end procedure comprobar;

    begin
        ------------------------------------------------------------------
        -- 1. Reset: la cuenta empieza en cero
        ------------------------------------------------------------------
        btn(0) <= '0';                       -- boton centro pulsado
        wait for 20 * PERIODO;
        assert led = x"0000"
            report "FALLO: con el reset pulsado los LEDs deberian estar a 0"
            severity failure;
        -- Se muestra el digito 0, patron "0000001", en el anodo 0 -> "1110"
        assert ca = "0000001"
            report "FALLO: el display deberia mostrar un 0, no " & to_hstring(ca)
            severity failure;
        assert an = "1110"
            report "FALLO: deberia encenderse el anodo 0, anodos = " & to_hstring(an)
            severity failure;
        assert dp = '1'
            report "FALLO: el punto decimal deberia estar apagado"
            severity failure;
        report "prueba 1 OK: el reset deja la cuenta a 0" severity note;

        btn(0) <= '1';                       -- suelta el reset
        wait for 20 * PERIODO;
        assert led = x"0000"
            report "FALLO: al soltar el reset la cuenta deberia seguir a 0"
            severity failure;

        ------------------------------------------------------------------
        -- 2. Una pulsacion suma uno
        ------------------------------------------------------------------
        pulsar;
        wait for 10 * PERIODO;
        comprobar("prueba 2", 1);

        ------------------------------------------------------------------
        -- 3. Nueve pulsaciones mas llevan a 0: el 9 -> 0 con acarreo
        ------------------------------------------------------------------
        for i in 1 to 9 loop
            pulsar;
        end loop;
        wait for 10 * PERIODO;
        comprobar("prueba 3", 0);
        report "prueba 3 OK: el acarreo decimal funciona (9 -> 0)" severity note;

        ------------------------------------------------------------------
        -- 4. Y siguiendo, vuelve a contar desde 0
        ------------------------------------------------------------------
        pulsar;
        wait for 10 * PERIODO;
        comprobar("prueba 4", 1);

        ------------------------------------------------------------------
        -- 5. El multiplexor reparte el tiempo entre los digitos
        ------------------------------------------------------------------
        -- Con DIGITOS => 1 hay un solo anodo, asi que se enciende durante
        -- una parte del intervalo de refresco y el resto del tiempo el
        -- display esta en blanco. Por eso NO se puede comprobar que "an"
        -- vale una cosa fija en un instante: hay que mirar una ventana
        -- entera, como se hace aqui.
        --
        -- Y cuando esta encendido, los segmentos tienen que mostrar el
        -- digito; cuando esta en blanco, todos a '1' (apagados).
        encendido := 0;
        for i in 1 to 32 loop
            case an is
                when "1110" =>
                    encendido := encendido + 1;
                    -- la cuenta es 1 en este momento (prueba 4)
                    assert ca = "1001111"
                        report "FALLO: con el anodo 0 encendido deberia verse un 1, no " &
                               to_hstring(ca)
                        severity failure;
                when "1111" =>
                    assert ca = "1111111"
                        report "FALLO: con el display en blanco los segmentos deberian estar apagados, no " &
                               to_hstring(ca)
                        severity failure;
                when others =>
                    assert false
                        report "FALLO: patron de anodos inesperado: " & to_hstring(an)
                        severity failure;
            end case;
            wait for PERIODO;
        end loop;

        assert encendido > 0
            report "FALLO: en 32 ciclos el anodo 0 no se ha encendido ni una vez"
            severity failure;
        report "prueba 5 OK: multiplexado y apagado correctos" severity note;

        report "contador_7seg: TODAS LAS PRUEBAS PASAN" severity note;

        -- La ventana de la prueba 5 dura 32 periodos (320 ns)

        -- Al terminar, la simulacion se detiene sola: sin esto GHDL seguiria
        -- hasta --stop-time y la onda seria mucho mas grande.
        std.env.stop;

        wait;
    end process;

end architecture tb;
