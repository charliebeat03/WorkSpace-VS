# modules/ventas_ui.py - VERSIÓN CORREGIDA CON TABLAS FUNCIONALES
import os
import sys
import re
from pathlib import Path
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
    QTableWidgetItem, QPushButton, QLabel, QGroupBox,
    QHeaderView, QMessageBox, QFrame, QFormLayout,
    QSpinBox, QComboBox, QTextEdit, QSplitter,
    QSizePolicy, QApplication, QDoubleSpinBox, QGridLayout
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont
from PyQt6 import uic

# IMPORTACIÓN CORREGIDA - Manejo de errores robusto
try:
    from modules.ventas import VentasManager
    print("✅ Módulo ventas importado correctamente")
except ImportError as e:
    print(f"❌ Error importando módulo ventas: {e}")
    # Crear una clase dummy para evitar errores
    class VentasManager:
        def __init__(self):
            print("⚠️ Usando VentasManager dummy")
        
        def obtener_ventas_dia(self):
            return []
        
        def obtener_detalle_ventas_dia(self):
            return []
        
        def registrar_venta(self, producto_id, cantidad):
            return cantidad * 10.0
        
        def cancelar_ultima_venta(self, producto_id):
            return 0.0
        
        def reiniciar_dia(self):
            return 0

try:
    from modules.catalogos import CatalogoManager
    print("✅ Módulo catalogos importado correctamente")
except ImportError as e:
    print(f"❌ Error importando módulo catalogos: {e}")
    class CatalogoManager:
        def __init__(self):
            print("⚠️ Usando CatalogoManager dummy")
        
        def obtener_productos(self):
            return []

try:
    from modules.inventario import InventarioManager
    print("✅ Módulo inventario importado correctamente")
except ImportError as e:
    print(f"❌ Error importando módulo inventario: {e}")
    class InventarioManager:
        def __init__(self):
            print("⚠️ Usando InventarioManager dummy")
        
        def obtener_inventario_productos(self):
            return []

try:
    from utils.date_utils import get_current_date, format_date
    print("✅ Módulo date_utils importado correctamente")
except ImportError as e:
    print(f"❌ Error importando módulo date_utils: {e}")
    from datetime import datetime
    
    def get_current_date():
        return datetime.now()
    
    def format_date(date):
        return date.strftime("%d/%m/%Y")

class VentasWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Configurar ruta del archivo .ui
        base_dir = Path(__file__).parent.parent
        
        # Variables para seguimiento
        self.ventas_acumuladas_hoy = {}
        self.total_ventas_dinero = 0.0
        self.producto_actual = None
        
        # Inicializar managers
        try:
            self.ventas_manager = VentasManager()
            self.catalogos_manager = CatalogoManager()
            self.inventario_manager = InventarioManager()
            print("✅ Managers inicializados correctamente")
        except Exception as e:
            print(f"❌ Error inicializando managers: {e}")
            # Crear managers dummy
            self.ventas_manager = VentasManager()
            self.catalogos_manager = CatalogoManager()
            self.inventario_manager = InventarioManager()
        
        # Crear interfaz programáticamente
        self.create_compact_ui()
        
        # Conectar señales
        self.connect_signals()
        
        # Cargar datos iniciales
        self.load_initial_data()
        
        # Configurar tablas
        self.setup_tables()
    
    def create_compact_ui(self):
        """Crea la interfaz compacta y funcional"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(6)
        
        # ==================== ENCABEZADO COMPACTO ====================
        header_frame = QFrame()
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(8, 6, 8, 6)
        
        # Título
        title_label = QLabel("💰 REGISTRAR VENTAS")
        title_font = QFont()
        title_font.setPointSize(11)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #000000;")
        
        # Fecha actual
        self.fecha_label = QLabel()
        fecha_font = QFont()
        fecha_font.setPointSize(9)
        self.fecha_label.setFont(fecha_font)
        
        # Total del día
        self.total_dia_label = QLabel("VENTAS HOY: $0.00")
        self.total_dia_label.setMinimumWidth(120)
        self.total_dia_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(self.fecha_label)
        header_layout.addWidget(self.total_dia_label)
        
        main_layout.addWidget(header_frame)
        
        # ==================== SPLITTER PRINCIPAL ====================
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # ==================== PANEL IZQUIERDO - FORMULARIO COMPACTO ====================
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(6, 6, 6, 6)
        left_layout.setSpacing(8)
        
        # Grupo: Nueva Venta
        nueva_venta_group = QGroupBox("➕ NUEVA VENTA")
        nueva_venta_layout = QVBoxLayout(nueva_venta_group)
        nueva_venta_layout.setSpacing(6)
        
        # Formulario en grid para mejor control
        form_grid = QGridLayout()
        form_grid.setVerticalSpacing(6)
        form_grid.setHorizontalSpacing(8)
        
        # Producto
        producto_label = QLabel("Producto:")
        producto_label.setMinimumWidth(70)
        producto_label.setStyleSheet("color: #000000;")
        self.producto_combo = QComboBox()
        self.producto_combo.setMinimumHeight(26)
        form_grid.addWidget(producto_label, 0, 0)
        form_grid.addWidget(self.producto_combo, 0, 1, 1, 2)
        
        # Información del producto
        info_frame = QFrame()
        info_layout = QHBoxLayout(info_frame)
        info_layout.setContentsMargins(6, 4, 6, 4)
        info_layout.setSpacing(10)
        
        self.precio_label = QLabel("Precio: $0.00")
        self.stock_label = QLabel("Disponible: 0")
        self.unidad_label = QLabel("unidad")
        
        info_layout.addWidget(self.precio_label)
        info_layout.addStretch()
        info_layout.addWidget(self.stock_label)
        info_layout.addWidget(self.unidad_label)
        
        form_grid.addWidget(info_frame, 1, 0, 1, 3)
        
        # Cantidad
        cantidad_label = QLabel("Cantidad:")
        cantidad_label.setStyleSheet("color: #000000;")
        self.cantidad_input = QSpinBox()
        self.cantidad_input.setRange(1, 1000)
        self.cantidad_input.setValue(1)
        self.cantidad_input.setMinimumHeight(26)
        self.cantidad_input.setMinimumWidth(100)
        
        form_grid.addWidget(cantidad_label, 2, 0)
        form_grid.addWidget(self.cantidad_input, 2, 1)
        
        # Total venta actual
        total_label = QLabel("Total:")
        total_label.setStyleSheet("color: #000000;")
        self.venta_actual_label = QLabel("$0.00")
        self.venta_actual_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.venta_actual_label.setMinimumHeight(26)
        
        form_grid.addWidget(total_label, 3, 0)
        form_grid.addWidget(self.venta_actual_label, 3, 1, 1, 2)
        
        # Botones
        button_layout = QHBoxLayout()
        button_layout.setSpacing(8)
        
        self.agregar_btn = QPushButton("✅ Agregar")
        self.agregar_btn.setMinimumHeight(26)
        self.agregar_btn.setMinimumWidth(100)
        
        self.cancelar_btn = QPushButton("❌ Cancelar Última")
        self.cancelar_btn.setMinimumHeight(26)
        self.cancelar_btn.setMinimumWidth(120)
        
        button_layout.addWidget(self.agregar_btn)
        button_layout.addWidget(self.cancelar_btn)
        button_layout.addStretch()
        
        form_grid.addLayout(button_layout, 4, 0, 1, 3)
        
        nueva_venta_layout.addLayout(form_grid)
        left_layout.addWidget(nueva_venta_group)
        
        # Información
        info_group = QGroupBox("💡 Información")
        info_group_layout = QVBoxLayout(info_group)
        info_text = QLabel(
            "• Ventas acumulativas por día\n"
            "• Stock se descuenta automáticamente\n"
            "• Puede cancelar la última venta"
        )
        info_text.setWordWrap(True)
        info_text.setStyleSheet("""
            font-size: 10px; 
            color: #000000;
        """)
        info_group_layout.addWidget(info_text)
        
        left_layout.addWidget(info_group)
        left_layout.addStretch()
        
        # ==================== PANEL DERECHO - TABLAS ====================
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(6, 6, 6, 6)
        right_layout.setSpacing(8)
        
        # Estadísticas
        stats_frame = QFrame()
        stats_layout = QHBoxLayout(stats_frame)
        stats_layout.setSpacing(10)
        
        self.total_unidades_label = QLabel("Unidades: 0")
        self.promedio_venta_label = QLabel("Promedio: $0.00")
        
        stats_layout.addWidget(self.total_unidades_label)
        stats_layout.addStretch()
        stats_layout.addWidget(self.promedio_venta_label)
        
        right_layout.addWidget(stats_frame)
        
        # Tabla de ventas acumuladas
        ventas_group = QGroupBox("📋 VENTAS ACUMULADAS HOY")
        ventas_layout = QVBoxLayout(ventas_group)
        
        self.ventas_table = QTableWidget()
        self.ventas_table.setColumnCount(4)
        self.ventas_table.setHorizontalHeaderLabels(["Producto", "Cantidad", "Precio", "Total"])
        self.ventas_table.horizontalHeader().setStretchLastSection(True)
        
        ventas_layout.addWidget(self.ventas_table)
        right_layout.addWidget(ventas_group)
        
        # Botones de tabla
        table_buttons = QHBoxLayout()
        table_buttons.setSpacing(8)
        
        self.detalle_btn = QPushButton("📖 Ver Detalle")
        self.detalle_btn.setMinimumHeight(26)
        
        self.actualizar_btn = QPushButton("🔄 Actualizar")
        self.actualizar_btn.setMinimumHeight(26)
        
        table_buttons.addWidget(self.detalle_btn)
        table_buttons.addWidget(self.actualizar_btn)
        table_buttons.addStretch()
        
        right_layout.addLayout(table_buttons)
        
        # Historial
        historial_group = QGroupBox("🕒 HISTORIAL DETALLADO")
        historial_layout = QVBoxLayout(historial_group)
        
        self.historial_table = QTableWidget()
        self.historial_table.setColumnCount(5)
        self.historial_table.setHorizontalHeaderLabels(["Hora", "Producto", "Cantidad", "Precio", "Total"])
        
        historial_layout.addWidget(self.historial_table)
        right_layout.addWidget(historial_group)
        
        # ==================== CONFIGURAR SPLITTER ====================
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([300, 500])
        
        main_layout.addWidget(splitter, 1)
        
        # Guardar referencias
        self.splitter = splitter
        
        # Aplicar estilos específicos
        self.apply_specific_styles()
    
    def apply_specific_styles(self):
        """Aplica estilos específicos para este widget"""
        # Estilo para botones
        button_style = """
            QPushButton {
                background-color: #f0f0f0;
                border: 1px solid #cccccc;
                border-radius: 3px;
                padding: 4px 10px;
                font-size: 11px;
                min-height: 26px;
                min-width: 80px;
                color: #000000;
            }
            QPushButton:hover {
                background-color: #e0e0e0;
                border-color: #999999;
                color: #000000;
            }
            QPushButton:pressed {
                background-color: #d0d0d0;
                color: #000000;
            }
        """
        
        # Estilo para campos
        field_style = """
            QComboBox, QSpinBox {
                border: 1px solid #cccccc;
                border-radius: 3px;
                padding: 3px 6px;
                font-size: 11px;
                min-height: 26px;
                background-color: white;
                color: #000000;
            }
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
        """
        
        # Estilo para etiquetas
        label_style = """
            QLabel {
                font-size: 11px;
                color: #000000;
                padding: 2px;
            }
            QGroupBox {
                font-size: 11px;
                font-weight: bold;
                border: 1px solid #dddddd;
                border-radius: 4px;
                margin-top: 6px;
                color: #000000;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
                color: #000000;
            }
        """
        
        # Aplicar estilos
        self.setStyleSheet(button_style + field_style + label_style)
        
        # Estilo específico para total_dia_label
        self.total_dia_label.setStyleSheet("""
            QLabel {
                background-color: #28a745;
                color: white;
                font-weight: bold;
                padding: 4px 8px;
                border-radius: 3px;
                font-size: 11px;
            }
        """)
        
        # Estilo para precio_label, stock_label y venta_actual_label
        self.precio_label.setStyleSheet("font-weight: bold; color: #000000;")
        self.stock_label.setStyleSheet("font-weight: bold; color: #000000;")
        self.venta_actual_label.setStyleSheet("""
            QLabel {
                font-weight: bold;
                font-size: 12px;
                color: #000000;
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 3px;
                padding: 4px;
            }
        """)
        
        # Estilo para fecha_label
        self.fecha_label.setStyleSheet("color: #000000; font-size: 11px;")
        
        # Estilos para estadísticas
        self.total_unidades_label.setStyleSheet("font-weight: bold; color: #000000;")
        self.promedio_venta_label.setStyleSheet("font-weight: bold; color: #000000;")
        
        # Estilo para tablas
        table_style = """
            QTableWidget {
                font-size: 11px;
                alternate-background-color: #f8f9fa;
                selection-background-color: #3498db;
                selection-color: white;
                color: #000000;
            }
            QHeaderView::section {
                background-color: #e9ecef;
                padding: 6px 4px;
                border: 1px solid #dee2e6;
                font-size: 11px;
                font-weight: bold;
                color: #000000;
            }
            QTableWidget::item {
                color: #000000;
            }
            QTableWidget::item:selected {
                background-color: #3498db;
                color: #ffffff;
            }
        """
        
        self.ventas_table.setStyleSheet(table_style)
        self.historial_table.setStyleSheet(table_style)
    
    def connect_signals(self):
        """Conecta todas las señales"""
        self.producto_combo.currentIndexChanged.connect(self.actualizar_info_producto)
        self.cantidad_input.valueChanged.connect(self.calcular_venta_actual)
        self.agregar_btn.clicked.connect(self.agregar_venta)
        self.cancelar_btn.clicked.connect(self.cancelar_ultima_venta)
        self.actualizar_btn.clicked.connect(self.actualizar_todo)
        self.detalle_btn.clicked.connect(self.cargar_historial_detalle)
    
    def load_initial_data(self):
        """Carga los datos iniciales"""
        self.actualizar_fecha()
        self.cargar_productos()
        self.actualizar_todo()
    
    def setup_tables(self):
        """Configura las tablas"""
        # Tabla de ventas
        header = self.ventas_table.horizontalHeader()
        header.setDefaultSectionSize(100)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        
        # Tabla de historial
        header = self.historial_table.horizontalHeader()
        header.setDefaultSectionSize(100)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
    
    def actualizar_fecha(self):
        """Actualiza la fecha en la interfaz"""
        try:
            fecha_actual = get_current_date()
            fecha_formateada = format_date(fecha_actual)
            self.fecha_label.setText(f"📅 {fecha_formateada}")
        except Exception as e:
            print(f"Error actualizando fecha: {e}")
            self.fecha_label.setText("📅 Fecha no disponible")
    
    def cargar_productos(self):
        """Carga TODOS los productos desde el catálogo"""
        try:
            print("🔄 Intentando cargar productos...")
            productos = self.catalogos_manager.obtener_productos()
            
            self.producto_combo.clear()
            
            if not productos:
                print("⚠️ No se encontraron productos")
                self.producto_combo.addItem("No hay productos disponibles", -1)
                return
            
            print(f"✅ {len(productos)} productos encontrados")
            
            # Mostrar TODOS los productos
            for prod in productos:
                display_text = f"{prod['nombre']} (${prod.get('precio_venta', 0):.2f})"
                self.producto_combo.addItem(display_text, prod['id'])
            
            # Seleccionar el primer producto por defecto
            if self.producto_combo.count() > 0:
                self.producto_combo.setCurrentIndex(0)
                self.actualizar_info_producto()
                
        except Exception as e:
            print(f"❌ ERROR cargando productos: {str(e)}")
            import traceback
            traceback.print_exc()
            self.producto_combo.addItem("Error cargando productos", -1)
    
    def actualizar_info_producto(self):
        """Actualiza la información del producto seleccionado"""
        try:
            index = self.producto_combo.currentIndex()
            if index < 0:
                return
            
            producto_id = self.producto_combo.itemData(index)
            if not producto_id or producto_id == -1:
                self.reset_info_producto()
                return
            
            # Obtener información del producto
            productos = self.catalogos_manager.obtener_productos()
            self.producto_actual = None
            
            for prod in productos:
                if prod['id'] == producto_id:
                    self.producto_actual = prod
                    break
            
            if self.producto_actual:
                # Actualizar precio
                precio = self.producto_actual.get('precio_venta', 0)
                self.precio_label.setText(f"Precio: ${precio:.2f}")
                
                # Actualizar unidad
                self.unidad_label.setText(self.producto_actual.get('unidad_venta', 'unidad'))
                
                # Obtener stock
                self.actualizar_stock_producto()
            else:
                self.reset_info_producto()
            
            # Calcular venta actual
            self.calcular_venta_actual()
            
        except Exception as e:
            print(f"❌ Error actualizando información del producto: {e}")
            self.reset_info_producto()
    
    def actualizar_stock_producto(self):
        """Actualiza el stock disponible del producto actual"""
        try:
            if not self.producto_actual:
                self.stock_label.setText("Disponible: 0")
                return
            
            # Obtener stock del inventario
            inventario = self.inventario_manager.obtener_inventario_productos()
            stock_disponible = 0
            
            for inv in inventario:
                if inv.get('nombre') == self.producto_actual.get('nombre'):
                    stock_disponible = inv.get('cantidad_disponible', 0)
                    break
            
            # Actualizar etiqueta
            self.stock_label.setText(f"Disponible: {stock_disponible}")
            
        except Exception as e:
            print(f"Error obteniendo stock: {e}")
            self.stock_label.setText("Disponible: Error")
    
    def reset_info_producto(self):
        """Resetea la información del producto"""
        self.precio_label.setText("Precio: $0.00")
        self.unidad_label.setText("unidad")
        self.stock_label.setText("Disponible: 0")
        self.venta_actual_label.setText("$0.00")
    
    def calcular_venta_actual(self):
        """Calcula el total de la venta actual"""
        try:
            cantidad = self.cantidad_input.value()
            precio = 0.0
            
            if self.producto_actual:
                precio = self.producto_actual.get('precio_venta', 0)
            else:
                # Intentar extraer de la etiqueta
                precio_text = self.precio_label.text()
                if "$" in precio_text:
                    match = re.search(r'\$([\d\.]+)', precio_text)
                    if match:
                        precio = float(match.group(1))
            
            total = cantidad * precio
            self.venta_actual_label.setText(f"${total:.2f}")
                
        except Exception as e:
            print(f"❌ Error en cálculo de venta actual: {e}")
            self.venta_actual_label.setText("$0.00")
    
    def actualizar_todo(self):
        """Actualiza TODOS los componentes de la interfaz"""
        try:
            print("🔄 Actualizando interfaz de ventas...")
            
            self.actualizar_fecha()
            self.cargar_ventas_dia()
            self.cargar_estadisticas_dia()
            self.cargar_historial_detalle()
            
            # Actualizar información del producto actual
            if self.producto_combo.currentIndex() >= 0:
                self.actualizar_info_producto()
            
        except Exception as e:
            print(f"❌ Error en actualización completa de ventas: {e}")
    
    def cargar_ventas_dia(self):
        """Carga las ventas acumuladas del día - CORREGIDA"""
        try:
            print("🔄 cargar_ventas_dia()...")
            ventas = self.ventas_manager.obtener_ventas_dia()
            
            print(f"📊 Ventas obtenidas: {len(ventas)} registros")
            
            self.ventas_table.setRowCount(len(ventas))
            
            self.total_ventas_dinero = 0.0
            total_unidades = 0
            
            for i, venta in enumerate(ventas):
                # Obtener datos con nombres de campo correctos
                nombre = venta.get('nombre') or venta.get('producto_nombre') or 'Desconocido'
                cantidad = venta.get('cantidad') or venta.get('cantidad_total') or 0
                precio = venta.get('precio') or venta.get('precio_venta') or 0
                total = venta.get('total') or venta.get('total_ventas') or 0
                
                # Convertir a números
                try:
                    cantidad_num = float(cantidad)
                    precio_num = float(precio)
                    total_num = float(total)
                except (ValueError, TypeError):
                    cantidad_num = 0
                    precio_num = 0
                    total_num = 0
                
                # Mostrar en la tabla
                self.ventas_table.setItem(i, 0, QTableWidgetItem(str(nombre)))
                self.ventas_table.setItem(i, 1, QTableWidgetItem(f"{cantidad_num:.0f}"))
                self.ventas_table.setItem(i, 2, QTableWidgetItem(f"${precio_num:.2f}"))
                self.ventas_table.setItem(i, 3, QTableWidgetItem(f"${total_num:.2f}"))
                
                self.total_ventas_dinero += total_num
                total_unidades += cantidad_num
                
                # Centrar columnas numéricas
                for col in [1, 2, 3]:
                    item = self.ventas_table.item(i, col)
                    if item:
                        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Actualizar total del día
            self.total_dia_label.setText(f"VENTAS HOY: ${self.total_ventas_dinero:.2f}")
            
            # Ajustar alto de filas
            for i in range(self.ventas_table.rowCount()):
                self.ventas_table.setRowHeight(i, 24)
            
            # Si no hay ventas, mostrar mensaje
            if len(ventas) == 0:
                print("ℹ️ No hay ventas para mostrar hoy")
                self.ventas_table.setRowCount(1)
                self.ventas_table.setItem(0, 0, QTableWidgetItem("No hay ventas registradas hoy"))
                self.ventas_table.item(0, 0).setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.ventas_table.setSpan(0, 0, 1, 4)
            
            print(f"✅ Tabla de ventas actualizada. Total: ${self.total_ventas_dinero:.2f}")
                
        except Exception as e:
            print(f"❌ Error cargando ventas del día: {e}")
            import traceback
            traceback.print_exc()
    
    def cargar_estadisticas_dia(self):
        """Carga las estadísticas de ventas del día"""
        try:
            detalle = self.ventas_manager.obtener_detalle_ventas_dia()
            total_ventas_count = len(detalle)
            
            # Calcular promedio por venta
            promedio = 0.0
            if total_ventas_count > 0:
                promedio = self.total_ventas_dinero / total_ventas_count
            
            # Calcular total de unidades
            total_unidades = 0
            for item in detalle:
                cantidad = item.get('cantidad', 0)
                try:
                    total_unidades += float(cantidad)
                except (ValueError, TypeError):
                    pass
            
            # Actualizar etiquetas
            self.total_unidades_label.setText(f"Unidades: {total_unidades:.0f}")
            self.promedio_venta_label.setText(f"Promedio: ${promedio:.2f}")
                
        except Exception as e:
            print(f"❌ Error cargando estadísticas: {e}")
    
    def cargar_historial_detalle(self):
        """Carga el historial detallado de ventas"""
        try:
            detalle = self.ventas_manager.obtener_detalle_ventas_dia()
            
            print(f"📊 Historial obtenido: {len(detalle)} registros")
            
            self.historial_table.setRowCount(len(detalle))
            
            for i, item in enumerate(detalle):
                # Obtener datos
                hora = item.get('hora', '--:--')
                nombre = item.get('nombre') or item.get('producto_nombre') or 'Desconocido'
                cantidad = item.get('cantidad', 0)
                precio = item.get('precio') or item.get('precio_venta', 0)
                total = item.get('total') or item.get('total_venta', 0)
                
                # Convertir a números
                try:
                    cantidad_num = float(cantidad)
                    precio_num = float(precio)
                    total_num = float(total)
                except (ValueError, TypeError):
                    cantidad_num = 0
                    precio_num = 0
                    total_num = 0
                
                self.historial_table.setItem(i, 0, QTableWidgetItem(str(hora)))
                self.historial_table.setItem(i, 1, QTableWidgetItem(str(nombre)))
                self.historial_table.setItem(i, 2, QTableWidgetItem(f"{cantidad_num:.0f}"))
                self.historial_table.setItem(i, 3, QTableWidgetItem(f"${precio_num:.2f}"))
                self.historial_table.setItem(i, 4, QTableWidgetItem(f"${total_num:.2f}"))
                
                # Centrar columnas
                for col in [0, 2, 3, 4]:
                    item_widget = self.historial_table.item(i, col)
                    if item_widget:
                        item_widget.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Ajustar alto de filas
            for i in range(self.historial_table.rowCount()):
                self.historial_table.setRowHeight(i, 24)
            
            # Si no hay historial, mostrar mensaje
            if len(detalle) == 0:
                print("ℹ️ No hay historial para mostrar hoy")
                self.historial_table.setRowCount(1)
                self.historial_table.setItem(0, 0, QTableWidgetItem("No hay historial de ventas hoy"))
                self.historial_table.item(0, 0).setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.historial_table.setSpan(0, 0, 1, 5)
            
        except Exception as e:
            print(f"❌ Error cargando historial: {e}")
            import traceback
            traceback.print_exc()
    
    def agregar_venta(self):
        """Agrega una nueva venta"""
        try:
            # Validar selección de producto
            if self.producto_combo.currentIndex() < 0:
                QMessageBox.warning(self, "Validación", "Debe seleccionar un producto")
                return
            
            producto_id = self.producto_combo.itemData(self.producto_combo.currentIndex())
            if not producto_id or producto_id == -1:
                QMessageBox.warning(self, "Validación", "Producto no válido")
                return
            
            # Validar cantidad
            cantidad = self.cantidad_input.value()
            if cantidad <= 0:
                QMessageBox.warning(self, "Validación", "La cantidad debe ser mayor a 0")
                return
            
            producto_nombre = self.producto_combo.currentText().split("(")[0].strip()
            
            # Obtener precio del producto actual
            precio = 0.0
            if self.producto_actual:
                precio = self.producto_actual.get('precio_venta', 0)
            else:
                # Intentar extraer de texto del combo
                combo_text = self.producto_combo.currentText()
                match = re.search(r'\$([\d\.]+)', combo_text)
                if match:
                    precio = float(match.group(1))
            
            total_venta = cantidad * precio
            
            # Confirmar acción
            reply = QMessageBox.question(
                self, 'Confirmar Venta',
                f'¿Registrar venta de {cantidad} {self.unidad_label.text()} '
                f'de "{producto_nombre}"?\n\n'
                f'• Total: ${total_venta:.2f}',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                # Registrar venta
                total_registrado = self.ventas_manager.registrar_venta(producto_id, cantidad)
                
                QMessageBox.information(
                    self, 
                    "✅ Venta Registrada", 
                    f"Venta registrada correctamente.\nTotal: ${total_registrado:.2f}"
                )
                
                # Limpiar cantidad
                self.cantidad_input.setValue(1)
                
                # Actualizar interfaz
                self.actualizar_todo()
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo registrar la venta:\n{str(e)}")
            print(f"Error detallado: {e}")
    
    def cancelar_ultima_venta(self):
        """Cancela la última venta del producto seleccionado"""
        try:
            if self.producto_combo.currentIndex() < 0:
                QMessageBox.warning(self, "Validación", "Debe seleccionar un producto")
                return
            
            producto_id = self.producto_combo.itemData(self.producto_combo.currentIndex())
            if not producto_id or producto_id == -1:
                QMessageBox.warning(self, "Validación", "Producto no válido")
                return
            
            producto_nombre = self.producto_combo.currentText().split("(")[0].strip()
            
            # Verificar si hay ventas para cancelar
            detalle = self.ventas_manager.obtener_detalle_ventas_dia()
            ventas_producto = [v for v in detalle if v.get('id_producto') == producto_id]
            
            if not ventas_producto:
                QMessageBox.warning(self, "Sin Ventas", f"No hay ventas de {producto_nombre} para cancelar")
                return
            
            # Confirmar cancelación
            reply = QMessageBox.question(
                self, 'Confirmar Cancelación',
                f'¿Cancelar la última venta de "{producto_nombre}"?',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                # Cancelar venta
                monto_cancelado = self.ventas_manager.cancelar_ultima_venta(producto_id)
                
                QMessageBox.information(
                    self, 
                    "✅ Venta Cancelada", 
                    f"Se canceló la última venta.\nSe devolvió ${monto_cancelado:.2f} al inventario."
                )
                
                # Actualizar interfaz
                self.actualizar_todo()
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo cancelar la venta:\n{str(e)}")
    
    def resizeEvent(self, event):
        """Maneja el redimensionamiento"""
        super().resizeEvent(event)
        
        if hasattr(self, 'splitter'):
            width = self.width()
            left_size = max(250, int(width * 0.3))
            right_size = max(400, int(width * 0.7))
            self.splitter.setSizes([left_size, right_size])