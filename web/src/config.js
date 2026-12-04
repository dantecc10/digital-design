// ============================================================================
// Punto unico de referencia a la API del simulador (frontend).
// ============================================================================
// VITE_API_BASE se sustituye en tiempo de COMPILACION (Vite, archivo .env).
//
//   VITE_API_BASE=                                  -> rutas relativas '/api/...'
//        Valor por defecto y recomendado en produccion: el frontend se sirve
//        bajo el mismo dominio que la API (nginx -> 127.0.0.1:1900).
//
//   VITE_API_BASE=https://digital-design.castelancarpinteyro.com
//        Solo si el frontend se sirve desde otro origen distinto.
//
// En produccion no hace falta escribir la IP del servidor: las rutas relativas
// llegan al mismo dominio y nginx las reenvia al puerto 1900.
const base = (import.meta.env.VITE_API_BASE || '').replace(/\/+$/, '');

export const API_BASE = base;
export const urlAPI = (ruta) => `${base}${ruta}`;
