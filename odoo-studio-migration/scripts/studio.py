# -*- coding: utf-8 -*-
"""
Odoo Studio Migration Module
============================

Módulo específico para migración de módulos a Odoo Studio.
Proporciona funciones para crear campos, vistas, acciones y menús compatibles con Studio.

Características:
- Creación de campos con prefijo x_ y state='manual'
- Registro automático en ir.model.data con studio=True
- Soporte para vistas heredadas y nuevas
- Automated Actions compatibles con V18
- Menús y acciones de ventana

Uso:
    from scripts import OdooConnection, OdooOperations, StudioMigration

    conn = OdooConnection(...)
    conn.authenticate()

    studio = StudioMigration(conn)

    # Crear campo
    field_id = studio.create_field(model_id, 'x_custom_field', 'char', 'Campo Personalizado')

    # Registrar en Studio
    studio.register_in_studio(field_id, 'ir.model.fields', 'custom_field')

    # Crear vista heredada
    view_id = studio.create_inherited_view(
        'res.partner.form.inherit',
        'res.partner',
        parent_view_id,
        '<xpath expr="//field[@name=\'name\']" position="after">'
        '<field name="x_custom_field"/>'
        '</xpath>'
    )
"""

import re
import uuid
import logging
from typing import Optional, Dict, Any, List, Union

try:
    from .connection import OdooConnection, OdooConnectionError
    from .operations import OdooOperations
except ImportError:
    from connection import OdooConnection, OdooConnectionError
    from operations import OdooOperations

logger = logging.getLogger(__name__)


