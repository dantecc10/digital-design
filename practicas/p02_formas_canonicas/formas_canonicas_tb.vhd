-- ============================================================================
-- formas_canonicas_tb.vhd - Practica 02
-- ============================================================================

library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

use work.tb_utils.all;

entity formas_canonicas_tb is
end entity formas_canonicas_tb;

architecture tb of formas_canonicas_tb is
    signal sw  : std_logic_vector(15 downto 0) := (others => '0');
    signal led : std_logic_vector(15 downto 0);
begin
    dut : entity work.formas_canonicas port map (SW => sw, LED => led);

    estimulo : process
        variable esperado : std_logic;
    begin
        for i in 0 to 7 loop
            sw(2 downto 0) <= std_logic_vector(to_unsigned(i, 3));
            wait for 1 ns;

            if i = 1 or i = 2 or i = 3 or i = 7 then
                esperado := '1';
            else
                esperado := '0';
            end if;

            comprobar_bit(led(0), esperado,
                          "canonica mintermino " & integer'image(i));
            comprobar_bit(led(1), esperado,
                          "minimizada mintermino " & integer'image(i));
        end loop;

        comprobar(led(15 downto 2), (15 downto 2 => '0'), "LEDs sin uso a 0");
        fin_sim("formas_canonicas");
    end process;
end architecture tb;
