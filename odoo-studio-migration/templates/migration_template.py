#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
TEMPLATE DE MIGRACIÓN STUDIO - Odoo V18/V19
================================================================================

Este template proporciona la estructura completa para migrar un módulo de Odoo
a una implementación No-Code usando Odoo Studio.

USO:
    1. Copiar este archivo al directorio de migración
    2. Configurar las credenciales de conexión
    3. Personalizar la sección de migración según el módulo a migrar
    4. Ejecutar: python migration_template.py

Autor: Indaws/Dynapps
Versión: 1.0.0
================================================================================
"""

import sys
import os
import logging
from typing import Optional, Dict, Any, List

# Añadir el directorio de scripts al path
SCRIPTS_DIR = os.path.join(os.path.dirname(__file__), '..', 'scripts')
sys.path.insert(0, SCRIPTS_DIR)

from connection import OdooConnection, OdooAuthenticationError
from operations import OdooOperations
from studio import StudioMigration

# =============================================================================
# CONFIGURACIÓN DE LOGGING
# =============================================================================

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# =============================================================================
# CONFIGURACIÓN DE CONEXIÓN
# =============================================================================

# TODO: Modificar estas credenciales según tu entorno
CONFIG = {
    'url': 'http://localhost:18000',
    'db': 'odoo_18_standar_eurolotes',
    'user': 'admin',
    'key': '123',  # Contraseña o API key
}

# =============================================================================
# FUNCIONES DE UTILIDAD
# =============================================================================

def extract_id(result: Any) -> Optional[int]:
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


def print_separator(title: str = '') -> None:
    """Imprime un separador visual."""
    print("\n" + "=" * 60)
    if title:
        print(f"  {title}")
        print("=" * 60)


def print_step(step: str, message: str) -> None:
    """Imprime un paso del proceso."""
    print(f"\n{step}: {message}")


def print_success(message: str) -> None:
    """Imprime mensaje de éxito."""
    print(f"  ✅ {message}")


def print_error(message: str) -> None:
    """Imprime mensaje de error."""
    print(f"  ❌ {message}")


def print_warning(message: str) -> None:
    """Imprime mensaje de advertencia."""
    print(f"  ⚠️ {message}")

# =============================================================================
# CLASE PRINCIPAL DE MIGRACIÓN
# =============================================================================

class ModuleMigration:
    """
    Clase principal para migrar un módulo a Studio.

    Personaliza esta clase según las necesidades específicas del módulo.
    """

    def __init__(self, config: Dict[str, str]):
        """
        Inicializa la migración.

        Args:
            config: Configuración de conexión
        """
        self.config = config
        self.conn: Optional[OdooConnection] = None
        self.ops: Optional[OdooOperations] = None
        self.studio: Optional[StudioMigration] = None

        # IDs creados durante la migración
        self.created_ids: Dict[str, List[int]] = {
            'models': [],
            'fields': [],
            'views': [],
            'actions': [],
            'menus': [],
            'automated_actions': [],
        }

    def connect(self) -> bool:
        """
        Conecta y autentica con Odoo.

        Returns:
            True si la conexión fue exitosa
        """
        print_separator("CONECTANDO A ODOO")

        try:
            self.conn = OdooConnection(
                url=self.config['url'],
                db=self.config['db'],
                user=self.config['user'],
                key=self.config['key']
            )

            if self.conn.authenticate():
                self.ops = OdooOperations(self.conn)
                self.studio = StudioMigration(self.conn)

                print_success(f"Conectado a {self.config['url']}")
                print(f"     Base de datos: {self.config['db']}")
                print(f"     Usuario: {self.config['user']} (UID: {self.conn.uid})")
                print(f"     Versión: {self.conn.version}")
                print(f"     Protocolo: {self.conn.protocol}")
                return True
            else:
                print_error("Error de autenticación")
                return False

        except OdooAuthenticationError as e:
            print_error(f"Error de autenticación: {e}")
            return False
        except Exception as e:
            print_error(f"Error de conexión: {e}")
            return False

    def verify_dependencies(self, required_modules: List[str]) -> bool:
        """
        Verifica que los módulos requeridos estén instalados.

        Args:
            required_modules: Lista de nombres de módulos

        Returns:
            True si todos están instalados
        """
        print_separator("VERIFICANDO DEPENDENCIAS")

        status = self.studio.verify_modules_installed(required_modules)
        all_ok = True

        for module, installed in status.items():
            if installed:
                print_success(f"{module} instalado")
            else:
                print_error(f"{module} NO instalado")
                all_ok = False

        return all_ok

    # =========================================================================
    # PERSONALIZAR ESTOS MÉTODOS SEGÚN EL MÓDULO A MIGRAR
    # =========================================================================

    def create_custom_fields(self) -> bool:
        """
        Crea los campos personalizados.

        TODO: Personalizar según el módulo a migrar.

        Returns:
            True si todos los campos se crearon correctamente
        """
        print_separator("CREANDO CAMPOS PERSONALIZADOS")

        # Ejemplo: Crear campo en modelo existente
        # model_id = self.studio.get_model_id('res.partner')
        #
        # field_id = self.studio.create_field(
        #     model_id=model_id,
        #     name='x_custom_field',
        #     field_type='char',
        #     label='Campo Personalizado'
        # )
        #
        # if field_id:
        #     self.studio.register_field_in_studio(field_id, 'x_custom_field')
        #     self.created_ids['fields'].append(field_id)

        print_warning("TODO: Implementar create_custom_fields()")
        return True

    def create_custom_views(self) -> bool:
        """
        Crea las vistas personalizadas.

        TODO: Personalizar según el módulo a migrar.

        Returns:
            True si todas las vistas se crearon correctamente
        """
        print_separator("CREANDO VISTAS PERSONALIZADAS")

        # Ejemplo: Crear vista heredada
        # parent_view_id = self.studio.get_view_id('base.view_partner_form')
        #
        # arch = '''<data>
        #     <xpath expr="//field[@name='name']" position="after">
        #         <field name="x_custom_field"/>
        #     </xpath>
        # </data>'''
        #
        # view_id = self.studio.create_inherited_view(
        #     'res.partner.custom.form',
        #     'res.partner',
        #     parent_view_id,
        #     arch
        # )
        #
        # if view_id:
        #     self.studio.register_view_in_studio(view_id, 'res.partner.custom.form')
        #     self.created_ids['views'].append(view_id)

        print_warning("TODO: Implementar create_custom_views()")
        return True

    def create_server_actions(self) -> bool:
        """
        Crea las Server Actions.

        TODO: Personalizar según el módulo a migrar.

        Returns:
            True si todas las acciones se crearon correctamente
        """
        print_separator("CREANDO SERVER ACTIONS")

        # Ejemplo: Crear Server Action
        # model_id = self.studio.get_model_id('res.partner')
        #
        # code = '''
        # # Tu código aquí
        # result = record.x_field_a + record.x_field_b
        # record['x_total'] = result
        # '''
        #
        # sa_id = self.studio.create_server_action(
        #     'Mi Acción',
        #     model_id,
        #     code
        # )
        #
        # if sa_id:
        #     self.created_ids['actions'].append(sa_id)

        print_warning("TODO: Implementar create_server_actions()")
        return True

    def create_automated_actions(self) -> bool:
        """
        Crea las Automated Actions.

        TODO: Personalizar según el módulo a migrar.

        Returns:
            True si todas las automatizaciones se crearon correctamente
        """
        print_separator("CREANDO AUTOMATED ACTIONS")

        # Ejemplo: Crear Automated Action
        # model_id = self.studio.get_model_id('res.partner')
        #
        # # Primero crear la Server Action
        # code = '''
        # if record.x_trigger:
        #     # Tu lógica aquí
        #     record['x_result'] = 'processed'
        # '''
        #
        # sa_id = self.studio.create_server_action(
        #     'AA - Procesar',
        #     model_id,
        #     code
        # )
        #
        # # Luego crear la Automated Action
        # if sa_id:
        #     aa_id = self.studio.create_automated_action(
        #         'Procesar automáticamente',
        #         model_id,
        #         'on_write',
        #         sa_id,
        #         filter_domain="[('x_trigger', '=', True)]"
        #     )
        #     if aa_id:
        #         self.created_ids['automated_actions'].append(aa_id)

        print_warning("TODO: Implementar create_automated_actions()")
        return True

    def create_menus(self) -> bool:
        """
        Crea los menús personalizados.

        TODO: Personalizar según el módulo a migrar.

        Returns:
            True si todos los menús se crearon correctamente
        """
        print_separator("CREANDO MENÚS")

        # Ejemplo: Crear menú
        # # Buscar menú padre
        # parent_id = self.studio.find_menu_by_name('Configuración', 'Fabricación')
        #
        # # Crear acción
        # action_id = self.studio.create_window_action(
        #     'Mi Modelo',
        #     'x_mi_modelo',
        #     'list,form'
        # )
        #
        # # Crear menú
        # if action_id and parent_id:
        #     menu_id = self.studio.create_menu(
        #         'Mi Menú',
        #         parent_id,
        #         action_id
        #     )
        #     if menu_id:
        #         self.created_ids['menus'].append(menu_id)

        print_warning("TODO: Implementar create_menus()")
        return True

    def run_migration(self) -> bool:
        """
        Ejecuta el proceso completo de migración.

        Returns:
            True si la migración fue exitosa
        """
        print("""
    ╔════════════════════════════════════════════════════════════════╗
    ║     MIGRACIÓN STUDIO - Odoo V18/V19                           ║
    ╚════════════════════════════════════════════════════════════════╝
        """)

        # Paso 1: Conectar
        if not self.connect():
            return False

        # Paso 2: Verificar dependencias
        required = ['web_studio']  # Añadir módulos requeridos
        if not self.verify_dependencies(required):
            print_warning("Algunos módulos requeridos no están instalados")

        # Paso 3: Crear campos
        if not self.create_custom_fields():
            print_error("Error creando campos")
            return False

        # Paso 4: Crear vistas
        if not self.create_custom_views():
            print_error("Error creando vistas")
            return False

        # Paso 5: Crear Server Actions
        if not self.create_server_actions():
            print_error("Error creando server actions")
            return False

        # Paso 6: Crear Automated Actions
        if not self.create_automated_actions():
            print_error("Error creando automated actions")
            return False

        # Paso 7: Crear menús
        if not self.create_menus():
            print_error("Error creando menús")
            return False

        # Paso 8: Corregir IDs numéricos en botones de vistas
        if not self.fix_button_action_ids():
            print_warning("Algunos botones no pudieron corregirse (ver errores arriba)")

        # Mostrar resumen
        self.print_summary()

        return True

    def fix_button_action_ids(self) -> bool:
        """
        Corrige IDs numéricos en botones type="action" de vistas Studio.

        Después de crear vistas con botones, los IDs numéricos deben
        reemplazarse con XML IDs para que la exportación sea portable.

        Returns:
            True si la corrección fue exitosa o no necesaria
        """
        print_separator("CORRIGIENDO IDs DE BOTONES EN VISTAS")

        affected = self.studio.find_button_numeric_action_ids()

        if not affected:
            print_success("No hay botones con IDs numéricos")
            return True

        print_warning(f"Encontradas {len(affected)} vistas con IDs numéricos en botones")

        result = self.studio.fix_button_action_ids()

        if result['views_fixed'] > 0:
            print_success(
                f"Corregidas {result['views_fixed']} vistas, "
                f"{result['buttons_fixed']} botones"
            )

        if result['errors']:
            for err in result['errors']:
                print_error(err)
            return False

        return True

    def print_summary(self) -> None:
        """Imprime un resumen de la migración."""
        print_separator("RESUMEN DE MIGRACIÓN")

        total = 0
        for category, ids in self.created_ids.items():
            count = len(ids)
            total += count
            print(f"  {category.upper()}: {count} creados")

        print(f"\n  TOTAL: {total} elementos creados")

        print("""
    ═══════════════════════════════════════════════════════════════
    PROXIMOS PASOS:
    1. Recargar Odoo (Ctrl+F5)
    2. Verificar que los campos aparecen en los formularios
    3. Probar las Server Actions y Automated Actions
    4. Verificar que los botones usan XML IDs (find_button_numeric_action_ids)
    5. Exportar desde Studio si es necesario
    ═══════════════════════════════════════════════════════════════
        """)

        print("✅ MIGRACIÓN COMPLETADA")


# =============================================================================
# PUNTO DE ENTRADA
# =============================================================================

def main():
    """Función principal."""
    migration = ModuleMigration(CONFIG)

    try:
        success = migration.run_migration()
        sys.exit(0 if success else 1)

    except KeyboardInterrupt:
        print("\n\n⚠️ Migración cancelada por el usuario")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error fatal: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
