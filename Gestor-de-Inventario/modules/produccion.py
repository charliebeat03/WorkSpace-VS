# modules/produccion.py - VERSIÓN CORREGIDA DEFINITIVA
import traceback
import sqlite3
from utils.db_operations import DBOperations
from utils.date_utils import get_current_date
from utils.calculos import actualizar_inventario_producto

class ProduccionManager:
    def __init__(self, db_path=None):
        try:
            # Modificar la inicialización para evitar el error de database
            self.db_path = db_path or 'data/inventario.db'
            print(f"✅ ProduccionManager inicializado con db_path: {self.db_path}")
            
            # Intentar inicializar DBOperations pero manejando errores
            try:
                self.db_ops = DBOperations(self.db_path)
                print("✅ DBOperations inicializado correctamente")
            except Exception as e:
                print(f"⚠️ DBOperations no pudo inicializarse: {e}")
                self.db_ops = None
                
        except Exception as e:
            print(f"❌ Error inicializando ProduccionManager: {e}")
            traceback.print_exc()
            self.db_path = db_path or 'data/inventario.db'
            self.db_ops = None
    
    def cargar_productos(self):
        """✅ CARGA PRODUCTOS PARA FORMULARIO DE PRODUCCIÓN"""
        try:
            print("🔄 ProduccionManager.cargar_productos() - Cargando para formulario...")
            
            # Intentar importar CatalogoManager dinámicamente
            try:
                from modules.catalogos import CatalogoManager
                catalogo = CatalogoManager(self.db_path)
                productos = catalogo.obtener_productos_activos()
            except Exception as e:
                print(f"⚠️ Error importando CatalogoManager: {e}")
                productos = self._cargar_productos_directo()
            
            if not productos:
                print("⚠️ No se pudieron cargar productos desde catálogo, intentando directo...")
                productos = self._cargar_productos_directo()
            
            print(f"✅ {len(productos)} productos cargados para producción")
            return productos
            
        except Exception as e:
            print(f"❌ Error en cargar_productos: {e}")
            traceback.print_exc()
            return []
    
    def cargar_ingredientes(self):
        """✅ CARGA INGREDIENTES PARA FORMULARIO DE PRODUCCIÓN"""
        try:
            print("🔄 ProduccionManager.cargar_ingredientes() - Cargando para formulario...")
            
            # Intentar importar CatalogoManager dinámicamente
            try:
                from modules.catalogos import CatalogoManager
                catalogo = CatalogoManager(self.db_path)
                ingredientes = catalogo.obtener_ingredientes_activos()
            except Exception as e:
                print(f"⚠️ Error importando CatalogoManager: {e}")
                ingredientes = self._cargar_ingredientes_directo()
            
            if not ingredientes:
                print("⚠️ No se pudieron cargar ingredientes desde catálogo, intentando directo...")
                ingredientes = self._cargar_ingredientes_directo()
            
            print(f"✅ {len(ingredientes)} ingredientes cargados para producción")
            return ingredientes
            
        except Exception as e:
            print(f"❌ Error en cargar_ingredientes: {e}")
            traceback.print_exc()
            return []
    
    def _cargar_productos_directo(self):
        """Carga productos directamente desde BD"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT id, nombre, precio_venta, unidad_venta
                    FROM productos
                    WHERE activo = 1
                    ORDER BY nombre
                ''')
                resultados = cursor.fetchall()
                return [(row['id'], row['nombre'], row['precio_venta'], row['unidad_venta']) 
                       for row in resultados]
        except sqlite3.Error as e:
            print(f"❌ Error en carga directa de productos: {e}")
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
    
    def registrar_produccion(self, producto_id, cantidad, notas=""):
        """Registra producción de productos - CORREGIDO: sin validate_positive"""
        try:
            print(f"📝 ProduccionManager.registrar_produccion: producto_id={producto_id}, cantidad={cantidad}")
            
            # ✅ CORRECCIÓN: Validación manual sin validate_positive
            try:
                # Convertir a número
                cantidad_num = float(cantidad)
                if cantidad_num <= 0:
                    raise ValueError("La cantidad debe ser mayor a 0")
                if cantidad_num > 10000:  # Límite razonable
                    raise ValueError("La cantidad es demasiado grande")
            except (ValueError, TypeError) as e:
                raise ValueError(f"Cantidad inválida: {str(e)}")
            
            # Si DBOperations está disponible, usarlo
            if self.db_ops and hasattr(self.db_ops, 'registrar_produccion'):
                try:
                    resultado = self.db_ops.registrar_produccion(producto_id, cantidad, notas)
                    print(f"✅ Producción registrada mediante DBOperations: {resultado}")
                    return resultado
                except Exception as e:
                    print(f"⚠️ Error con DBOperations.registrar_produccion: {e}, usando fallback")
            
            # FALLBACK: Implementación directa
            fecha = get_current_date()
            
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                # Verificar que el producto existe y está activo
                cursor.execute('SELECT id, nombre FROM productos WHERE id = ? AND activo = 1', (producto_id,))
                producto = cursor.fetchone()
                
                if not producto:
                    raise ValueError(f"Producto con ID {producto_id} no encontrado o inactivo")
                
                # Insertar producción
                cursor.execute('''
                    INSERT INTO produccion (producto_id, cantidad, notas, fecha)
                    VALUES (?, ?, ?, ?)
                ''', (producto_id, cantidad_num, notas, fecha))
                produccion_id = cursor.lastrowid
                
                conn.commit()
                
                # Actualizar inventario del producto
                try:
                    actualizar_inventario_producto(producto_id, cantidad_num, 'sumar')
                except Exception as e:
                    print(f"⚠️ Error actualizando inventario: {e}")
                
                print(f"✅ Producción registrada exitosamente (ID: {produccion_id})")
                return produccion_id
                
        except Exception as e:
            print(f"❌ Error registrando producción: {e}")
            traceback.print_exc()
            raise
    
    def obtener_produccion_dia(self, fecha=None):
        """Obtiene la producción del día"""
        try:
            if fecha is None:
                fecha = get_current_date()
            
            if hasattr(fecha, 'strftime'):
                fecha = fecha.strftime('%Y-%m-%d')
            
            return self._execute_query('''
                SELECT p.nombre, pr.cantidad, pr.notas, p.unidad_venta, pr.fecha, pr.producto_id
                FROM produccion pr
                JOIN productos p ON pr.producto_id = p.id
                WHERE pr.fecha = ?
                ORDER BY pr.id DESC
            ''', (fecha,))
                
        except Exception as e:
            print(f"❌ Error obteniendo producción del día: {e}")
            traceback.print_exc()
            return []
    
    def obtener_total_produccion_dia(self, fecha=None):
        """Obtiene el total de productos elaborados en el día"""
        try:
            if fecha is None:
                fecha = get_current_date()
            
            if hasattr(fecha, 'strftime'):
                fecha = fecha.strftime('%Y-%m-%d')
            
            resultado = self._execute_query('''
                SELECT SUM(cantidad) as total
                FROM produccion 
                WHERE fecha = ?
            ''', (fecha,))
            
            if resultado and resultado[0]['total'] is not None:
                return int(resultado[0]['total'])
            
            return 0
                
        except Exception as e:
            print(f"❌ Error obteniendo total producción día: {e}")
            traceback.print_exc()
            return 0
    
    def obtener_produccion_periodo(self, fecha_inicio, fecha_fin=None):
        """Obtiene la producción en un período"""
        try:
            if fecha_fin is None:
                fecha_fin = get_current_date()
            
            if hasattr(fecha_inicio, 'strftime'):
                fecha_inicio = fecha_inicio.strftime('%Y-%m-%d')
            if hasattr(fecha_fin, 'strftime'):
                fecha_fin = fecha_fin.strftime('%Y-%m-%d')
            
            return self._execute_query('''
                SELECT p.nombre, SUM(pr.cantidad) as total, p.unidad_venta, p.id as producto_id
                FROM produccion pr
                JOIN productos p ON pr.producto_id = p.id
                WHERE pr.fecha BETWEEN ? AND ?
                GROUP BY pr.producto_id
                ORDER BY total DESC
            ''', (fecha_inicio, fecha_fin))
                
        except Exception as e:
            print(f"❌ Error obteniendo producción período: {e}")
            traceback.print_exc()
            return []
    
    def obtener_productos_mas_producidos(self, dias=30):
        """Obtiene los productos más producidos en un período"""
        try:
            fecha_inicio_result = self._execute_query(
                "SELECT date('now', ?) as fecha", (f'-{dias} days',)
            )
            
            if not fecha_inicio_result:
                fecha_inicio = get_current_date()
            else:
                fecha_inicio = fecha_inicio_result[0]['fecha']
            
            return self._execute_query('''
                SELECT p.nombre, SUM(pr.cantidad) as total_producido, p.unidad_venta, p.id as producto_id
                FROM produccion pr
                JOIN productos p ON pr.producto_id = p.id
                WHERE pr.fecha >= ?
                GROUP BY pr.producto_id
                ORDER BY total_producido DESC
            ''', (fecha_inicio,))
                
        except Exception as e:
            print(f"❌ Error obteniendo productos más producidos: {e}")
            traceback.print_exc()
            return []
    
    def cancelar_ultima_produccion(self, producto_id, fecha=None):
        """Cancela la última producción del día para un producto - DESHABILITADA TEMPORALMENTE"""
        # Mostrar mensaje de en desarrollo
        raise NotImplementedError("La función de cancelación de producción está en desarrollo. Por favor, use ajustes manuales en el inventario.")
    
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
            print(f"❌ Error en consulta directa (produccion): {e}")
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