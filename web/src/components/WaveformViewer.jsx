import { useMemo, useState } from 'react';

const MULTIPLICADOR = { s: 1e9, ms: 1e6, us: 1e3, ns: 1, ps: 1e-3, fs: 1e-6 };
const IZQ = 180;
const DER = 985;
const ANCHO_GRAFICO = DER - IZQ;
const ALTO_FILA = 34;

function formatear(tiempo, timescale) {
  const mul = MULTIPLICADOR[timescale?.unit] ?? 1e-6;
  const ns = tiempo * (timescale?.value ?? 1) * mul;
  if (ns >= 1e6) return `${(ns / 1e6).toFixed(2)} ms`;
  if (ns >= 1e3) return `${(ns / 1e3).toFixed(2)} µs`;
  if (ns >= 1) return `${ns.toFixed(2)} ns`;
  return `${(ns * 1e3).toFixed(2)} ps`;
}

export default function WaveformViewer({ onda }) {
  const maxT = Math.max(onda.max_time || 1, 1);
  const [vista, setVista] = useState({ inicio: 0, fin: maxT });

  const series = useMemo(() => {
    const porId = new Map(onda.signals.map((s) => [s.id, []]));
    for (const cambioTiempo of onda.transitions) {
      for (const cambio of cambioTiempo.changes) {
        if (porId.has(cambio.id)) {
          porId.get(cambio.id).push({ t: cambioTiempo.time, v: cambio.value });
        }
      }
    }
    return onda.signals.map((s) => ({ ...s, puntos: porId.get(s.id) || [] }));
  }, [onda]);

  const x = (t) => IZQ + ((t - vista.inicio) / (vista.fin - vista.inicio)) * ANCHO_GRAFICO;
  const alto = 44 + series.length * ALTO_FILA;

  const zoom = (factor) => {
    setVista((v) => {
      const centro = (v.inicio + v.fin) / 2;
      let span = (v.fin - v.inicio) * factor;
      span = Math.max(maxT / 1000, Math.min(maxT, span));
      let inicio = centro - span / 2;
      let fin = centro + span / 2;
      if (inicio < 0) { inicio = 0; fin = span; }
      if (fin > maxT) { fin = maxT; inicio = maxT - span; }
      return { inicio, fin };
    });
  };

  const mover = (inicio) => {
    const span = vista.fin - vista.inicio;
    setVista({ inicio, fin: inicio + span });
  };

  return (
    <div className="visor">
      <div className="visor-barra">
        <span><strong>{series.length}</strong> señales · {onda.transitions.length} cambios</span>
        <div className="zoom">
          <button onClick={() => zoom(0.5)} title="Acercar">＋</button>
          <button onClick={() => zoom(2)} title="Alejar">－</button>
          <button onClick={() => setVista({ inicio: 0, fin: maxT })}>Todo</button>
          <input
            type="range"
            min="0"
            max={Math.max(0, maxT - (vista.fin - vista.inicio))}
            value={vista.inicio}
            onChange={(e) => mover(Number(e.target.value))}
            aria-label="Desplazar ventana de tiempo"
          />
        </div>
      </div>

      <div className="visor-scroll">
        <svg viewBox={`0 0 1000 ${alto}`} className="onda" role="img" aria-label="Formas de onda de la simulación">
          {/* Rejilla y eje de tiempo */}
          {Array.from({ length: 6 }, (_, i) => {
            const t = vista.inicio + ((vista.fin - vista.inicio) * i) / 5;
            const px = x(t);
            return (
              <g key={i}>
                <line x1={px} y1="22" x2={px} y2={alto} className="rejilla" />
                <text x={px + 3} y="15" className="eje">{formatear(t, onda.timescale)}</text>
              </g>
            );
          })}

          {series.map((s, i) => {
            const y = 44 + i * ALTO_FILA;
            const esBit = s.width === 1;

            const puntos = [{ t: vista.inicio, v: s.puntos.filter((p) => p.t <= vista.inicio).at(-1)?.v ?? '0' },
              ...s.puntos.filter((p) => p.t > vista.inicio && p.t <= vista.fin),
              { t: vista.fin, v: '\\' }];

            const segmentos = [];
            for (let k = 0; k < puntos.length - 1; k += 1) {
              const a = puntos[k];
              const b = puntos[k + 1];
              if (b.t <= a.t) continue;
              segmentos.push({ x1: x(a.t), x2: x(b.t), v: a.v, t: a.t });
            }

            return (
              <g key={s.id}>
                <line x1={IZQ} y1={y} x2={DER} y2={y} className="linea-base" />
                {segmentos.map((seg, k) => (
                  <g key={k}>
                    {esBit ? (
                      <rect
                        x={seg.x1}
                        y={y - 9}
                        width={Math.max(0, seg.x2 - seg.x1)}
                        height="18"
                        className={`nivel ${seg.v === '1' ? 'alto' : seg.v === '0' ? 'bajo' : 'indefinido'}`}
                      />
                    ) : (
                      <line x1={seg.x1} y1={y} x2={seg.x2} y2={y} className="bus" />
                    )}
                    {k > 0 && seg.x2 - seg.x1 > 26 && (
                      <text x={seg.x1 + 3} y={y - (esBit ? 13 : 7)} className="valor">
                        {seg.v === '\\' ? '' : seg.v}
                      </text>
                    )}
                  </g>
                ))}
                <line x1={IZQ - 6} y1={y - 11} x2={IZQ - 6} y2={y + 11} className="marca" />
                <text x="6" y={y - 1} className="nombre-senal">
                  {s.name}
                </text>
                <text x="6" y={y + 11} className="ancho-senal">
                  {s.width === 1 ? '1 bit' : `${s.width} bits`}
                </text>
              </g>
            );
          })}
        </svg>
      </div>
      <p className="aviso-onde">
        Ventana: {formatear(vista.inicio, onda.timescale)} → {formatear(vista.fin, onda.timescale)}
        {' · '}Escala del VCD: {onda.timescale?.value} {onda.timescale?.unit}
      </p>
    </div>
  );
}
