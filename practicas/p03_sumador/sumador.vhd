-- ============================================================================
-- sumador.vhd - Sumador ripple-carry de 4 bits (practica 03)
-- ============================================================================
--
-- Cuatro sumadores completos encadenados: el acarreo de cada etapa entra en
-- la siguiente. Es el circuito aritmetico basico del examen de combinacionales.
--
--     SW(3:0)   A
--     SW(7:4)   B
--     SW(8)     Carry-in
--     LED(3:0)  Suma
--     LED(4)    Carry-out (overflow)
-- ============================================================================

library ieee;
use ieee.std_logic_1164.all;

entity sumador is
    port (
        SW  : in  std_logic_vector(15 downto 0);
        LED : out std_logic_vector(15 downto 0)
    );
end entity sumador;

architecture rtl of sumador is
    signal a, b, s : std_logic_vector(3 downto 0);
    signal c       : std_logic_vector(4 downto 0);
begin
    a   <= SW(3 downto 0);
    b   <= SW(7 downto 4);
    c(0) <= SW(8);

    cadena : for i in 0 to 3 generate
        fa : entity work.full_adder
            port map (
                a    => a(i),
                b    => b(i),
                cin  => c(i),
                s    => s(i),
                cout => c(i + 1)
            );
    end generate cadena;

    LED(3 downto 0)  <= s;
    LED(4)           <= c(4);
    LED(15 downto 5) <= (others => '0');
end architecture rtl;
