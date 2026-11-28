-- ============================================================================
-- bcd7seg_tb.vhd - Comprobacion de la tabla del decodificador de 7 segmentos
-- ============================================================================
--
-- Testbench independiente del hardware: recorre los 16 codigos de 4 bits y
-- comprueba que la tabla de util_7seg es la del 7-segmentos de la Nexys 4 DDR.
--
--     make sim TB=bcd7seg_tb.vhd
-- ============================================================================

library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

use work.util_7seg.all;

entity bcd7seg_tb is
end entity bcd7seg_tb;

architecture tb of bcd7seg_tb is

    -- patron esperado de cada codigo, en el mismo orden a..g que la funcion
    type tabla_t is array (0 to 15) of std_logic_vector(6 downto 0);
    constant esperado : tabla_t := (
        0  => "0000001",  -- 0
        1  => "1001111",  -- 1
        2  => "0010010",  -- 2
        3  => "0000110",  -- 3
        4  => "1001100",  -- 4
        5  => "0100100",  -- 5
        6  => "0100000",  -- 6
        7  => "0001111",  -- 7
        8  => "0000000",  -- 8
        9  => "0000100",  -- 9
        10 => "1001000",  -- A
        11 => "1100000",  -- b
        12 => "1110001",  -- C
        13 => "1000010",  -- d
        14 => "0110000",  -- E
        15 => "0000000"   -- F: sin patron, apagado
    );

begin

    prueba : process
        variable patron : std_logic_vector(6 downto 0);
    begin
        for i in 0 to 15 loop
            patron := bcd7seg(to_unsigned(i, 4));
            assert patron = esperado(i)
                report "FALLO en el codigo " & integer'image(i) &
                       ": esperado " & to_hstring(esperado(i)) &
                       ", obtenido " & to_hstring(patron)
                severity failure;
        end loop;

        report "bcd7seg: los 16 codigos correctos" severity note;

        -- severidad note: no detiene la simulacion, a diferencia de failure
        wait;
    end process;

end architecture tb;
