const ETIQUETAS = {
  combinacional: 'Combinacional',
  secuencial: 'Secuencial',
};

const ICONOS = {
  combinacional: '◧',
  secuencial: '◉',
};

export default function PracticaList({ practicas, seleccionada, onSeleccionar }) {
  const grupos = practicas.reduce((acc, p) => {
    const tema = p.tema || 'otro';
    (acc[tema] ||= []).push(p);
    return acc;
  }, {});

  return (
    <aside className="lista">
      <h2>Prácticas</h2>
      <p className="ayuda">Selecciona una práctica para simularla.</p>
      {Object.entries(grupos).map(([tema, items]) => (
        <div className="grupo" key={tema}>
          <h3><span aria-hidden="true">{ICONOS[tema] || '▸'}</span> {ETIQUETAS[tema] || tema}</h3>
          {items.map((p) => (
            <button
              key={p.id}
              className={`tarjeta ${p.id === seleccionada ? 'seleccionada' : ''}`}
              onClick={() => onSeleccionar(p.id)}
            >
              <span className="titulo">{p.titulo}</span>
              <span className="meta">
                <code>{p.top}</code>
                <span className={`dificultad ${p.dificultad || ''}`}>{p.dificultad || '—'}</span>
              </span>
            </button>
          ))}
        </div>
      ))}
    </aside>
  );
}
