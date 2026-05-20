# -*- coding: utf-8 -*-
"""
Odoo Connection Module
======================

Módulo de conexión para Odoo que soporta múltiples protocolos y métodos de autenticación.
Basado en patrones extraídos de odoo-pilot (https://github.com/OCA/odoo-pilot)

Protocolos soportados:
- JSON-RPC (Odoo < 19.0)
- JSON2 (Odoo >= 19.0)

Métodos de autenticación:
- Sesión web (contraseña)
- API Key (common.authenticate)
- Bearer token (JSON2)

Uso:
    conn = OdooConnection(
        url="http://localhost:18000",
        db="mi_base_datos",
        user="admin",
        key="password_o_api_key"
    )

    if conn.authenticate():
        print(f"Conectado: UID={conn.uid}")
        # Usar conn.execute() para operaciones
"""

import urllib.request
import urllib.error
import json
import logging
from typing import Optional, Dict, Any, List, Union

# Configurar logging
logger = logging.getLogger(__name__)


class OdooConnectionError(Exception):
    """Error de conexión a Odoo"""
    pass


class OdooAuthenticationError(Exception):
    """Error de autenticación en Odoo"""
    pass


class OdooConnection:
    """
    Clase principal para conexión con Odoo.

    Implementa autenticación robusta con detección automática de protocolo
    y fallback entre métodos de autenticación.

    Attributes:
        url (str): URL del servidor Odoo
        db (str): Nombre de la base de datos
        user (str): Usuario de Odoo
        key (str): Contraseña o API key
        uid (int): ID del usuario autenticado
        session_id (str): ID de sesión (si aplica)
        protocol (str): Protocolo detectado ('jsonrpc' o 'json2')
        version (str): Versión de Odoo detectada
    """

    def __init__(
        self,
        url: str,
        db: str,
        user: str,
        key: str,
        timeout: int = 30
    ):
        """
        Inicializa la conexión a Odoo.

        Args:
            url: URL del servidor (ej: http://localhost:18000)
            db: Nombre de la base de datos
            user: Usuario de Odoo
            key: Contraseña o API key
            timeout: Timeout para peticiones HTTP (default: 30)
        """
        self.url = url.rstrip('/')
        self.db = db
        self.user = user
        self.key = key
        self.timeout = timeout

        # Estado de conexión
        self.uid: Optional[int] = None
        self.session_id: Optional[str] = None
        self.protocol: Optional[str] = None
        self.version: Optional[str] = None

        # Cookie de sesión
        self._cookies: Dict[str, str] = {}

    def _make_request(
        self,
        endpoint: str,
        data: Dict[str, Any],
        method: str = 'POST'
    ) -> Optional[Dict[str, Any]]:
        """
        Realiza una petición HTTP a Odoo.

        Args:
            endpoint: Endpoint de la API (ej: /web/session/authenticate)
            data: Datos a enviar (se convierte a JSON)
            method: Método HTTP (POST por defecto)

        Returns:
            Respuesta JSON o None si hay error
        """
        url = f"{self.url}{endpoint}"
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
        }

        # Añadir cookies si existen
        if self._cookies:
            cookie_header = '; '.join(f"{k}={v}" for k, v in self._cookies.items())
            headers['Cookie'] = cookie_header

        json_data = json.dumps(data).encode('utf-8')
        req = urllib.request.Request(url, data=json_data, headers=headers, method=method)

        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as response:
                # Extraer cookies de la respuesta
                set_cookie = response.headers.get('Set-Cookie', '')
                if set_cookie:
                    self._parse_cookies(set_cookie)

                result = json.loads(response.read().decode('utf-8'))

                if 'error' in result and result['error']:
                    error_data = result['error']
                    error_msg = error_data.get('data', {}).get('message', str(error_data))
                    logger.error(f"Odoo error: {error_msg}")
                    return None

                return result.get('result')

        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8') if e.fp else str(e)
            logger.error(f"HTTP Error {e.code}: {error_body[:200]}")
            return None
        except urllib.error.URLError as e:
            logger.error(f"URL Error: {e.reason}")
            return None
        except json.JSONDecodeError as e:
            logger.error(f"JSON Decode Error: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return None

    def _parse_cookies(self, set_cookie: str) -> None:
        """
        Parsea las cookies de la respuesta HTTP.

        Args:
            set_cookie: Valor del header Set-Cookie
        """
        for part in set_cookie.split(';'):
            part = part.strip()
            if '=' in part:
                key, value = part.split('=', 1)
                key_lower = key.lower().strip()
                value = value.strip()
                if key_lower == 'session_id':
                    self.session_id = value
                    # Guardar en _cookies para envío en próximas peticiones
                    self._cookies['session_id'] = value
                    logger.debug(f"Cookie session_id guardada: {value[:20]}...")

    def get_version(self) -> Optional[str]:
        """
        Obtiene la versión del servidor Odoo.

        Returns:
            Versión de Odoo o None si no se puede obtener
        """
        result = self._make_request('/jsonrpc', {
            'jsonrpc': '2.0',
            'method': 'call',
            'params': {
                'service': 'common',
                'method': 'version',
                'args': []
            },
            'id': 1
        })

        if result and 'server_version' in result:
            return result['server_version']
        return None

    def _try_json2_auth(self) -> bool:
        """
        Intenta autenticación JSON2 (Odoo >= 19.0).

        JSON2 usa Bearer token en el header Authorization.

        Returns:
            True si la autenticación fue exitosa
        """
        logger.info("Intentando autenticación JSON2 (Odoo >= 19.0)...")

        result = self._make_request('/json/2/res.users/search_read', {
            'domain': [],
            'fields': ['id', 'name', 'login'],
            'limit': 1
        })

        # Verificar si el endpoint está disponible
        if result is None:
            logger.info("Endpoint JSON2 no disponible (404)")
            return False

        # Extraer información del usuario
        if isinstance(result, list) and len(result) > 0:
            user_data = result[0]
            self.uid = user_data.get('id')
            self.protocol = 'json2'
            self.version = '19.0+'  # Asumir 19+ si JSON2 funciona

            logger.info(f"✓ Autenticado via JSON2 (UID: {self.uid})")
            return True

        return False

    def _try_session_auth(self) -> bool:
        """
        Intenta autenticación por sesión web.

        Usa el endpoint /web/session/authenticate con contraseña.
        Este es el método principal para Odoo V18 (JSON-RPC puede no estar disponible).

        Returns:
            True si la autenticación fue exitosa
        """
        logger.info("Intentando autenticación por sesión web...")

        result = self._make_request('/web/session/authenticate', {
            'jsonrpc': '2.0',
            'method': 'call',
            'params': {
                'db': self.db,
                'login': self.user,
                'password': self.key
            },
            'id': 1
        })

        if result and result.get('uid'):
            self.uid = result['uid']
            self.protocol = 'jsonrpc'  # Usamos web/session que es compatible

            # Obtener versión del resultado de autenticación
            if result.get('server_version'):
                self.version = result['server_version']
            elif not self.version:
                self.version = '18.0'  # Asumir 18 si no podemos obtenerla

            logger.info(f"✓ Autenticado via sesión web (UID: {self.uid})")
            return True

        return False

    def _try_api_key_auth(self) -> bool:
        """
        Intenta autenticación por API key.

        Usa el endpoint /jsonrpc con common.authenticate.

        Returns:
            True si la autenticación fue exitosa
        """
        logger.info("Intentando autenticación por API key...")

        result = self._make_request('/jsonrpc', {
            'jsonrpc': '2.0',
            'method': 'call',
            'params': {
                'service': 'common',
                'method': 'authenticate',
                'args': [self.db, self.user, self.key, {}]
            },
            'id': 1
        })

        if result and isinstance(result, int) and result > 0:
            self.uid = result
            self.protocol = 'jsonrpc'

            # Obtener versión si no la tenemos
            if not self.version:
                self.version = self.get_version() or 'unknown'

            logger.info(f"✓ Autenticado via API key (UID: {self.uid})")
            return True

        return False

    def authenticate(self) -> bool:
        """
        Autentica con Odoo usando múltiples métodos con fallback.

        Orden de intentos (optimizado para V18):
        1. Sesión web (funciona en V18 sin JSON-RPC habilitado)
        2. JSON2 (si Odoo >= 19.0)
        3. API key (common.authenticate)

        Returns:
            True si la autenticación fue exitosa

        Raises:
            OdooAuthenticationError: Si todos los métodos fallan
        """
        logger.info(f"Conectando a Odoo: {self.url}")
        logger.info(f"Base de datos: {self.db}")
        logger.info(f"Usuario: {self.user}")

        # Método 1: Autenticación por sesión web (PRINCIPAL para V18)
        # Este método funciona incluso cuando /jsonrpc no está disponible
        if self._try_session_auth():
            return True

        # Método 2: Intentar JSON2 (para V19+)
        if self._try_json2_auth():
            return True

        # Método 3: Intentar autenticación por API key
        if self._try_api_key_auth():
            return True

        # Todos los métodos fallaron
        error_msg = """
Error de autenticación - Todos los métodos fallaron.

Solución de problemas:
1. Verifica que la URL sea correcta: {url}
2. Verifica que la base de datos exista: {db}
3. Verifica las credenciales (usuario: {user})
4. Para V18, usa la contraseña real del usuario
5. Verifica que el servidor Odoo esté accesible
6. Si /jsonrpc devuelve 404, es normal en V18 - se usará sesión web
""".format(url=self.url, db=self.db, user=self.user)

        logger.error(error_msg)
        raise OdooAuthenticationError(error_msg)

    def execute(
        self,
        model: str,
        method: str,
        args: Optional[List] = None,
        kwargs: Optional[Dict] = None
    ) -> Optional[Any]:
        """
        Ejecuta un método en un modelo de Odoo.

        Args:
            model: Nombre del modelo (ej: 'res.partner')
            method: Método a ejecutar (ej: 'search_read')
            args: Argumentos posicionales
            kwargs: Argumentos nombrados

        Returns:
            Resultado de la ejecución o None si hay error
        """
        if not self.uid:
            raise OdooConnectionError("No autenticado. Llama a authenticate() primero.")

        if args is None:
            args = []
        if kwargs is None:
            kwargs = {}

        if self.protocol == 'json2':
            return self._execute_json2(model, method, args, kwargs)
        else:
            return self._execute_jsonrpc(model, method, args, kwargs)

    def _execute_jsonrpc(
        self,
        model: str,
        method: str,
        args: List,
        kwargs: Dict
    ) -> Optional[Any]:
        """
        Ejecuta método via JSON-RPC (Odoo < 19.0).

        Usa /web/dataset/call_kw endpoint que funciona en V18
        incluso cuando /jsonrpc no está disponible.
        """
        endpoint = '/web/dataset/call_kw'

        data = {
            'jsonrpc': '2.0',
            'method': 'call',
            'params': {
                'model': model,
                'method': method,
                'args': args,
                'kwargs': kwargs
            },
            'id': 1
        }

        return self._make_request(endpoint, data)

    def _execute_json2(
        self,
        model: str,
        method: str,
        args: List,
        kwargs: Dict
    ) -> Optional[Any]:
        """
        Ejecuta método via JSON2 (Odoo >= 19.0).

        Usa endpoint /json/2/{model}/{method}.
        """
        endpoint = f'/json/2/{model}/{method}'

        data = {
            'args': args,
            'kwargs': kwargs
        }

        # JSON2 requiere Bearer token
        self._cookies['Authorization'] = f'bearer {self.key}'

        return self._make_request(endpoint, data)

    def is_connected(self) -> bool:
        """
        Verifica si la conexión está activa.

        Returns:
            True si está autenticado
        """
        return self.uid is not None

    def get_context(self) -> Dict[str, Any]:
        """
        Obtiene el contexto de conexión.

        Returns:
            Diccionario con información de conexión
        """
        return {
            'url': self.url,
            'db': self.db,
            'user': self.user,
            'uid': self.uid,
            'protocol': self.protocol,
            'version': self.version,
            'connected': self.is_connected()
        }

    def __repr__(self) -> str:
        status = "conectado" if self.is_connected() else "desconectado"
        return f"<OdooConnection {self.url} [{status}]>"