class StudioMigration:
    """
    Clase principal para migración a Odoo Studio.

    Proporciona métodos de alto nivel para crear todos los componentes
    necesarios en una migración Studio.
    """

    def __init__(self, connection: OdooConnection):
        """
        Inicializa la migración Studio.

        Args:
            connection: Conexión Odoo ya autenticada
        """
        self.conn = connection
        self.ops = OdooOperations(connection)

        if not connection.is_connected():
            raise OdooConnectionError("La conexión no está autenticada")

    # =========================================================================
    # MODELOS Y CAMPOS
    # =========================================================================

    def get_model_id(self, model_name: str) -> Optional[int]:
        """
        Obtiene el ID de un modelo por su nombre técnico.

        Args:
            model_name: Nombre del modelo (ej: 'res.partner')

        Returns:
            ID del modelo o None
        """
        result = self.ops.search('ir.model', [('model', '=', model_name)], limit=1)
        return result[0] if result else None

    def create_model(
        self,
        name: str,
        model: str,
        description: Optional[str] = None
    ) -> Optional[int]:
        """
        Crea un nuevo modelo personalizado (state='manual').

        Args:
            name: Nombre visible del modelo
            model: Nombre técnico (ej: 'x_custom_model')
            description: Descripción opcional

        Returns:
            ID del modelo creado

        Example:
            model_id = studio.create_model(
                'Mi Modelo',
                'x_mi_modelo',
                'Descripción del modelo'
            )
        """
        values = {
            'name': name,
            'model': model,
            'state': 'manual',
        }
        if description:
            values['info'] = description

        model_id = self.ops.create('ir.model', values)
        if model_id:
            logger.info(f"Modelo creado: {model} (ID: {model_id})")
        return model_id

    def get_or_create_field(
        self,
        model_id: int,
        name: str,
        field_type: str,
        label: Optional[str] = None,
        **kwargs
    ) -> Optional[int]:
        """
        Obtiene o crea un campo personalizado.

        Args:
            model_id: ID del modelo
            name: Nombre del campo (debe empezar con x_)
            field_type: Tipo de campo (char, text, boolean, integer, etc.)
            label: Etiqueta del campo
            **kwargs: Argumentos adicionales (relation, relation_field, etc.)

        Returns:
            ID del campo

        Example:
            field_id = studio.get_or_create_field(
                model_id=100,
                name='x_custom_field',
                field_type='many2one',
                label='Campo Personalizado',
                relation='res.partner'
            )
        """
        # Verificar si ya existe
        existing = self.ops.search('ir.model.fields', [
            ('model_id', '=', model_id),
            ('name', '=', name)
        ], limit=1)

        if existing:
            logger.info(f"Campo {name} ya existe (ID: {existing[0]})")
            return existing[0]

        # Crear campo
        values = {
            'model_id': model_id,
            'name': name,
            'ttype': field_type,
            'field_description': label or name.replace('x_', '').replace('_', ' ').title(),
            'state': 'manual',
        }

        # Añadir argumentos adicionales
        valid_field_keys = [
            'relation', 'relation_field', 'selection',
            'help', 'readonly', 'required', 'store',
            'on_delete', 'domain', 'context'
        ]

        for key in valid_field_keys:
            if key in kwargs:
                values[key] = kwargs[key]

        field_id = self.ops.create('ir.model.fields', values)
        if field_id:
            logger.info(f"Campo creado: {name} (ID: {field_id})")
        return field_id

    def create_field(
        self,
        model_id: int,
        name: str,
        field_type: str,
        label: Optional[str] = None,
        **kwargs
    ) -> Optional[int]:
        """
        Alias de get_or_create_field para compatibilidad.
        """
        return self.get_or_create_field(model_id, name, field_type, label, **kwargs)

    # =========================================================================
    # REGISTRO EN STUDIO (ir.model.data)
    # =========================================================================

    def register_in_studio(
        self,
        res_id: int,
        res_model: str,
        name_prefix: str = 'studio'
    ) -> Optional[int]:
        """
        Registra un elemento en Studio para exportación.

        Crea un registro en ir.model.data con studio=True.

        Args:
            res_id: ID del registro a registrar
            res_model: Modelo del registro (ej: 'ir.model.fields')
            name_prefix: Prefijo para el nombre XML ID

        Returns:
            ID del ir.model.data creado

        Example:
            studio.register_in_studio(field_id, 'ir.model.fields', 'custom_field')
        """
        # Verificar si ya existe
        existing = self.ops.search('ir.model.data', [
            ('model', '=', res_model),
            ('res_id', '=', res_id),
            ('studio', '=', True)
        ], limit=1)

        if existing:
            logger.info(f"Ya registrado en Studio: {res_model}({res_id})")
            return existing[0]

        # Generar nombre único
        safe_name = f"{name_prefix}_{uuid.uuid4().hex[:8]}"

        values = {
            'name': safe_name,
            'module': 'studio_customization',
            'model': res_model,
            'res_id': res_id,
            'studio': True,
            'noupdate': False,
        }

        xmlid_id = self.ops.create('ir.model.data', values)
        if xmlid_id:
            logger.info(f"Registrado en Studio: {safe_name}")
        return xmlid_id

    def register_model_in_studio(self, model_id: int, model_name: str) -> Optional[int]:
        """
        Registra un modelo en Studio.
        """
        safe_name = f"model_{model_name.replace('.', '_')}"
        return self.register_in_studio(model_id, 'ir.model', safe_name)

    def register_field_in_studio(self, field_id: int, field_name: str) -> Optional[int]:
        """
        Registra un campo en Studio.
        """
        return self.register_in_studio(field_id, 'ir.model.fields', f"field_{field_name}")

    def get_xml_id(self, res_id: int, res_model: str) -> Optional[str]:
        """
        Obtiene el XML ID completo (module.name) de un registro.

        Args:
            res_id: ID del registro
            res_model: Modelo del registro (ej: 'ir.actions.server')

        Returns:
            XML ID completo (ej: 'studio_customization.action_name_abc12345') o None

        Example:
            xml_id = studio.get_xml_id(738, 'ir.actions.act_window')
            # 'studio_customization.action_mrp_change_warehouse_9bf26345'
        """
        xml_records = self.ops.search_read(
            'ir.model.data',
            [('model', '=', res_model), ('res_id', '=', res_id)],
            ['name', 'module'],
            limit=1
        )
        if xml_records:
            return f"{xml_records[0]['module']}.{xml_records[0]['name']}"
        return None

    def get_action_xml_id(self, action_id: int, action_type: str = 'server') -> Optional[str]:
        """
        Obtiene el XML ID de una acción (server, act_window, etc.).

        Args:
            action_id: ID numérico de la acción
            action_type: Tipo ('server', 'act_window', 'act_url')

        Returns:
            XML ID completo o None

        Example:
            xml_id = studio.get_action_xml_id(738, 'act_window')
            # 'studio_customization.action_mrp_change_warehouse_9bf26345'
        """
        return self.get_xml_id(action_id, f'ir.actions.{action_type}')

    def register_view_in_studio(self, view_id: int, view_name: str) -> Optional[int]:
        """
        Registra una vista en Studio.
        """
        safe_name = view_name.replace('.', '_').replace(' ', '_')[:50]
        return self.register_in_studio(view_id, 'ir.ui.view', f"view_{safe_name}")

    # =========================================================================
    # VISTAS
    # =========================================================================

    def get_view_id(self, xml_id: str) -> Optional[int]:
        """
        Obtiene el ID de una vista por su XML ID externo.

        Args:
            xml_id: XML ID (ej: 'base.view_partner_form')

        Returns:
            ID de la vista o None
        """
        parts = xml_id.split('.')
        if len(parts) != 2:
            return None

        module, name = parts
        xmlid = self.ops.search('ir.model.data', [
            ('module', '=', module),
            ('name', '=', name),
            ('model', '=', 'ir.ui.view')
        ], limit=1)

        if xmlid:
            data = self.ops.read('ir.model.data', [xmlid[0]], ['res_id'])
            if data:
                return data[0].get('res_id')
        return None

    def create_view(
        self,
        name: str,
        model: str,
        arch: str,
        view_type: str = 'form',
        inherit_id: Optional[int] = None,
        priority: int = 16
    ) -> Optional[int]:
        """
        Crea una vista nueva o heredada.

        Args:
            name: Nombre de la vista
            model: Modelo de la vista
            arch: Arquitectura XML de la vista
            view_type: Tipo de vista (form, list, search, kanban)
            inherit_id: ID de la vista padre (para vistas heredadas)
            priority: Prioridad de la vista

        Returns:
            ID de la vista creada

        Note:
            En V18, usar 'list' en lugar de 'tree'

        Example:
            # Vista heredada
            view_id = studio.create_view(
                'res.partner.custom.form',
                'res.partner',
                '''<data>
                    <xpath expr="//field[@name='name']" position="after">
                        <field name="x_custom_field"/>
                    </xpath>
                </data>''',
                view_type='form',
                inherit_id=parent_view_id
            )
        """
        values = {
            'name': name,
            'model': model,
            'type': view_type,
            'arch': arch,
            'priority': priority,
        }

        if inherit_id:
            values['inherit_id'] = inherit_id

        view_id = self.ops.create('ir.ui.view', values)
        if view_id:
            logger.info(f"Vista creada: {name} (ID: {view_id})")
        return view_id

    def create_inherited_view(
        self,
        name: str,
        model: str,
        inherit_id: int,
        arch: str,
        priority: int = 100
    ) -> Optional[int]:
        """
        Crea una vista heredada de forma simplificada.

        Args:
            name: Nombre de la vista
            model: Modelo
            inherit_id: ID de la vista a heredar
            arch: XPath con los cambios
            priority: Prioridad (default 100)

        Returns:
            ID de la vista
        """
        return self.create_view(name, model, arch, 'form', inherit_id, priority)

    # =========================================================================
    # ACCIONES Y MENÚS
    # =========================================================================

    def create_window_action(
        self,
        name: str,
        model: str,
        view_mode: str = 'list,form',
        target: str = 'current',
        domain: Optional[str] = None,
        context: Optional[Dict] = None
    ) -> Optional[int]:
        """
        Crea una acción de ventana.

        Args:
            name: Nombre de la acción
            model: Modelo objetivo
            view_mode: Modos de vista (usar 'list' no 'tree' en V18)
            target: Destino (current, new)
            domain: Dominio de filtro
            context: Contexto adicional

        Returns:
            ID de la acción

        Example:
            action_id = studio.create_window_action(
                'Mi Acción',
                'x_mi_modelo',
                'list,form',
                target='current'
            )
        """
        values = {
            'name': name,
            'res_model': model,
            'view_mode': view_mode,
            'target': target,
        }

        if domain:
            values['domain'] = domain
        if context:
            values['context'] = str(context)

        action_id = self.ops.create('ir.actions.act_window', values)
        if action_id:
            logger.info(f"Acción creada: {name} (ID: {action_id})")
        return action_id

    def create_server_action(
        self,
        name: str,
        model_id: int,
        code: str,
        binding_type: str = 'action'
    ) -> Optional[int]:
        """
        Crea una Server Action.

        Args:
            name: Nombre de la acción
            model_id: ID del modelo
            code: Código Python a ejecutar
            binding_type: Tipo de binding ('action' o 'button')

        Returns:
            ID de la Server Action

        Warning:
            En Server Actions V18 NO están disponibles:
            - imports
            - hasattr/getattr/setattr
            - Debe usar variables globales: env, record, records, etc.

        Example:
            sa_id = studio.create_server_action(
                'Mi Acción',
                model_id,
                '''result = record.x_field_a + record.x_field_b
                record['x_total'] = result'''
            )
        """
        values = {
            'name': name,
            'model_id': model_id,
            'state': 'code',
            'code': code,
            'binding_type': binding_type,
            'binding_model_id': model_id,
        }

        action_id = self.ops.create('ir.actions.server', values)
        if action_id:
            logger.info(f"Server Action creada: {name} (ID: {action_id})")
        return action_id

    def create_automated_action(
        self,
        name: str,
        model_id: int,
        trigger: str,
        server_action_id: int,
        filter_domain: Optional[str] = None,
        trigger_field_ids: Optional[List[int]] = None
    ) -> Optional[int]:
        """
        Crea una Automated Action (base.automation).

        Args:
            name: Nombre de la automatización
            model_id: ID del modelo
            trigger: Tipo de trigger (on_write, on_create, on_unlink)
            server_action_id: ID de la Server Action a ejecutar
            filter_domain: Filtro de dominio (como string)
            trigger_field_ids: IDs de campos que disparan (para on_write específico)

        Returns:
            ID de la Automated Action

        Note:
            En V18, el campo es action_server_ids (plural, one2many)

        Example:
            aa_id = studio.create_automated_action(
                'Sincronizar campo',
                model_id,
                'on_write',
                sa_id,
                filter_domain="[('x_trigger', '=', True)]",
                trigger_field_ids=[field_id]
            )
        """
        values = {
            'name': name,
            'model_id': model_id,
            'trigger': trigger,
            'action_server_ids': [(6, 0, [server_action_id])],
            'active': True,
        }

        if filter_domain:
            values['filter_domain'] = filter_domain

        if trigger_field_ids:
            values['on_change_field_ids'] = [(6, 0, trigger_field_ids)]

        aa_id = self.ops.create('base.automation', values)
        if aa_id:
            logger.info(f"Automated Action creada: {name} (ID: {aa_id})")
        return aa_id

    def create_menu(
        self,
        name: str,
        parent_id: Optional[int] = None,
        action_id: Optional[int] = None,
        sequence: int = 10
    ) -> Optional[int]:
        """
        Crea un menú.

        Args:
            name: Nombre del menú
            parent_id: ID del menú padre (None = menú raíz)
            action_id: ID de la acción de ventana
            sequence: Orden dentro del padre

        Returns:
            ID del menú

        Example:
            menu_id = studio.create_menu(
                'Mi Menú',
                parent_menu_id,
                action_id
            )
        """
        values = {
            'name': name,
            'sequence': sequence,
        }

        if parent_id:
            values['parent_id'] = parent_id

        if action_id:
            values['action'] = f'ir.actions.act_window,{action_id}'

        menu_id = self.ops.create('ir.ui.menu', values)
        if menu_id:
            logger.info(f"Menú creado: {name} (ID: {menu_id})")
        return menu_id

    def find_menu_by_name(
        self,
        name: str,
        parent_name: Optional[str] = None
    ) -> Optional[int]:
        """
        Busca un menú por nombre, opcionalmente filtrado por padre.

        Args:
            name: Nombre del menú a buscar
            parent_name: Nombre del menú padre (para búsqueda jerárquica)

        Returns:
            ID del menú o None
        """
        domain = [('name', 'ilike', name)]

        if parent_name:
            # Buscar menús padre primero
            parent_menus = self.ops.search_read(
                'ir.ui.menu',
                [('name', 'ilike', parent_name)],
                ['id', 'name', 'parent_id']
            )

            for pm in parent_menus:
                # Buscar el menú hijo con el padre específico
                child_menus = self.ops.search('ir.ui.menu', [
                    ('name', 'ilike', name),
                    ('parent_id', '=', pm['id'])
                ], limit=1)

                if child_menus:
                    return child_menus[0]

            return None

        menus = self.ops.search('ir.ui.menu', domain, limit=1)
        return menus[0] if menus else None

    # =========================================================================
    # PERMISOS
    # =========================================================================

    def create_access_right(
        self,
        model_id: int,
        name: Optional[str] = None,
        group_id: Optional[int] = None,
        perm_read: bool = True,
        perm_write: bool = True,
        perm_create: bool = True,
        perm_unlink: bool = True
    ) -> Optional[int]:
        """
        Crea permisos de acceso para un modelo.

        Args:
            model_id: ID del modelo
            name: Nombre del permiso (auto-generado si None)
            group_id: ID del grupo (None = todos los usuarios)
            perm_read: Permiso de lectura
            perm_write: Permiso de escritura
            perm_create: Permiso de creación
            perm_unlink: Permiso de eliminación

        Returns:
            ID del permiso

        Example:
            access_id = studio.create_access_right(
                model_id,
                perm_read=True,
                perm_write=True
            )
        """
        if not name:
            # Obtener nombre del modelo
            model = self.ops.read('ir.model', [model_id], ['model'])
            model_name = model[0]['model'].replace('.', '_') if model else 'unknown'
            name = f'access_{model_name}'

        values = {
            'name': name,
            'model_id': model_id,
            'group_id': group_id,
            'perm_read': perm_read,
            'perm_write': perm_write,
            'perm_create': perm_create,
            'perm_unlink': perm_unlink,
        }

        access_id = self.ops.create('ir.model.access', values)
        if access_id:
            logger.info(f"Permiso creado: {name} (ID: {access_id})")
        return access_id

    # =========================================================================
    # UTILIDADES
    # =========================================================================

    def verify_modules_installed(self, module_names: List[str]) -> Dict[str, bool]:
        """
        Verifica si los módulos especificados están instalados.

        Args:
            module_names: Lista de nombres de módulos

        Returns:
            Diccionario {nombre: instalado}

        Example:
            status = studio.verify_modules_installed(['mrp', 'sale', 'stock'])
            # {'mrp': True, 'sale': True, 'stock': False}
        """
        result = {}

        for name in module_names:
            module = self.ops.search_read(
                'ir.module.module',
                [('name', '=', name)],
                ['state'],
                limit=1
            )

            if module:
                result[name] = module[0]['state'] == 'installed'
            else:
                result[name] = False

        return result

    def install_module(self, module_name: str) -> bool:
        """
        Instala un módulo si no está instalado.

        Args:
            module_name: Nombre del módulo

        Returns:
            True si se instaló o ya estaba instalado
        """
        module = self.ops.search_read(
            'ir.module.module',
            [('name', '=', module_name)],
            ['state'],
            limit=1
        )

        if not module:
            logger.warning(f"Módulo no encontrado: {module_name}")
            return False

        if module[0]['state'] == 'installed':
            logger.info(f"✓ {module_name} ya instalado")
            return True

        logger.info(f"Instalando {module_name}...")
        self.ops.execute_method(
            'ir.module.module',
            'button_immediate_install',
            [module[0]['id']]
        )
        return True

    # =========================================================================
    # CORRECCIÓN DE IDs NUMÉRICOS EN BOTONES DE VISTAS
    # =========================================================================

    def find_button_numeric_action_ids(
        self,
        view_id: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Busca botones con type="action" que usan IDs numéricos en vistas Studio.

        Cuando una vista tiene <button name="738" type="action" .../>, el ID
        numérico no es portable entre bases de datos. Este método detecta
        esas vistas para que puedan corregirse.

        Args:
            view_id: ID de vista específica (None = buscar todas las de Studio)

        Returns:
            Lista de diccionarios con información de cada vista afectada:
            [{'view_id': int, 'view_name': str, 'model': str, 'numeric_ids': [int]}]

        Example:
            affected = studio.find_button_numeric_action_ids()
            for v in affected:
                print(f"Vista {v['view_name']}: IDs numéricos {v['numeric_ids']}")
        """
        if view_id:
            domain = [('id', '=', view_id)]
        else:
            studio_view_data = self.ops.search_read(
                'ir.model.data',
                [('module', '=', 'studio_customization'), ('model', '=', 'ir.ui.view')],
                ['res_id']
            )
            if not studio_view_data:
                return []
            domain = [('id', 'in', [v['res_id'] for v in studio_view_data])]

        views = self.ops.search_read('ir.ui.view', domain, ['name', 'model', 'arch_db'])

        # Patrones para ambos ordenes: name antes de type y type antes de name
        patterns = [
            re.compile(r'<button[^>]*\bname=["\'](\d+)["\'][^>]*\btype=["\']action["\']', re.DOTALL),
            re.compile(r'<button[^>]*\btype=["\']action["\'][^>]*\bname=["\'](\d+)["\']', re.DOTALL),
        ]

        affected = []
        for view in views:
            arch = view.get('arch_db', '') or ''
            matches = set()
            for pattern in patterns:
                for m in pattern.finditer(arch):
                    matches.add(int(m.group(1)))

            if matches:
                affected.append({
                    'view_id': view['id'],
                    'view_name': view['name'],
                    'model': view['model'],
                    'numeric_ids': sorted(list(matches)),
                })

        return affected

    def fix_button_action_ids(
        self,
        view_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Reemplaza IDs numéricos en botones type="action" con sus XML IDs.

        Para cada vista Studio que contenga botones como:
            <button name="738" type="action" .../>
        Busca el XML ID de la acción en ir.model.data y lo reemplaza:
            <button name="studio_customization.action_xyz_abc12345" type="action" .../>

        Odoo resuelve XML IDs en el atributo name de botones type="action" en runtime
        vía /web/action/load.

        Args:
            view_id: ID de vista específica (None = corregir todas las de Studio)

        Returns:
            {
                'views_checked': int,
                'views_fixed': int,
                'buttons_fixed': int,
                'errors': [str],
                'details': [{'view_id': int, 'view_name': str, 'replacements': {old: new}}]
            }

        Example:
            result = studio.fix_button_action_ids()
            print(f"Vistas corregidas: {result['views_fixed']}")
            print(f"Botones corregidos: {result['buttons_fixed']}")
        """
        result = {
            'views_checked': 0,
            'views_fixed': 0,
            'buttons_fixed': 0,
            'errors': [],
            'details': []
        }

        affected = self.find_button_numeric_action_ids(view_id)
        result['views_checked'] = len(affected)

        for view_info in affected:
            vid = view_info['view_id']
            view_data = self.ops.read('ir.ui.view', [vid], ['arch_db'])
            if not view_data:
                result['errors'].append(f"No se pudo leer vista {vid}")
                continue

            arch = view_data[0].get('arch_db', '')
            new_arch = arch
            replacements = {}

            for numeric_id in view_info['numeric_ids']:
                # Buscar XML ID: primero server action, luego window action
                xml_id = self.get_xml_id(numeric_id, 'ir.actions.server')
                if not xml_id:
                    xml_id = self.get_xml_id(numeric_id, 'ir.actions.act_window')

                if not xml_id:
                    result['errors'].append(
                        f"Vista {vid} ({view_info['view_name']}): "
                        f"No se encontró XML ID para acción ID={numeric_id}. "
                        f"Registrar la acción primero con register_action_in_studio()"
                    )
                    continue

                # Reemplazar en el arch (comillas dobles y simples)
                for quote in ['"', "'"]:
                    old = f'name={quote}{numeric_id}{quote}'
                    new = f'name={quote}{xml_id}{quote}'
                    if old in new_arch:
                        new_arch = new_arch.replace(old, new)
                        replacements[str(numeric_id)] = xml_id

            if replacements:
                success = self.ops.write('ir.ui.view', [vid], {'arch_db': new_arch})
                if success:
                    result['views_fixed'] += 1
                    result['buttons_fixed'] += len(replacements)
                    result['details'].append({
                        'view_id': vid,
                        'view_name': view_info['view_name'],
                        'replacements': replacements
                    })
                    logger.info(
                        f"Vista {view_info['view_name']} corregida: "
                        f"{len(replacements)} botones actualizados"
                    )
                else:
                    result['errors'].append(f"Error al escribir vista {vid}")

        return result

    def resolve_arch_action_ids(self, arch: str) -> str:
        """
        Reemplaza IDs numéricos en botones type="action" de un arch string.

        Usar ANTES de crear una vista para asegurar que el arch sea portable.

        Args:
            arch: String XML del arch de la vista

        Returns:
            arch con IDs numéricos reemplazados por XML IDs

        Example:
            arch = f'<button name="{sa_id}" type="action" string="Ejecutar"/>'
            portable_arch = studio.resolve_arch_action_ids(arch)
            view_id = studio.create_view('mi.vista', 'mi.modelo', portable_arch)
        """
        patterns = [
            re.compile(
                r'(<button[^>]*\bname=["\'])(\d+)(["\'][^>]*\btype=["\']action["\'])',
                re.DOTALL
            ),
            re.compile(
                r'(<button[^>]*\btype=["\']action["\'][^>]*\bname=["\'])(\d+)(["\'])',
                re.DOTALL
            ),
        ]

        def _replace_id(match):
            prefix = match.group(1)
            numeric_id = int(match.group(2))
            suffix = match.group(3)

            xml_id = self.get_xml_id(numeric_id, 'ir.actions.server')
            if not xml_id:
                xml_id = self.get_xml_id(numeric_id, 'ir.actions.act_window')

            if xml_id:
                logger.info(f"Arch: action ID {numeric_id} -> {xml_id}")
                return f"{prefix}{xml_id}{suffix}"

            logger.warning(f"Arch: No se encontró XML ID para acción {numeric_id}")
            return match.group(0)

        result = arch
        for pattern in patterns:
            result = pattern.sub(_replace_id, result)
        return result

    # =========================================================================
    # VERIFICACIÓN Y CORRECCIÓN DE EXPORTACIÓN
    # =========================================================================

    def verify_exportable(
        self,
        res_id: int,
        res_model: str
    ) -> Dict[str, Any]:
        """
        Verifica si un elemento es exportable por Studio.

        Para que Studio exporte un elemento, debe tener un registro en
        ir.model.data con:
        - module = 'studio_customization'
        - studio = True
        - noupdate = False

        Args:
            res_id: ID del registro a verificar
            res_model: Modelo del registro (ej: 'ir.model.fields')

        Returns:
            Diccionario con estado de verificación:
            {
                'is_exportable': bool,
                'xml_id': str or None,
                'issues': list of str,
                'ir_model_data_id': int or None
            }

        Example:
            result = studio.verify_exportable(field_id, 'ir.model.fields')
            if not result['is_exportable']:
                print(f"Problemas: {result['issues']}")
        """
        result = {
            'is_exportable': True,
            'xml_id': None,
            'issues': [],
            'ir_model_data_id': None
        }

        # Buscar registro en ir.model.data
        xml_records = self.ops.search_read(
            'ir.model.data',
            [
                ('model', '=', res_model),
                ('res_id', '=', res_id)
            ],
            ['name', 'module', 'studio', 'noupdate']
        )

        if not xml_records:
            result['is_exportable'] = False
            result['issues'].append('Sin registro en ir.model.data')
            return result

        # Verificar cada registro
        for xml in xml_records:
            result['ir_model_data_id'] = xml['id']
            result['xml_id'] = f"{xml['module']}.{xml['name']}"

            issues = []

            # Verificar module
            if xml['module'] != 'studio_customization':
                issues.append(f"module='{xml['module']}' (debe ser 'studio_customization')")

            # Verificar studio (CRÍTICO)
            if not xml.get('studio', False):
                issues.append("studio=False (CRÍTICO: debe ser True)")

            # Verificar noupdate
            if xml.get('noupdate', False):
                issues.append("noupdate=True (debe ser False)")

            if issues:
                result['is_exportable'] = False
                result['issues'].extend(issues)
            else:
                # Este registro es exportable
                return result

        return result

    def fix_exportable(
        self,
        res_id: int,
        res_model: str,
        name_prefix: Optional[str] = None
    ) -> Optional[int]:
        """
        Corrige un elemento para que sea exportable por Studio.

        Args:
            res_id: ID del registro a corregir
            res_model: Modelo del registro
            name_prefix: Prefijo para el nombre XML ID (opcional)

        Returns:
            ID del ir.model.data corregido/creado

        Example:
            xml_id = studio.fix_exportable(field_id, 'ir.model.fields', 'custom_field')
        """
        # Verificar estado actual
        verification = self.verify_exportable(res_id, res_model)

        if verification['is_exportable']:
            logger.info(f"Ya es exportable: {verification['xml_id']}")
            return verification['ir_model_data_id']

        # Si tiene registro pero con valores incorrectos
        if verification['ir_model_data_id']:
            # Actualizar valores
            self.ops.write(
                'ir.model.data',
                [verification['ir_model_data_id']],
                {
                    'module': 'studio_customization',
                    'studio': True,
                    'noupdate': False,
                }
            )
            logger.info(f"Corregido: {verification['xml_id']}")
            return verification['ir_model_data_id']

        # No tiene registro, crear uno nuevo
        return self.register_in_studio(res_id, res_model, name_prefix or 'fixed')

    def fix_all_exportable(self) -> Dict[str, int]:
        """
        Corrige TODOS los elementos de studio_customization para que sean exportables.

        Este método busca todos los registros en ir.model.data con
        module='studio_customization' y corrige studio=True y noupdate=False.

        Returns:
            Diccionario con conteo de correcciones por modelo:
            {'ir.model.fields': 10, 'ir.ui.view': 5, ...}

        Example:
            results = studio.fix_all_exportable()
            print(f"Corregidos: {results}")
        """
        # Buscar todos los registros de studio_customization con problemas
        problematic = self.ops.search_read(
            'ir.model.data',
            [
                ('module', '=', 'studio_customization'),
                '|', ('studio', '=', False), ('noupdate', '=', True)
            ],
            ['model', 'res_id', 'name', 'studio', 'noupdate']
        )

        if not problematic:
            logger.info("No hay elementos no exportables")
            return {}

        # Agrupar por modelo
        by_model = {}
        for record in problematic:
            model = record['model']
            if model not in by_model:
                by_model[model] = []
            by_model[model].append(record['id'])

        # Corregir todos
        all_ids = [r['id'] for r in problematic]
        self.ops.write(
            'ir.model.data',
            all_ids,
            {
                'studio': True,
                'noupdate': False,
            }
        )

        # Contar por modelo
        result = {model: len(ids) for model, ids in by_model.items()}

        logger.info(f"Corregidos {len(all_ids)} elementos: {result}")
        return result

    def verify_all_exportable(self) -> Dict[str, Any]:
        """
        Verifica el estado de exportación de todos los elementos de studio_customization.

        Returns:
            Diccionario con:
            {
                'total': int,
                'exportable': int,
                'not_exportable': int,
                'by_model': {...},
                'issues': [...]
            }

        Example:
            status = studio.verify_all_exportable()
            print(f"Exportables: {status['exportable']}/{status['total']}")
            for issue in status['issues']:
                print(f"  - {issue}")
        """
        result = {
            'total': 0,
            'exportable': 0,
            'not_exportable': 0,
            'by_model': {},
            'issues': []
        }

        # Buscar todos los registros de studio_customization
        all_records = self.ops.search_read(
            'ir.model.data',
            [('module', '=', 'studio_customization')],
            ['model', 'res_id', 'name', 'studio', 'noupdate']
        )

        result['total'] = len(all_records)

        for record in all_records:
            model = record['model']
            xml_id = f"studio_customization.{record['name']}"

            if model not in result['by_model']:
                result['by_model'][model] = {'exportable': 0, 'not_exportable': 0}

            is_exportable = record.get('studio', False) and not record.get('noupdate', False)

            if is_exportable:
                result['exportable'] += 1
                result['by_model'][model]['exportable'] += 1
            else:
                result['not_exportable'] += 1
                result['by_model'][model]['not_exportable'] += 1

                issues = []
                if not record.get('studio', False):
                    issues.append('studio=False')
                if record.get('noupdate', False):
                    issues.append('noupdate=True')

                result['issues'].append({
                    'xml_id': xml_id,
                    'model': model,
                    'res_id': record['res_id'],
                    'issues': issues
                })

        return result

    def register_action_in_studio(
        self,
        action_id: int,
        action_type: str = 'act_window',
        name_prefix: str = 'action'
    ) -> Optional[int]:
        """
        Registra una acción de ventana en Studio para exportación.

        Args:
            action_id: ID de la acción (ir.actions.act_window)
            action_type: Tipo de acción (act_window, server, etc.)
            name_prefix: Prefijo para el nombre XML ID

        Returns:
            ID del ir.model.data creado

        Example:
            xml_id = studio.register_action_in_studio(action_id, 'act_window', 'mi_accion')
        """
        model = f'ir.actions.{action_type}'
        return self.register_in_studio(action_id, model, name_prefix)

    def register_access_in_studio(
        self,
        access_id: int,
        model_name: str
    ) -> Optional[int]:
        """
        Registra un acceso de modelo en Studio para exportación.

        Args:
            access_id: ID del acceso (ir.model.access)
            model_name: Nombre del modelo (para el prefijo)

        Returns:
            ID del ir.model.data creado

        Example:
            xml_id = studio.register_access_in_studio(access_id, 'x_custom_model')
        """
        safe_name = f"access_{model_name.replace('x_', '').replace('.', '_')}"
        return self.register_in_studio(access_id, 'ir.model.access', safe_name)
