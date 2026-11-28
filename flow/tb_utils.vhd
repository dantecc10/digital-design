-- ============================================================================
-- tb_utils.vhd - Utilidades compartidas por los testbenches del curso
-- ============================================================================
--
-- Se añade automaticamente a la fase de simulacion desde flow/nexys4ddr.mk
-- (variable TB_SRCS), por lo que NO hay que ponerlo en ADDITIONAL_SRCS y
-- tampoco llega a la sintesis.
--
-- Uso tipico:
--
--     use work.tb_utils.all;
--
--     reloj : process
--     begin
--         clk_gen(clk, 10 ns);          -- se llama una vez; no vuelve
--     end process;
--
--     estimulo : process
--     begin
--         btn <= (others => '1');       -- botones en reposo (activo a nivel bajo)
--         wait for 20 * PERIODO;
--         pulsar(btn(1), PERIODO);      -- una pulsacion = un flanco
--         comprobar(led(3 downto 0), 5, "tras 5 pulsaciones");
--         fin_sim("mi_practica");
--     end process;
-- ============================================================================

library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

package tb_utils is

    -- Generador de reloj. Se llama UNA sola vez desde un proceso: el bucle
    -- es infinito y el procedimiento no retorna.
    procedure clk_gen (
        signal   clk     : inout std_logic;
        constant periodo : time
    );

    -- Simula una pulsacion de un boton ACTIVO A NIVEL BAJO (los de la Nexys):
    -- baja durante 'ciclos' periodos y vuelve a subir otros tantos. Eso da
    -- tiempo al sincronizador de 2 etapas a detectar el flanco.
    procedure pulsar (
        signal   btn     : out std_logic;
        constant periodo : time;
        constant ciclos  : positive := 6
    );

    -- Comprueba que un vector (std_logic_vector) vale lo esperado.
    procedure comprobar (
        signal   observado : in  std_logic_vector;
        constant esperado  : in  std_logic_vector;
        constant etiqueta  : in  string
    );

    -- Igual, pero el valor esperado se da como entero (util para contadores).
    procedure comprobar (
        signal   observado : in  std_logic_vector;
        constant esperado  : in  natural;
        constant etiqueta  : in  string
    );

    -- Comprueba una señal std_logic suelta.
    procedure comprobar_bit (
        signal   observado : in  std_logic;
        constant esperado  : in  std_logic;
        constant etiqueta  : in  string
    );

    -- Reporte final y parada limpia de la simulacion (evita esperar al
    -- --stop-time y genera una onda mucho mas pequena).
    procedure fin_sim (constant etiqueta : string);

end package tb_utils;

package body tb_utils is

    procedure clk_gen (
        signal   clk     : inout std_logic;
        constant periodo : time
    ) is
    begin
        clk <= '0';
        wait for periodo / 2;
        loop
            clk <= not clk;
            wait for periodo / 2;
        end loop;
    end procedure clk_gen;

    procedure pulsar (
        signal   btn     : out std_logic;
        constant periodo : time;
        constant ciclos  : positive := 6
    ) is
    begin
        btn <= '0';
        wait for ciclos * periodo;
        btn <= '1';
        wait for ciclos * periodo;
    end procedure pulsar;

    procedure comprobar (
        signal   observado : in  std_logic_vector;
        constant esperado  : in  std_logic_vector;
        constant etiqueta  : in  string
    ) is
    begin
        assert observado = esperado
            report etiqueta & ": esperado " & to_hstring(esperado) &
                   ", obtenido " & to_hstring(observado)
            severity failure;
        if observado = esperado then
            report "  OK  " & etiqueta severity note;
        end if;
    end procedure comprobar;

    procedure comprobar (
        signal   observado : in  std_logic_vector;
        constant esperado  : in  natural;
        constant etiqueta  : in  string
    ) is
        variable esperado_v : std_logic_vector(observado'length - 1 downto 0);
    begin
        esperado_v := std_logic_vector(to_unsigned(esperado, esperado_v'length));
        comprobar(observado, esperado_v, etiqueta);
    end procedure comprobar;

    procedure comprobar_bit (
        signal   observado : in  std_logic;
        constant esperado  : in  std_logic;
        constant etiqueta  : in  string
    ) is
    begin
        assert observado = esperado
            report etiqueta & ": esperado " & std_logic'image(esperado) &
                   ", obtenido " & std_logic'image(observado)
            severity failure;
        if observado = esperado then
            report "  OK  " & etiqueta severity note;
        end if;
    end procedure comprobar_bit;

    procedure fin_sim (constant etiqueta : string) is
    begin
        report etiqueta & ": TODAS LAS PRUEBAS PASAN" severity note;
        std.env.stop;
        wait;
    end procedure fin_sim;

end package body tb_utils;
