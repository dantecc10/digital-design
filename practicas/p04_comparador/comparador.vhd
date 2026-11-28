-- ============================================================================
-- comparador.vhd - Comparador de 4 bits (practica 04)
-- ============================================================================
--
--     SW(3:0) = A,  SW(7:4) = B
--     LED(0)  = 1 si A > B
--     LED(1)  = 1 si A = B
--     LED(2)  = 1 si A < B
-- ============================================================================

library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity comparador is
    port (
        SW  : in  std_logic_vector(15 downto 0);
        LED : out std_logic_vector(15 downto 0)
    );
end entity comparador;

architecture rtl of comparador is
    signal a, b : unsigned(3 downto 0);
begin
    a <= unsigned(SW(3 downto 0));
    b <= unsigned(SW(7 downto 4));

    LED(0) <= '1' when a > b else '0';
    LED(1) <= '1' when a = b else '0';
    LED(2) <= '1' when a < b else '0';
    LED(15 downto 3) <= (others => '0');
end architecture rtl;
