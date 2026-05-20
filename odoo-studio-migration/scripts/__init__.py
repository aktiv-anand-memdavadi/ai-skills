# -*- coding: utf-8 -*-
"""
Odoo Studio Migration - Scripts Package
Módulos de conexión y operaciones para migración a Odoo Studio

Basado en patrones de odoo-pilot (https://github.com/OCA/odoo-pilot)
"""

from .connection import OdooConnection
from .operations import OdooOperations
from .studio import StudioMigration

__all__ = ['OdooConnection', 'OdooOperations', 'StudioMigration']
__version__ = '1.0.0'
