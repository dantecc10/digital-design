import { useMemo, useState } from 'react';

const OPERACIONES = {
  AND: { simbolo: '&', n: 2, f: (a, b) => a & b },
  OR: { simbolo: '≥1', n: 2, f: (a, b) => a | b },
  XOR: { simbolo: '⊕', n: 2, f: (a, b) => a ^ b },
  NAND: { simbolo: '&̅', n: 2, f: (a, b) => 1 - (a & b) },
  NOR: { simbolo: '≥1̅', n: 2, f: (a, b) => 1 - (a | b) },
  NOT: { simbolo: '1', n: 1, f: (a) => 1 - a },
};

let siguienteId = 1;
const nuevoId = (prefijo) => `${prefijo}${siguienteId++}`;

export default function Playground() {
  const [entradas, setEntradas] = useState([
    { id: 'A', nombre: 'A' },
    { id: 'B', nombre: 'B' },
  ]);
  const [compuertas, setCompuertas] = useState([]);
  const [valores, setValores] = useState({ A: 0, B: 0 });

  const fuentes = useMemo(
    () => [...entradas.map((e) => ({ id: e.id, nombre: e.nombre })),
      ...compuertas.map((g) => ({ id: g.id, nombre: g.id }))],
    [entradas, compuertas],
  );

  const evaluar = (id, asignacion, visitando = new Set()) => {
    if (asignacion[id] !== undefined) return asignacion[id];
    if (visitando.has(id)) return null;
    const compuerta = compuertas.find((g) => g.id === id);
    if (!compuerta) return null;
    const nuevosVisitando = new Set(visitando).add(id);
    const args = compuerta.entradas.map((e) => evaluar(e, asignacion, nuevosVisitando));
    if (args.some((v) => v === null)) return null;
    return OPERACIONES[compuerta.tipo].f(...args);
  };

  const usadas = new Set(compuertas.flatMap((g) => g.entradas));
  const salidas = compuertas.filter((g) => !usadas.has(g.id));

  const tabla = useMemo(() => {
    const filas = [];
    for (let mascara = 0; mascara < 2 ** entradas.length; mascara += 1) {
      const asignacion = {};
      entradas.forEach((e, i) => {
        asignacion[e.id] = (mascara >> (entradas.length - 1 - i)) & 1;
      });
      filas.push({
        entradas: entradas.map((e) => asignacion[e.id]),
        salidas: salidas.map((g) => evaluar(g.id, asignacion)),
      });
    }
    return filas;
  }, [entradas, compuertas, salidas.length]);

  const posiciones = useMemo(() => {
    const mapa = {};
    const profundidad = (id, visitando = new Set()) => {
      if (visitando.has(id)) return 0;
      if (id.startsWith('A') || entradas.some((e) => e.id === id)) return 0;
      const g = compuertas.find((x) => x.id === id);
      if (!g) return 0;
      return 1 + Math.max(0, ...g.entradas.map((e) => profundidad(e, new Set(visitando).add(id))));
    };
    entradas.forEach((e) => { mapa[e.id] = { x: 30, y: 40 + entradas.indexOf(e) * 70 }; });
    const porColumna = {};
    compuertas.forEach((g) => {
      const col = profundidad(g.id);
      const fila = porColumna[col] || 0;
      porColumna[col] = fila + 1;
      mapa[g.id] = { x: 30 + col * 190, y: 40 + fila * 70 };
    });
    return mapa;
  }, [entradas, compuertas]);

  const anchoSvg = Math.max(620, 30 + Math.max(0, ...Object.values(posiciones).map((p) => p.x)) + 180);
  const altoSvg = Math.max(240, 40 + Math.max(entradas.length, compuertas.length) * 70);

  const anyadirCompuerta = (tipo) => {
    const entrada = nuevoId('G');
    const disponibles = fuentes.slice(-2).map((f) => f.id);
    while (disponibles.length < OPERACIONES[tipo].n) disponibles.push(disponibles[0] || 'A');
    setCompuertas((g) => [...g, { id: entrada, tipo, entradas: disponibles.slice(0, OPERACIONES[tipo].n) }]);
  };

  const cargarSumador = () => {
    siguienteId = 1;
    setEntradas([{ id: 'A', nombre: 'A' }, { id: 'B', nombre: 'B' }]);
    setValores({ A: 0, B: 0 });
    setCompuertas([
      { id: 'G1', tipo: 'XOR', entradas: ['A', 'B'] },
      { id: 'G2', tipo: 'AND', entradas: ['A', 'B'] },
    ]);
    siguienteId = 3;
  };

  return (
    <div className="playground">
      <div className="playground-cabecera">
        <div>
          <h2>Playground de compuertas</h2>
          <p>Construye un circuito combinacional y mira su tabla de verdad al instante, sin toolchain.</p>
        </div>
        <button className="boton-simular" onClick={cargarSumador}>Cargar ejemplo: sumador</button>
      </div>

      <div className="playground-rejilla">
        <section className="panel">
          <h3>1. Entradas</h3>
          <div className="interruptores">
            {entradas.map((e) => (
              <button
                key={e.id}
                className={`interruptor ${valores[e.id] ? 'encendido' : ''}`}
                onClick={() => setValores((v) => ({ ...v, [e.id]: 1 - (v[e.id] || 0) }))}
              >
                <strong>{e.nombre}</strong>
                <span>{valores[e.id] ? '1' : '0'}</span>
              </button>
            ))}
          </div>
          <div className="botones-pequenos">
            <button
              disabled={entradas.length >= 4}
              onClick={() => {
                const nombre = String.fromCharCode(65 + entradas.length);
                setEntradas((es) => [...es, { id: nombre, nombre }]);
                setValores((v) => ({ ...v, [nombre]: 0 }));
              }}
            >+ Entrada</button>
            <button
              disabled={entradas.length <= 1}
              onClick={() => setEntradas((es) => es.slice(0, -1))}
            >− Entrada</button>
          </div>

          <h3>2. Compuertas</h3>
          <div className="paleta">
            {Object.keys(OPERACIONES).map((tipo) => (
              <button key={tipo} onClick={() => anyadirCompuerta(tipo)}>+ {tipo}</button>
            ))}
          </div>

          <div className="lista-compuertas">
            {compuertas.map((g) => (
              <div className="fila-compuerta" key={g.id}>
                <strong>{g.id}</strong>
                <span className="tipo">{g.tipo}</span>
                {g.entradas.map((entrada, i) => (
                  <select
                    key={i}
                    value={entrada}
                    onChange={(e) => setCompuertas((gs) => gs.map((x) =>
                      x.id === g.id
                        ? { ...x, entradas: x.entradas.map((v, j) => (j === i ? e.target.value : v)) }
                        : x))}
                  >
                    {fuentes.filter((f) => f.id !== g.id).map((f) => (
                      <option key={f.id} value={f.id}>{f.nombre}</option>
                    ))}
                  </select>
                ))}
                <span className="valor">{evaluar(g.id, valores) ?? '?'}</span>
                <button
                  className="borrar"
                  title="Borrar compuerta"
                  onClick={() => setCompuertas((gs) => gs.filter((x) => x.id !== g.id))}
                >×</button>
              </div>
            ))}
            {compuertas.length === 0 && <p className="ayuda">Añade una compuerta para empezar.</p>}
          </div>
        </section>

        <section className="panel">
          <h3>3. Circuito</h3>
          <div className="lienzo">
            <svg viewBox={`0 0 ${anchoSvg} ${altoSvg}`} role="img" aria-label="Circuito combinacional">
              {compuertas.flatMap((g) => g.entradas.map((origen, i) => {
                const a = posiciones[origen];
                const b = posiciones[g.id];
                if (!a || !b) return null;
                const y2 = b.y - 8 + i * 12;
                return <path key={`${g.id}-${origen}-${i}`} className="cable-logico"
                  d={`M ${a.x + 110} ${a.y} C ${a.x + 150} ${a.y}, ${b.x - 40} ${y2}, ${b.x} ${y2}`} />;
              }))}
              {entradas.map((e) => (
                <g key={e.id} transform={`translate(${posiciones[e.id].x},${posiciones[e.id].y})`}>
                  <rect width="110" height="34" rx="6" className="nodo-entrada" />
                  <text x="55" y="22" textAnchor="middle" className="texto-nodo">
                    {e.nombre} = {valores[e.id]}
                  </text>
                </g>
              ))}
              {compuertas.map((g) => (
                <g key={g.id} transform={`translate(${posiciones[g.id].x},${posiciones[g.id].y})`}>
                  <rect width="120" height="46" rx="8" className="nodo-compuerta" />
                  <text x="60" y="19" textAnchor="middle" className="texto-nodo">{g.tipo}</text>
                  <text x="60" y="36" textAnchor="middle" className="texto-nodo-pequeno">
                    {g.id} → {evaluar(g.id, valores) ?? '?'}
                  </text>
                </g>
              ))}
            </svg>
          </div>
        </section>

        <section className="panel tabla-panel">
          <h3>4. Tabla de verdad</h3>
          <table className="tabla-verdad">
            <thead>
              <tr>
                {entradas.map((e) => <th key={e.id}>{e.nombre}</th>)}
                {salidas.map((g) => <th key={g.id} className="salida">{g.id}</th>)}
              </tr>
            </thead>
            <tbody>
              {tabla.map((fila, i) => (
                <tr key={i} className={entradas.every((_, j) => fila.entradas[j] === valores[entradas[j].id]) ? 'actual' : ''}>
                  {fila.entradas.map((v, j) => <td key={j}>{v}</td>)}
                  {fila.salidas.map((v, j) => <td key={j} className="salida">{v ?? '?'}</td>)}
                </tr>
              ))}
            </tbody>
          </table>
          <p className="ayuda">La fila resaltada corresponde al valor actual de las entradas.</p>
        </section>
      </div>
    </div>
  );
}
