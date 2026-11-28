-- ============================================================================
-- compuertas_tb.vhd - Tabla de verdad de las compuertas (practica 01)
-- ============================================================================

library ieee;
use ieee.std_logic_1164.all;

use work.tb_utils.all;

entity compuertas_tb is
end entity compuertas_tb;

architecture tb of compuertas_tb is
    signal sw  : std_logic_vector(15 downto 0) := (others => '0');
    signal led : std_logic_vector(15 downto 0);
begin
    dut : entity work.compuertas port map (SW => sw, LED => led);

    estimulo : process
        variable a, b       : std_logic;
        variable esperado   : std_logic_vector(6 downto 0);
    begin
        for va in 0 to 1 loop
            for vb in 0 to 1 loop
                if va = 1 then a := '1'; else a := '0'; end if;
                if vb = 1 then b := '1'; else b := '0'; end if;

                sw(0) <= a;
                sw(1) <= b;
                wait for 1 ns;

                esperado := std_logic_vector'(
                    6 => a and b,     -- AND
                    5 => a or b,      -- OR
                    4 => not a,       -- NOT A
                    3 => a xor b,     -- XOR
                    2 => a nand b,    -- NAND
                    1 => a nor b,     -- NOR
                    0 => a xnor b     -- XNOR
                );
                comprobar(led(6 downto 0), esperado,
                          "A=" & integer'image(va) & " B=" & integer'image(vb));
            end loop;
        end loop;

        comprobar(led(15 downto 7), (15 downto 7 => '0'), "LEDs sin uso a 0");
        fin_sim("compuertas");
    end process;
end architecture tb;
