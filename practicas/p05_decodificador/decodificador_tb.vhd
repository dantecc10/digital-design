-- ============================================================================
-- decodificador_tb.vhd - Practica 05
-- ============================================================================

library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

use work.tb_utils.all;

entity decodificador_tb is
end entity decodificador_tb;

architecture tb of decodificador_tb is
    signal sw  : std_logic_vector(15 downto 0) := (others => '0');
    signal led : std_logic_vector(15 downto 0);
begin
    dut : entity work.decodificador port map (SW => sw, LED => led);

    estimulo : process
        variable esperado : std_logic_vector(7 downto 0);
    begin
        for i in 0 to 7 loop
            sw(2 downto 0) <= std_logic_vector(to_unsigned(i, 3));
            esperado := (others => '0');
            esperado(i) := '1';
            wait for 1 ns;
            comprobar(led(7 downto 0), esperado,
                      "entrada " & integer'image(i));
        end loop;

        comprobar(led(15 downto 8), (15 downto 8 => '0'), "LEDs sin uso a 0");
        fin_sim("decodificador");
    end process;
end architecture tb;
