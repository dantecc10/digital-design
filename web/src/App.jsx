import { useEffect, useState } from 'react';
import { obtenerPracticas, obtenerSalud } from './api.js';
import PracticaList from './components/PracticaList.jsx';
import PracticaDetalle from './components/PracticaDetalle.jsx';
import Playground from './components/Playground.jsx';
import DecodificadorFisico from './components/DecodificadorFisico.jsx';
import PasosMontaje from './components/PasosMontaje.jsx';

export default function App() {
  const [practicas, setPracticas] = useState([]);
  const [seleccionada, setSeleccionada] = useState(null);
  const [salud, setSalud] = useState(null);
  const [pestaña, setPestaña] = useState('simulador');
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    let vivo = true;
    Promise.all([obtenerPracticas(), obtenerSalud().catch(() => null)])
      .then(([lista, estado]) => {
        if (!vivo) return;
        setPracticas(lista.practicas || []);
        setSeleccionada(lista.practicas?.[0]?.id || null);
        setSalud(estado);
      })
      .catch((e) => vivo && setError(e.message))
      .finally(() => vivo && setCargando(false));
    return () => { vivo = false; };
  }, []);

  const practica = practicas.find((p) => p.id === seleccionada);

  return (
    <div className="app">
      <header className="cabecera">
        <div className="marca">
          <span className="logo" aria-hidden="true">◈</span>
          <div>
            <h1>Simulador de Prácticas</h1>
            <p>Diseño Digital · Nexys 4 DDR · VHDL + GHDL</p>
          </div>
        </div>
        <nav className="pestañas" aria-label="Secciones">
          <button
            className={pestaña === 'simulador' ? 'activa' : ''}
            onClick={() => setPestaña('simulador')}
          >Simulador</button>
          <button
            className={pestaña === 'playground' ? 'activa' : ''}
            onClick={() => setPestaña('playground')}
          >Playground de compuertas</button>
          <button
            className={pestaña === 'decodificador' ? 'activa' : ''}
            onClick={() => setPestaña('decodificador')}
          >Proyecto ESP32</button>
          <button
            className={pestaña === 'montaje' ? 'activa' : ''}
            onClick={() => setPestaña('montaje')}
          >Montaje por pasos</button>
        </nav>
        <div className={`estado-toolchain ${salud ? 'bien' : ''}`} title={salud?.repositorio || ''}>
          <span className="punto" />
          {salud ? `${salud.practicas} prácticas · GHDL listo` : 'toolchain no disponible'}
        </div>
      </header>

      {error && <div className="aviso error">No se pudo conectar con el backend: {error}</div>}

      <main className="cuerpo">
        {pestaña === 'playground' ? (
          <Playground />
        ) : pestaña === 'decodificador' ? (
          <DecodificadorFisico />
        ) : pestaña === 'montaje' ? (
          <PasosMontaje />
        ) : cargando ? (
          <div className="cargando">Cargando prácticas…</div>
        ) : (
          <>
            <PracticaList
              practicas={practicas}
              seleccionada={seleccionada}
              onSeleccionar={setSeleccionada}
            />
            <section className="detalle">
              {practica ? (
                <PracticaDetalle key={practica.id} practica={practica} />
              ) : (
                <div className="vacio">No hay prácticas con manifiesto válido.</div>
              )}
            </section>
          </>
        )}
      </main>

      <footer className="pie">
        <span>Hecho con React + Vite · simulación real con GHDL</span>
        <code>make web</code>
      </footer>
    </div>
  );
}
