-- ============================================================================
-- registro_contador.vhd - Registro de desplazamiento + contador mod-N (08)
-- ============================================================================
--
-- Dos bloques secuenciales que comparten reloj y habilitacion:
--
--   * Un registro de desplazamiento de 8 bits (LED(7:0)).
--       SW(0)  dato serial que entra por la derecha
--       SW(1)  1 = cargar el patron A5, 0 = desplazar a la izquierda
--
--   * Un contador modular de 4 bits (LED(11:8)).
--       Cuenta de 0 a MODULO-1 y vuelve a 0.
--
--       SW(15) reset asincrono a nivel alto
--
-- El divisor DIVISOR baja el reloj de 100 MHz a una velocidad visible en la
-- placa (por defecto, un evento cada 0,5 s). En simulacion se pone a 2.
-- ============================================================================

library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity registro_contador is
    generic (
        DIVISOR : positive := 50000000;
        MODULO  : positive := 10
    );
    port (
        CLK100MHZ : in  std_logic;
        SW        : in  std_logic_vector(15 downto 0);
        LED       : out std_logic_vector(15 downto 0)
    );
end entity registro_contador;

architecture rtl of registro_contador is

    constant PATRON : std_logic_vector(7 downto 0) := x"A5";

    signal desplazamiento : std_logic_vector(7 downto 0) := (others => '0');
    signal cuenta         : unsigned(3 downto 0) := (others => '0');
    signal tick           : std_logic := '0';

    signal serial : std_logic;
    signal carga  : std_logic;
    signal rst    : std_logic;

begin

    serial <= SW(0);
    carga  <= SW(1);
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

    -- Registro de desplazamiento: carga en paralelo o desplaza un bit.
    reg : process (CLK100MHZ)
    begin
        if rising_edge(CLK100MHZ) then
            if rst = '1' then
                desplazamiento <= (others => '0');
            elsif tick = '1' then
                if carga = '1' then
                    desplazamiento <= PATRON;
                else
                    desplazamiento <= desplazamiento(6 downto 0) & serial;
                end if;
            end if;
        end if;
    end process reg;

    -- Contador modular: 0, 1, ... MODULO-1, 0, ...
    cont : process (CLK100MHZ)
    begin
        if rising_edge(CLK100MHZ) then
            if rst = '1' then
                cuenta <= (others => '0');
            elsif tick = '1' then
                if cuenta = to_unsigned(MODULO - 1, cuenta'length) then
                    cuenta <= (others => '0');
                else
                    cuenta <= cuenta + 1;
                end if;
            end if;
        end if;
    end process cont;

    LED(7 downto 0)   <= desplazamiento;
    LED(11 downto 8)  <= std_logic_vector(cuenta);
    LED(15 downto 12) <= (others => '0');

end architecture rtl;
