# -*- coding: utf-8 -*-
"""
Odoo Operations Module
======================

Módulo de operaciones CRUD para Odoo.
Proporciona métodos para buscar, crear, actualizar y eliminar registros.

Basado en patrones extraídos de odoo-pilot (https://github.com/OCA/odoo-pilot)

Uso:
    ops = OdooOperations(connection)

    # Buscar registros
    partners = ops.search_read('res.partner', [['is_company', '=', True]], ['name', 'email'])

    # Crear registro
    partner_id = ops.create('res.partner', {'name': 'Nueva Empresa'})

    # Actualizar registro
    ops.write('res.partner', [partner_id], {'email': 'info@empresa.com'})

    # Eliminar registro
    ops.unlink('res.partner', [partner_id])
"""

import logging
from typing import Optional, Dict, Any, List, Union

try:
    from .connection import OdooConnection, OdooConnectionError
except ImportError:
    from connection import OdooConnection, OdooConnectionError

logger = logging.getLogger(__name__)


class OdooOperations:
    """
    Clase para operaciones CRUD en Odoo.

    Proporciona métodos de alto nivel para interactuar con los modelos de Odoo.

    Attributes:
        connection (OdooConnection): Conexión a Odoo
    """

    def __init__(self, connection: OdooConnection):
        """
        Inicializa las operaciones.

        Args:
            connection: Instancia de OdooConnection ya autenticada
        """
        self.conn = connection

        if not connection.is_connected():
            raise OdooConnectionError("La conexión no está autenticada")

    def search(
        self,
        model: str,
        domain: List,
        limit: Optional[int] = None,
        offset: int = 0,
        order: Optional[str] = None
    ) -> List[int]:
        """
        Busca IDs de registros que coinciden con el dominio.

        Args:
            model: Nombre del modelo
            domain: Dominio de búsqueda (notación polaca)
            limit: Número máximo de resultados
            offset: Número de resultados a saltar
            order: Campo de ordenación

        Returns:
            Lista de IDs encontrados

        Example:
            ids = ops.search('res.partner', [['is_company', '=', True]], limit=10)
        """
        kwargs = {}
        if limit is not None:
            kwargs['limit'] = limit
        if offset:
            kwargs['offset'] = offset
        if order:
            kwargs['order'] = order

        result = self.conn.execute(model, 'search', [domain], kwargs)
        return result if result else []

    def read(
        self,
        model: str,
        ids: List[int],
        fields: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        Lee registros por sus IDs.

        Args:
            model: Nombre del modelo
            ids: Lista de IDs a leer
            fields: Campos a obtener (None = todos)

        Returns:
            Lista de diccionarios con los datos de los registros

        Example:
            data = ops.read('res.partner', [1, 2, 3], ['name', 'email'])
        """
        kwargs = {}
        if fields:
            kwargs['fields'] = fields

        result = self.conn.execute(model, 'read', [ids], kwargs)
        return result if result else []

    def search_read(
        self,
        model: str,
        domain: List,
        fields: Optional[List[str]] = None,
        limit: Optional[int] = None,
        offset: int = 0,
        order: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Busca y lee registros en una sola operación.

        Combina search() y read() para mayor eficiencia.

        Args:
            model: Nombre del modelo
            domain: Dominio de búsqueda
            fields: Campos a obtener
            limit: Número máximo de resultados
            offset: Resultados a saltar
            order: Campo de ordenación

        Returns:
            Lista de diccionarios con los datos

        Example:
            partners = ops.search_read(
                'res.partner',
                [['is_company', '=', True]],
                ['name', 'email', 'phone'],
                limit=10
            )
        """
        kwargs = {}
        if fields:
            kwargs['fields'] = fields
        if limit is not None:
            kwargs['limit'] = limit
        if offset:
            kwargs['offset'] = offset
        if order:
            kwargs['order'] = order

        result = self.conn.execute(model, 'search_read', [domain], kwargs)
        return result if result else []

    def create(
        self,
        model: str,
        values: Dict[str, Any]
    ) -> Optional[int]:
        """
        Crea un nuevo registro.

        Args:
            model: Nombre del modelo
            values: Diccionario con los valores del registro

        Returns:
            ID del registro creado o None si falla

        Example:
            partner_id = ops.create('res.partner', {
                'name': 'Nueva Empresa',
                'email': 'info@empresa.com',
                'is_company': True
            })
        """
        result = self.conn.execute(model, 'create', [values])
        return self._extract_id(result)

    def write(
        self,
        model: str,
        ids: Union[int, List[int]],
        values: Dict[str, Any]
    ) -> bool:
        """
        Actualiza registros existentes.

        Args:
            model: Nombre del modelo
            ids: ID o lista de IDs a actualizar
            values: Diccionario con los nuevos valores

        Returns:
            True si la actualización fue exitosa

        Example:
            ops.write('res.partner', [1, 2], {'phone': '+34600123456'})
        """
        if isinstance(ids, int):
            ids = [ids]

        result = self.conn.execute(model, 'write', [ids, values])
        return result is True or result is not None

    def unlink(
        self,
        model: str,
        ids: Union[int, List[int]]
    ) -> bool:
        """
        Elimina registros.

        Args:
            model: Nombre del modelo
            ids: ID o lista de IDs a eliminar

        Returns:
            True si la eliminación fue exitosa

        Warning:
            Esta operación es irreversible. Asegúrate de tener backups.

        Example:
            ops.unlink('res.partner', [1, 2, 3])
        """
        if isinstance(ids, int):
            ids = [ids]

        result = self.conn.execute(model, 'unlink', [ids])
        return result is True or result is not None

    def copy(
        self,
        model: str,
        id: int,
        default: Optional[Dict[str, Any]] = None
    ) -> Optional[int]:
        """
        Duplica un registro.

        Args:
            model: Nombre del modelo
            id: ID del registro a duplicar
            default: Valores a modificar en la copia

        Returns:
            ID del nuevo registro

        Example:
            new_id = ops.copy('res.partner', 1, {'name': 'Copia de Partner'})
        """
        kwargs = {}
        if default:
            kwargs['default'] = default

        result = self.conn.execute(model, 'copy', [id], kwargs)
        return self._extract_id(result)

    def name_search(
        self,
        model: str,
        name: str = '',
        args: Optional[List] = None,
        operator: str = 'ilike',
        limit: int = 100
    ) -> List[tuple]:
        """
        Busca registros por nombre (para campos Many2one).

        Args:
            model: Nombre del modelo
            name: Texto a buscar
            args: Dominio adicional
            operator: Operador de comparación
            limit: Máximo de resultados

        Returns:
            Lista de tuplas (id, display_name)

        Example:
            results = ops.name_search('res.partner', 'Empresa')
            # [(1, 'Empresa ABC'), (5, 'Mi Empresa')]
        """
        kwargs = {
            'operator': operator,
            'limit': limit
        }
        if args:
            kwargs['args'] = args

        result = self.conn.execute(model, 'name_search', [name], kwargs)
        return result if result else []

    def name_get(
        self,
        model: str,
        ids: Union[int, List[int]]
    ) -> List[tuple]:
        """
        Obtiene la representación en texto de registros.

        Args:
            model: Nombre del modelo
            ids: ID o lista de IDs

        Returns:
            Lista de tuplas (id, display_name)

        Example:
            names = ops.name_get('res.partner', [1, 2])
            # [(1, 'Empresa ABC'), (2, 'Contacto X')]
        """
        if isinstance(ids, int):
            ids = [ids]

        result = self.conn.execute(model, 'name_get', [ids])
        return result if result else []

    def browse(
        self,
        model: str,
        ids: Union[int, List[int]]
    ) -> 'OdooRecordSet':
        """
        Obtiene un recordset para operaciones en cadena.

        Args:
            model: Nombre del modelo
            ids: ID o lista de IDs

        Returns:
            Objeto OdooRecordSet

        Example:
            rs = ops.browse('res.partner', 1)
            data = rs.read(['name', 'email'])
        """
        if isinstance(ids, int):
            ids = [ids]

        return OdooRecordSet(self, model, ids)

    def execute_method(
        self,
        model: str,
        method: str,
        *args,
        **kwargs
    ) -> Optional[Any]:
        """
        Ejecuta un método arbitrario en un modelo.

        Args:
            model: Nombre del modelo
            method: Nombre del método
            *args: Argumentos posicionales
            **kwargs: Argumentos nombrados

        Returns:
            Resultado del método

        Example:
            # Confirmar orden de venta
            ops.execute_method('sale.order', 'action_confirm', [order_id])
        """
        return self.conn.execute(model, method, list(args), kwargs)

    def _extract_id(self, result: Any) -> Optional[int]:
        """
        Extrae un ID de un resultado que puede ser lista o entero.

        Args:
            result: Resultado de create() u otra operación

        Returns:
            ID entero o None
        """
        if result is None:
            return None
        if isinstance(result, list):
            return result[0] if result else None
        if isinstance(result, (int, bool)):
            return result if result else None
        return None

    def count(
        self,
        model: str,
        domain: List
    ) -> int:
        """
        Cuenta registros que coinciden con el dominio.

        Args:
            model: Nombre del modelo
            domain: Dominio de búsqueda

        Returns:
            Número de registros

        Example:
            count = ops.count('res.partner', [['is_company', '=', True]])
        """
        result = self.conn.execute(model, 'search_count', [domain])
        return result if isinstance(result, int) else 0


class OdooRecordSet:
    """
    Representa un conjunto de registros de Odoo para operaciones en cadena.

    Permite encadenar operaciones como read(), write(), etc.
    """

    def __init__(self, operations: OdooOperations, model: str, ids: List[int]):
        self._ops = operations
        self._model = model
        self._ids = ids

    def read(self, fields: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """Lee los registros del recordset."""
        return self._ops.read(self._model, self._ids, fields)

    def write(self, values: Dict[str, Any]) -> bool:
        """Actualiza los registros del recordset."""
        return self._ops.write(self._model, self._ids, values)

    def unlink(self) -> bool:
        """Elimina los registros del recordset."""
        return self._ops.unlink(self._model, self._ids)

    def __len__(self) -> int:
        return len(self._ids)

    def __iter__(self):
        return iter(self._ids)

    def __repr__(self) -> str:
        return f"<OdooRecordSet {self._model}({self._ids})>"
