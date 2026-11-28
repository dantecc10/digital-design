-- ============================================================================
-- formas_canonicas.vhd - Forma canonica vs forma minimizada (practica 02)
-- ============================================================================
--
-- Funcion F(A,B,C) = suma de minterminos 1, 2, 3 y 7:
--
--   F = A'B'C + A'BC' + A'BC + ABC
--
-- El mapa de Karnaugh agrupa (1,3), (2,3) y (3,7), que dan:
--
--   F = A'C + A'B + BC
--
-- Se implementan las dos versiones para comprobar que son equivalentes:
--     SW(2)=A, SW(1)=B, SW(0)=C
--     LED(0) = forma canonica (suma de minterminos)
--     LED(1) = forma minimizada (K-map)
-- ============================================================================

library ieee;
use ieee.std_logic_1164.all;

entity formas_canonicas is
    port (
        SW  : in  std_logic_vector(15 downto 0);
        LED : out std_logic_vector(15 downto 0)
    );
end entity formas_canonicas;

architecture rtl of formas_canonicas is
    signal a, b, c : std_logic;
    signal canonica, minimizada : std_logic;
begin
    a <= SW(2);
    b <= SW(1);
    c <= SW(0);

    canonica   <= ((not a) and (not b) and c) or
                  ((not a) and b and (not c)) or
                  ((not a) and b and c) or
                  (a and b and c);

    minimizada <= ((not a) and c) or ((not a) and b) or (b and c);

    LED(0) <= canonica;
    LED(1) <= minimizada;
    LED(15 downto 2) <= (others => '0');
end architecture rtl;
