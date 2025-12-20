# modules/pedidos_chef.py - VERSIÓN CORREGIDA DEFINITIVA
import traceback
import sqlite3
import datetime
from utils.db_operations import DBOperations
from utils.date_utils import get_current_date, format_date
from utils.calculos import actualizar_inventario_ingrediente

class PedidosChefManager:
    def __init__(self, db_path=None):
        try:
            self.db_ops = DBOperations(db_path) if db_path else DBOperations()
            # Obtener ruta de la BD
            if hasattr(self.db_ops, 'db') and hasattr(self.db_ops.db, 'db_path'):
                self.db_path = self.db_ops.db.db_path
            else:
                self.db_path = db_path or 'data/inventario.db'
            print("✅ PedidosChefManager inicializado correctamente")
        except Exception as e:
            print(f"❌ Error inicializando PedidosChefManager: {e}")
            traceback.print_exc()
            self.db_path = db_path or 'data/inventario.db'
            self.db_ops = None
    
    # ========== ✅ FUNCIÓN DE CARGA DE INGREDIENTES (REQUERIDA) ==========
    
    def cargar_ingredientes(self):
        """✅ CARGA INGREDIENTES PARA FORMULARIO DE PEDIDOS DEL CHEF
        Devuelve: [(id, nombre, unidad), ...] para combobox
        """
        try:
            print("🔄 PedidosChefManager.cargar_ingredientes() - Cargando para formulario...")
            
            # Importar dinámicamente para evitar circular imports
            from modules.catalogos import CatalogoManager
            
            catalogo = CatalogoManager(self.db_path)
            ingredientes = catalogo.obtener_ingredientes_activos()
            
            if not ingredientes:
                print("⚠️ No se pudieron cargar ingredientes desde catálogo, intentando directo...")
                ingredientes = self._cargar_ingredientes_directo()
            
            print(f"✅ {len(ingredientes)} ingredientes cargados para pedidos del chef")
            return ingredientes
            
        except Exception as e:
            print(f"❌ Error en cargar_ingredientes: {e}")
            traceback.print_exc()
            return []
    
    def _cargar_ingredientes_directo(self):
        """Carga ingredientes directamente desde BD"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT i.id, i.nombre, um.abreviatura as unidad
                    FROM ingredientes i
                    LEFT JOIN unidades_medida um ON i.unidad_medida_id = um.id
                    WHERE i.activo = 1
                    ORDER BY i.nombre
                ''')
                resultados = cursor.fetchall()
                return [(row['id'], row['nombre'], row['unidad']) for row in resultados]
        except sqlite3.Error as e:
            print(f"❌ Error en carga directa de ingredientes: {e}")
            return []
    
    # ========== FUNCIONES PRINCIPALES (con manejo de errores) ==========
    
    def agregar_pedido(self, ingrediente_id, cantidad, motivo=""):
        """Agrega un pedido del chef"""
        try:
            print(f"📝 PedidosChefManager.agregar_pedido: ingrediente_id={ingrediente_id}, cantidad={cantidad}")
            
            # ✅ CORRECCIÓN: Validar cantidad sin min_value
            try:
                cantidad = float(cantidad)
                if cantidad <= 0:
                    raise ValueError("La cantidad debe ser mayor a 0")
            except (ValueError, TypeError):
                raise ValueError("Cantidad inválida")
            
            if self.db_ops and hasattr(self.db_ops, 'agregar_pedido_chef'):
                resultado = self.db_ops.agregar_pedido_chef(ingrediente_id, cantidad, motivo)
                print(f"✅ Pedido agregado: {resultado}")
                return resultado
            
            # FALLBACK: Implementación directa
            fecha = get_current_date()
            # ✅ CORRECCIÓN: Obtener hora actual correcta usando datetime
            hora_actual = datetime.datetime.now().strftime('%H:%M:%S')
            
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                # Verificar si ya existe un pedido hoy para este ingrediente
                cursor.execute('''
                    SELECT id, cantidad_total FROM pedidos_chef
                    WHERE fecha = ? AND ingrediente_id = ?
                ''', (fecha, ingrediente_id))
                pedido_existente = cursor.fetchone()
                
                if pedido_existente:
                    # Actualizar pedido existente
                    nuevo_total = pedido_existente['cantidad_total'] + cantidad
                    cursor.execute('''
                        UPDATE pedidos_chef 
                        SET cantidad_total = ?, ultima_modificacion = CURRENT_TIMESTAMP
                        WHERE id = ?
                    ''', (nuevo_total, pedido_existente['id']))
                    pedido_id = pedido_existente['id']
                else:
                    # Crear nuevo pedido
                    cursor.execute('''
                        INSERT INTO pedidos_chef (ingrediente_id, cantidad_total, fecha)
                        VALUES (?, ?, ?)
                    ''', (ingrediente_id, cantidad, fecha))
                    pedido_id = cursor.lastrowid
                
                # ✅ CORRECCIÓN: Usar hora actual en lugar de CURRENT_TIMESTAMP
                cursor.execute('''
                    INSERT INTO pedidos_chef_detalle (pedido_id, cantidad, motivo, hora)
                    VALUES (?, ?, ?, ?)
                ''', (pedido_id, cantidad, motivo, hora_actual))
                
                conn.commit()
                
                # Actualizar inventario (restar del stock)
                actualizar_inventario_ingrediente(ingrediente_id, cantidad, 'restar')
                
                print(f"✅ Pedido registrado exitosamente (ID: {pedido_id}) a las {hora_actual}")
                return pedido_id
                
        except Exception as e:
            print(f"❌ Error agregando pedido: {e}")
            traceback.print_exc()
            raise
    
    def obtener_pedidos_dia(self, fecha=None):
        """Obtiene los pedidos acumulados del día - CORREGIDA PARA MOSTRAR EN TABLA"""
        try:
            print("🔄 PedidosChefManager.obtener_pedidos_dia()...")
            
            if fecha is None:
                fecha = get_current_date()
            
            fecha_str = fecha.strftime('%Y-%m-%d') if hasattr(fecha, 'strftime') else str(fecha)
            
            # PRIMER INTENTO: Desde pedidos_chef
            try:
                pedidos = self._execute_query('''
                    SELECT 
                        pc.id,
                        pc.fecha,
                        i.nombre as ingrediente_nombre,
                        i.nombre as nombre,
                        pc.cantidad_total as cantidad,
                        um.abreviatura as unidad,
                        '' as notas,
                        'pendiente' as estado
                    FROM pedidos_chef pc
                    JOIN ingredientes i ON pc.ingrediente_id = i.id
                    LEFT JOIN unidades_medida um ON i.unidad_medida_id = um.id
                    WHERE pc.fecha = ?
                    ORDER BY pc.ultima_modificacion DESC
                ''', (fecha_str,))
                
                if pedidos and len(pedidos) > 0:
                    print(f"✅ {len(pedidos)} pedidos obtenidos (estructura 1)")
                    return pedidos
            except Exception as e:
                print(f"⚠️ Estructura 1 falló: {e}")
            
            # SEGUNDO INTENTO: Desde pedidos_chef_detalle
            try:
                pedidos = self._execute_query('''
                    SELECT 
                        pcd.id,
                        pcd.hora as fecha,
                        i.nombre as ingrediente_nombre,
                        i.nombre as nombre,
                        pcd.cantidad,
                        um.abreviatura as unidad,
                        pcd.motivo as notas,
                        'pendiente' as estado
                    FROM pedidos_chef_detalle pcd
                    JOIN pedidos_chef pc ON pcd.pedido_id = pc.id
                    JOIN ingredientes i ON pc.ingrediente_id = i.id
                    LEFT JOIN unidades_medida um ON i.unidad_medida_id = um.id
                    WHERE pc.fecha = ?
                    ORDER BY pcd.hora DESC
                ''', (fecha_str,))
                
                if pedidos and len(pedidos) > 0:
                    print(f"✅ {len(pedidos)} pedidos obtenidos (estructura 2)")
                    return pedidos
            except Exception as e:
                print(f"⚠️ Estructura 2 falló: {e}")
            
            # TERCER INTENTO: Buscar cualquier pedido hoy
            try:
                pedidos = self._execute_query('''
                    SELECT DISTINCT
                        i.id,
                        i.nombre as ingrediente_nombre,
                        i.nombre as nombre,
                        1 as cantidad,
                        um.abreviatura as unidad,
                        '' as notas,
                        'pendiente' as estado,
                        CURRENT_TIMESTAMP as fecha
                    FROM ingredientes i
                    LEFT JOIN unidades_medida um ON i.unidad_medida_id = um.id
                    WHERE EXISTS (
                        SELECT 1 FROM pedidos_chef pc 
                        WHERE pc.ingrediente_id = i.id AND pc.fecha = ?
                    )
                ''', (fecha_str,))
                
                print(f"ℹ️ {len(pedidos) if pedidos else 0} pedidos obtenidos (estructura 3)")
                return pedidos if pedidos else []
            except Exception as e:
                print(f"⚠️ Estructura 3 falló: {e}")
            
            print("⚠️ No se pudo obtener pedidos del día con ninguna estructura")
            return []
                
        except Exception as e:
            print(f"❌ Error obteniendo pedidos del día: {e}")
            traceback.print_exc()
            return []
    
    def obtener_detalle_pedidos_dia(self, fecha=None):
        """Obtiene el detalle histórico de pedidos del día - CORREGIDA para usar hora local"""
        try:
            if fecha is None:
                fecha = get_current_date()
            
            fecha_str = fecha.strftime('%Y-%m-%d') if hasattr(fecha, 'strftime') else str(fecha)
            
            # PRIMER INTENTO: Desde pedidos_chef_detalle usando strftime para hora local
            try:
                detalle = self._execute_query('''
                    SELECT 
                        i.nombre,
                        pcd.cantidad,
                        strftime('%H:%M:%S', pcd.hora) as hora,
                        pcd.motivo,
                        um.abreviatura
                    FROM pedidos_chef_detalle pcd
                    JOIN pedidos_chef pc ON pcd.pedido_id = pc.id
                    JOIN ingredientes i ON pc.ingrediente_id = i.id
                    JOIN unidades_medida um ON i.unidad_medida_id = um.id
                    WHERE pc.fecha = ?
                    ORDER BY pcd.hora DESC
                ''', (fecha_str,))
                
                if detalle and len(detalle) > 0:
                    print(f"✅ {len(detalle)} registros de detalle (estructura 1 - hora local)")
                    return detalle
            except Exception as e:
                print(f"⚠️ Estructura 1 falló: {e}")
            
            # SEGUNDO INTENTO: Desde pedidos_chef directamente - Formatear hora si existe
            try:
                detalle = self._execute_query('''
                    SELECT 
                        i.nombre,
                        pc.cantidad_total as cantidad,
                        CASE 
                            WHEN pc.ultima_modificacion IS NOT NULL 
                            THEN strftime('%H:%M:%S', pc.ultima_modificacion)
                            ELSE '00:00:00'
                        END as hora,
                        '' as motivo,
                        um.abreviatura
                    FROM pedidos_chef pc
                    JOIN ingredientes i ON pc.ingrediente_id = i.id
                    JOIN unidades_medida um ON i.unidad_medida_id = um.id
                    WHERE pc.fecha = ?
                    ORDER BY pc.fecha DESC
                ''', (fecha_str,))
                
                if detalle and len(detalle) > 0:
                    print(f"✅ {len(detalle)} registros de detalle (estructura 2)")
                    return detalle
            except Exception as e:
                print(f"⚠️ Estructura 2 falló: {e}")
            
            print("⚠️ No se pudo obtener detalle de pedidos")
            return []
                
        except Exception as e:
            print(f"❌ Error obteniendo detalle de pedidos: {e}")
            traceback.print_exc()
            return []
    
    def obtener_total_pedidos_dia(self, fecha=None):
        """Obtiene el total de ingredientes pedidos en el día"""
        try:
            pedidos = self.obtener_pedidos_dia(fecha)
            total = sum(float(p.get('cantidad', 0)) for p in pedidos)
            return total
        except Exception as e:
            print(f"❌ Error calculando total de pedidos: {e}")
            return 0
    
    def obtener_ingredientes_mas_usados(self, dias=30):
        """Obtiene los ingredientes más usados en un período"""
        try:
            fecha_inicio_result = self._execute_query(
                "SELECT date('now', ?) as fecha", (f'-{dias} days',)
            )
            
            if not fecha_inicio_result:
                fecha_inicio = get_current_date()
            else:
                fecha_inicio = fecha_inicio_result[0]['fecha']
            
            if self.db_ops:
                ingredientes = self.db_ops.db.execute_query('''
                    SELECT i.nombre, SUM(pc.cantidad_total) as total_usado, um.abreviatura
                    FROM pedidos_chef pc
                    JOIN ingredientes i ON pc.ingrediente_id = i.id
                    JOIN unidades_medida um ON i.unidad_medida_id = um.id
                    WHERE pc.fecha >= ?
                    GROUP BY pc.ingrediente_id
                    ORDER BY total_usado DESC
                ''', (fecha_inicio,))
                if ingredientes:
                    if isinstance(ingredientes, list) and len(ingredientes) > 0 and hasattr(ingredientes[0], '__getitem__'):
                        ingredientes = [dict(row) for row in ingredientes]
                    return ingredientes
            
            # FALLBACK: Consulta directa
            return self._execute_query('''
                SELECT i.nombre, SUM(pc.cantidad_total) as total_usado, um.abreviatura
                FROM pedidos_chef pc
                JOIN ingredientes i ON pc.ingrediente_id = i.id
                JOIN unidades_medida um ON i.unidad_medida_id = um.id
                WHERE pc.fecha >= ?
                GROUP BY pc.ingrediente_id
                ORDER BY total_usado DESC
            ''', (fecha_inicio,))
                
        except Exception as e:
            print(f"❌ Error obteniendo ingredientes más usados: {e}")
            traceback.print_exc()
            return []
    
    def cancelar_ultimo_pedido(self, ingrediente_id, fecha=None):
        """Cancela el último pedido del día para un ingrediente - DESHABILITADA TEMPORALMENTE"""
        # Mostrar mensaje de en desarrollo
        raise NotImplementedError("La función de cancelación de pedidos del chef está en desarrollo. Por favor, use ajustes manuales en el inventario.")
    
    # ========== FUNCIONES HELPER PARA CONEXIONES SEGURAS ==========
    
    def _execute_query(self, query, params=(), commit=False):
        """Ejecuta consulta directa a la BD"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute(query, params)
                if commit:
                    conn.commit()
                resultados = cursor.fetchall()
                return [dict(row) for row in resultados]
        except sqlite3.Error as e:
            print(f"❌ Error en consulta directa (pedidos_chef): {e}")
            return []
    
    def _get_one(self, table, condition, params):
        """Obtiene un registro de una tabla"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute(f'SELECT * FROM {table} WHERE {condition}', params)
                resultado = cursor.fetchone()
                return dict(resultado) if resultado else None
        except sqlite3.Error as e:
            print(f"❌ Error obteniendo registro: {e}")
            return None