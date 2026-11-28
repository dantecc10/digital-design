-- ============================================================================
-- registro_contador_tb.vhd - Testbench de la practica 08
-- ============================================================================
--
-- Comprueba:
--   * reset -> registro y contador a 0
--   * carga del patron A5 y desplazamientos con 1 y con 0
--   * la cuenta MODULO-1 -> 0
--
-- El testbench espera a que cada señal cambie, asi que funciona con cualquier
-- DIVISOR y con cualquier MODULO (el valor esperado se calcula con MODULO).
--
--     make sim TB=registro_contador_tb.vhd
--     make sim TB=registro_contador_tb.vhd SIM_ARGS="-gDIVISOR=5 -gMODULO=8"
-- ============================================================================

library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

use work.tb_utils.all;

entity registro_contador_tb is
    generic (
        DIVISOR : positive := 2;
        MODULO  : positive := 4
    );
end entity registro_contador_tb;

architecture tb of registro_contador_tb is

    constant PERIODO : time := 10 ns;
    constant ESPERA  : time := 400 * PERIODO;

    signal clk : std_logic := '0';
    signal sw  : std_logic_vector(15 downto 0) := (others => '0');
    signal led : std_logic_vector(15 downto 0);

begin

    reloj : process
    begin
        clk_gen(clk, PERIODO);
    end process reloj;

    dut : entity work.registro_contador
        generic map (
            DIVISOR => DIVISOR,
            MODULO  => MODULO
        )
        port map (
            CLK100MHZ => clk,
            SW        => sw,
            LED       => led
        );

    estimulo : process
        variable anterior : std_logic_vector(7 downto 0);
    begin
        -- Reset
        sw <= (others => '0');
        sw(15) <= '1';
        wait for 10 * PERIODO;
        comprobar(led(7 downto 0), x"00", "reset pone el registro a 0");
        comprobar(led(11 downto 8), 0, "reset pone el contador a 0");
        comprobar(led(15 downto 12), x"0", "LEDs sin uso a 0");

        sw(15) <= '0';
        wait for 10 * PERIODO;

        -- Carga del patron A5
        sw(1) <= '1';
        wait until led(7 downto 0) = x"A5" for ESPERA;
        comprobar(led(7 downto 0), x"A5", "carga del patron A5");

        -- Desplazamiento con 1: A5 << 1 | 1 = 4B
        sw(1) <= '0';
        sw(0) <= '1';
        anterior := led(7 downto 0);
        wait until led(7 downto 0) /= anterior for ESPERA;
        comprobar(led(7 downto 0), x"4B", "desplazar metiendo un 1");

        -- Desplazamiento con 0: 4B << 1 | 0 = 96
        sw(0) <= '0';
        anterior := led(7 downto 0);
        wait until led(7 downto 0) /= anterior for ESPERA;
        comprobar(led(7 downto 0), x"96", "desplazar metiendo un 0");

        -- Contador: recorre todos los valores y vuelve a 0. Primero nos
        -- sincronizamos con el instante en que vale 0.
        wait until led(11 downto 8) = x"0" for ESPERA;
        for i in 1 to MODULO loop
            wait until led(11 downto 8) /= std_logic_vector(to_unsigned(i - 1, 4)) for ESPERA;
            comprobar(led(11 downto 8), i mod MODULO,
                      "contador valor " & integer'image(i mod MODULO));
        end loop;

        fin_sim("registro_contador");
    end process;

end architecture tb;
