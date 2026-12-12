import { useEffect, useState, type FormEvent } from 'react';
import { api } from './api';
import type { I1M_ARTICULO, EstadoPedido } from './types';
import './ventas.css';

export const etiquetas: Record<EstadoPedido, string> = {
  REGISTRADO: 'Por cobrar', PAGADO: 'Pagado', RESERVADO: 'Reserva confirmada',
  EN_ENVIO: 'En camino', ENTREGADO: 'Entregado', ANULADO: 'Anulado',
};

export const acciones: Partial<Record<EstadoPedido, EstadoPedido[]>> = {
  REGISTRADO: ['PAGADO', 'ANULADO'], PAGADO: ['RESERVADO'],
  RESERVADO: ['EN_ENVIO'], EN_ENVIO: ['ENTREGADO'],
};

export const operaciones: Partial<Record<EstadoPedido, string>> = {
  PAGADO: 'Confirmar pago', RESERVADO: 'Confirmar reserva y comprobante',
  EN_ENVIO: 'Registrar despacho', ENTREGADO: 'Confirmar entrega', ANULADO: 'Anular pedido',
};

const soles = new Intl.NumberFormat('es-PE', { style: 'currency', currency: 'PEN' });
export const dinero = (valor: string | number) => soles.format(Number(valor));

function extraerMensajes(data: unknown): string[] {
  if (typeof data === 'string') {
    const texto = data.trim();
    return texto && !texto.startsWith('<') ? [texto] : [];
  }
  if (Array.isArray(data)) return data.flatMap(extraerMensajes);
  if (data && typeof data === 'object') return Object.values(data).flatMap(extraerMensajes);
  return [];
}

export function mensajeError(error: unknown, alternativo: string): string {
  const data = (error as { response?: { data?: unknown } })?.response?.data;
  const mensajes = extraerMensajes(data);
  return mensajes.length ? mensajes.join(' ') : alternativo;
}

export async function mensajeErrorAsync(error: unknown, alternativo: string): Promise<string> {
  const data = (error as { response?: { data?: unknown } })?.response?.data;
  if (data instanceof Blob) {
    try {
      const parsed = JSON.parse(await data.text()) as unknown;
      const mensajes = extraerMensajes(parsed);
      if (mensajes.length) return mensajes.join(' ');
    } catch {
      return alternativo;
    }
  }
  return mensajeError(error, alternativo);
}

export type ProductoVitrina = Pick<I1M_ARTICULO,
  'ArtCod' | 'ArtNom' | 'ArtPreUni' | 'imagen_url' | 'categoria'> & { disponible: boolean };

const portada: Record<string, number> = {
  'ART-001': 0, 'ART-002': 1, 'ART-003': 2, 'ART-005': 3, 'ART-006': 4, 'ART-007': 5,
};

export function priorizarFotos(a: ProductoVitrina | I1M_ARTICULO, b: ProductoVitrina | I1M_ARTICULO) {
  return Number(Boolean(b.imagen_url) || portada[b.ArtCod] !== undefined)
    - Number(Boolean(a.imagen_url) || portada[a.ArtCod] !== undefined);
}

export function FotoProducto({ articulo }: { articulo: ProductoVitrina | I1M_ARTICULO }) {
  const [fallida, setFallida] = useState('');
  const indice = portada[articulo.ArtCod];
  const foto = articulo.imagen_url;
  if (foto && foto !== fallida) {
    return <div className="product-photo"><img src={foto} alt={articulo.ArtNom} loading="lazy"
      referrerPolicy="no-referrer" onError={() => setFallida(foto)} /></div>;
  }
  if (indice !== undefined) {
    return <div role="img" aria-label={'Foto de ' + articulo.ArtNom}
      className={'product-photo studio-photo studio-' + indice} />;
  }
  return <div className="product-photo product-empty" aria-label="Sin fotografía">
    <svg viewBox="0 0 48 48" width="44" height="44" fill="none" stroke="currentColor" strokeWidth="1.4" aria-hidden="true">
      <path d="M7 17 24 8l17 9v17L24 43 7 34V17Zm0 0 17 9 17-9M24 26v17M16 12l16 9" />
    </svg>
    <span>{articulo.categoria || 'Artículo'}</span>
  </div>;
}

