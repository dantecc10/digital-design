import { urlAPI } from './config.js';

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

export const obtenerPracticas = () => peticion(urlAPI('/api/practicas'));
export const obtenerPractica = (id) => peticion(urlAPI(`/api/practicas/${encodeURIComponent(id)}`));
export const obtenerSalud = () => peticion(urlAPI('/api/health'));

// --- Proyecto: decodificador fisico + ESP32 ---
export const obtenerPasos = () => peticion(urlAPI('/api/pasos'));
export const obtenerEstadoESP = () => peticion(urlAPI('/api/esp/estado'));
export const obtenerHistoricoESP = (n = 50) => peticion(urlAPI(`/api/esp/historico?n=${n}`));
export const obtenerConfigESP = () => peticion(urlAPI('/api/esp/config'));
export const limpiarHistoricoESP = () => peticion(urlAPI('/api/esp/limpiar'), { method: 'POST' });

export function enviarLecturaESP(lectura) {
  return peticion(urlAPI('/api/esp/lectura'), {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(lectura),
  });
}

export function simular({ practica, testbench, generics }) {
  return peticion(urlAPI('/api/simular'), {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ practica, testbench, generics }),
  });
}
