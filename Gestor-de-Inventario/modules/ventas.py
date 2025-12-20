# modules/ventas.py - VERSIÓN CON CANCELACIÓN DESHABILITADA
import traceback
import sqlite3
from datetime import datetime, date  # CORRECCIÓN: Import directo del sistema
from utils.db_operations import DBOperations
from utils.calculos import calcular_excedentes_dia, actualizar_inventario_producto

class VentasManager:
    def __init__(self, db_path=None):
        try:
            # Modificar la inicialización para evitar el error de database
            self.db_path = db_path or 'data/inventario.db'
            print(f"✅ VentasManager inicializado con db_path: {self.db_path}")
            
            # Intentar inicializar DBOperations pero manejando errores
            try:
                self.db_ops = DBOperations(self.db_path)
                print("✅ DBOperations inicializado correctamente")
            except Exception as e:
                print(f"⚠️ DBOperations no pudo inicializarse: {e}")
                self.db_ops = None
                
        except Exception as e:
            print(f"❌ Error inicializando VentasManager: {e}")
            traceback.print_exc()
            self.db_path = db_path or 'data/inventario.db'
            self.db_ops = None
    
    def cargar_productos(self):
        """✅ CARGA PRODUCTOS PARA FORMULARIO DE VENTAS"""
        try:
            print("🔄 VentasManager.cargar_productos() - Cargando para formulario...")
            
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
            
            print(f"✅ {len(productos)} productos cargados para ventas")
            return productos
            
        except Exception as e:
            print(f"❌ Error en cargar_productos: {e}")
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
    
    def registrar_venta(self, producto_id, cantidad):
        """Registra una venta"""
        try:
            print(f"📝 VentasManager.registrar_venta: producto_id={producto_id}, cantidad={cantidad}")
            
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
            if self.db_ops and hasattr(self.db_ops, 'registrar_venta'):
                try:
                    resultado = self.db_ops.registrar_venta(producto_id, cantidad)
                    print(f"✅ Venta registrada mediante DBOperations: {resultado}")
                    return resultado
                except Exception as e:
                    print(f"⚠️ Error con DBOperations.registrar_venta: {e}, usando fallback")
            
            # FALLBACK: Implementación directa
            # ✅ CORRECCIÓN: Tomar fecha directo del sistema
            fecha_actual = date.today().isoformat()  # Formato YYYY-MM-DD
            
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                # Obtener precio del producto
                cursor.execute('SELECT precio_venta FROM productos WHERE id = ?', (producto_id,))
                producto = cursor.fetchone()
                
                if not producto:
                    raise ValueError(f"Producto con ID {producto_id} no encontrado")
                
                precio = producto['precio_venta']
                total_venta = cantidad_num * precio
                
                # Buscar si ya existe una venta hoy para este producto
                cursor.execute('''
                    SELECT id, cantidad_total, total_ventas FROM ventas
                    WHERE fecha = ? AND producto_id = ?
                ''', (fecha_actual, producto_id))
                venta_existente = cursor.fetchone()
                
                if venta_existente:
                    # Actualizar venta existente
                    nueva_cantidad = venta_existente['cantidad_total'] + cantidad_num
                    nuevo_total = venta_existente['total_ventas'] + total_venta
                    
                    cursor.execute('''
                        UPDATE ventas 
                        SET cantidad_total = ?, total_ventas = ?
                        WHERE id = ?
                    ''', (nueva_cantidad, nuevo_total, venta_existente['id']))
                    venta_id = venta_existente['id']
                else:
                    # Insertar nueva venta
                    cursor.execute('''
                        INSERT INTO ventas (producto_id, cantidad_total, total_ventas, fecha)
                        VALUES (?, ?, ?, ?)
                    ''', (producto_id, cantidad_num, total_venta, fecha_actual))
                    venta_id = cursor.lastrowid
                
                # Registrar detalle con hora actual del sistema
                # ✅ CORRECCIÓN: Tomar hora directo del sistema
                hora_actual = datetime.now().strftime('%H:%M:%S')
                cursor.execute('''
                    INSERT INTO ventas_detalle (venta_id, cantidad, hora)
                    VALUES (?, ?, ?)
                ''', (venta_id, cantidad_num, hora_actual))
                
                # Actualizar inventario
                self._actualizar_inventario_producto(cursor, producto_id, cantidad_num, 'restar')
                
                conn.commit()
                
                # Calcular excedentes
                try:
                    calcular_excedentes_dia(fecha_actual)
                except Exception as e:
                    print(f"⚠️ Error calculando excedentes: {e}")
                
                print(f"✅ Venta registrada exitosamente (ID: {venta_id})")
                return total_venta
                
        except Exception as e:
            print(f"❌ Error registrando venta: {e}")
            traceback.print_exc()
            raise
    
    def _actualizar_inventario_producto(self, cursor, producto_id, cantidad, operacion):
        """Actualiza el inventario del producto"""
        try:
            # Buscar inventario actual del producto
            cursor.execute('''
                SELECT id, cantidad_disponible FROM inventario_productos 
                WHERE producto_id = ?
            ''', (producto_id,))
            
            inventario = cursor.fetchone()
            
            if inventario:
                # Obtener la cantidad actual
                cantidad_actual = inventario['cantidad_disponible']
                
                # Calcular nueva cantidad según operación
                if operacion == 'restar':
                    nueva_cantidad = cantidad_actual - cantidad
                else:  # sumar
                    nueva_cantidad = cantidad_actual + cantidad
                
                # Asegurar que no sea negativo
                if nueva_cantidad < 0:
                    nueva_cantidad = 0
                    print(f"⚠️ Atención: Inventario quedaría negativo, se establece a 0")
                
                cursor.execute('''
                    UPDATE inventario_productos 
                    SET cantidad_disponible = ?
                    WHERE producto_id = ?
                ''', (nueva_cantidad, producto_id))
            else:
                # Crear registro de inventario si no existe
                if operacion == 'restar':
                    # Si se va a restar y no hay inventario, crear con 0
                    cursor.execute('''
                        INSERT INTO inventario_productos (producto_id, cantidad_disponible)
                        VALUES (?, 0)
                    ''', (producto_id,))
                    print(f"⚠️ Producto {producto_id} creado con inventario 0. No se puede restar.")
                else:  # sumar
                    # Si se va a sumar y no hay inventario, crear con la cantidad
                    cursor.execute('''
                        INSERT INTO inventario_productos (producto_id, cantidad_disponible)
                        VALUES (?, ?)
                    ''', (producto_id, cantidad))
            
        except Exception as e:
            print(f"❌ Error actualizando inventario: {e}")
            raise
    
    def obtener_ventas_dia(self, fecha=None):
        """Obtiene las ventas acumuladas del día"""
        try:
            print("🔄 VentasManager.obtener_ventas_dia()...")
            
            # ✅ CORRECCIÓN: Si no hay fecha, usar la fecha actual del sistema
            if fecha is None:
                fecha_actual = date.today()
                fecha_str = fecha_actual.strftime('%Y-%m-%d')
            else:
                fecha_str = fecha.strftime('%Y-%m-%d') if hasattr(fecha, 'strftime') else str(fecha)
            
            # Estructura principal
            try:
                ventas = self._execute_query('''
                    SELECT 
                        p.nombre,
                        v.cantidad_total as cantidad,
                        p.precio_venta as precio,
                        v.total_ventas as total,
                        p.unidad_venta
                    FROM ventas v
                    JOIN productos p ON v.producto_id = p.id
                    WHERE v.fecha = ?
                    ORDER BY v.id DESC
                ''', (fecha_str,))
                
                if ventas and len(ventas) > 0:
                    print(f"✅ {len(ventas)} ventas obtenidas")
                    return ventas
                else:
                    return []
            except Exception as e:
                print(f"❌ Error obteniendo ventas: {e}")
                return []
            
        except Exception as e:
            print(f"❌ Error obteniendo ventas del día: {e}")
            traceback.print_exc()
            return []
    
    def obtener_detalle_ventas_dia(self, fecha=None):
        """Obtiene el detalle histórico de ventas del día"""
        try:
            print("🔄 VentasManager.obtener_detalle_ventas_dia()...")
            
            # ✅ CORRECCIÓN: Si no hay fecha, usar la fecha actual del sistema
            if fecha is None:
                fecha_actual = date.today()
                fecha_str = fecha_actual.strftime('%Y-%m-%d')
            else:
                fecha_str = fecha.strftime('%Y-%m-%d') if hasattr(fecha, 'strftime') else str(fecha)
            
            # Desde ventas_detalle
            try:
                detalle = self._execute_query('''
                    SELECT 
                        vd.hora,
                        p.nombre,
                        vd.cantidad,
                        p.precio_venta as precio,
                        (vd.cantidad * p.precio_venta) as total,
                        p.id as id_producto,
                        p.unidad_venta
                    FROM ventas_detalle vd
                    JOIN ventas v ON vd.venta_id = v.id
                    JOIN productos p ON v.producto_id = p.id
                    WHERE v.fecha = ?
                    ORDER BY vd.hora DESC
                ''', (fecha_str,))
                
                if detalle and len(detalle) > 0:
                    print(f"✅ {len(detalle)} registros de detalle obtenidos")
                    return detalle
                else:
                    return []
            except Exception as e:
                print(f"⚠️ Error obteniendo detalle: {e}")
                return []
            
        except Exception as e:
            print(f"❌ Error obteniendo detalle de ventas: {e}")
            traceback.print_exc()
            return []
    
    def obtener_total_ventas_dia(self, fecha=None):
        """Obtiene el total de ventas del día en dinero"""
        try:
            ventas = self.obtener_ventas_dia(fecha)
            total = sum(float(v.get('total', 0)) for v in ventas)
            return total
        except Exception as e:
            print(f"❌ Error calculando total ventas día: {e}")
            return 0
    
    def obtener_cantidad_ventas_dia(self, fecha=None):
        """Obtiene la cantidad total de productos vendidos en el día"""
        try:
            ventas = self.obtener_ventas_dia(fecha)
            cantidad = sum(float(v.get('cantidad', 0)) for v in ventas)
            return cantidad
        except Exception as e:
            print(f"❌ Error calculando cantidad ventas día: {e}")
            return 0
    
    def obtener_productos_mas_vendidos(self, dias=30):
        """Obtiene los productos más vendidos en un período"""
        try:
            print(f"🔄 Obteniendo productos más vendidos (últimos {dias} días)...")
            
            fecha_inicio_result = self._execute_query(
                "SELECT date('now', ?) as fecha", (f'-{dias} days',)
            )
            
            if not fecha_inicio_result:
                # ✅ CORRECCIÓN: Usar fecha actual del sistema si falla la consulta
                fecha_inicio = date.today().isoformat()
            else:
                fecha_inicio = fecha_inicio_result[0]['fecha']
            
            productos = self._execute_query('''
                SELECT 
                    p.nombre,
                    SUM(v.cantidad_total) as total_vendido,
                    SUM(v.total_ventas) as total_ingresos,
                    p.unidad_venta
                FROM ventas v
                JOIN productos p ON v.producto_id = p.id
                WHERE v.fecha >= ?
                GROUP BY v.producto_id
                ORDER BY total_vendido DESC
                LIMIT 10
            ''', (fecha_inicio,))
            
            return productos
            
        except Exception as e:
            print(f"❌ Error obteniendo productos más vendidos: {e}")
            traceback.print_exc()
            return []
    
    def cancelar_ultima_venta(self, producto_id, fecha=None):
        """⚠️ FUNCIÓN DESHABILITADA - EN DESARROLLO"""
        try:
            print("⚠️ Intento de usar cancelar_ultima_venta - FUNCIÓN DESHABILITADA")
            raise NotImplementedError("Lo sentimos, no es posible usar esta opción aún. Está en desarrollo.")
            
        except Exception as e:
            print(f"❌ Error en cancelar_ultima_venta (deshabilitada): {e}")
            raise
    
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
            print(f"❌ Error en consulta directa (ventas): {e}")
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