export function Acceso({ error, ocupado, entrar, verTienda }: {
  error: string; ocupado: boolean; entrar: (usuario: string, clave: string) => Promise<void>; verTienda: () => void;
}) {
  const [usuario, setUsuario] = useState('');
  const [clave, setClave] = useState('');
  return <main className="login-page">
    <section className="login-brand">
      <span className="brand-mark" aria-hidden="true">V</span>
      <p className="eyebrow">ERP Ingresos · Grupo B</p>
      <h1>Ventas<br />Virtuales</h1>
      <p>Gestiona tu catálogo y acompaña cada pedido desde el registro hasta la entrega.</p>
      <button type="button" className="secondary-button light-outline" onClick={verTienda}>Ver tienda</button>
    </section>
    <section className="login-panel">
      <form className="login-form" onSubmit={(e) => { e.preventDefault(); void entrar(usuario, clave); }}>
        <p className="eyebrow">Acceso del equipo</p>
        <h2>Iniciar sesión</h2>
        <label>Usuario<input required autoComplete="username" value={usuario} onChange={(e) => setUsuario(e.target.value)} /></label>
        <label>Contraseña<input required type="password" autoComplete="current-password" value={clave} onChange={(e) => setClave(e.target.value)} /></label>
        {error && <p role="alert" className="notice error">{error}</p>}
        <button className="primary-button" disabled={ocupado}>{ocupado ? 'Ingresando…' : 'Iniciar sesión'}</button>
      </form>
    </section>
  </main>;
}

export function Vitrina({ volver, panel }: { volver: () => void; panel: boolean }) {
  const [productos, setProductos] = useState<ProductoVitrina[] | null>(null);
  const [error, setError] = useState('');
  const [buscar, setBuscar] = useState('');
  useEffect(() => {
    api.get<ProductoVitrina[]>('/vitrina/').then(({ data }) => setProductos(data))
      .catch(() => setError('No se pudo cargar la tienda.'));
  }, []);
  const visibles = productos?.filter((p) => (p.ArtNom + ' ' + p.categoria).toLocaleLowerCase('es').includes(buscar.trim().toLocaleLowerCase('es'))).sort(priorizarFotos);
  return <main className="store-page">
    <header className="store-header"><strong>Ventas Virtuales</strong><button className="secondary-button" onClick={volver}>{panel ? "Volver al panel" : "Acceso del equipo"}</button></header>
    <div className="store-body">
      <section className="catalog-hero"><p className="eyebrow">Tienda de demostración</p><h1>Tecnología para tu día a día</h1>
        <p>Explora productos, precios y disponibilidad. El equipo registra los pedidos desde su panel.</p></section>
      <label className="catalog-search">Buscar productos<input value={buscar} onChange={(e) => setBuscar(e.target.value)} placeholder="Ej. teclado o accesorios" /></label>
      {error && <p role="alert" className="notice error">{error}</p>}
      {!productos && !error && <p>Cargando catálogo…</p>}
      {visibles?.length === 0 && <p className="empty-state">No hay productos para esta búsqueda.</p>}
      <div className="product-grid">{visibles?.map((articulo) => <article className="product-card" key={articulo.ArtCod}>
        <FotoProducto articulo={articulo} /><div className="product-body">
          <span className="product-category">{articulo.categoria || 'General'}</span>
          <h2>{articulo.ArtNom}</h2><div className="product-price"><strong>{dinero(articulo.ArtPreUni)}</strong>
          <span className={'status-pill ' + (articulo.disponible ? 'available' : 'unavailable')}>{articulo.disponible ? 'Disponible' : 'Agotado'}</span></div>
          <small className="muted">Precio antes de IGV</small>
        </div>
      </article>)}</div>
    </div>
  </main>;
}

