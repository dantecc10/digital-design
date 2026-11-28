-- ============================================================================
-- detector_moore.vhd - Detector de "1011" version MOORE (practica 09)
-- ============================================================================
--
-- La salida depende SOLO del estado: se activa un ciclo DESPUES del ultimo
-- bit de la secuencia. Secuencia NO solapada (tras detectar vuelve a S0).
--
--     SW(0)      bit de entrada
--     SW(15)     reset asincrono a nivel alto
--     LED(0)     detectado
--     LED(5:2)   estado codificado
--     LED(10)    pulso de habilitacion del divisor (depuracion)
-- ============================================================================

library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity detector_moore is
    generic (
        DIVISOR : positive := 50000000
    );
    port (
        CLK100MHZ : in  std_logic;
        SW        : in  std_logic_vector(15 downto 0);
        LED       : out std_logic_vector(15 downto 0)
    );
end entity detector_moore;

architecture rtl of detector_moore is

    type estado_t is (S0, S1, S2, S3, S4);
    signal estado : estado_t := S0;
    signal tick   : std_logic := '0';

    signal bit_in : std_logic;
    signal rst    : std_logic;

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
                estado <= S0;
            elsif tick = '1' then
                case estado is
                    when S0 =>
                        if bit_in = '1' then estado <= S1; end if;
                    when S1 =>
                        if bit_in = '0' then estado <= S2; end if;
                    when S2 =>
                        if bit_in = '1' then estado <= S3;
                        else estado <= S0; end if;
                    when S3 =>
                        if bit_in = '1' then estado <= S4;
                        else estado <= S2; end if;
                    when S4 =>
                        estado <= S0;          -- no solapado
                    when others =>
                        estado <= S0;
                end case;
            end if;
        end if;
    end process fsm;

    LED(0)         <= '1' when estado = S4 else '0';
    LED(5 downto 2) <= std_logic_vector(to_unsigned(estado_t'pos(estado), 4));
    LED(9 downto 6) <= (others => '0');
    LED(10)        <= tick;
    LED(15 downto 11) <= (others => '0');

end architecture rtl;
