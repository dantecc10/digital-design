-- ============================================================================
-- mux4_1.vhd - Multiplexor de 4 entradas de 3 bits (practica 06)
-- ============================================================================
--
-- Un multiplexor elige una de varias entradas y la saca por una sola salida.
-- Aqui la seleccion y los datos vienen de los switches de la Nexys 4 DDR:
--
--     SW(1:0)    seleccion (SEL)
--     SW(4:2)    dato 0
--     SW(7:5)    dato 1
--     SW(10:8)   dato 2
--     SW(13:11)  dato 3
--     LED(2:0)   salida elegida
--
-- Se omiten SW(15:14) porque solo hay 2 + 4*3 = 14 bits utiles. Los LEDs
-- restantes se ponen a 0 para que el estado de la placa sea inequivoco.
--
-- La asignacion 'with ... select' es CONCURRENTE: no hay procesos ni reloj.
-- El resultado cambia en cuanto cambia la seleccion o cualquier dato.
-- ============================================================================

library ieee;
use ieee.std_logic_1164.all;

entity mux4_1 is
    port (
        SW  : in  std_logic_vector(15 downto 0);
        LED : out std_logic_vector(15 downto 0)
    );
end entity mux4_1;

architecture rtl of mux4_1 is

    signal sel             : std_logic_vector(1 downto 0);
    signal d0, d1, d2, d3  : std_logic_vector(2 downto 0);
    signal salida          : std_logic_vector(2 downto 0);

begin

    -- Los switches se reparten en grupos contiguos de 3 bits.
    sel <= SW(1 downto 0);
    d0  <= SW(4 downto 2);
    d1  <= SW(7 downto 5);
    d2  <= SW(10 downto 8);
    d3  <= SW(13 downto 11);

    with sel select
        salida <= d0 when "00",
                  d1 when "01",
                  d2 when "10",
                  d3 when "11",
                  (others => '0') when others;

    LED(2 downto 0)   <= salida;
    LED(15 downto 3)  <= (others => '0');

end architecture rtl;