type EdicionArticulo = Pick<I1M_ARTICULO,
  'ArtCod' | 'ArtNom' | 'ArtPreUni' | 'ArtStkDis' | 'ArtEstReg' | 'categoria' | 'imagen_url'>;

const articuloVacio: EdicionArticulo = {
  ArtCod: '', ArtNom: '', ArtPreUni: '', ArtStkDis: '0', ArtEstReg: 'A', categoria: '', imagen_url: '',
};

export function EditorArticulo({ articulo, cerrar, guardar }: {
  articulo: I1M_ARTICULO | null; cerrar: () => void; guardar: (datos: EdicionArticulo) => Promise<void>;
}) {
  const [datos, setDatos] = useState<EdicionArticulo>(() => articulo ? {
    ArtCod: articulo.ArtCod, ArtNom: articulo.ArtNom, ArtPreUni: articulo.ArtPreUni,
    ArtStkDis: articulo.ArtStkDis, ArtEstReg: articulo.ArtEstReg,
    categoria: articulo.categoria, imagen_url: articulo.imagen_url,
  } : articuloVacio);
  const [error, setError] = useState('');
  const [guardando, setGuardando] = useState(false);
  const actualizar = (campo: keyof EdicionArticulo, valor: string) => setDatos((actual) => ({ ...actual, [campo]: valor }));
  const enviar = async (e: FormEvent) => {
    e.preventDefault();
    setGuardando(true);
    setError('');
    try {
      const cambios = articulo
        ? Object.fromEntries(Object.entries(datos).filter(([campo, valor]) => articulo[campo] !== valor))
        : datos;
      if (Object.keys(cambios).length) await guardar(cambios as EdicionArticulo);
      else cerrar();
    } catch (fallo) {
      setError(mensajeError(fallo, 'No se pudo guardar el artículo.'));
    } finally {
      setGuardando(false);
    }
  };

  return <section className="surface editor" aria-label="Editor de artículos">
    <div className="section-head"><h2>{articulo ? 'Editar artículo' : 'Nuevo artículo'}</h2>
      <button className="text-button" onClick={cerrar} type="button">Cerrar</button></div>
    <form className="form-grid" onSubmit={enviar}>
      <label>Código<input required readOnly={!!articulo} maxLength={50} value={datos.ArtCod} onChange={(e) => actualizar('ArtCod', e.target.value)} /></label>
      <label>Nombre<input required maxLength={255} value={datos.ArtNom} onChange={(e) => actualizar('ArtNom', e.target.value)} /></label>
      <label>Categoría<input maxLength={40} value={datos.categoria} onChange={(e) => actualizar('categoria', e.target.value)} /></label>
      <label>Precio sin IGV<input required type="number" min="0.01" step="0.01" value={datos.ArtPreUni} onChange={(e) => actualizar('ArtPreUni', e.target.value)} /></label>
      <label>Unidades disponibles<input required type="number" min="0" step="0.01" value={datos.ArtStkDis} onChange={(e) => actualizar('ArtStkDis', e.target.value)} /></label>
      <label>Visibilidad<select value={datos.ArtEstReg} onChange={(e) => actualizar('ArtEstReg', e.target.value)}><option value="A">Activo</option><option value="I">Archivado</option></select></label>
      <label className="full">Enlace de la foto (HTTPS)<input type="url" value={datos.imagen_url} onChange={(e) => actualizar('imagen_url', e.target.value)} placeholder="https://..." /></label>
      {error && <p role="alert" className="notice error full">{error}</p>}
      <div className="full"><button className="primary-button" disabled={guardando}>{guardando ? 'Guardando…' : 'Guardar artículo'}</button></div>
    </form>
  </section>;
}
