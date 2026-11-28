-- ============================================================================
-- detector_secuencia_tb.vhd - Testbench del detector 1011 (practica 09)
-- ============================================================================
--
-- Envía la cadena 00101101011, que contiene DOS apariciones de 1011, y
-- comprueba que tanto la version Moore como la Mealy las detectan.
-- Se espera al pulso de habilitacion (LED(10)) para sincronizar cada bit,
-- por lo que el testbench funciona con cualquier DIVISOR.
--
--     make sim TB=detector_secuencia_tb.vhd
--     make sim TB=detector_secuencia_tb.vhd SIM_ARGS="-gDIVISOR=5"
-- ============================================================================

library ieee;
use ieee.std_logic_1164.all;

use work.tb_utils.all;

entity detector_secuencia_tb is
    generic (
        DIVISOR : positive := 2
    );
end entity detector_secuencia_tb;

architecture tb of detector_secuencia_tb is

    type bits_t is array (natural range <>) of std_logic;

    constant PERIODO : time := 10 ns;
    constant ESPERA  : time := 400 * PERIODO;
    -- 00101101011 contiene 1011 en 2..5 y 7..10 (no solapados)
    constant CADENA  : bits_t(0 to 10) :=
        ('0', '0', '1', '0', '1', '1', '0', '1', '0', '1', '1');

    signal clk    : std_logic := '0';
    signal sw     : std_logic_vector(15 downto 0) := (others => '0');
    signal led_moore : std_logic_vector(15 downto 0);
    signal led_mealy : std_logic_vector(15 downto 0);

begin

    reloj : process
    begin
        clk_gen(clk, PERIODO);
    end process reloj;

    dut_moore : entity work.detector_moore
        generic map (DIVISOR => DIVISOR)
        port map (CLK100MHZ => clk, SW => sw, LED => led_moore);

    dut_mealy : entity work.detector_mealy
        generic map (DIVISOR => DIVISOR)
        port map (CLK100MHZ => clk, SW => sw, LED => led_mealy);

    estimulo : process
        variable detecciones_moore : natural := 0;
        variable detecciones_mealy : natural := 0;
    begin
        -- Reset
        sw <= (others => '0');
        sw(15) <= '1';
        wait for 10 * PERIODO;
        comprobar_bit(led_moore(0), '0', "reset Moore: sin deteccion");
        comprobar_bit(led_mealy(1), '0', "reset Mealy: sin deteccion");
        comprobar(led_moore(5 downto 2), x"0", "reset Moore: estado S0");
        comprobar(led_mealy(9 downto 6), x"0", "reset Mealy: estado Q0");

        sw(15) <= '0';
        wait for 10 * PERIODO;

        -- Un bit por pulso de habilitacion.
        for i in CADENA'range loop
            sw(0) <= CADENA(i);
            wait until led_moore(10) = '1' for ESPERA;
            wait until led_moore(10) = '0' for ESPERA;

            if led_moore(0) = '1' then
                detecciones_moore := detecciones_moore + 1;
            end if;
            if led_mealy(1) = '1' then
                detecciones_mealy := detecciones_mealy + 1;
            end if;
        end loop;

        assert detecciones_moore = 2
            report "Moore: se esperaban 2 detecciones, hubo " & integer'image(detecciones_moore)
            severity failure;
        assert detecciones_mealy = 2
            report "Mealy: se esperaban 2 detecciones, hubo " & integer'image(detecciones_mealy)
            severity failure;

        report "  OK  Moore detecta 2 veces" severity note;
        report "  OK  Mealy detecta 2 veces" severity note;

        fin_sim("detector_secuencia");
    end process;

end architecture tb;
