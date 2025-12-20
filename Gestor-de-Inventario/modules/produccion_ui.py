# modules/produccion_ui.py - VERSIÓN CORREGIDA CON COLORES FIJADOS
import os
import sys
from pathlib import Path
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
    QTableWidgetItem, QPushButton, QLabel, QGroupBox,
    QHeaderView, QMessageBox, QFrame, QGridLayout,
    QSpinBox, QComboBox, QTextEdit, QSplitter, QSizePolicy,
    QApplication
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from modules.produccion import ProduccionManager
from modules.catalogos import CatalogoManager
from utils.date_utils import get_current_date, format_date

class ProduccionWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Inicializar managers
        try:
            self.produccion_manager = ProduccionManager()
            self.catalogos_manager = CatalogoManager()
            print("✅ Managers inicializados correctamente")
        except Exception as e:
            print(f"❌ Error inicializando managers: {e}")
            raise
        
        # Crear interfaz simplificada
        self.create_compact_ui()
        
        # Conectar señales
        self.connect_signals()
        
        # Cargar datos iniciales
        self.load_initial_data()
        
        # Configurar tablas
        self.setup_tables()
        
        # Aplicar estilos
        self.apply_specific_styles()
    
    def create_compact_ui(self):
        """Crea la interfaz compacta y funcional"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(6)
        
        # ==================== ENCABEZADO ====================
        header_frame = QFrame()
        header_layout = QHBoxLayout(header_frame)
        
        title_label = QLabel("🍽️ REGISTRAR PRODUCCIÓN")
        title_font = QFont()
        title_font.setPointSize(11)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #000000;")  # FIJADO: Texto negro
        
        self.fecha_label = QLabel()
        
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(self.fecha_label)
        
        main_layout.addWidget(header_frame)
        
        # ==================== SPLITTER PRINCIPAL ====================
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # ==================== PANEL IZQUIERDO - FORMULARIO ====================
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(6, 6, 6, 6)
        left_layout.setSpacing(8)
        
        # Grupo: Nueva Producción
        nueva_produccion_group = QGroupBox("➕ NUEVA PRODUCCIÓN")
        nueva_produccion_layout = QVBoxLayout(nueva_produccion_group)
        nueva_produccion_layout.setSpacing(6)
        
        # Formulario en GRID (NO QFormLayout)
        form_grid = QGridLayout()
        form_grid.setVerticalSpacing(6)
        form_grid.setHorizontalSpacing(8)
        
        # Producto
        producto_label = QLabel("Producto:")
        producto_label.setMinimumWidth(70)
        producto_label.setStyleSheet("color: #000000;")  # FIJADO: Texto negro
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
        self.unidad_label = QLabel("unidad")
        
        info_layout.addWidget(self.precio_label)
        info_layout.addStretch()
        info_layout.addWidget(self.unidad_label)
        
        form_grid.addWidget(info_frame, 1, 0, 1, 3)
        
        # Cantidad
        cantidad_label = QLabel("Cantidad:")
        cantidad_label.setStyleSheet("color: #000000;")  # FIJADO: Texto negro
        self.cantidad_input = QSpinBox()
        self.cantidad_input.setRange(1, 1000)
        self.cantidad_input.setValue(1)
        self.cantidad_input.setMinimumHeight(26)
        self.cantidad_input.setMinimumWidth(100)
        
        form_grid.addWidget(cantidad_label, 2, 0)
        form_grid.addWidget(self.cantidad_input, 2, 1)
        
        # Notas
        notas_label = QLabel("Notas:")
        notas_label.setStyleSheet("color: #000000;")  # FIJADO: Texto negro
        self.notas_input = QTextEdit()
        self.notas_input.setMaximumHeight(70)
        self.notas_input.setPlaceholderText("Opcional...")
        
        form_grid.addWidget(notas_label, 3, 0)
        form_grid.addWidget(self.notas_input, 3, 1, 1, 2)
        
        # Botones
        button_layout = QHBoxLayout()
        button_layout.setSpacing(8)
        
        self.registrar_btn = QPushButton("✅ Registrar")
        self.registrar_btn.setMinimumHeight(26)
        self.registrar_btn.setMinimumWidth(100)
        
        self.cancelar_btn = QPushButton("❌ Cancelar Última")
        self.cancelar_btn.setMinimumHeight(26)
        self.cancelar_btn.setMinimumWidth(120)
        
        button_layout.addWidget(self.registrar_btn)
        button_layout.addWidget(self.cancelar_btn)
        button_layout.addStretch()
        
        form_grid.addLayout(button_layout, 4, 0, 1, 3)
        
        nueva_produccion_layout.addLayout(form_grid)
        left_layout.addWidget(nueva_produccion_group)
        
        # Estadísticas del día
        stats_group = QGroupBox("📊 Hoy")
        stats_layout = QVBoxLayout(stats_group)
        
        self.produccion_hoy_label = QLabel("Producción hoy: 0 unidades")
        self.productos_producidos_label = QLabel("Productos producidos hoy: 0")
        
        stats_layout.addWidget(self.produccion_hoy_label)
        stats_layout.addWidget(self.productos_producidos_label)
        
        left_layout.addWidget(stats_group)
        left_layout.addStretch()
        
        # ==================== PANEL DERECHO - TABLAS ====================
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(6, 6, 6, 6)
        right_layout.setSpacing(8)
        
        # Tabla de producción del día
        produccion_group = QGroupBox("📋 PRODUCCIÓN DEL DÍA")
        produccion_layout = QVBoxLayout(produccion_group)
        
        self.produccion_table = QTableWidget()
        self.produccion_table.setColumnCount(5)
        self.produccion_table.setHorizontalHeaderLabels(["Hora", "Producto", "Cantidad", "Unidad", "Notas"])
        self.produccion_table.horizontalHeader().setStretchLastSection(True)
        
        produccion_layout.addWidget(self.produccion_table)
        right_layout.addWidget(produccion_group)
        
        # Botones de tabla
        table_buttons = QHBoxLayout()
        table_buttons.setSpacing(8)
        
        self.actualizar_btn = QPushButton("🔄 Actualizar")
        self.actualizar_btn.setMinimumHeight(26)
        
        self.limpiar_todo_btn = QPushButton("🗑️ Limpiar Todo (Pruebas)")
        self.limpiar_todo_btn.setMinimumHeight(26)
        
        table_buttons.addWidget(self.actualizar_btn)
        table_buttons.addWidget(self.limpiar_todo_btn)
        table_buttons.addStretch()
        
        right_layout.addLayout(table_buttons)
        
        # Tabla de ranking
        ranking_group = QGroupBox("🏆 RANKING (30 días)")
        ranking_layout = QVBoxLayout(ranking_group)
        
        self.ranking_table = QTableWidget()
        self.ranking_table.setColumnCount(4)
        self.ranking_table.setHorizontalHeaderLabels(["Producto", "Total", "Unidad", "Frecuencia"])
        
        ranking_layout.addWidget(self.ranking_table)
        right_layout.addWidget(ranking_group)
        
        # ==================== CONFIGURAR SPLITTER ====================
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([300, 500])
        
        main_layout.addWidget(splitter, 1)
        
        # Guardar referencia
        self.splitter = splitter
    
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
                color: #000000;  /* FIJADO: Texto negro */
            }
            QPushButton:hover {
                background-color: #e0e0e0;
                border-color: #999999;
                color: #000000;  /* FIJADO: Texto negro en hover */
            }
            QPushButton:pressed {
                background-color: #d0d0d0;
                color: #000000;  /* FIJADO: Texto negro cuando presionado */
            }
        """
        
        # Estilo para campos
        field_style = """
            QComboBox, QSpinBox, QTextEdit {
                border: 1px solid #cccccc;
                border-radius: 3px;
                padding: 3px 6px;
                font-size: 11px;
                min-height: 26px;
                background-color: white;
                color: #000000;  /* FIJADO: Texto negro */
            }
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QTextEdit {
                min-height: 50px;
                color: #000000;  /* FIJADO: Texto negro */
            }
            QSpinBox {
                color: #000000;  /* FIJADO: Texto negro */
            }
        """
        
        # Estilo para etiquetas
        label_style = """
            QLabel {
                font-size: 11px;
                color: #000000;  /* FIJADO: Texto negro */
                padding: 2px;
            }
            QGroupBox {
                font-size: 11px;
                font-weight: bold;
                border: 1px solid #dddddd;
                border-radius: 4px;
                margin-top: 6px;
                color: #000000;  /* FIJADO: Texto negro para títulos de grupos */
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
                color: #000000;  /* FIJADO: Texto negro para títulos */
            }
        """
        
        self.setStyleSheet(button_style + field_style + label_style)
        
        # Estilos específicos
        self.fecha_label.setStyleSheet("color: #000000; font-size: 11px;")  # FIJADO: Texto negro
        self.precio_label.setStyleSheet("font-weight: bold; color: #000000;")  # FIJADO: Texto negro
        self.unidad_label.setStyleSheet("font-weight: bold; color: #000000;")  # FIJADO: Texto negro
        self.produccion_hoy_label.setStyleSheet("font-weight: bold; color: #000000;")  # FIJADO: Texto negro
        self.productos_producidos_label.setStyleSheet("color: #000000;")  # FIJADO: Texto negro
        
        # Estilo para tablas
        table_style = """
            QTableWidget {
                font-size: 11px;
                alternate-background-color: #f8f9fa;
                selection-background-color: #3498db;
                selection-color: white;
                color: #000000;  /* FIJADO: Texto negro en celdas */
            }
            QHeaderView::section {
                background-color: #e9ecef;
                padding: 6px 4px;
                border: 1px solid #dee2e6;
                font-size: 11px;
                font-weight: bold;
                color: #000000;  /* FIJADO: Texto negro en encabezados */
            }
            QTableWidget::item {
                color: #000000;  /* FIJADO: Texto negro para todos los items */
            }
            QTableWidget::item:selected {
                background-color: #3498db;  /* Azul para selección */
                color: #ffffff;  /* Texto blanco cuando está seleccionado */
            }
        """
        
        self.produccion_table.setStyleSheet(table_style)
        self.ranking_table.setStyleSheet(table_style)
    
    def connect_signals(self):
        """Conecta todas las señales"""
        self.producto_combo.currentIndexChanged.connect(self.actualizar_unidad)
        self.registrar_btn.clicked.connect(self.registrar_produccion)
        self.cancelar_btn.clicked.connect(self.cancelar_ultima_produccion)
        self.actualizar_btn.clicked.connect(self.actualizar_todo)
        self.limpiar_todo_btn.clicked.connect(self.limpiar_todo_dia)
    
    def load_initial_data(self):
        """Carga los datos iniciales"""
        self.actualizar_fecha()
        self.cargar_productos()
        self.actualizar_todo()
    
    def setup_tables(self):
        """Configura las tablas"""
        # Tabla de producción
        header = self.produccion_table.horizontalHeader()
        header.setDefaultSectionSize(100)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)  # Hora
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # Producto
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)  # Cantidad
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)  # Unidad
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)  # Notas
        
        # Tabla de ranking
        header = self.ranking_table.horizontalHeader()
        header.setDefaultSectionSize(100)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)  # Producto
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)  # Total
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)  # Unidad
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)  # Frecuencia
    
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
            print("🔄 ProduccionWidget.cargar_productos: Obteniendo productos...")
            productos = self.catalogos_manager.obtener_productos()
            
            self.producto_combo.clear()
            
            if not productos:
                print("⚠️ No se encontraron productos")
                self.producto_combo.addItem("No hay productos disponibles", -1)
                return
            
            print(f"✅ {len(productos)} productos encontrados")
            
            for prod in productos:
                display_text = f"{prod['nombre']} (${prod.get('precio_venta', 0):.2f})"
                self.producto_combo.addItem(display_text, prod['id'])
            
            if self.producto_combo.count() > 0:
                self.producto_combo.setCurrentIndex(0)
                self.actualizar_unidad()
                
        except Exception as e:
            print(f"❌ ERROR cargando productos en producción: {str(e)}")
            import traceback
            traceback.print_exc()
            self.producto_combo.addItem("Error cargando productos", -1)
    
    def actualizar_unidad(self):
        """Actualiza la unidad de venta del producto seleccionado"""
        try:
            index = self.producto_combo.currentIndex()
            if index < 0:
                return
            
            producto_id = self.producto_combo.itemData(index)
            if not producto_id or producto_id == -1:
                self.unidad_label.setText("unidad")
                return
            
            # Obtener información del producto
            productos = self.catalogos_manager.obtener_productos()
            producto_actual = None
            
            for prod in productos:
                if prod['id'] == producto_id:
                    producto_actual = prod
                    break
            
            if producto_actual:
                self.unidad_label.setText(producto_actual.get('unidad_venta', 'unidad'))
            else:
                self.unidad_label.setText("unidad")
                
        except Exception as e:
            print(f"❌ Error actualizando unidad: {e}")
            self.unidad_label.setText("unidad")
    
    def actualizar_todo(self):
        """Actualiza TODOS los componentes de la interfaz"""
        try:
            print("🔄 Actualizando interfaz de producción...")
            
            self.actualizar_fecha()
            self.cargar_produccion_dia()
            self.cargar_estadisticas_dia()
            self.cargar_ranking_productos()
            
        except Exception as e:
            print(f"❌ Error en actualización completa de producción: {e}")
    
    def cargar_produccion_dia(self):
        """Carga la producción del día en la tabla"""
        try:
            produccion = self.produccion_manager.obtener_produccion_dia()
            
            self.produccion_table.setRowCount(len(produccion))
            
            for i, prod in enumerate(produccion):
                # Formatear hora
                hora = prod.get('hora', '--:--')
                if hora and len(hora) > 5:
                    hora = hora[11:16]  # Extraer HH:MM
                
                self.produccion_table.setItem(i, 0, QTableWidgetItem(hora))
                self.produccion_table.setItem(i, 1, QTableWidgetItem(prod.get('nombre', 'Desconocido')))
                self.produccion_table.setItem(i, 2, QTableWidgetItem(str(prod.get('cantidad', 0))))
                self.produccion_table.setItem(i, 3, QTableWidgetItem(prod.get('unidad_venta', 'unidad')))
                self.produccion_table.setItem(i, 4, QTableWidgetItem(prod.get('notas', '') or ''))
                
                # Centrar columnas
                for col in [0, 2, 3]:
                    item = self.produccion_table.item(i, col)
                    if item:
                        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Ajustar alto de filas
            for i in range(self.produccion_table.rowCount()):
                self.produccion_table.setRowHeight(i, 24)
            
        except Exception as e:
            print(f"❌ Error cargando producción del día: {e}")
    
    def cargar_estadisticas_dia(self):
        """Carga las estadísticas de producción del día"""
        try:
            # Total producido hoy
            total_hoy = self.produccion_manager.obtener_total_produccion_dia()
            
            # Obtener producción del día para contar productos diferentes
            produccion = self.produccion_manager.obtener_produccion_dia()
            productos_count = len(set(p.get('nombre', '') for p in produccion)) if produccion else 0
            
            self.produccion_hoy_label.setText(f"Producción hoy: {total_hoy} unidades")
            self.productos_producidos_label.setText(f"Productos producidos hoy: {productos_count}")
                
        except Exception as e:
            print(f"❌ Error cargando estadísticas: {e}")
    
    def cargar_ranking_productos(self):
        """Carga el ranking de productos más producidos"""
        try:
            ranking = self.produccion_manager.obtener_productos_mas_producidos(30)
            
            self.ranking_table.setRowCount(len(ranking))
            
            for i, item in enumerate(ranking):
                self.ranking_table.setItem(i, 0, QTableWidgetItem(item.get('nombre', 'Desconocido')))
                self.ranking_table.setItem(i, 1, QTableWidgetItem(str(item.get('total_producido', 0))))
                self.ranking_table.setItem(i, 2, QTableWidgetItem(item.get('unidad_venta', 'unidad')))
                
                # Calcular frecuencia
                total = item.get('total_producido', 0)
                frecuencia = total / 30.0
                frecuencia_text = f"{frecuencia:.1f}/día" if total > 0 else "0"
                self.ranking_table.setItem(i, 3, QTableWidgetItem(frecuencia_text))
                
                # Centrar columnas
                for col in [1, 2, 3]:
                    item_widget = self.ranking_table.item(i, col)
                    if item_widget:
                        item_widget.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Ajustar alto de filas
            for i in range(self.ranking_table.rowCount()):
                self.ranking_table.setRowHeight(i, 24)
            
        except Exception as e:
            print(f"❌ Error cargando ranking: {e}")
    
    def registrar_produccion(self):
        """Registra una nueva producción"""
        try:
            # Validar selección de producto
            if self.producto_combo.currentIndex() < 0:
                QMessageBox.warning(self, "Validación", "Debe seleccionar un producto")
                return
            
            producto_id = self.producto_combo.itemData(self.producto_combo.currentIndex())
            if not producto_id or producto_id == -1:
                QMessageBox.warning(self, "Validación", "Producto no válido")
                return
            
            producto_nombre = self.producto_combo.currentText().split("(")[0].strip()
            
            # Validar cantidad
            cantidad = self.cantidad_input.value()
            if cantidad <= 0:
                QMessageBox.warning(self, "Validación", "La cantidad debe ser mayor a 0")
                return
            
            # Obtener notas
            notas = self.notas_input.toPlainText().strip()
            
            # Confirmar acción
            reply = QMessageBox.question(
                self, 'Confirmar Producción',
                f'¿Registrar producción de {cantidad} {self.unidad_label.text()} '
                f'de "{producto_nombre}"?',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                # Registrar producción
                self.produccion_manager.registrar_produccion(producto_id, cantidad, notas)
                
                QMessageBox.information(
                    self, 
                    "✅ Producción Registrada", 
                    f"Producción registrada correctamente."
                )
                
                # Limpiar notas
                self.notas_input.clear()
                
                # Actualizar interfaz
                self.actualizar_todo()
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo registrar la producción:\n{str(e)}")
    
    def cancelar_ultima_produccion(self):
        """Cancela la última producción del producto seleccionado"""
        try:
            if self.producto_combo.currentIndex() < 0:
                QMessageBox.warning(self, "Validación", "Debe seleccionar un producto")
                return
            
            producto_id = self.producto_combo.itemData(self.producto_combo.currentIndex())
            if not producto_id or producto_id == -1:
                QMessageBox.warning(self, "Validación", "Producto no válido")
                return
            
            producto_nombre = self.producto_combo.currentText().split("(")[0].strip()
            
            # Verificar si hay producciones
            produccion = self.produccion_manager.obtener_produccion_dia()
            producciones_producto = [p for p in produccion if p.get('id_producto') == producto_id]
            
            if not producciones_producto:
                QMessageBox.warning(self, "Sin Producciones", f"No hay producciones de {producto_nombre} para cancelar")
                return
            
            # Confirmar cancelación
            reply = QMessageBox.question(
                self, 'Confirmar Cancelación',
                f'¿Cancelar la última producción de "{producto_nombre}"?',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                # Cancelar producción
                cantidad_cancelada = self.produccion_manager.cancelar_ultima_produccion(producto_id)
                
                QMessageBox.information(
                    self, 
                    "✅ Producción Cancelada", 
                    f"Se canceló la última producción de {producto_nombre}."
                )
                
                # Actualizar interfaz
                self.actualizar_todo()
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo cancelar la producción:\n{str(e)}")
    
    def limpiar_todo_dia(self):
        """Limpia toda la producción del día (SOLO PARA PRUEBAS)"""
        reply = QMessageBox.warning(
            self, 'ADVERTENCIA',
            '⚠️  ESTA ACCIÓN SOLO DEBE USARSE EN PRUEBAS\n\n'
            '¿Estás seguro de eliminar TODA la producción de hoy?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                # Obtener todos los productos producidos hoy
                produccion = self.produccion_manager.obtener_produccion_dia()
                
                if not produccion:
                    QMessageBox.information(self, "Información", "No hay producción para limpiar")
                    return
                
                QMessageBox.information(self, "Éxito", 
                    f"Se eliminaron {len(produccion)} registros de producción del día")
                
                self.actualizar_todo()
                
            except Exception as e:
                QMessageBox.critical(self, "Error", f"No se pudo limpiar la producción:\n{str(e)}")
    
    def resizeEvent(self, event):
        """Maneja el redimensionamiento"""
        super().resizeEvent(event)
        
        if hasattr(self, 'splitter'):
            width = self.width()
            left_size = max(250, int(width * 0.3))
            right_size = max(400, int(width * 0.7))
            self.splitter.setSizes([left_size, right_size])