import React, { useState, useEffect } from 'react';
import type {
  I1M_ARTICULO,
  I1M_CLIENTE,
  I1T_PEDIDO,
  ItemCarrito,
  EstadoPedido,
} from './types';
import { api } from './api';
import { Acceso, EditorArticulo, FotoProducto, Vitrina, acciones, dinero, etiquetas, mensajeError, mensajeErrorAsync, operaciones, priorizarFotos } from './componentes';

type PaginaPedidos = { results: I1T_PEDIDO[]; count: number };
const porPagina = 10;
const listarPedidos = (page: number, filtros = {}) =>
  api.get<PaginaPedidos>('/pedidos/', { params: { ...filtros, page, page_size: porPagina } });

export function App() {
  const [pestana, setPestana] = useState<'catalogo' | 'carrito' | 'pedidos' | 'clientes'>('catalogo');
  const [tienda, setTienda] = useState(window.location.pathname === '/tienda');
  const [entrando, setEntrando] = useState(false);
  const [guardandoPedido, setGuardandoPedido] = useState(false);
  const [actualizando, setActualizando] = useState(false);
  const [busqueda, setBusqueda] = useState('');
  const [categoria, setCategoria] = useState('');
  const [mostrarArchivados, setMostrarArchivados] = useState(false);
  const [editor, setEditor] = useState<{ articulo: I1M_ARTICULO | null } | null>(null);
  const [sesion, setSesion] = useState<{ usuario: string; simulada: boolean } | null>(null);
  const [cargando, setCargando] = useState(true);
  const [errorCarga, setErrorCarga] = useState('');
  const [referenciaPago, setReferenciaPago] = useState('');
  const [montoPago, setMontoPago] = useState('');
  const [filtros, setFiltros] = useState({ desde: '', hasta: '', estado: '' });
  const [filtrosAplicados, setFiltrosAplicados] = useState<Record<string, string>>({});
  const [pagina, setPagina] = useState(1);
  const [totalPedidos, setTotalPedidos] = useState(0);
  const [buscarCliente, setBuscarCliente] = useState('');
  const [consultando, setConsultando] = useState(false);
  const [resumen, setResumen] = useState<{
    total: number; estados: Record<string, number>; ingresos_completados: string;
    ventas_diarias: { fecha: string; importe: string }[];
    productos: { codigo: string; unidades: string; importe: string }[];
  } | null>(null);

  // Estados de datos maestros y transaccionales
  const [articulos, setArticulos] = useState<I1M_ARTICULO[]>([]);
  const [clientes, setClientes] = useState<I1M_CLIENTE[]>([]);
  const [pedidos, setPedidos] = useState<I1T_PEDIDO[]>([]);
  const [carrito, setCarrito] = useState<ItemCarrito[]>([]);

  // Formulario de Registro de Pedido (I1T_PEDIDO)
  const [cliCod, setCliCod] = useState<string>('');
  const [medCod, setMedCod] = useState<'TRANSFERENCIA' | 'TARJETA' | 'BILLETERA'>('TRANSFERENCIA');
  const [docTipCod, setDocTipCod] = useState<'01' | '03'>('01');
  const [pedDirEnt, setPedDirEnt] = useState<string>('');
  const [pedSolCod, setPedSolCod] = useState<string>(() => crypto.randomUUID());

  // Mensajes de feedback y modal de estado
  const [alerta, setAlerta] = useState<{ tipo: 'ok' | 'error'; msg: string } | null>(null);
  const [pedidoSeleccionado, setPedidoSeleccionado] = useState<I1T_PEDIDO | null>(null);
  const [nuevoEstado, setNuevoEstado] = useState<EstadoPedido>('PAGADO');
  const [motivoEstado, setMotivoEstado] = useState<string>('');

  const cargarIndicadores = async () => {
    const { data } = await api.get('/indicadores/', { params: filtrosAplicados });
    setResumen(data);
  };

  const parametrosReporte = () =>
    Object.fromEntries(Object.entries(filtros).filter(([, valor]) => valor));

  const consultarReporte = async (e: React.FormEvent) => {
    e.preventDefault();
    setAlerta(null);
    if (filtros.desde && filtros.hasta && filtros.desde > filtros.hasta) {
      setAlerta({ tipo: 'error', msg: 'La fecha final debe ser igual o posterior a la inicial.' });
      return;
    }
    setConsultando(true);
    try {
      const params = parametrosReporte();
      const [listado, indicadores] = await Promise.all([
        listarPedidos(1, params),
        api.get('/indicadores/', { params }),
      ]);
      setFiltrosAplicados(params);
      setPedidos(listado.data.results);
      setTotalPedidos(listado.data.count);
      setPagina(1);
      setPedidoSeleccionado(null);
      setResumen(indicadores.data);
    } catch (error) {
      setAlerta({ tipo: 'error', msg: mensajeError(error, 'No se pudo consultar el reporte. Revisa las fechas.') });
    } finally {
      setConsultando(false);
    }
  };

  const limpiarFiltros = async () => {
    setAlerta(null);
    setFiltros({ desde: '', hasta: '', estado: '' });
    setConsultando(true);
    try {
      const [listado, indicadores] = await Promise.all([
        listarPedidos(1, {}),
        api.get('/indicadores/', { params: {} }),
      ]);
      setFiltrosAplicados({});
      setPedidos(listado.data.results);
      setTotalPedidos(listado.data.count);
      setPagina(1);
      setPedidoSeleccionado(null);
      setResumen(indicadores.data);
    } catch (error) {
      setAlerta({ tipo: 'error', msg: mensajeError(error, 'No se pudieron limpiar los filtros.') });
    } finally {
      setConsultando(false);
    }
  };

  const descargarReporte = async () => {
    try {
      const { data } = await api.get<Blob>('/reportes/pedidos.csv', {
        params: filtrosAplicados, responseType: 'blob',
      });
      const url = URL.createObjectURL(data);
      const enlace = document.createElement('a');
      enlace.href = url;
      enlace.download = 'pedidos.csv';
      enlace.click();
      window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    } catch (error) {
      setAlerta({ tipo: 'error', msg: await mensajeErrorAsync(error, 'No se pudo exportar el reporte. Revisa las fechas.') });
    }
  };

  const refrescarPedidos = async (numero = pagina) => {
    try {
      const { data } = await listarPedidos(numero, filtrosAplicados);
      setPedidos(data.results);
      setTotalPedidos(data.count);
      setPagina(numero);
    } catch (error) {
      const status = (error as { response?: { status?: number } })?.response?.status;
      if (status === 404 && numero > 1) {
        const { data } = await listarPedidos(1, filtrosAplicados);
        setPedidos(data.results);
        setTotalPedidos(data.count);
        setPagina(1);
        return;
      }
      throw error;
    }
  };

  const navegar = async (numero: number) => {
    setConsultando(true);
    try {
      await refrescarPedidos(numero);
      setPedidoSeleccionado(null);
    } catch (error) {
      setAlerta({ tipo: 'error', msg: mensajeError(error, 'No se pudo cargar esa página. Vuelve a filtrar los pedidos.') });
    } finally {
      setConsultando(false);
    }
  };

  const refrescarCatalogo = async () => {
    const { data } = await api.get<I1M_ARTICULO[]>('/articulos/');
    setArticulos(data);
  };

  const cargarDatos = async () => {
    setCargando(true);
    setErrorCarga('');
    try {
      const { data } = await api.get('/sesion/');
      setSesion(data);
      const [pedidosApi, clientesApi] = await Promise.all([
        listarPedidos(1), api.get<I1M_CLIENTE[]>('/clientes/'),
        refrescarCatalogo(), cargarIndicadores(),
      ]);
      setPedidos(pedidosApi.data.results);
      setTotalPedidos(pedidosApi.data.count);
      setClientes(clientesApi.data);
      const cliente = clientesApi.data.find((item) => item.CliEstReg === 'A');
      if (cliente) {
        setCliCod(cliente.CliCod);
        setPedDirEnt(cliente.CliDirEnt);
        setDocTipCod(cliente.DocIdeTip === '6' ? '01' : '03');
      }
    } catch (error) {
      const respuesta = error as { response?: { status: number } };
      setErrorCarga(respuesta.response?.status === 403
        ? ''
        : 'No se pudieron cargar los datos de Django.');
    } finally {
      setCargando(false);
    }
  };

  useEffect(() => {
    void cargarDatos();
  }, []);

  const abrirTienda = () => {
    window.history.replaceState(null, '', '/tienda');
    setTienda(true);
  };

  const entrar = async (usuario: string, clave: string) => {
    setEntrando(true);
    setErrorCarga('');
    try {
      await api.get('/acceso/');
      await api.post('/acceso/', { usuario, clave });
      window.location.assign('/');
    } catch (error) {
      setErrorCarga(mensajeError(error, 'No se pudo iniciar sesión. Inténtalo nuevamente.'));
    } finally {
      setEntrando(false);
    }
  };

  // Actualizar dirección por defecto al cambiar de cliente
  const handleClienteChange = (nuevoCliCod: string) => {
    setCliCod(nuevoCliCod);
    const cli = clientes.find((c) => c.CliCod === nuevoCliCod);
    if (cli) {
      setPedDirEnt(cli.CliDirEnt);
      // Si el cliente tiene DNI ('1'), sugerir Boleta ('03')
      if (cli.DocIdeTip !== '6') setDocTipCod('03');
    } else {
      setPedDirEnt('');
    }
  };

  // --- FUNCIONES DEL CARRITO (RE_DetUnicoArt y RE_DetCanPos) ---
  const agregarAlCarrito = (articulo: I1M_ARTICULO) => {
    setAlerta(null);
    if (articulo.ArtEstReg !== 'A') {
      setAlerta({ tipo: 'error', msg: 'Este artículo está archivado.' });
      return;
    }
    const stockMax = parseFloat(articulo.ArtStkDis);
    const existente = carrito.find((item) => item.articulo.ArtCod === articulo.ArtCod);

    if (existente) {
      if (existente.cantidad + 1 > stockMax) {
        setAlerta({
          tipo: 'error',
          msg: `La cantidad supera las unidades disponibles (${stockMax}).`,
        });
        return;
      }
      setCarrito(
        carrito.map((item) =>
          item.articulo.ArtCod === articulo.ArtCod
            ? { ...item, cantidad: item.cantidad + 1 }
            : item
        )
      );
    } else {
      if (stockMax < 1) {
        setAlerta({ tipo: 'error', msg: 'Este artículo está agotado.' });
        return;
      }
      setCarrito([...carrito, { articulo, cantidad: 1 }]);
    }
    setAlerta({ tipo: 'ok', msg: `Se agregó "${articulo.ArtNom}" al carrito.` });
  };

  const cambiarCantidadCarrito = (artCod: string, nuevaCantidad: number) => {
    if (!Number.isFinite(nuevaCantidad)) return;
    setAlerta(null);
    const item = carrito.find((i) => i.articulo.ArtCod === artCod);
    if (!item) return;

    if (nuevaCantidad <= 0) {
      setCarrito(carrito.filter((i) => i.articulo.ArtCod !== artCod));
      return;
    }

    const stockMax = Number(articulos.find((a) => a.ArtCod === artCod)?.ArtStkDis ?? 0);
    if (nuevaCantidad > stockMax) {
      setAlerta({
        tipo: 'error',
        msg: `La cantidad solicitada (${nuevaCantidad}) supera el stock disponible (${stockMax}).`,
      });
      return;
    }

    setCarrito(
      carrito.map((i) =>
        i.articulo.ArtCod === artCod ? { ...i, cantidad: nuevaCantidad } : i
      )
    );
  };

  // --- CÁLCULOS EXACTOS A 2 DECIMALES (RE_DetSubCalc y RE_PedTotCuadre) ---
  const calcularTotales = () => {
    const subtotalCents = carrito.reduce((acc, item) => {
      const precioCents = Math.round(parseFloat(item.articulo.ArtPreUni) * 100);
      return acc + precioCents * item.cantidad;
    }, 0);

    const igvCents = Math.round(subtotalCents * 0.18);
    const totalCents = subtotalCents + igvCents;

    return {
      PedSubTot: (subtotalCents / 100).toFixed(2),
      PedIgvImp: (igvCents / 100).toFixed(2),
      PedTotImp: (totalCents / 100).toFixed(2),
    };
  };

  const totales = calcularTotales();

  // --- CREATE: REGISTRAR PEDIDO VIRTUAL (POST /api/pedidos/) ---
  const confirmarPedido = async (e: React.FormEvent) => {
    e.preventDefault();
    setAlerta(null);

    const clienteActual = clientes.find((c) => c.CliCod === cliCod);
    if (!clienteActual || clienteActual.CliEstReg !== 'A') {
      setAlerta({
        tipo: 'error',
        msg: 'Selecciona un cliente activo.',
      });
      return;
    }

    // Validación Carrito no vacío
    if (carrito.length === 0) {
      setAlerta({ tipo: 'error', msg: 'El carrito está vacío. Agregue al menos un artículo.' });
      return;
    }

    // Validación RE_PedDirObl: dirección obligatoria
    if (!pedDirEnt.trim()) {
      setAlerta({
        tipo: 'error',
        msg: 'Escribe la dirección de entrega.',
      });
      return;
    }

    // Validación RE_TipCompRuc: Factura (01) exige RUC (Tipo Doc 6)
    if (docTipCod === '01' && clienteActual.DocIdeTip !== '6') {
      setAlerta({
        tipo: 'error',
        msg: 'La factura requiere un cliente con RUC.',
      });
      return;
    }

    setGuardandoPedido(true);
    const nuevoPedido = {
      PedSolCod: pedSolCod, CliCod: cliCod, MonCod: 'PEN', MedCod: medCod,
      DocTipCod: docTipCod, PedDirEnt: pedDirEnt.trim(),
      detalles: carrito.map((item) => ({ ArtCod: item.articulo.ArtCod, DetCan: item.cantidad.toFixed(2) })),
    };

    try {
      const { data: pedidoRegistrado } = await api.post<I1T_PEDIDO>('/pedidos/', nuevoPedido);
      setPedidos((actuales) => [
        pedidoRegistrado, ...actuales.filter((pedido) => pedido.PedCod !== pedidoRegistrado.PedCod),
      ]);
      void Promise.all([refrescarCatalogo(), cargarIndicadores(), refrescarPedidos(1)]).catch(() =>
        setAlerta({ tipo: 'error', msg: 'Cambio guardado. Recarga para actualizar las consultas.' }));
      setCarrito([]);
      setPedSolCod(crypto.randomUUID());
      abrirPedido(pedidoRegistrado);
      setPestana('pedidos');
      setAlerta({ tipo: 'ok', msg: 'Pedido registrado por ' + dinero(pedidoRegistrado.PedTotImp) + '.' });
    } catch (error) {
      setAlerta({ tipo: 'error', msg: mensajeError(error, 'No se pudo registrar el pedido.') });
    } finally {
      setGuardandoPedido(false);
    }
  };

  // --- UPDATE / DELETE LÓGICO: CAMBIAR ESTADO (POST /api/pedidos/{id}/estados/) ---
  const actualizarEstadoPedido = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!pedidoSeleccionado) return;
    setAlerta(null);

    // Validación RE_HisAnul: Anular exige motivo obligatorio
    if (nuevoEstado === 'ANULADO' && !motivoEstado.trim()) {
      setAlerta({
        tipo: 'error',
        msg: 'Indica el motivo de la anulación.',
      });
      return;
    }

    setActualizando(true);
    try {
      const ruta = '/pedidos/' + pedidoSeleccionado.PedCod + '/';
      await api.post(ruta + 'estados/', {
        HisEstNue: nuevoEstado,
        HisEstMot: motivoEstado,
        ...(nuevoEstado === 'PAGADO' ? { RefExt: referenciaPago, Monto: montoPago } : {}),
      });
      const { data: pedidoActualizado } = await api.get<I1T_PEDIDO>(ruta);
      void Promise.all([refrescarCatalogo(), cargarIndicadores(), refrescarPedidos(pagina)]).catch(() =>
        setAlerta({ tipo: 'error', msg: 'Cambio guardado. Recarga para actualizar las consultas.' }));
      setPedidos((actuales) => actuales.map((pedido) =>
        pedido.PedCod === pedidoActualizado.PedCod ? pedidoActualizado : pedido));
      abrirPedido(pedidoActualizado);
      setAlerta({ tipo: 'ok', msg: 'Pedido actualizado: ' + etiquetas[pedidoActualizado.PedEstAct] + '.' });
    } catch (error) {
      setAlerta({ tipo: 'error', msg: mensajeError(error, 'No se pudo actualizar el pedido.') });
    } finally {
      setActualizando(false);
    }
  };

  if (tienda) return <Vitrina panel={!!sesion} volver={() => { setTienda(false); window.history.replaceState(null, '', '/'); }} />;
  if (cargando) return <main className="boot" aria-live="polite">Cargando Ventas Virtuales…</main>;
  if (!sesion) return <Acceso error={errorCarga} ocupado={entrando} entrar={entrar} verTienda={abrirTienda} />;

  const cantidadCarrito = carrito.reduce((total, linea) => total + linea.cantidad, 0);
  const categorias = [...new Set(articulos.map((articulo) => articulo.categoria).filter(Boolean))].sort();
  const consulta = busqueda.trim().toLocaleLowerCase('es');
  const articulosVisibles = articulos.filter((articulo) =>
    (articulo.ArtEstReg === 'A' || mostrarArchivados) &&
    (!categoria || articulo.categoria === categoria) &&
    (articulo.ArtNom + ' ' + articulo.ArtCod).toLocaleLowerCase('es').includes(consulta)).sort(priorizarFotos);
  const estados = resumen?.estados ?? {};
  const tabs = [
    { id: 'catalogo', nombre: 'Catálogo', marca: '▦' },
    { id: 'carrito', nombre: 'Carrito', marca: '◫' },
    { id: 'clientes', nombre: 'Clientes', marca: '◎' },
    { id: 'pedidos', nombre: 'Pedidos', marca: '☷' },
  ] as const;

  const abrirPedido = (pedido: I1T_PEDIDO) => {
    setPedidoSeleccionado(pedido);
    setNuevoEstado(acciones[pedido.PedEstAct]?.[0] ?? 'PAGADO');
    setMontoPago(pedido.PedTotImp);
    setReferenciaPago('');
    setMotivoEstado('');
  };

  const salir = async () => {
    try {
      await api.post('/salir/');
      window.location.assign('/');
    } catch {
      setAlerta({ tipo: 'error', msg: 'No se pudo cerrar la sesión.' });
    }
  };

  const guardarArticulo = async (datos: Partial<I1M_ARTICULO>) => {
    if (editor?.articulo) await api.patch('/articulos/' + encodeURIComponent(editor.articulo.ArtCod) + '/', datos);
    else await api.post('/articulos/', datos);
    setEditor(null);
    setAlerta({ tipo: 'ok', msg: 'El artículo se guardó correctamente.' });
    try { await refrescarCatalogo(); }
    catch { setAlerta({ tipo: 'error', msg: 'El artículo se guardó. Recarga el catálogo para verlo.' }); }
  };

  return (
    <div className="workspace">
      <aside className="sidebar">
        <div className="sidebar-brand"><span className="brand-mark" aria-hidden="true">V</span>
          <div><strong>Ventas Virtuales</strong><small>ERP Ingresos · Grupo B</small></div>
        </div>
        <nav aria-label="Navegación principal">{tabs.map((tab) =>
          <button type="button" key={tab.id} aria-current={pestana === tab.id ? 'page' : undefined}
            onClick={() => { setPestana(tab.id); setAlerta(null); }}>
            <span className="nav-icon" aria-hidden="true">{tab.marca}</span>{tab.nombre}
            {tab.id === 'carrito' && cantidadCarrito > 0 && <span className="nav-count">{cantidadCarrito}</span>}
          </button>
        )}</nav>
        <button className="sidebar-store" type="button" onClick={abrirTienda}>Ver tienda <span aria-hidden="true">↗</span></button>
        <div className="sidebar-footer"><span>Tribu Ingresos</span><strong>UNSA</strong></div>
      </aside>
      <div className="workspace-main">
        <header className="topbar">
          <span className="section-trail">Ventas / {tabs.find((tab) => tab.id === pestana)?.nombre}</span>
          <div className="topbar-actions">
            {sesion.simulada && <span className="demo-pill"><i /> Modo demo</span>}
            <span className="user-name">{sesion.usuario}</span>
            <button type="button" className="text-button" onClick={salir}>Cerrar sesión</button>
          </div>
        </header>
        <main className="page-content">
          {errorCarga && <div className="notice error" role="alert">
            <span>{errorCarga}</span>
            <button type="button" className="text-button" onClick={() => void cargarDatos()}>Reintentar</button>
          </div>}
          {alerta && <div className={'notice ' + alerta.tipo} role={alerta.tipo === 'error' ? 'alert' : 'status'}>
            <span>{alerta.msg}</span><button type="button" aria-label="Cerrar mensaje" onClick={() => setAlerta(null)}>×</button>
          </div>}
          {pestana === 'catalogo' && <>
            <section className="catalog-hero">
              <p className="eyebrow">Ventas Virtuales</p><h1>Catálogo de productos</h1>
              <p>Busca artículos, consulta sus existencias y prepara un pedido.</p>
              <div className="hero-actions">
                <button type="button" className="primary-button" onClick={() => setPestana('carrito')}>Ver carrito {cantidadCarrito > 0 && '(' + cantidadCarrito + ')'}</button>
                {sesion.simulada && <button type="button" className="secondary-button light-outline" onClick={() => setEditor({ articulo: null })}>+ Nuevo artículo</button>}
              </div>
            </section>
            {editor && <EditorArticulo key={editor.articulo?.ArtCod ?? 'nuevo'} articulo={editor.articulo}
              cerrar={() => setEditor(null)} guardar={guardarArticulo} />}
            <div className="catalog-toolbar">
              <label className="catalog-search">Buscar productos<input value={busqueda} onChange={(e) => setBusqueda(e.target.value)} placeholder="Ej. teclado o monitor" /></label>
              <label>Categoría<select value={categoria} onChange={(e) => setCategoria(e.target.value)}>
                <option value="">Todas</option>{categorias.map((item) => <option key={item}>{item}</option>)}
              </select></label>
              {sesion.simulada && <label className="check-line"><input type="checkbox" checked={mostrarArchivados} onChange={(e) => setMostrarArchivados(e.target.checked)} /> Mostrar archivados</label>}
              <span className="result-count">{articulosVisibles.length} {articulosVisibles.length === 1 ? 'artículo' : 'artículos'}</span>
            </div>
            {!articulosVisibles.length && <p className="empty-state">No encontramos artículos con estos filtros.</p>}
            <div className="product-grid">
              {articulosVisibles.map((articulo) => {
                const activo = articulo.ArtEstReg === 'A';
                const disponible = activo && Number(articulo.ArtStkDis) >= 1;
                return <article className="product-card" key={articulo.ArtCod}>
                  <FotoProducto articulo={articulo} />
                  <div className="product-body">
                    <div className="product-meta"><span className="product-category">{articulo.categoria || 'General'}</span>
                      {sesion.simulada && <button type="button" className="text-button" onClick={() => setEditor({ articulo })}>Editar<span className="sr-only"> {articulo.ArtNom}</span></button>}
                    </div>
                    <h2>{articulo.ArtNom}</h2>
                    <div className="product-price"><strong>{dinero(articulo.ArtPreUni)}</strong><small>sin IGV</small></div>
                    <div className="product-bottom">
                      <span className={'status-pill ' + (disponible ? 'available' : 'unavailable')}>
                        {!activo ? 'Archivado' : disponible ? Number(articulo.ArtStkDis) + ' disponibles' : 'Agotado'}
                      </span>
                      <button type="button" className="secondary-button add-button" disabled={!disponible} onClick={() => agregarAlCarrito(articulo)}>
                        + Agregar<span className="sr-only"> {articulo.ArtNom}</span>
                      </button>
                    </div>
                  </div>
                </article>;
              })}
            </div>
          </>}
          {pestana === 'carrito' && <>
            <div className="page-heading"><div><p className="eyebrow">Nuevo pedido</p><h1>Carrito</h1></div>
              <button type="button" className="secondary-button" onClick={() => setPestana('catalogo')}>Volver al catálogo</button></div>
            {!carrito.length ? <div className="surface empty-state">El carrito está vacío. Agrega un artículo para crear un pedido.</div> :
              <div className="cart-layout">
                <section className="surface"><h2>Artículos del pedido</h2>
                  {carrito.map(({ articulo, cantidad }) => <div className="cart-row" key={articulo.ArtCod}>
                    <div><strong>{articulo.ArtNom}</strong><small>{dinero(articulo.ArtPreUni)} por unidad</small></div>
                    <div className="stepper">
                      <button type="button" aria-label={'Quitar una unidad de ' + articulo.ArtNom} onClick={() => cambiarCantidadCarrito(articulo.ArtCod, cantidad - 1)}>−</button>
                      <output>{cantidad}</output>
                      <button type="button" aria-label={'Agregar una unidad de ' + articulo.ArtNom} onClick={() => cambiarCantidadCarrito(articulo.ArtCod, cantidad + 1)}>+</button>
                    </div>
                    <strong>{dinero(Number(articulo.ArtPreUni) * cantidad)}</strong>
                    <button type="button" aria-label={'Retirar ' + articulo.ArtNom} className="text-button" onClick={() => cambiarCantidadCarrito(articulo.ArtCod, 0)}>Retirar</button>
                  </div>)}
                </section>
                <form className="surface checkout" onSubmit={confirmarPedido}>
                  <h2>Datos del pedido</h2>
                  <label>Cliente<select required value={cliCod} onChange={(e) => handleClienteChange(e.target.value)}>
                    <option value="">Selecciona un cliente</option>
                    {clientes.filter((cliente) => cliente.CliEstReg === 'A').map((cliente) =>
                      <option value={cliente.CliCod} key={cliente.CliCod}>{cliente.CliNom}</option>)}
                  </select></label>
                  <label>Comprobante<select value={docTipCod} onChange={(e) => setDocTipCod(e.target.value as '01' | '03')}>
                    <option value="03">Boleta</option><option value="01" disabled={clientes.find((cliente) => cliente.CliCod === cliCod)?.DocIdeTip !== '6'}>Factura</option>
                  </select></label>
                  <label>Forma de pago<select value={medCod} onChange={(e) => setMedCod(e.target.value as typeof medCod)}>
                    <option value="TRANSFERENCIA">Transferencia</option><option value="TARJETA">Tarjeta</option><option value="BILLETERA">Billetera digital</option>
                  </select></label>
                  <label>Dirección de entrega<textarea required maxLength={250} value={pedDirEnt} onChange={(e) => setPedDirEnt(e.target.value)} /></label>
                  <dl className="totals"><div><dt>Subtotal</dt><dd>{dinero(totales.PedSubTot)}</dd></div>
                    <div><dt>IGV (18 %)</dt><dd>{dinero(totales.PedIgvImp)}</dd></div>
                    <div className="grand-total"><dt>Total</dt><dd>{dinero(totales.PedTotImp)}</dd></div></dl>
                  <button className="primary-button" disabled={guardandoPedido || !sesion.simulada || !cliCod}>
                    {guardandoPedido ? 'Registrando…' : 'Registrar pedido'}</button>
                  {!sesion.simulada && <p className="muted">El registro de pedidos requiere modo demo.</p>}
                </form>
              </div>}
          </>}
          {pestana === 'clientes' && <>
            <div className="page-heading"><div><p className="eyebrow">Directorio comercial</p><h1>Clientes</h1></div></div>
            <section className="surface">
              <label>Buscar por nombre o documento
                <input type="search" value={buscarCliente} onChange={e => setBuscarCliente(e.target.value)} />
              </label>
              <ul className="plain-list">{clientes.filter(c =>
                (c.CliNom + ' ' + c.CliDocNum).toLowerCase().includes(buscarCliente.trim().toLowerCase())
              ).map(c => <li key={c.CliCod}>
                <div><strong>{c.CliNom}</strong><p className="muted">{c.CliDocNum} · {c.CliDirEnt}</p></div>
                <div className="client-actions">
                  {cliCod === c.CliCod && <span className="status-pill available">Seleccionado</span>}
                  <button type="button" className="text-button" disabled={c.CliEstReg !== 'A'} onClick={() => {
                    handleClienteChange(c.CliCod);
                    setPestana(carrito.length ? 'carrito' : 'catalogo');
                    setAlerta({ tipo: 'ok', msg: 'Cliente seleccionado para el pedido: ' + c.CliNom });
                  }}>{c.CliEstReg === 'A' ? 'Elegir para pedido' : 'Inactivo'}</button>
                </div>
              </li>)}</ul>
              {!clientes.some(c => (c.CliNom + ' ' + c.CliDocNum).toLowerCase().includes(buscarCliente.trim().toLowerCase())) &&
                <p className="empty-state">No se encontraron clientes.</p>}
            </section>
          </>}
          {pestana === 'pedidos' && <>
            <div className="page-heading"><div><p className="eyebrow">Seguimiento de ventas</p><h1>Pedidos</h1></div>
              <button type="button" className="secondary-button" onClick={descargarReporte}>Descargar CSV</button></div>
            {resumen && <dl className="metric-grid">
              <div><dt>Pedidos</dt><dd>{resumen.total}</dd></div>
              <div><dt>Por cobrar</dt><dd>{estados.REGISTRADO ?? 0}</dd></div>
              <div><dt>En camino</dt><dd>{estados.EN_ENVIO ?? 0}</dd></div>
              <div><dt>Ventas entregadas</dt><dd>{estados.ENTREGADO ?? 0}</dd></div>
              <div><dt>Ingresos completados</dt><dd>{dinero(resumen.ingresos_completados)}</dd></div>
            </dl>}
            <form className="surface filters" noValidate onSubmit={consultarReporte}>
              <label>Desde<input type="date" value={filtros.desde} max={filtros.hasta || undefined}
                onChange={(e) => setFiltros({ ...filtros, desde: e.target.value })} /></label>
              <label>Hasta<input type="date" value={filtros.hasta} min={filtros.desde || undefined}
                onChange={(e) => setFiltros({ ...filtros, hasta: e.target.value })} /></label>
              <label>Estado<select value={filtros.estado} onChange={(e) => setFiltros({ ...filtros, estado: e.target.value })}>
                <option value="">Todos</option>{Object.entries(etiquetas).map(([clave, nombre]) =>
                  <option key={clave} value={clave}>{nombre}</option>)}</select></label>
              <div className="filter-actions">
                <button className="primary-button" disabled={consultando}>{consultando ? 'Consultando…' : 'Filtrar pedidos'}</button>
                {(Object.values(filtros).some(Boolean) || Object.keys(filtrosAplicados).length > 0) &&
                  <button type="button" className="secondary-button" disabled={consultando} onClick={limpiarFiltros}>Limpiar</button>}
              </div>
            </form>
            <div className="orders-layout">
              <section className="surface"><h2>Lista de pedidos</h2>
                {pedidos.length ? <div className="table-scroll"><table><thead><tr><th>Cliente</th><th>Fecha</th><th>Estado</th><th>Total</th><th><span className="sr-only">Acciones</span></th></tr></thead>
                  <tbody>{pedidos.map((pedido) => <tr key={pedido.PedCod}>
                    <td>{clientes.find((cliente) => cliente.CliCod === pedido.CliCod)?.CliNom ?? pedido.CliCod}</td>
                    <td>{pedido.PedFecEmi}</td><td><span className={'status-pill order-' + pedido.PedEstAct}>{etiquetas[pedido.PedEstAct]}</span></td>
                    <td>{dinero(pedido.PedTotImp)}</td><td><button type="button" className="text-button" onClick={() => abrirPedido(pedido)}>Ver pedido</button></td>
                  </tr>)}</tbody></table></div> : <p className="empty-state">No hay pedidos para los filtros seleccionados.</p>}
                {totalPedidos > porPagina && <nav className="section-head pagination" aria-label="Páginas de pedidos">
                  <button type="button" className="text-button" disabled={consultando || pagina === 1} onClick={() => navegar(pagina - 1)}>Anterior</button>
                  <span aria-live="polite">{pagina} de {Math.ceil(totalPedidos / porPagina)}</span>
                  <button type="button" className="text-button" disabled={consultando || pagina * porPagina >= totalPedidos} onClick={() => navegar(pagina + 1)}>Siguiente</button>
                </nav>}
              </section>
              {pedidoSeleccionado && <section className="surface order-detail">
                <div className="section-head"><h2>Detalle del pedido</h2><button type="button" className="text-button" onClick={() => setPedidoSeleccionado(null)}>Cerrar</button></div>
                <p><span className={'status-pill order-' + pedidoSeleccionado.PedEstAct}>{etiquetas[pedidoSeleccionado.PedEstAct]}</span></p>
                <p className="muted">{pedidoSeleccionado.PedDirEnt}</p>
                <ul className="plain-list">{pedidoSeleccionado.detalles.map((detalle) => <li key={detalle.PedDetCod || detalle.ArtCod}>
                  <span>{Number(detalle.DetCan)} × {detalle.ArtNom || detalle.ArtCod}</span><strong>{dinero(detalle.DetSubLin)}</strong>
                </li>)}</ul>
                <p className="detail-total">Total <strong>{dinero(pedidoSeleccionado.PedTotImp)}</strong></p>
                {sesion.simulada && Boolean(acciones[pedidoSeleccionado.PedEstAct]?.length) && <form className="order-actions" onSubmit={actualizarEstadoPedido}>
                  <h3>Continuar pedido</h3>
                  <label>Acción<select value={nuevoEstado} onChange={(e) => setNuevoEstado(e.target.value as EstadoPedido)}>
                    {acciones[pedidoSeleccionado.PedEstAct]?.map((estado) => <option key={estado} value={estado}>{operaciones[estado]}</option>)}</select></label>
                  {nuevoEstado === 'PAGADO' && <>
                    <label>Referencia de pago<input required maxLength={100} value={referenciaPago} onChange={(e) => setReferenciaPago(e.target.value)} placeholder="Ej. PAGO-DEMO-001" /></label>
                    <label>Importe en soles<input required type="number" step="0.01" min="0.01" value={montoPago} onChange={(e) => setMontoPago(e.target.value)} /></label>
                  </>}
                  {nuevoEstado === 'ANULADO' && <label>Motivo de anulación<textarea required maxLength={500} value={motivoEstado} onChange={(e) => setMotivoEstado(e.target.value)} /></label>}
                  <button className="primary-button" disabled={actualizando}>{actualizando ? 'Guardando…' : operaciones[nuevoEstado]}</button>
                </form>}
                <h3>Historial</h3>
                <ol className="timeline">{pedidoSeleccionado.historial?.map((evento) => <li key={evento.HisEstCod}>
                  <strong>{etiquetas[evento.HisEstNue]}</strong>
                  <span>{evento.HisRegIns ? new Date(evento.HisRegIns).toLocaleString('es-PE') : ''}</span>
                  {evento.HisEstNue === 'ANULADO' && <p>{evento.HisEstMot}</p>}
                </li>)}</ol>
              </section>}
            </div>
            {resumen && <div className="summary-layout">
              <section className="surface"><h2>Productos más vendidos</h2>
                {resumen.productos.length ? <ol className="plain-list">{resumen.productos.map((producto) => <li key={producto.codigo}>
                  <span>{articulos.find((articulo) => articulo.ArtCod === producto.codigo)?.ArtNom ?? producto.codigo}</span><strong>{Number(producto.unidades)} unidades</strong>
                </li>)}</ol> : <p className="muted">Todavía no hay ventas entregadas.</p>}</section>
              <section className="surface"><h2>Ingresos por fecha de pedido</h2>
                {resumen.ventas_diarias.length ? <ul className="plain-list">{resumen.ventas_diarias.map((dia) => <li key={dia.fecha}>
                  <time dateTime={dia.fecha}>{dia.fecha}</time><strong>{dinero(dia.importe)}</strong>
                </li>)}</ul> : <p className="muted">Sin ingresos para el periodo.</p>}</section>
            </div>}
          </>}
        </main>
      </div>
    </div>
  );
}
