-- ============================================================================
-- banco_ff_tb.vhd - Testbench del banco de flip-flops (practica 07)
-- ============================================================================
--
-- Prueba el reset y las cuatro filas de la tabla del JK, ademas del D y del T.
-- El divisor se baja a 2 ciclos para que la simulacion sea corta. En vez de
-- contar ciclos a ciegas, el testbench espera a que la señal cambie (wait
-- until ... for ...) y asi no depende de la fase exacta del divisor.
--
--     make sim TB=banco_ff_tb.vhd
--     make sim TB=banco_ff_tb.vhd SIM_ARGS="-gDIVISOR=5"
-- ============================================================================

library ieee;
use ieee.std_logic_1164.all;

use work.tb_utils.all;

entity banco_ff_tb is
    generic (
        DIVISOR : positive := 2
    );
end entity banco_ff_tb;

architecture tb of banco_ff_tb is

    constant PERIODO : time := 10 ns;
    constant ESPERA  : time := 200 * PERIODO;

    signal clk : std_logic := '0';
    signal sw  : std_logic_vector(15 downto 0) := (others => '0');
    signal led : std_logic_vector(15 downto 0);

begin

    reloj : process
    begin
        clk_gen(clk, PERIODO);
    end process reloj;

    dut : entity work.banco_ff
        generic map (
            DIVISOR => DIVISOR
        )
        port map (
            CLK100MHZ => clk,
            SW        => sw,
            LED       => led
        );

    estimulo : process
        variable anterior : std_logic;
    begin
        ---------------------------------------------------------------
        -- Reset: los tres Q a cero
        ---------------------------------------------------------------
        sw <= (others => '0');
        sw(15) <= '1';
        wait for 10 * PERIODO;
        comprobar(led(2 downto 0), "000", "reset pone los tres Q a 0");
        comprobar(led(15 downto 3), (15 downto 3 => '0'), "LEDs sin uso a 0");

        sw(15) <= '0';
        wait for 10 * PERIODO;

        ---------------------------------------------------------------
        -- D: copia el valor de SW(0)
        ---------------------------------------------------------------
        sw(0) <= '1';
        wait until led(0) = '1' for ESPERA;
        comprobar_bit(led(0), '1', "D copia un 1");

        sw(0) <= '0';
        wait until led(0) = '0' for ESPERA;
        comprobar_bit(led(0), '0', "D copia un 0");

        ---------------------------------------------------------------
        -- JK: puesta a 1, puesta a 0 y alternancia
        ---------------------------------------------------------------
        sw(1) <= '1';                 -- J=1 K=0 -> poner a 1
        sw(2) <= '0';
        wait until led(1) = '1' for ESPERA;
        comprobar_bit(led(1), '1', "JK: J=1 K=0 pone a 1");

        sw(1) <= '0';                 -- J=0 K=1 -> poner a 0
        sw(2) <= '1';
        wait until led(1) = '0' for ESPERA;
        comprobar_bit(led(1), '0', "JK: J=0 K=1 pone a 0");

        sw(1) <= '0';                 -- J=0 K=0 -> mantiene
        sw(2) <= '0';
        wait for 8 * PERIODO;
        comprobar_bit(led(1), '0', "JK: J=0 K=0 mantiene");

        sw(1) <= '1';                 -- J=1 K=1 -> alterna
        sw(2) <= '1';
        anterior := led(1);
        wait until led(1) /= anterior for ESPERA;
        comprobar_bit(led(1), not anterior, "JK: J=1 K=1 alterna");

        ---------------------------------------------------------------
        -- T: alterna mientras T=1, se queda quieto cuando T=0
        ---------------------------------------------------------------
        sw(3) <= '1';
        anterior := led(2);
        wait until led(2) /= anterior for ESPERA;
        comprobar_bit(led(2), not anterior, "T alterna con T=1");

        sw(3) <= '0';
        wait for 8 * PERIODO;
        comprobar_bit(led(2), not anterior, "T mantiene con T=0");

        fin_sim("banco_ff");
    end process;

end architecture tb;
