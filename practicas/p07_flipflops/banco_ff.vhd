-- ============================================================================
-- banco_ff.vhd - Banco de flip-flops D, JK y T (practica 07)
-- ============================================================================
--
-- Tres biestables basicos, sincronos y con reset:
--
--     SW(0)   D      entrada del flip-flop D
--     SW(1)   J     entrada J del JK
--     SW(2)   K      entrada K del JK
--     SW(3)   T      entrada T del T
--     SW(15)  RST   reset asincrono a nivel alto
--     LED(0)  Q_D
--     LED(1)  Q_JK
--     LED(2)  Q_T
--
-- Los biestables NO cambian en cada ciclo de 100 MHz: un divisor interno
-- genera un pulso de habilitacion cada DIVISOR ciclos. En la placa el valor
-- por defecto (50.000.000) da un cambio cada 0,5 s, visible a simple vista.
-- En simulacion se baja a 2 desde el testbench.
--
-- Tabla del JK:  J K | Q siguiente
--                0 0 | Q (mantiene)
--                0 1 | 0
--                1 0 | 1
--                1 1 | not Q (alterna)
-- ============================================================================

library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity banco_ff is
    generic (
        DIVISOR : positive := 50000000
    );
    port (
        CLK100MHZ : in  std_logic;
        SW        : in  std_logic_vector(15 downto 0);
        LED       : out std_logic_vector(15 downto 0)
    );
end entity banco_ff;

architecture rtl of banco_ff is

    signal q_d  : std_logic := '0';
    signal q_jk : std_logic := '0';
    signal q_t  : std_logic := '0';
    signal tick : std_logic := '0';

    signal d_in : std_logic;
    signal j_in : std_logic;
    signal k_in : std_logic;
    signal t_in : std_logic;
    signal rst  : std_logic;

begin

    d_in <= SW(0);
    j_in <= SW(1);
    k_in <= SW(2);
    t_in <= SW(3);
    rst  <= SW(15);

    -- Divisor de reloj: un pulso de un ciclo cada DIVISOR ciclos.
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

    -- Flip-flop D: copia la entrada en cada habilitacion.
    ff_d : process (CLK100MHZ)
    begin
        if rising_edge(CLK100MHZ) then
            if rst = '1' then
                q_d <= '0';
            elsif tick = '1' then
                q_d <= d_in;
            end if;
        end if;
    end process ff_d;

    -- Flip-flop JK: segun la tabla de la cabecera.
    ff_jk : process (CLK100MHZ)
    begin
        if rising_edge(CLK100MHZ) then
            if rst = '1' then
                q_jk <= '0';
            elsif tick = '1' then
                if j_in = '0' and k_in = '1' then
                    q_jk <= '0';
                elsif j_in = '1' and k_in = '0' then
                    q_jk <= '1';
                elsif j_in = '1' and k_in = '1' then
                    q_jk <= not q_jk;
                end if;
            end if;
        end if;
    end process ff_jk;

    -- Flip-flop T: alterna cuando T=1, mantiene cuando T=0.
    ff_t : process (CLK100MHZ)
    begin
        if rising_edge(CLK100MHZ) then
            if rst = '1' then
                q_t <= '0';
            elsif tick = '1' and t_in = '1' then
                q_t <= not q_t;
            end if;
        end if;
    end process ff_t;

    LED(0)        <= q_d;
    LED(1)        <= q_jk;
    LED(2)        <= q_t;
    LED(15 downto 3) <= (others => '0');

end architecture rtl;
