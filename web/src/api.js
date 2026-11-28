async function peticion(url, opciones) {
  const respuesta = await fetch(url, opciones);
  let datos;
  try {
    datos = await respuesta.json();
  } catch {
    throw new Error(`El servidor devolvió una respuesta no válida (${respuesta.status})`);
  }
  if (!respuesta.ok) {
    throw new Error(datos.error || `Error ${respuesta.status}`);
  }
  return datos;
}

export const obtenerPracticas = () => peticion('/api/practicas');
export const obtenerPractica = (id) => peticion(`/api/practicas/${encodeURIComponent(id)}`);
export const obtenerSalud = () => peticion('/api/health');

export function simular({ practica, testbench, generics }) {
  return peticion('/api/simular', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ practica, testbench, generics }),
  });
}
