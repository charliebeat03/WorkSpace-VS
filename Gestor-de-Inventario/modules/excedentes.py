# modules/excedentes.py - Gestión de excedentes
from utils.db_operations import DBOperations
from utils.calculos import calcular_excedentes_dia
from utils.date_utils import get_current_date, format_date
from utils.validators import validate_positive

class ExcedentesManager:
    def __init__(self):
        self.db_ops = DBOperations()
    
    def obtener_excedentes_dia(self, fecha=None):
        """Obtiene los excedentes del día"""
        return self.db_ops.obtener_excedentes_dia(fecha)
    
    def calcular_y_guardar_excedentes(self, fecha=None):
        """Calcula y guarda los excedentes del día"""
        return calcular_excedentes_dia(fecha)
    
    def usar_excedente(self, producto_id, cantidad):
        """Usa excedentes del inventario"""
        return self.db_ops.usar_excedente(producto_id, cantidad)
    
    def obtener_excedentes_acumulados(self):
        """Obtiene todos los excedentes acumulados en inventario"""
        return self.db_ops.get_inventario_productos()
    
    def obtener_excedentes_periodo(self, fecha_inicio, fecha_fin=None):
        """Obtiene los excedentes en un período"""
        if fecha_fin is None:
            fecha_fin = get_current_date()
        
        return self.db_ops.db.execute_query('''
            SELECT p.nombre, SUM(e.excedente) as total_excedente, p.unidad_venta
            FROM excedentes e
            JOIN productos p ON e.producto_id = p.id
            WHERE e.fecha BETWEEN ? AND ?
            GROUP BY e.producto_id
            ORDER BY total_excedente DESC
        ''', (fecha_inicio, fecha_fin))
    
    def descartar_excedente(self, producto_id, cantidad, motivo="Vencimiento"):
        """Descarta excedentes (pérdida)"""
        # Validaciones
        cantidad = validate_positive(cantidad, "cantidad")
        
        # Verificar que hay suficientes excedentes
        inventario = self.db_ops.db.get_one('inventario_productos', 
                                           'producto_id = ?', (producto_id,))
        
        if not inventario or inventario['cantidad_disponible'] < cantidad:
            raise ValueError(f"Excedentes insuficientes. Disponible: {inventario['cantidad_disponible'] if inventario else 0}")
        
        # Actualizar inventario (restar)
        from utils.calculos import actualizar_inventario_producto
        nueva_cantidad = inventario['cantidad_disponible'] - cantidad
        actualizar_inventario_producto(producto_id, nueva_cantidad, 'set')
        
        # Registrar ajuste
        self.db_ops.db.execute_insert('''
            INSERT INTO ajustes_inventario 
            (tipo, elemento_id, cantidad_anterior, cantidad_nueva, motivo)
            VALUES ('producto', ?, ?, ?, ?)
        ''', (producto_id, inventario['cantidad_disponible'], nueva_cantidad, motivo))
        
        return cantidad
    
    def transferir_excedente(self, producto_origen_id, producto_destino_id, cantidad, motivo="Transferencia"):
        """Transfiere excedentes entre productos"""
        # Validaciones
        cantidad = validate_positive(cantidad, "cantidad")
        
        if producto_origen_id == producto_destino_id:
            raise ValueError("No se puede transferir al mismo producto")
        
        # Verificar que hay suficientes excedentes en origen
        inventario_origen = self.db_ops.db.get_one('inventario_productos', 
                                                  'producto_id = ?', (producto_origen_id,))
        
        if not inventario_origen or inventario_origen['cantidad_disponible'] < cantidad:
            raise ValueError(f"Excedentes insuficientes en origen. Disponible: {inventario_origen['cantidad_disponible'] if inventario_origen else 0}")
        
        # Obtener inventario destino
        inventario_destino = self.db_ops.db.get_one('inventario_productos', 
                                                   'producto_id = ?', (producto_destino_id,))
        
        cantidad_destino_anterior = inventario_destino['cantidad_disponible'] if inventario_destino else 0
        
        # Realizar transferencia
        from utils.calculos import actualizar_inventario_producto
        
        # Restar del origen
        nueva_cantidad_origen = inventario_origen['cantidad_disponible'] - cantidad
        actualizar_inventario_producto(producto_origen_id, nueva_cantidad_origen, 'set')
        
        # Sumar al destino
        nueva_cantidad_destino = cantidad_destino_anterior + cantidad
        actualizar_inventario_producto(producto_destino_id, nueva_cantidad_destino, 'set')
        
        # Registrar ajustes
        self.db_ops.db.execute_insert('''
            INSERT INTO ajustes_inventario 
            (tipo, elemento_id, cantidad_anterior, cantidad_nueva, motivo)
            VALUES ('producto', ?, ?, ?, ?)
        ''', (producto_origen_id, inventario_origen['cantidad_disponible'], 
              nueva_cantidad_origen, f"{motivo} (a producto {producto_destino_id})"))
        
        self.db_ops.db.execute_insert('''
            INSERT INTO ajustes_inventario 
            (tipo, elemento_id, cantidad_anterior, cantidad_nueva, motivo)
            VALUES ('producto', ?, ?, ?, ?)
        ''', (producto_destino_id, cantidad_destino_anterior, 
              nueva_cantidad_destino, f"{motivo} (de producto {producto_origen_id})"))
        
        return cantidad