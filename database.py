# database.py - Base de datos SQLite completa
import sqlite3
import os
from datetime import datetime
from config import DB_PATH

class Database:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self.db_path = DB_PATH
            self._create_tables()
            self._insert_default_data()
            self._initialized = True
    
    def get_connection(self):
        """Obtiene una conexión a la base de datos"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Para acceder por nombre de columna
        conn.execute("PRAGMA foreign_keys = ON")  # Activar claves foráneas
        return conn
    
    def _create_tables(self):
        """Crea todas las tablas de la base de datos"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Tabla de unidades de medida
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS unidades_medida (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT UNIQUE NOT NULL,
            tipo TEXT NOT NULL,
            abreviatura TEXT,
            activo BOOLEAN DEFAULT 1
        )
        ''')
        
        # Tabla de ingredientes
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS ingredientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT UNIQUE NOT NULL,
            unidad_medida_id INTEGER NOT NULL,
            stock_minimo REAL DEFAULT 0,
            costo_promedio REAL DEFAULT 0,
            fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
            activo BOOLEAN DEFAULT 1,
            notas TEXT,
            FOREIGN KEY (unidad_medida_id) REFERENCES unidades_medida(id)
        )
        ''')
        
        # Tabla de inventario de ingredientes
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS inventario_ingredientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ingrediente_id INTEGER UNIQUE NOT NULL,
            cantidad_actual REAL DEFAULT 0,
            fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (ingrediente_id) REFERENCES ingredientes(id)
        )
        ''')
        
        # Tabla de productos
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT UNIQUE NOT NULL,
            precio_venta REAL NOT NULL,
            unidad_venta TEXT NOT NULL,
            costo_estimado REAL DEFAULT 0,
            fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
            activo BOOLEAN DEFAULT 1,
            descripcion TEXT,
            CHECK (precio_venta >= 0)
        )
        ''')
        
        # Tabla de inventario de productos
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS inventario_productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            producto_id INTEGER UNIQUE NOT NULL,
            cantidad_disponible INTEGER DEFAULT 0,
            fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (producto_id) REFERENCES productos(id)
        )
        ''')
        
        # Tabla de compras
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS compras (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
            ingrediente_id INTEGER NOT NULL,
            cantidad REAL NOT NULL,
            costo_unitario REAL NOT NULL,
            total REAL GENERATED ALWAYS AS (cantidad * costo_unitario) STORED,
            notas TEXT,
            FOREIGN KEY (ingrediente_id) REFERENCES ingredientes(id)
        )
        ''')
        
        # Tabla de pedidos del chef (acumulativo por día)
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS pedidos_chef (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha DATE NOT NULL,
            ingrediente_id INTEGER NOT NULL,
            cantidad_total REAL NOT NULL DEFAULT 0,
            FOREIGN KEY (ingrediente_id) REFERENCES ingredientes(id),
            UNIQUE(fecha, ingrediente_id)
        )
        ''')
        
        # Tabla de detalle de pedidos del chef (historial por hora)
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS pedidos_chef_detalle (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pedido_id INTEGER NOT NULL,
            hora TIME DEFAULT CURRENT_TIME,
            cantidad REAL NOT NULL,
            motivo TEXT,
            FOREIGN KEY (pedido_id) REFERENCES pedidos_chef(id)
        )
        ''')
        
        # Tabla de producción
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS produccion (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha DATE NOT NULL,
            producto_id INTEGER NOT NULL,
            cantidad INTEGER NOT NULL,
            costo_total REAL,
            notas TEXT,
            FOREIGN KEY (producto_id) REFERENCES productos(id)
        )
        ''')
        
        # Tabla de ventas (acumulativo por día)
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS ventas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha DATE NOT NULL,
            producto_id INTEGER NOT NULL,
            cantidad_total INTEGER NOT NULL DEFAULT 0,
            total_ventas REAL DEFAULT 0,
            FOREIGN KEY (producto_id) REFERENCES productos(id),
            UNIQUE(fecha, producto_id)
        )
        ''')
        
        # Tabla de detalle de ventas (historial por hora)
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS ventas_detalle (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            venta_id INTEGER NOT NULL,
            hora TIME DEFAULT CURRENT_TIME,
            cantidad INTEGER NOT NULL,
            FOREIGN KEY (venta_id) REFERENCES ventas(id)
        )
        ''')
        
        # Tabla de excedentes
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS excedentes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha DATE NOT NULL,
            producto_id INTEGER NOT NULL,
            producido INTEGER NOT NULL,
            vendido INTEGER NOT NULL,
            excedente INTEGER GENERATED ALWAYS AS (producido - vendido) STORED,
            FOREIGN KEY (producto_id) REFERENCES productos(id),
            UNIQUE(fecha, producto_id)
        )
        ''')
        
        # Tabla de ajustes de inventario
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS ajustes_inventario (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
            tipo TEXT NOT NULL,
            elemento_id INTEGER NOT NULL,
            cantidad_anterior REAL NOT NULL,
            cantidad_nueva REAL NOT NULL,
            motivo TEXT NOT NULL,
            notas TEXT
        )
        ''')
        
        # Crear índices para mejorar el rendimiento
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_compras_fecha ON compras(fecha)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_pedidos_fecha ON pedidos_chef(fecha)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_ventas_fecha ON ventas(fecha)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_produccion_fecha ON produccion(fecha)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_excedentes_fecha ON excedentes(fecha)')
        
        conn.commit()
        conn.close()
    
    def _insert_default_data(self):
        """Inserta datos por defecto en la base de datos"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Unidades de medida por defecto
        unidades = [
            # Peso
            ('kilogramo', 'peso', 'kg'),
            ('gramo', 'peso', 'g'),
            ('libra', 'peso', 'lb'),
            ('onza', 'peso', 'oz'),
            # Volumen
            ('litro', 'volumen', 'L'),
            ('mililitro', 'volumen', 'ml'),
            # Unidades
            ('unidad', 'unidad', 'ud'),
            ('docena', 'unidad', 'dz'),
            ('paquete', 'unidad', 'pqt'),
            ('caja', 'unidad', 'caja'),
            ('ración', 'unidad', 'ración'),
            ('porción', 'unidad', 'porción'),
        ]
        
        cursor.executemany('''
        INSERT OR IGNORE INTO unidades_medida (nombre, tipo, abreviatura)
        VALUES (?, ?, ?)
        ''', unidades)
        
        conn.commit()
        conn.close()
    
    def execute_query(self, query, params=()):
        """Ejecuta una consulta y retorna el cursor"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        result = cursor.fetchall()
        conn.close()
        return result
    
    def execute_insert(self, query, params=()):
        """Ejecuta una inserción y retorna el ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        last_id = cursor.lastrowid
        conn.close()
        return last_id
    
    def get_all(self, table, where=None, params=()):
        """Obtiene todos los registros de una tabla"""
        query = f"SELECT * FROM {table}"
        if where:
            query += f" WHERE {where}"
        return self.execute_query(query, params)
    
    def get_one(self, table, where, params=()):
        """Obtiene un registro de una tabla"""
        query = f"SELECT * FROM {table} WHERE {where} LIMIT 1"
        result = self.execute_query(query, params)
        return result[0] if result else None
    
    def update(self, table, set_data, where, params=()):
        """Actualiza registros en una tabla"""
        set_clause = ', '.join([f"{key} = ?" for key in set_data.keys()])
        query = f"UPDATE {table} SET {set_clause} WHERE {where}"
        all_params = list(set_data.values()) + list(params)
        return self.execute_query(query, all_params)

# Instancia global de la base de datos
db = Database()