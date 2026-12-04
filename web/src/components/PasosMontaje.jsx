import { useEffect, useState } from 'react';
import { obtenerPasos } from '../api.js';

export default function PasosMontaje() {
  const [pasos, setPasos] = useState([]);
  const [actual, setActual] = useState(1);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    obtenerPasos()
      .then((datos) => { setPasos(datos.pasos); setCargando(false); })
      .catch((e) => { setError(e.message); setCargando(false); });
  }, []);

  const paso = pasos.find((p) => p.numero === actual);

  return (
    <div className="pasos">
      <div className="deco-cab">
        <div>
          <h2>Montaje por pasos</h2>
          <p className="deco-sub">
            Sigue el circuito poco a poco: lo ya cableado se ve atenuado y el paso
            actual a color. Guia completa en{' '}
            <a href="/proyecto/assembling-guide.md" target="_blank" rel="noreferrer">
              project/assembling-guide.md
            </a>.
          </p>
        </div>
      </div>

      {error && <div className="aviso error">No se pudieron cargar los pasos: {error}</div>}
      {cargando ? (
        <div className="cargando">Cargando pasos de montaje…</div>
      ) : (
        <>
          <div className="pasos-nav">
            <button className="btn" disabled={actual <= 1} onClick={() => setActual(actual - 1)}>
              ← Anterior
            </button>
            <div className="pasos-indice">
              {pasos.map((p) => (
                <button
                  key={p.numero}
                  className={`paso-dot ${p.numero === actual ? 'activo' : ''}`}
                  onClick={() => setActual(p.numero)}
                  title={p.titulo}
                >
                  {p.numero}
                </button>
              ))}
            </div>
            <button
              className="btn"
              disabled={actual >= pasos.length}
              onClick={() => setActual(actual + 1)}
            >
              Siguiente →
            </button>
          </div>

          {paso && (
            <div className="panel paso-panel">
              <h3>
                Paso {paso.numero} de {pasos.length} — {paso.titulo}
              </h3>
              <ul className="paso-tareas">
                {paso.tareas.map((tarea, i) => <li key={i}>{tarea}</li>)}
              </ul>
              <img className="paso-img" src={paso.svg} alt={`Paso ${paso.numero}: ${paso.titulo}`} />
              <p className="nota">
                <a href={paso.svg} target="_blank" rel="noreferrer">Abrir SVG</a>
                {' · '}
                <a href={paso.png} target="_blank" rel="noreferrer">Abrir PNG</a>
                {' · '}
                <a href="/proyecto/mapa_protoboard.svg" target="_blank" rel="noreferrer">
                  Mapa completo
                </a>
              </p>
            </div>
          )}
        </>
      )}
    </div>
  );
}
