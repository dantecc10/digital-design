-- ============================================================================
-- compuertas.vhd - Compuertas logicas basicas (practica 01)
-- ============================================================================
--
-- Las seis compuertas fundamentales sobre dos entradas A y B:
--     SW(0) = A,  SW(1) = B
--     LED(0) = A AND B      LED(3) = A XOR B
--     LED(1) = A OR B       LED(4) = A NAND B
--     LED(2) = NOT A        LED(5) = A NOR B
--                           LED(6) = A XNOR B
--     LED(15:7) = 0
--
-- Todas las asignaciones son CONCURRENTES: no hay procesos ni reloj.
-- ============================================================================

library ieee;
use ieee.std_logic_1164.all;

entity compuertas is
    port (
        SW  : in  std_logic_vector(15 downto 0);
        LED : out std_logic_vector(15 downto 0)
    );
end entity compuertas;

architecture rtl of compuertas is
    signal a, b : std_logic;
begin
    a <= SW(0);
    b <= SW(1);

    LED(0) <= a and b;
    LED(1) <= a or b;
    LED(2) <= not a;
    LED(3) <= a xor b;
    LED(4) <= a nand b;
    LED(5) <= a nor b;
    LED(6) <= a xnor b;
    LED(15 downto 7) <= (others => '0');
end architecture rtl;
