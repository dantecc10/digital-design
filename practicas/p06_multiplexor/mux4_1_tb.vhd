-- ============================================================================
-- mux4_1_tb.vhd - Testbench del multiplexor 4:1 (practica 06)
-- ============================================================================
--
-- Comprueba que:
--   1. cada valor de SEL saca el dato correcto,
--   2. los datos NO seleccionados no afectan a la salida,
--   3. los LEDs sin uso quedan a 0.
--
--     make sim TB=mux4_1_tb.vhd
-- ============================================================================

library ieee;
use ieee.std_logic_1164.all;

use work.tb_utils.all;

entity mux4_1_tb is
end entity mux4_1_tb;

architecture tb of mux4_1_tb is

    constant PERIODO : time := 10 ns;

    signal sw  : std_logic_vector(15 downto 0) := (others => '0');
    signal led : std_logic_vector(15 downto 0);

begin

    dut : entity work.mux4_1
        port map (
            SW  => sw,
            LED => led
        );

    estimulo : process
    begin
        -- Cuatro patrones distintos, uno por entrada de datos.
        sw(4 downto 2)   <= "001";   -- D0 = 1
        sw(7 downto 5)   <= "010";   -- D1 = 2
        sw(10 downto 8)  <= "011";   -- D2 = 3
        sw(13 downto 11) <= "100";   -- D3 = 4
        sw(1 downto 0)   <= "00";
        wait for PERIODO;

        comprobar(led(2 downto 0), "001", "SEL=00 elige D0");
        comprobar(led(15 downto 3), (15 downto 3 => '0'), "LEDs sin uso a 0");

        sw(1 downto 0) <= "01";
        wait for PERIODO;
        comprobar(led(2 downto 0), "010", "SEL=01 elige D1");

        sw(1 downto 0) <= "10";
        wait for PERIODO;
        comprobar(led(2 downto 0), "011", "SEL=10 elige D2");

        sw(1 downto 0) <= "11";
        wait for PERIODO;
        comprobar(led(2 downto 0), "100", "SEL=11 elige D3");

        -- Si cambia un dato NO seleccionado, la salida no debe moverse.
        sw(1 downto 0) <= "01";
        sw(4 downto 2) <= "111";
        wait for PERIODO;
        comprobar(led(2 downto 0), "010", "D0 no afecta cuando SEL=01");

        fin_sim("mux4_1");
    end process;

end architecture tb;
