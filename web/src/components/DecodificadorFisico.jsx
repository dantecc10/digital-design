import { useCallback, useEffect, useState } from 'react';
import {
  enviarLecturaESP,
  obtenerConfigESP,
  obtenerEstadoESP,
  obtenerHistoricoESP,
  limpiarHistoricoESP,
} from '../api.js';
import Display7Seg from './Display7Seg.jsx';

const SEG_CLAVES = ['A', 'B', 'C', 'D', 'E', 'F', 'G'];
const DIP_CLAVES = ['D', 'C', 'B', 'A'];
const GPIO_SEG = { A: 36, B: 39, C: 34, D: 35, E: 32, F: 33, G: 25 };
const GPIO_DIP = { D: 26, C: 27, B: 14, A: 13 };

// Segmentos encendidos por digito (catodo comun). Fuente: project/context2.txt
const PATRON = {
  0: 'abcdef',
  1: 'bc',
  2: 'abdeg',
  3: 'abcdg',
  4: 'bcfg',
  5: 'acdfg',
  6: 'acdefg',
  7: 'abc',
  8: 'abcdefg',
  9: 'abcdfg',
};

function segmentosDeDigito(digito) {
  const s = { A: 0, B: 0, C: 0, D: 0, E: 0, F: 0, G: 0 };
  for (const c of PATRON[digito] || '') s[c.toUpperCase()] = 1;
  return s;
}

function horaCorta(ts) {
  if (!ts) return '—';
  const fecha = new Date(ts);
  if (Number.isNaN(fecha.getTime())) return ts;
  return fecha.toLocaleString();
}

function aCsv(filas) {
  const cab = 'indice,fecha,dispositivo,digito,valido,D,C,B,A,A,B,C,D,E,F,G,rssi';
  const lineas = filas.map((f) =>
    [
      f.indice,
      f.timestamp,
      f.dispositivo,
      f.digito ?? '',
      f.valido ? 1 : 0,
      f.dip?.D, f.dip?.C, f.dip?.B, f.dip?.A,
      f.segmentos?.A, f.segmentos?.B, f.segmentos?.C, f.segmentos?.D,
      f.segmentos?.E, f.segmentos?.F, f.segmentos?.G,
      f.rssi ?? '',
    ].join(','),
  );
  return [cab, ...lineas].join('\n');
}

