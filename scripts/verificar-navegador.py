"""Verificación del flujo de venta en Edge, con servidores y datos desechables."""

import os
from contextlib import contextmanager
from uuid import uuid4
import socket
import subprocess
import sys
import time
from pathlib import Path
from secrets import token_urlsafe
from tempfile import TemporaryDirectory
from urllib.error import URLError
from urllib.request import urlopen

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parent.parent
BACKEND = ROOT / 'backend'
FRONTEND = ROOT / 'frontend'


def puerto_libre():
    with socket.socket() as listener:
        listener.bind(('127.0.0.1', 0))
        return listener.getsockname()[1]


def esperar_servidor(url, proceso):
    for _ in range(50):
        if proceso.poll() is not None:
            break
        try:
            with urlopen(url, timeout=1):
                return
        except (TimeoutError, URLError):
            time.sleep(0.25)
    raise RuntimeError(f'Servidor no disponible: {url}')


def comprobar_navegador(url, clave):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel='msedge', headless=True)
        try:
            contexto = browser.new_context(viewport={'width': 1366, 'height': 900})
            page = contexto.new_page()
            page.goto(url, wait_until='networkidle')
            page.get_by_label('Usuario').fill('operador_e2e')
            page.get_by_label('Contraseña').fill(clave)
            page.get_by_role('button', name='Iniciar sesión').click()
            expect(page.get_by_role('heading', name='Catálogo de productos')).to_be_visible()
            page.get_by_role('button', name='Nuevo artículo').click()
            for etiqueta, valor in [
                ('Código', 'QA-E2E'), ('Nombre', 'Artículo de prueba'),
                ('Precio sin IGV', '11.90'), ('Unidades disponibles', '3'),
            ]:
                page.get_by_label(etiqueta, exact=True).fill(valor)
            page.get_by_role('button', name='Guardar artículo').click()
            page.get_by_label('Buscar productos').fill('QA-E2E')
            page.get_by_role('button', name='Editar Artículo de prueba').click()
            page.get_by_label('Visibilidad').select_option('I')
            page.get_by_role('button', name='Guardar artículo').click()
            expect(page.locator('.product-card')).to_have_count(0)
            page.get_by_label('Mostrar archivados').check()
            expect(page.locator('.product-card')).to_have_count(1)
            page.get_by_label('Mostrar archivados').uncheck()
            api = page.context.new_page()
            api.goto(url + '/api/swagger/')
            operacion = api.locator('.opblock-get').filter(has_text='Consultar catálogo público')
            operacion.locator('.opblock-summary').click()
            operacion.get_by_text('Try it out', exact=True).click()
            operacion.get_by_role('button', name='Execute', exact=True).click()
            expect(operacion.locator('.live-responses-table')).to_contain_text('ART-001')
            alta = api.locator('.opblock-post').filter(has_text='Registrar o recuperar').first
            alta.locator('.opblock-summary').click(timeout=5000)
            alta.get_by_text('Try it out', exact=True).click()
            alta.get_by_role('button', name='Execute', exact=True).click()
            expect(alta.locator('.live-responses-table')).to_contain_text('REGISTRADO')
            api.close()
            page.set_viewport_size({'width': 390, 'height': 844})
            page.get_by_role('button', name='Clientes', exact=False).click()
            page.get_by_label('Buscar por nombre').fill('20601234567')
            page.get_by_role('button', name='Elegir para pedido').click()
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            page.set_viewport_size({'width': 1366, 'height': 900})
            page.get_by_label('Buscar productos').fill('teclado')
            agregar = page.locator('.product-card').get_by_role('button', name='Agregar', exact=False)
            agregar.click()
            agregar.click()
            page.get_by_role('button', name='Ver carrito', exact=False).click()
            expect(page.locator('.grand-total')).to_contain_text('118.00')
            page.get_by_role('button', name='Registrar pedido').click()
            expect(page.get_by_text('Pedido registrado por', exact=False)).to_be_visible()
            page.get_by_label('Referencia de pago').fill('E2E-118')
            page.get_by_label('Importe en soles').fill('119.00')
            page.get_by_role('button', name='Confirmar pago').click()
            expect(page.get_by_role('alert')).to_contain_text('saldo total')
            page.get_by_label('Importe en soles').fill('118.00')
            for accion in (
                'Confirmar pago', 'Confirmar reserva y comprobante',
                'Registrar despacho', 'Confirmar entrega',
            ):
                page.get_by_role('button', name=accion, exact=True).click()
            expect(page.get_by_text('Pedido actualizado: Entregado.')).to_be_visible()
            expect(page.get_by_role('heading', name='Historial')).to_be_visible()
            expect(page.locator('.metric-grid').get_by_text('118.00', exact=False)).to_be_visible()
            token = next(c['value'] for c in contexto.cookies() if c['name'] == 'csrftoken')
            for indice in range(8):
                respuesta = page.request.post(url + '/api/pedidos/', headers={'X-CSRFToken': token, 'Origin': url}, data={
                    'PedSolCod': f'pagina-{indice}', 'CliCod': 'CLI-001', 'MonCod': 'PEN',
                    'MedCod': 'TRANSFERENCIA', 'DocTipCod': '01', 'PedDirEnt': 'Demo',
                    'detalles': [{'ArtCod': 'ART-011', 'DetCan': '1.00'}],
                })
                assert respuesta.status == 201, respuesta.text()
            page.reload(wait_until='networkidle')
            page.get_by_role('button', name='Pedidos', exact=False).first.click()
            page.get_by_role('button', name='Siguiente').click()
            expect(page.locator('tbody tr')).to_have_count(1)
            page.get_by_role('button', name='Anterior').click()
            expect(page.locator('tbody tr')).to_have_count(10)
            page.locator('tr').filter(has_text='Entregado').get_by_text('Ver pedido').first.click()
            expect(page.locator('.order-detail')).to_contain_text('118.00')
            expect(page.locator('.timeline li')).to_have_count(5)
            page.locator('form.filters select').select_option('ENTREGADO')
            page.get_by_role('button', name='Filtrar pedidos').click()
            expect(page.locator('tbody tr')).to_have_count(1)
            with page.expect_download() as descarga:
                page.get_by_role('button', name='Descargar CSV').click()
            assert 'ENTREGADO' in descarga.value.path().read_text(encoding='utf-8-sig')
            page.get_by_role('button', name='Cerrar sesión').click()
            expect(page.get_by_role('heading', name='Iniciar sesión')).to_be_visible()
        finally:
            browser.close()


