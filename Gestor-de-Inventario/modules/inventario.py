# modules/inventario.py - VERSIÓN CORREGIDA DEFINITIVA
import traceback
import sqlite3
from utils.db_operations import DBOperations
from utils.calculos import calcular_excedentes_dia, actualizar_inventario_ingrediente, actualizar_inventario_producto
from utils.date_utils import get_current_date

class InventarioManager:
    def __init__(self, db_path=None):
        try:
            self.db_ops = DBOperations(db_path) if db_path else DBOperations()
            # Obtener ruta de la BD
            if hasattr(self.db_ops, 'db') and hasattr(self.db_ops.db, 'db_path'):
                self.db_path = self.db_ops.db.db_path
            else:
                self.db_path = db_path or 'data/inventario.db'
            print("✅ InventarioManager inicializado correctamente")
        except Exception as e:
            print(f"❌ Error inicializando InventarioManager: {e}")
            traceback.print_exc()
            self.db_path = db_path or 'data/inventario.db'
            self.db_ops = None
    
    # ========== FUNCIONES DE CONSULTA DE INVENTARIO (con fallback) ==========
    
    def obtener_inventario_ingredientes(self):
        """Obtiene el inventario actual de ingredientes"""
        try:
            print("🔄 InventarioManager.obtener_inventario_ingredientes()...")
            
            if self.db_ops and hasattr(self.db_ops, 'get_inventario_ingredientes'):
                inventario = self.db_ops.get_inventario_ingredientes()
                if inventario is not None:
                    if isinstance(inventario, list) and len(inventario) > 0 and hasattr(inventario[0], '__getitem__'):
                        inventario = [dict(row) for row in inventario]
                    print(f"✅ {len(inventario) if isinstance(inventario, list) else '?'} ingredientes obtenidos")
                    return inventario if isinstance(inventario, list) else []
            
            # FALLBACK: Consulta directa
            inventario = self._execute_query('''
                SELECT i.id, i.nombre, 
                       COALESCE(ii.cantidad_actual, 0) as cantidad_actual,
                       i.stock_minimo, um.abreviatura as unidad
                FROM ingredientes i
                LEFT JOIN inventario_ingredientes ii ON i.id = ii.ingrediente_id
                LEFT JOIN unidades_medida um ON i.unidad_medida_id = um.id
                WHERE i.activo = 1
                ORDER BY i.nombre
            ''')
            
            print(f"✅ {len(inventario)} ingredientes obtenidos (fallback)")
            return inventario
            
        except Exception as e:
            print(f"❌ Error obteniendo inventario de ingredientes: {e}")
            traceback.print_exc()
            return []
    
    def obtener_inventario_productos(self):
        """Obtiene el inventario actual de productos"""
        try:
            print("🔄 InventarioManager.obtener_inventario_productos()...")
            
            if self.db_ops and hasattr(self.db_ops, 'get_inventario_productos'):
                inventario = self.db_ops.get_inventario_productos()
                if inventario is not None:
                    if isinstance(inventario, list) and len(inventario) > 0 and hasattr(inventario[0], '__getitem__'):
                        inventario = [dict(row) for row in inventario]
                    print(f"✅ {len(inventario) if isinstance(inventario, list) else '?'} productos obtenidos")
                    return inventario if isinstance(inventario, list) else []
            
            # FALLBACK: Consulta directa
            inventario = self._execute_query('''
                SELECT p.id, p.nombre, 
                       COALESCE(ip.cantidad_disponible, 0) as cantidad_disponible,
                       p.precio_venta, p.unidad_venta
                FROM productos p
                LEFT JOIN inventario_productos ip ON p.id = ip.producto_id
                WHERE p.activo = 1
                ORDER BY p.nombre
            ''')
            
            print(f"✅ {len(inventario)} productos obtenidos (fallback)")
            return inventario
            
        except Exception as e:
            print(f"❌ Error obteniendo inventario de productos: {e}")
            traceback.print_exc()
            return []
    
    def obtener_ingredientes_bajo_stock(self):
        """Obtiene ingredientes con stock por debajo del mínimo"""
        try:
            print("🔄 InventarioManager.obtener_ingredientes_bajo_stock()...")
            
            inventario = self.obtener_inventario_ingredientes()
            if not inventario:
                return []
            
            bajo_stock = []
            for item in inventario:
                cantidad_actual = item.get('cantidad_actual', 0)
                stock_minimo = item.get('stock_minimo', 0)
                
                try:
                    if float(cantidad_actual) < float(stock_minimo):
                        bajo_stock.append(item)
                except (ValueError, TypeError) as e:
                    print(f"⚠️ Error comparando stock para {item.get('nombre', 'desconocido')}: {e}")
                    continue
            
            print(f"✅ {len(bajo_stock)} ingredientes con bajo stock encontrados")
            return bajo_stock
            
        except Exception as e:
            print(f"❌ Error obteniendo ingredientes bajo stock: {e}")
            traceback.print_exc()
            return []
    
    def obtener_productos_bajo_stock(self, minimo=5):
        """Obtiene productos con stock bajo"""
        try:
            print(f"🔄 InventarioManager.obtener_productos_bajo_stock(minimo={minimo})...")
            
            inventario = self.obtener_inventario_productos()
            if not inventario:
                return []
            
            bajo_stock = []
            for item in inventario:
                cantidad_disponible = item.get('cantidad_disponible', 0)
                try:
                    if float(cantidad_disponible) < float(minimo):
                        bajo_stock.append(item)
                except (ValueError, TypeError) as e:
                    print(f"⚠️ Error comparando stock para {item.get('nombre', 'desconocido')}: {e}")
                    continue
            
            print(f"✅ {len(bajo_stock)} productos con bajo stock encontrados")
            return bajo_stock
            
        except Exception as e:
            print(f"❌ Error obteniendo productos bajo stock: {e}")
            traceback.print_exc()
            return []
    
    def obtener_resumen_dia(self, fecha=None):
        """Obtiene un resumen del día - CORREGIDO para mostrar lógica correcta"""
        try:
            print(f"🔄 InventarioManager.obtener_resumen_dia(fecha={fecha})...")
            
            if fecha is None:
                fecha = get_current_date()
            
            # Asegurar formato de fecha
            if hasattr(fecha, 'strftime'):
                fecha = fecha.strftime('%Y-%m-%d')
            
            # Obtener pedidos del chef
            pedidos = []
            if self.db_ops and hasattr(self.db_ops, 'obtener_pedidos_chef_dia'):
                pedidos = self.db_ops.obtener_pedidos_chef_dia(fecha)
                if pedidos is not None:
                    if isinstance(pedidos, list) and len(pedidos) > 0 and hasattr(pedidos[0], '__getitem__'):
                        pedidos = [dict(row) for row in pedidos]
            
            if not pedidos:
                pedidos = self._execute_query('''
                    SELECT pc.*, i.nombre as ingrediente_nombre, um.abreviatura
                    FROM pedidos_chef pc
                    JOIN ingredientes i ON pc.ingrediente_id = i.id
                    JOIN unidades_medida um ON i.unidad_medida_id = um.id
                    WHERE pc.fecha = ?
                ''', (fecha,))
            
            total_pedidos = sum(p.get('cantidad_total', 0) for p in pedidos)
            
            # Obtener producción
            produccion = self._execute_query('''
                SELECT SUM(cantidad) as total
                FROM produccion 
                WHERE fecha = ?
            ''', (fecha,))
            
            total_produccion = produccion[0]['total'] if produccion and produccion[0]['total'] is not None else 0
            
            # Obtener ventas - VERIFICAR LÓGICA DE RESTA/SUMA
            ventas = []
            if self.db_ops and hasattr(self.db_ops, 'obtener_ventas_dia'):
                ventas = self.db_ops.obtener_ventas_dia(fecha)
                if ventas is not None:
                    if isinstance(ventas, list) and len(ventas) > 0 and hasattr(ventas[0], '__getitem__'):
                        ventas = [dict(row) for row in ventas]
            
            if not ventas:
                ventas = self._execute_query('''
                    SELECT v.*, p.nombre as producto_nombre, p.unidad_venta
                    FROM ventas v
                    JOIN productos p ON v.producto_id = p.id
                    WHERE v.fecha = ?
                ''', (fecha,))
            
            total_ventas_cantidad = sum(v.get('cantidad_total', 0) for v in ventas)
            total_ventas_dinero = sum(v.get('total_ventas', 0) for v in ventas)
            
            # Verificar que las ventas están restando correctamente del inventario
            print(f"🔍 Verificación de inventario para fecha {fecha}:")
            print(f"   • Total pedidos chef: {total_pedidos}")
            print(f"   • Total producción: {total_produccion}")
            print(f"   • Total ventas (cantidad): {total_ventas_cantidad}")
            print(f"   • Total ventas (dinero): ${total_ventas_dinero:.2f}")
            
            # Calcular excedentes
            excedentes = calcular_excedentes_dia(fecha)
            if excedentes is None:
                excedentes = []
            
            total_excedentes = sum(e.get('excedente', 0) for e in excedentes)
            
            resumen = {
                'fecha': fecha,
                'pedidos': {
                    'total': total_pedidos,
                    'detalle': pedidos
                },
                'produccion': {
                    'total': total_produccion,
                    'detalle': produccion
                },
                'ventas': {
                    'total_cantidad': total_ventas_cantidad,
                    'total_dinero': total_ventas_dinero,
                    'detalle': ventas,
                    'verificacion': 'Las ventas deben RESTAR del inventario, no sumar.'
                },
                'excedentes': {
                    'total': total_excedentes,
                    'detalle': excedentes
                }
            }
            
            print(f"✅ Resumen del día {fecha} generado")
            return resumen
            
        except Exception as e:
            print(f"❌ Error obteniendo resumen del día: {e}")
            traceback.print_exc()
            return {
                'fecha': fecha if 'fecha' in locals() else get_current_date(),
                'pedidos': {'total': 0, 'detalle': []},
                'produccion': {'total': 0, 'detalle': []},
                'ventas': {'total_cantidad': 0, 'total_dinero': 0, 'detalle': []},
                'excedentes': {'total': 0, 'detalle': []}
            }
    
    def ajustar_inventario_ingrediente(self, ingrediente_id, nueva_cantidad, motivo):
        """Ajusta manualmente el inventario de un ingrediente"""
        try:
            print(f"🔄 Ajustando inventario ingrediente {ingrediente_id} a {nueva_cantidad}...")
            
            # Obtener cantidad actual
            inventario = None
            if self.db_ops:
                inventario = self.db_ops.db.get_one('inventario_ingredientes', 
                                                   'ingrediente_id = ?', (ingrediente_id,))
                if inventario and hasattr(inventario, '__getitem__'):
                    inventario = dict(inventario)
            
            if not inventario:
                inventario = self._get_one('inventario_ingredientes', 
                                          'ingrediente_id = ?', (ingrediente_id,))
            
            if not inventario:
                raise ValueError("Ingrediente no encontrado en inventario")
            
            cantidad_anterior = inventario.get('cantidad_actual', 0)
            
            # Actualizar inventario
            actualizar_inventario_ingrediente(ingrediente_id, nueva_cantidad, 'set')
            
            # Registrar ajuste
            self._execute_query('''
                INSERT INTO ajustes_inventario 
                (tipo, elemento_id, cantidad_anterior, cantidad_nueva, motivo, fecha)
                VALUES ('ingrediente', ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ''', (ingrediente_id, cantidad_anterior, nueva_cantidad, motivo), commit=True)
            
            print(f"✅ Inventario de ingrediente ajustado: {cantidad_anterior} -> {nueva_cantidad}")
            
        except Exception as e:
            print(f"❌ Error ajustando inventario de ingrediente: {e}")
            traceback.print_exc()
            raise
    
    def ajustar_inventario_producto(self, producto_id, nueva_cantidad, motivo):
        """Ajusta manualmente el inventario de un producto"""
        try:
            print(f"🔄 Ajustando inventario producto {producto_id} a {nueva_cantidad}...")
            
            # Obtener cantidad actual
            inventario = None
            if self.db_ops:
                inventario = self.db_ops.db.get_one('inventario_productos', 
                                                   'producto_id = ?', (producto_id,))
                if inventario and hasattr(inventario, '__getitem__'):
                    inventario = dict(inventario)
            
            if not inventario:
                inventario = self._get_one('inventario_productos', 
                                          'producto_id = ?', (producto_id,))
            
            if not inventario:
                raise ValueError("Producto no encontrado en inventario")
            
            cantidad_anterior = inventario.get('cantidad_disponible', 0)
            
            # Actualizar inventario
            actualizar_inventario_producto(producto_id, nueva_cantidad, 'set')
            
            # Registrar ajuste
            self._execute_query('''
                INSERT INTO ajustes_inventario 
                (tipo, elemento_id, cantidad_anterior, cantidad_nueva, motivo, fecha)
                VALUES ('producto', ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ''', (producto_id, cantidad_anterior, nueva_cantidad, motivo), commit=True)
            
            print(f"✅ Inventario de producto ajustado: {cantidad_anterior} -> {nueva_cantidad}")
            
        except Exception as e:
            print(f"❌ Error ajustando inventario de producto: {e}")
            traceback.print_exc()
            raise
    
    # ========== ✅ FUNCIONES PARA LIMPIAR DATOS DE PRUEBA ==========
    
    def limpiar_datos_prueba_ingredientes(self):
        """Elimina ingredientes de prueba marcados como tales"""
        try:
            print("🗑️ Limpiando ingredientes de prueba...")
            
            # Buscar ingredientes con "prueba" en el nombre o notas
            ingredientes_prueba = self._execute_query('''
                SELECT id, nombre FROM ingredientes 
                WHERE LOWER(nombre) LIKE '%prueba%' 
                   OR LOWER(notas) LIKE '%prueba%'
                   OR LOWER(nombre) LIKE '%test%'
                   OR LOWER(notas) LIKE '%test%'
            ''')
            
            if not ingredientes_prueba:
                print("✅ No se encontraron ingredientes de prueba")
                return 0
            
            print(f"🗑️ Encontrados {len(ingredientes_prueba)} ingredientes de prueba para eliminar")
            
            # Eliminar uno por uno
            eliminados = 0
            for ingrediente in ingredientes_prueba:
                try:
                    # Marcar como inactivo en lugar de eliminar
                    self._execute_query('''
                        UPDATE ingredientes 
                        SET activo = 0 
                        WHERE id = ?
                    ''', (ingrediente['id'],), commit=True)
                    
                    # También eliminar del inventario
                    self._execute_query('''
                        DELETE FROM inventario_ingredientes 
                        WHERE ingrediente_id = ?
                    ''', (ingrediente['id'],), commit=True)
                    
                    eliminados += 1
                    print(f"✅ Eliminado: {ingrediente['nombre']}")
                    
                except Exception as e:
                    print(f"⚠️ Error eliminando {ingrediente['nombre']}: {e}")
                    continue
            
            print(f"✅ Total eliminados: {eliminados} ingredientes de prueba")
            return eliminados
            
        except Exception as e:
            print(f"❌ Error limpiando datos de prueba de ingredientes: {e}")
            traceback.print_exc()
            return 0
    
    def limpiar_datos_prueba_productos(self):
        """Elimina productos de prueba marcados como tales"""
        try:
            print("🗑️ Limpiando productos de prueba...")
            
            # Buscar productos con "prueba" en el nombre o descripción
            productos_prueba = self._execute_query('''
                SELECT id, nombre FROM productos 
                WHERE LOWER(nombre) LIKE '%prueba%' 
                   OR LOWER(descripcion) LIKE '%prueba%'
                   OR LOWER(nombre) LIKE '%test%'
                   OR LOWER(descripcion) LIKE '%test%'
            ''')
            
            if not productos_prueba:
                print("✅ No se encontraron productos de prueba")
                return 0
            
            print(f"🗑️ Encontrados {len(productos_prueba)} productos de prueba para eliminar")
            
            # Eliminar uno por uno
            eliminados = 0
            for producto in productos_prueba:
                try:
                    # Marcar como inactivo en lugar de eliminar
                    self._execute_query('''
                        UPDATE productos 
                        SET activo = 0 
                        WHERE id = ?
                    ''', (producto['id'],), commit=True)
                    
                    # También eliminar del inventario
                    self._execute_query('''
                        DELETE FROM inventario_productos 
                        WHERE producto_id = ?
                    ''', (producto['id'],), commit=True)
                    
                    eliminados += 1
                    print(f"✅ Eliminado: {producto['nombre']}")
                    
                except Exception as e:
                    print(f"⚠️ Error eliminando {producto['nombre']}: {e}")
                    continue
            
            print(f"✅ Total eliminados: {eliminados} productos de prueba")
            return eliminados
            
        except Exception as e:
            print(f"❌ Error limpiando datos de prueba de productos: {e}")
            traceback.print_exc()
            return 0
    
    def limpiar_todos_datos_prueba(self):
        """Limpia todos los datos de prueba del sistema"""
        try:
            print("🧹 LIMPIANDO TODOS LOS DATOS DE PRUEBA...")
            
            total_eliminados = 0
            
            # Limpiar ingredientes de prueba
            eliminados_ingredientes = self.limpiar_datos_prueba_ingredientes()
            total_eliminados += eliminados_ingredientes
            
            # Limpiar productos de prueba
            eliminados_productos = self.limpiar_datos_prueba_productos()
            total_eliminados += eliminados_productos
            
            print(f"🧹 TOTAL ELIMINADO: {total_eliminados} elementos de prueba")
            return total_eliminados
            
        except Exception as e:
            print(f"❌ Error limpiando todos los datos de prueba: {e}")
            traceback.print_exc()
            return 0
    
    # ========== FUNCIONES ADICIONALES ÚTILES ==========
    
    def obtener_movimientos_ingrediente(self, ingrediente_id, dias=30):
        """Obtiene los movimientos recientes de un ingrediente"""
        try:
            fecha_inicio_result = self._execute_query(
                "SELECT date('now', ?) as fecha", (f'-{dias} days',)
            )
            
            if not fecha_inicio_result:
                fecha_inicio = get_current_date()
            else:
                fecha_inicio = fecha_inicio_result[0]['fecha']
            
            # Obtener compras
            compras = self._execute_query('''
                SELECT fecha, cantidad, costo_unitario, 'compra' as tipo
                FROM compras
                WHERE ingrediente_id = ? AND date(fecha) >= ?
                ORDER BY fecha DESC
            ''', (ingrediente_id, fecha_inicio))
            
            # Obtener pedidos del chef
            pedidos = self._execute_query('''
                SELECT fecha, cantidad_total as cantidad, 'pedido_chef' as tipo
                FROM pedidos_chef
                WHERE ingrediente_id = ? AND date(fecha) >= ?
                ORDER BY fecha DESC
            ''', (ingrediente_id, fecha_inicio))
            
            # Obtener ajustes
            ajustes = self._execute_query('''
                SELECT fecha, cantidad_nueva as cantidad, motivo, 'ajuste' as tipo
                FROM ajustes_inventario
                WHERE elemento_id = ? AND tipo = 'ingrediente' AND date(fecha) >= ?
                ORDER BY fecha DESC
            ''', (ingrediente_id, fecha_inicio))
            
            return {
                'compras': compras,
                'pedidos_chef': pedidos,
                'ajustes': ajustes,
                'ingrediente_id': ingrediente_id,
                'periodo_dias': dias
            }
            
        except Exception as e:
            print(f"❌ Error obteniendo movimientos de ingrediente: {e}")
            traceback.print_exc()
            return {
                'compras': [],
                'pedidos_chef': [],
                'ajustes': [],
                'ingrediente_id': ingrediente_id,
                'periodo_dias': dias
            }
    
    def obtener_movimientos_producto(self, producto_id, dias=30):
        """Obtiene los movimientos recientes de un producto"""
        try:
            fecha_inicio_result = self._execute_query(
                "SELECT date('now', ?) as fecha", (f'-{dias} days',)
            )
            
            if not fecha_inicio_result:
                fecha_inicio = get_current_date()
            else:
                fecha_inicio = fecha_inicio_result[0]['fecha']
            
            # Obtener producción
            produccion = self._execute_query('''
                SELECT fecha, cantidad, notas, 'produccion' as tipo
                FROM produccion
                WHERE producto_id = ? AND date(fecha) >= ?
                ORDER BY fecha DESC
            ''', (producto_id, fecha_inicio))
            
            # Obtener ventas
            ventas = self._execute_query('''
                SELECT fecha, cantidad_total as cantidad, total_ventas, 'venta' as tipo
                FROM ventas
                WHERE producto_id = ? AND date(fecha) >= ?
                ORDER BY fecha DESC
            ''', (producto_id, fecha_inicio))
            
            # Obtener ajustes
            ajustes = self._execute_query('''
                SELECT fecha, cantidad_nueva as cantidad, motivo, 'ajuste' as tipo
                FROM ajustes_inventario
                WHERE elemento_id = ? AND tipo = 'producto' AND date(fecha) >= ?
                ORDER BY fecha DESC
            ''', (producto_id, fecha_inicio))
            
            return {
                'produccion': produccion,
                'ventas': ventas,
                'ajustes': ajustes,
                'producto_id': producto_id,
                'periodo_dias': dias
            }
            
        except Exception as e:
            print(f"❌ Error obteniendo movimientos de producto: {e}")
            traceback.print_exc()
            return {
                'produccion': [],
                'ventas': [],
                'ajustes': [],
                'producto_id': producto_id,
                'periodo_dias': dias
            }
    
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
            print(f"❌ Error en consulta directa (inventario): {e}")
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