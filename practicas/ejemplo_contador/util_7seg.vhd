-- ============================================================================
-- util_7seg.vhd - Decodificador BCD (4 bits) a 7 segmentos
-- ============================================================================
--
-- El 7-segmentos de la Nexys 4 DDR es de CATODO COMUN con ANODO COMUN: para
-- encender un segmento hay que llevar su catodo a 0. Por eso en esta tabla
-- un 0 significa "segmento encendido".
--
-- Orden de los bits (de izquierda a derecha en la cadena):
--
--     bit 0   a   arriba
--     bit 1   b   arriba derecha
--     bit 2   c   abajo derecha
--     bit 3   d   abajo
--     bit 4   e   abajo izquierda
--     bit 5   f   arriba izquierda
--     bit 6   g   centro
--
-- Los codigos A..F (10..15) no son digitos decimales, pero se implementan
-- igual porque en un contador de 4 bits aparecen igualmente. El 15 se deja
-- apagado, que es lo que hace un decodificador real sin patron definido.
-- ============================================================================

library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

package util_7seg is

    -- Convierte un digito BCD en el patron de 7 segmentos, en orden a..g.
    function bcd7seg (d : unsigned(3 downto 0)) return std_logic_vector;

end package util_7seg;

package body util_7seg is

    function bcd7seg (d : unsigned(3 downto 0)) return std_logic_vector is
    begin
        case to_integer(d) is
            when 0      => return "0000001";  -- a b c d e f
            when 1      => return "1001111";  --   b c
            when 2      => return "0010010";  -- a b   d e   g
            when 3      => return "0000110";  -- a b c d     g
            when 4      => return "1001100";  --   b c     f   g
            when 5      => return "0100100";  -- a   c d     f   g
            when 6      => return "0100000";  -- a   c d e f   g
            when 7      => return "0001111";  -- a b c
            when 8      => return "0000000";  -- a b c d e f g
            when 9      => return "0000100";  -- a b c d     f   g
            when 10     => return "1001000";  --   b c   e f   g
            when 11     => return "1100000";  --   b c d e f   g
            when 12     => return "1110001";  --     c d e f
            when 13     => return "1000010";  --   b c d e     g
            when 14     => return "0110000";  -- a     d e f   g
            when others => return "0000000";  -- 15: sin patron, apagado
        end case;
    end function bcd7seg;

end package body util_7seg;
