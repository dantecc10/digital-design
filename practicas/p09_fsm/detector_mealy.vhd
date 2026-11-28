-- ============================================================================
-- detector_mealy.vhd - Detector de "1011" version MEALY (practica 09)
-- ============================================================================
--
-- La salida depende del estado Y de la entrada: se activa en el MISMO ciclo
-- en que llega el ultimo bit de la secuencia. Secuencia NO solapada.
--
--     SW(0)      bit de entrada
--     SW(15)     reset asincrono a nivel alto
--     LED(1)     detectado
--     LED(9:6)   estado codificado
-- ============================================================================

library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity detector_mealy is
    generic (
        DIVISOR : positive := 50000000
    );
    port (
        CLK100MHZ : in  std_logic;
        SW        : in  std_logic_vector(15 downto 0);
        LED       : out std_logic_vector(15 downto 0)
    );
end entity detector_mealy;

architecture rtl of detector_mealy is

    type estado_t is (Q0, Q1, Q2, Q3);
    signal estado : estado_t := Q0;
    signal tick   : std_logic := '0';

    signal bit_in : std_logic;
    signal rst    : std_logic;
    signal salida : std_logic := '0';

begin

    bit_in <= SW(0);
    rst    <= SW(15);

    div : process (CLK100MHZ)
        variable contador : natural := 0;
    begin
        if rising_edge(CLK100MHZ) then
            if rst = '1' then
                contador := 0;
                tick <= '0';
            elsif contador = DIVISOR - 1 then
                contador := 0;
                tick <= '1';
            else
                contador := contador + 1;
                tick <= '0';
            end if;
        end if;
    end process div;

    fsm : process (CLK100MHZ)
    begin
        if rising_edge(CLK100MHZ) then
            if rst = '1' then
                estado <= Q0;
                salida <= '0';
            elsif tick = '1' then
                salida <= '0';
                case estado is
                    when Q0 =>
                        if bit_in = '1' then estado <= Q1; end if;
                    when Q1 =>
                        if bit_in = '0' then estado <= Q2; end if;
                    when Q2 =>
                        if bit_in = '1' then estado <= Q3;
                        else estado <= Q0; end if;
                    when Q3 =>
                        if bit_in = '1' then
                            salida <= '1';      -- deteccion en el mismo ciclo
                            estado <= Q1;
                        else
                            estado <= Q2;
                        end if;
                    when others =>
                        estado <= Q0;
                end case;
            end if;
        end if;
    end process fsm;

    LED(1)         <= salida;
    LED(9 downto 6) <= std_logic_vector(to_unsigned(estado_t'pos(estado), 4));
    LED(15 downto 10) <= (others => '0');

end architecture rtl;
