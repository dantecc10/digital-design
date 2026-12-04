// Display de 7 segmentos dibujado con SVG. `segmentos` es {A:0|1, ..., G:0|1}.
const TRAMOS = [
  { k: 'A', x1: 18, y1: 10, x2: 82, y2: 10 },
  { k: 'B', x1: 90, y1: 20, x2: 90, y2: 80 },
  { k: 'C', x1: 90, y1: 100, x2: 90, y2: 160 },
  { k: 'D', x1: 18, y1: 170, x2: 82, y2: 170 },
  { k: 'E', x1: 10, y1: 100, x2: 10, y2: 160 },
  { k: 'F', x1: 10, y1: 20, x2: 10, y2: 80 },
  { k: 'G', x1: 18, y1: 90, x2: 82, y2: 90 },
];

export default function Display7Seg({ segmentos = {}, width = 190, etiqueta = '' }) {
  const valor = TRAMOS.map((t) => (segmentos[t.k] ? 1 : 0)).join('');
  return (
    <svg
      className="display7"
      viewBox="0 0 100 180"
      width={width}
      height={Math.round(width * 1.8)}
      role="img"
      aria-label={etiqueta || `Display 7 segmentos (${valor})`}
    >
      <rect x="0" y="0" width="100" height="180" rx="12" className="display7-caja" />
      {TRAMOS.map((t) => {
        const on = Boolean(segmentos[t.k]);
        return (
          <line
            key={t.k}
            x1={t.x1}
            y1={t.y1}
            x2={t.x2}
            y2={t.y2}
            className={on ? 'display7-seg activo' : 'display7-seg'}
          />
        );
      })}
    </svg>
  );
}