export default function DecodificadorFisico() {
  const [config, setConfig] = useState(null);
  const [ultima, setUltima] = useState(null);
  const [total, setTotal] = useState(0);
  const [historial, setHistorial] = useState([]);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState('');
  const [auto, setAuto] = useState(true);
  const [dipSim, setDipSim] = useState({ D: 0, C: 0, B: 0, A: 0 });
  const [aviso, setAviso] = useState('');

  const cargar = useCallback(async () => {
    try {
      const [estado, hist, cfg] = await Promise.all([
        obtenerEstadoESP(),
        obtenerHistoricoESP(60),
        obtenerConfigESP().catch(() => null),
      ]);
      setUltima(estado.ultima);
      setTotal(estado.total);
      setHistorial(hist.historial || []);
      setConfig(cfg);
      setError('');
    } catch (e) {
      setError(e.message);
    } finally {
      setCargando(false);
    }
  }, []);

  useEffect(() => { cargar(); }, [cargar]);

  useEffect(() => {
    if (!auto) return undefined;
    const id = setInterval(cargar, 2000);
    return () => clearInterval(id);
  }, [auto, cargar]);

  const limpiar = async () => {
    try {
      await limpiarHistoricoESP();
      await cargar();
      setAviso('Historial limpio.');
    } catch (e) {
      setError(e.message);
    }
  };

  const exportar = () => {
    const blob = new Blob([aCsv(historial)], { type: 'text/csv;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'lecturas-esp32.csv';
    a.click();
    URL.revokeObjectURL(url);
  };

  const enviarSimulada = async () => {
    setAviso('');
    try {
      const digito = DIP_CLAVES.reduce((acc, c) => acc * 2 + (dipSim[c] ? 1 : 0), 0);
      if (digito > 9) {
        setAviso('El DIP vale 10..15: no es un digito BCD valido (igual que en el circuito real).');
      }
      await enviarLecturaESP({
        dispositivo: 'front-simulacion',
        segmentos: segmentosDeDigito(digito),
        dip: dipSim,
        digito: digito <= 9 ? digito : undefined,
        rssi: -50,
      });
      await cargar();
      if (digito <= 9) setAviso(`Lectura de prueba enviada (digito ${digito}).`);
    } catch (e) {
      setError(e.message);
    }
  };

  const segmentos = ultima?.segmentos || {};
  const dip = ultima?.dip || { D: 0, C: 0, B: 0, A: 0 };

  return (
    <div className="deco">
      <div className="deco-cab">
        <div>
          <h2>Decodificador BCD → 7 segmentos · ESP32</h2>
          <p className="deco-sub">
            Estado que la ESP32 lee del circuito fisico y envia al backend.
          </p>
        </div>
        <label className="switch">
          <input type="checkbox" checked={auto} onChange={(e) => setAuto(e.target.checked)} />
          Actualizacion automatica (2 s)
        </label>
      </div>

      {error && <div className="aviso error">No se pudo hablar con el backend: {error}</div>}
      {aviso && <div className="aviso info">{aviso}</div>}

      {cargando ? (
        <div className="cargando">Cargando estado del circuito…</div>
      ) : (
        <>
          <div className="deco-grid">
            <div className="panel display-panel">
              <Display7Seg segmentos={segmentos} width={210} etiqueta={`Digito ${ultima?.digito ?? '—'}`} />
              <div className="digito-grande">{ultima ? (ultima.valido ? ultima.digito : '?') : '—'}</div>
              <div className={`badge ${ultima?.valido ? 'ok' : 'fallo'}`}>
                {ultima ? (ultima.valido ? 'Digito valido' : 'Patron no valido') : 'Sin lectura'}
              </div>
            </div>

            <div className="panel">
              <h3>Estado de la lectura</h3>
              <dl className="datos">
                <dt>Dispositivo</dt><dd>{ultima?.dispositivo || '—'}</dd>
                <dt>Fecha</dt><dd>{horaCorta(ultima?.timestamp)}</dd>
                <dt>RSSI WiFi</dt><dd>{ultima?.rssi != null ? `${ultima.rssi} dBm` : '—'}</dd>
                <dt>Lecturas total</dt><dd>{total}</dd>
                <dt>Fuente</dt><dd>{config ? `${config.segmentos.length} segmentos · ${config.dip.length} entradas` : '—'}</dd>
              </dl>

              <h3>DIP switch (D C B A)</h3>
              <div className="dip">
                {DIP_CLAVES.map((c) => (
                  <div key={c} className={`dip-pos ${dip[c] ? 'on' : ''}`}>
                    <span className="dip-palanca" />
                    <span className="dip-nombre">{c}</span>
                    <span className="dip-gpio">GPIO {GPIO_DIP[c]}</span>
                    <span className="dip-valor">{dip[c]}</span>
                  </div>
                ))}
              </div>
              <p className="nota">
                Valor BCD: {DIP_CLAVES.reduce((acc, c) => acc * 2 + (dip[c] ? 1 : 0), 0)}
              </p>

              <h3>Segmentos</h3>
              <div className="seg-lista">
                {SEG_CLAVES.map((c) => (
                  <span key={c} className={`chip ${segmentos[c] ? 'on' : ''}`}>
                    {c} · GPIO {GPIO_SEG[c]} · {segmentos[c] ? 1 : 0}
                  </span>
                ))}
              </div>
            </div>
          </div>

          <div className="panel">
            <h3>Simular DIP (prueba del circuito)</h3>
            <p className="nota">
              Pulsa las palancas y envia la lectura como si la ESP32 la hubiera leido.
              Util para probar el backend y el historial sin montar el circuito.
            </p>
            <div className="dip dip-sim">
              {DIP_CLAVES.map((c) => (
                <button
                  key={c}
                  type="button"
                  className={`dip-pos ${dipSim[c] ? 'on' : ''}`}
                  onClick={() => setDipSim((d) => ({ ...d, [c]: d[c] ? 0 : 1 }))}
                >
                  <span className="dip-palanca" />
                  <span className="dip-nombre">{c}</span>
                  <span className="dip-valor">{dipSim[c]}</span>
                </button>
              ))}
            </div>
            <div className="acciones">
              <button type="button" className="btn" onClick={enviarSimulada}>Enviar lectura de prueba</button>
              <button type="button" className="btn" onClick={cargar}>Actualizar</button>
              <button type="button" className="btn" onClick={exportar} disabled={!historial.length}>
                Exportar CSV
              </button>
              <button type="button" className="btn peligro" onClick={limpiar} disabled={!total}>
                Limpiar historial
              </button>
            </div>
          </div>

          <div className="panel">
            <h3>Historial de lecturas</h3>
            {historial.length === 0 ? (
              <p className="nota">Aun no hay lecturas. Enciende la ESP32 o envia una de prueba.</p>
            ) : (
              <div className="tabla-wrap">
                <table className="tabla">
                  <thead>
                    <tr>
                      <th>#</th><th>Hora</th><th>Digito</th><th>DIP</th>
                      <th>Segmentos</th><th>RSSI</th><th>Estado</th>
                    </tr>
                  </thead>
                  <tbody>
                    {historial.map((f) => (
                      <tr key={f.indice} className={f.valido ? '' : 'fila-mala'}>
                        <td>{f.indice}</td>
                        <td>{horaCorta(f.timestamp)}</td>
                        <td>{f.valido ? f.digito : '?'}</td>
                        <td>{DIP_CLAVES.map((c) => f.dip?.[c] ?? 0).join('')}</td>
                        <td className="mono">{SEG_CLAVES.map((c) => f.segmentos?.[c] ?? 0).join('')}</td>
                        <td>{f.rssi ?? '—'}</td>
                        <td>{f.valido ? 'OK' : 'invalido'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
}
