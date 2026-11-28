-- ============================================================================
-- decodificador.vhd - Decodificador 3 a 8 (practica 05)
-- ============================================================================
--
--     SW(2:0)   entrada de 3 bits
--     LED(7:0)  salida one-hot: solo el bit indicado por la entrada se enciende
--     LED(15:8) a 0
-- ============================================================================

library ieee;
use ieee.std_logic_1164.all;

entity decodificador is
    port (
        SW  : in  std_logic_vector(15 downto 0);
        LED : out std_logic_vector(15 downto 0)
    );
end entity decodificador;

architecture rtl of decodificador is
    signal sel : std_logic_vector(2 downto 0);
begin
    sel <= SW(2 downto 0);

    with sel select
        LED(7 downto 0) <= "00000001" when "000",
                           "00000010" when "001",
                           "00000100" when "010",
                           "00001000" when "011",
                           "00010000" when "100",
                           "00100000" when "101",
                           "01000000" when "110",
                           "10000000" when "111",
                           "00000000" when others;

    LED(15 downto 8) <= (others => '0');
end architecture rtl;
