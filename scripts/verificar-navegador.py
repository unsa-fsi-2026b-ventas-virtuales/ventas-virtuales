"""Verificación del flujo de venta en Edge, con servidores y datos desechables."""

import os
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
            page = browser.new_page(viewport={'width': 1366, 'height': 900})
            page.goto(url, wait_until='networkidle')
            page.get_by_label('Usuario').fill('operador_e2e')
            page.get_by_label('Contraseña').fill(clave)
            page.get_by_role('button', name='Iniciar sesión').click()
            expect(page.get_by_role('heading', name='Catálogo de productos')).to_be_visible()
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
            page.get_by_role('button', name='Cerrar sesión').click()
            expect(page.get_by_role('heading', name='Iniciar sesión')).to_be_visible()
        finally:
            browser.close()


def main():
    puerto_django = puerto_libre()
    puerto_vite = puerto_libre()
    servidor = f'http://127.0.0.1:{puerto_django}'
    sitio = f'http://127.0.0.1:{puerto_vite}'
    clave = token_urlsafe(18)
    with TemporaryDirectory(prefix='erp-e2e-') as temporal:
        scratch = Path(temporal)
        (scratch / 'config_e2e.py').write_text(
            "from config.settings import *\n"
            f"DATABASES = {{'default': {{'ENGINE': 'django.db.backends.sqlite3', "
            f"'NAME': {str(scratch / 'demo.sqlite3')!r}}}}}\n"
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
