-- ============================================================================
-- sumador_tb.vhd - Practica 03
-- ============================================================================

library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

use work.tb_utils.all;

entity sumador_tb is
end entity sumador_tb;

architecture tb of sumador_tb is
    signal sw  : std_logic_vector(15 downto 0) := (others => '0');
    signal led : std_logic_vector(15 downto 0);
begin
    dut : entity work.sumador port map (SW => sw, LED => led);

    estimulo : process

        procedure probar (va, vb, vcin, esperado : natural) is
        begin
            sw(3 downto 0)  <= std_logic_vector(to_unsigned(va, 4));
            sw(7 downto 4)  <= std_logic_vector(to_unsigned(vb, 4));
            if vcin = 1 then sw(8) <= '1'; else sw(8) <= '0'; end if;
            wait for 1 ns;
            comprobar(led(4 downto 0), std_logic_vector(to_unsigned(esperado, 5)),
                      integer'image(va) & " + " & integer'image(vb) & " + " &
                      integer'image(vcin));
        end procedure probar;

    begin
        probar(0, 0, 0, 0);
        probar(1, 1, 0, 2);
        probar(5, 3, 0, 8);
        probar(15, 0, 1, 16);
        probar(15, 15, 1, 31);
        probar(7, 8, 0, 15);

        comprobar(led(15 downto 5), (15 downto 5 => '0'), "LEDs sin uso a 0");
        fin_sim("sumador");
    end process;
end architecture tb;
