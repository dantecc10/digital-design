-- ============================================================================
-- comparador_tb.vhd - Practica 04
-- ============================================================================

library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

use work.tb_utils.all;

entity comparador_tb is
end entity comparador_tb;

architecture tb of comparador_tb is
    signal sw  : std_logic_vector(15 downto 0) := (others => '0');
    signal led : std_logic_vector(15 downto 0);
begin
    dut : entity work.comparador port map (SW => sw, LED => led);

    estimulo : process

        procedure probar (va, vb : natural) is
            variable esperado   : std_logic_vector(2 downto 0);
        begin
            sw(3 downto 0)  <= std_logic_vector(to_unsigned(va, 4));
            sw(7 downto 4)  <= std_logic_vector(to_unsigned(vb, 4));
            wait for 1 ns;
            if va > vb then
                esperado := "001";
            elsif va = vb then
                esperado := "010";
            else
                esperado := "100";
            end if;
            comprobar(led(2 downto 0), esperado,
                      integer'image(va) & " vs " & integer'image(vb));
        end procedure probar;

    begin
        probar(0, 0);
        probar(7, 7);
        probar(5, 3);
        probar(3, 5);
        probar(15, 0);
        probar(0, 15);

        comprobar(led(15 downto 3), (15 downto 3 => '0'), "LEDs sin uso a 0");
        fin_sim("comparador");
    end process;
end architecture tb;
