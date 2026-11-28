import { useEffect, useMemo, useState } from 'react';
import { obtenerPractica, simular } from '../api.js';
import WaveformViewer from './WaveformViewer.jsx';

function Diagrama({ puertos, top }) {
  const entradas = puertos.filter((p) => p.direccion === 'in');
  const salidas = puertos.filter((p) => p.direccion === 'out');
  const alto = Math.max(180, 40 + Math.max(entradas.length, salidas.length) * 42);
  const cy = alto / 2;

  const posicion = (lista, lado) => lista.map((p, i) => ({
    ...p,
    y: 30 + i * 42,
    x: lado === 'izquierda' ? 20 : 530,
  }));

  return (
    <svg className="diagrama" viewBox={`0 0 720 ${alto}`} role="img" aria-label={`Diagrama de ${top}`}>
      <rect x="250" y={cy - 42} width="220" height="84" rx="10" className="bloque" />
      <text x="360" y={cy - 12} textAnchor="middle" className="bloque-titulo">{top}</text>
      <text x="360" y={cy + 12} textAnchor="middle" className="bloque-sub">entidad VHDL</text>

      {posicion(entradas, 'izquierda').map((p) => (
        <g key={p.nombre}>
          <line x1="150" y1={p.y} x2="250" y2={cy} className="cable" />
          <rect x="20" y={p.y - 15} width="130" height="30" rx="6" className="puerto in" />
          <text x="85" y={p.y + 4} textAnchor="middle" className="puerto-texto">
            {p.nombre}{p.ancho > 1 ? `[${p.ancho - 1}:0]` : ''}
          </text>
        </g>
      ))}
      {posicion(salidas, 'derecha').map((p) => (
        <g key={p.nombre}>
          <line x1="470" y1={cy} x2="530" y2={p.y} className="cable" />
          <rect x="530" y={p.y - 15} width="170" height="30" rx="6" className="puerto out" />
          <text x="615" y={p.y + 4} textAnchor="middle" className="puerto-texto">
            {p.nombre}{p.ancho > 1 ? `[${p.ancho - 1}:0]` : ''}
          </text>
        </g>
      ))}
    </svg>
  );
}

export default function PracticaDetalle({ practica }) {
  const [detalle, setDetalle] = useState(practica);
  const [tb, setTb] = useState(practica.testbenches?.[0]?.archivo || '');
  const [generics, setGenerics] = useState({});
  const [resultado, setResultado] = useState(null);
  const [simulando, setSimulando] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    let vivo = true;
    setResultado(null);
    setError('');
    obtenerPractica(practica.id)
      .then((datos) => vivo && setDetalle(datos))
      .catch(() => vivo && setDetalle(practica));
    return () => { vivo = false; };
  }, [practica]);

  const testbench = useMemo(
    () => detalle.testbenches?.find((t) => t.archivo === tb) || detalle.testbenches?.[0],
    [detalle, tb],
  );

  useEffect(() => {
    if (!testbench) return;
    const valores = {};
    for (const nombre of testbench.generics || []) {
      const definicion = (detalle.generics || []).find((g) => g.nombre === nombre);
      valores[nombre] = definicion?.sim_valor ?? definicion?.valor ?? 2;
    }
    setGenerics(valores);
  }, [testbench, detalle]);

  const lanzar = async () => {
    setSimulando(true);
    setError('');
    setResultado(null);
    try {
      const datos = await simular({
        practica: detalle.id,
        testbench: testbench.archivo,
        generics,
      });
      setResultado(datos);
    } catch (e) {
      setError(e.message);
    } finally {
      setSimulando(false);
    }
  };

  return (
    <div className="contenido">
      <div className="cabecera-detalle">
        <div>
          <span className={`etiqueta tema-${detalle.tema}`}>{detalle.tema}</span>
          <h2>{detalle.titulo}</h2>
          <p className="objetivo">{detalle.objetivo}</p>
        </div>
        <div className="identificador"><code>{detalle.id}</code></div>
      </div>

      {detalle.descripcion && <p className="descripcion">{detalle.descripcion}</p>}

      <Diagrama puertos={detalle.puertos || []} top={detalle.top} />

      <div className="controles">
        <label>
          Testbench
          <select value={tb} onChange={(e) => setTb(e.target.value)}>
            {(detalle.testbenches || []).map((t) => (
              <option key={t.archivo} value={t.archivo}>{t.top}</option>
            ))}
          </select>
        </label>

        {(testbench?.generics || []).map((nombre) => {
          const definicion = (detalle.generics || []).find((g) => g.nombre === nombre);
          return (
            <label key={nombre} title={definicion?.descripcion}>
              {nombre}
              <input
                type="number"
                min="1"
                max="10000000"
                value={generics[nombre] ?? ''}
                onChange={(e) => setGenerics((g) => ({ ...g, [nombre]: Number(e.target.value) }))}
              />
            </label>
          );
        })}

        <button className="boton-simular" onClick={lanzar} disabled={simulando || !testbench}>
          {simulando ? 'Simulando…' : '▶ Simular'}
        </button>
      </div>

      {testbench?.descripcion && <p className="nota">{testbench.descripcion}</p>}
      {error && <div className="aviso error">{error}</div>}

      {resultado && (
        <section className="resultado">
          <div className="resultado-cabecera">
            <h3>Resultado</h3>
            <span className={`badge ${resultado.ok ? 'ok' : 'fallo'}`}>
              {resultado.ok ? '✓ simulación correcta' : '✗ fallo en el testbench'}
            </span>
          </div>
          {resultado.onda && <WaveformViewer onda={resultado.onda} />}
          <details className="log" open={!resultado.ok}>
            <summary>Log de GHDL</summary>
            <pre>{resultado.log}</pre>
          </details>
          <details className="log">
            <summary>Comando ejecutado</summary>
            <pre><code>{resultado.comando}</code></pre>
          </details>
        </section>
      )}

      <details className="extra">
        <summary>README de la práctica</summary>
        <pre>{detalle.readme || 'Sin README'}</pre>
      </details>
      {(detalle.bibliografia || []).length > 0 && (
        <div className="bibliografia">
          <strong>Referencias:</strong>{' '}
          {detalle.bibliografia.map((r) => <code key={r}>{r}</code>)}
        </div>
      )}
    </div>
  );
}