@contextmanager
def base_temporal(scratch):
    if '--postgres' not in sys.argv:
        yield f"DATABASES = {{'default': {{'ENGINE': 'django.db.backends.sqlite3', 'NAME': {str(scratch / 'demo.sqlite3')!r}}}}}\n"
        return

    import psycopg
    from dotenv import load_dotenv
    load_dotenv(BACKEND / '.env')
    nombre = 'erp_e2e_' + uuid4().hex
    with psycopg.connect(
        dbname=os.environ['POSTGRES_DB'], user=os.environ['POSTGRES_USER'],
        password=os.environ.get('POSTGRES_PASSWORD', ''),
        host=os.getenv('POSTGRES_HOST', 'localhost'), port=os.getenv('POSTGRES_PORT', '5432'),
        autocommit=True,
    ) as conexion:
        conexion.execute(f'CREATE DATABASE {nombre}')
        try:
            yield f"DATABASES['default']['NAME'] = '{nombre}'\n"
        finally:
            conexion.execute(f'DROP DATABASE {nombre} WITH (FORCE)')


def main():
    puerto_django = puerto_libre()
    puerto_vite = puerto_libre()
    servidor = f'http://127.0.0.1:{puerto_django}'
    sitio = f'http://127.0.0.1:{puerto_vite}'
    clave = token_urlsafe(18)
    with TemporaryDirectory(prefix='erp-e2e-') as temporal, base_temporal(Path(temporal)) as configuracion:
        scratch = Path(temporal)
        (scratch / 'config_e2e.py').write_text(
            "from config.settings import *\n"
            f"{configuracion}"
            "INTEGRACION_SIMULADA = True\n"
            "INTEGRACION_DEMO_INDISPONIBLES = frozenset()\n"
            "INTEGRACION_DEMO_RECHAZAR_COBRO = False\n"
            f"ALLOWED_HOSTS = ['127.0.0.1']\nCSRF_TRUSTED_ORIGINS = [{sitio!r}]\n",
            encoding='utf-8',
        )
        env = dict(
            os.environ,
            PYTHONPATH=os.pathsep.join((str(BACKEND), temporal)),
            DJANGO_SETTINGS_MODULE='config_e2e',
            DJANGO_SUPERUSER_USERNAME='operador_e2e',
            DJANGO_SUPERUSER_EMAIL='operador@example.invalid',
            DJANGO_SUPERUSER_PASSWORD=clave,
            ERP_VITE_BACKEND=servidor,
        )
        manage = [sys.executable, 'manage.py']
        for argumentos in (('migrate', '--noinput'), ('poblar_datos',), ('createsuperuser', '--noinput')):
            subprocess.run([*manage, *argumentos], cwd=BACKEND, env=env, check=True)

        procesos = []
        with (scratch / 'servidores.log').open('w', encoding='utf-8') as log:
            try:
                procesos.append(subprocess.Popen(
                    [*manage, 'runserver', f'127.0.0.1:{puerto_django}', '--noreload'],
                    cwd=BACKEND, env=env, stdout=log, stderr=log,
                ))
                procesos.append(subprocess.Popen(
                    ['node', 'node_modules/vite/bin/vite.js', '--host', '127.0.0.1',
                     '--port', str(puerto_vite), '--strictPort'],
                    cwd=FRONTEND, env=env, stdout=log, stderr=log,
                ))
                esperar_servidor(servidor + '/api/vitrina/', procesos[0])
                esperar_servidor(sitio, procesos[1])
                comprobar_navegador(sitio, clave)
            finally:
                for proceso in reversed(procesos):
                    if proceso.poll() is None:
                        proceso.terminate()
                    proceso.wait(timeout=10)
    print('Edge: sesión, alta por S/ 118, pago inválido, entrega, historial, indicadores y salida verificados.')


if __name__ == '__main__':
    main()
