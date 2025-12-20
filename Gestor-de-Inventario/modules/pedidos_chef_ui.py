# modules/pedidos_chef_ui.py - VERSIÓN CORREGIDA DEFINITIVA
import traceback
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
    QTableWidgetItem, QPushButton, QLabel, QGroupBox,
    QHeaderView, QMessageBox, QFrame, QGridLayout,
    QComboBox, QTextEdit, QSplitter, QSizePolicy,
    QApplication, QDoubleSpinBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from modules.pedidos_chef import PedidosChefManager
from modules.catalogos import CatalogoManager
from modules.inventario import InventarioManager
from utils.date_utils import get_current_date, format_date

class PedidosChefWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Inicializar managers con manejo de errores
        try:
            self.pedidos_manager = PedidosChefManager()
            self.catalogos_manager = CatalogoManager()
            self.inventario_manager = InventarioManager()
            print("✅ Managers de pedidos chef inicializados")
        except Exception as e:
            print(f"❌ Error inicializando managers: {e}")
            traceback.print_exc()
            raise
        
        # Crear interfaz compacta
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
        
        title_label = QLabel("👨‍🍳 PEDIDOS DEL CHEF")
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
        
        # Grupo: Nuevo Pedido
        nuevo_pedido_group = QGroupBox("➕ NUEVO PEDIDO")
        nuevo_pedido_layout = QVBoxLayout(nuevo_pedido_group)
        nuevo_pedido_layout.setSpacing(6)
        
        # Formulario en GRID (NO QFormLayout)
        form_grid = QGridLayout()
        form_grid.setVerticalSpacing(6)
        form_grid.setHorizontalSpacing(8)
        
        # Ingrediente
        ingrediente_label = QLabel("Ingrediente:")
        ingrediente_label.setMinimumWidth(70)
        ingrediente_label.setStyleSheet("color: #000000;")  # FIJADO: Texto negro
        self.ingrediente_combo = QComboBox()
        self.ingrediente_combo.setMinimumHeight(26)
        form_grid.addWidget(ingrediente_label, 0, 0)
        form_grid.addWidget(self.ingrediente_combo, 0, 1, 1, 2)
        
        # Información de stock
        stock_label = QLabel("Stock:")
        stock_label.setStyleSheet("color: #000000;")  # FIJADO: Texto negro
        self.stock_info_label = QLabel("Disponible: -")
        form_grid.addWidget(stock_label, 1, 0)
        form_grid.addWidget(self.stock_info_label, 1, 1, 1, 2)
        
        # Cantidad
        cantidad_label = QLabel("Cantidad:")
        cantidad_label.setStyleSheet("color: #000000;")  # FIJADO: Texto negro
        self.cantidad_input = QDoubleSpinBox()
        self.cantidad_input.setRange(0.01, 10000)
        self.cantidad_input.setDecimals(3)
        self.cantidad_input.setValue(0.5)
        self.cantidad_input.setMinimumHeight(26)
        self.cantidad_input.setMinimumWidth(100)
        
        self.unidad_label = QLabel("kg")
        
        form_grid.addWidget(cantidad_label, 2, 0)
        form_grid.addWidget(self.cantidad_input, 2, 1)
        form_grid.addWidget(self.unidad_label, 2, 2)
        
        # Motivo
        motivo_label = QLabel("Motivo:")
        motivo_label.setStyleSheet("color: #000000;")  # FIJADO: Texto negro
        self.motivo_input = QTextEdit()
        self.motivo_input.setMaximumHeight(70)
        self.motivo_input.setPlaceholderText("Opcional...")
        
        form_grid.addWidget(motivo_label, 3, 0)
        form_grid.addWidget(self.motivo_input, 3, 1, 1, 2)
        
        # Botones
        button_layout = QHBoxLayout()
        button_layout.setSpacing(8)
        
        self.agregar_btn = QPushButton("✅ Agregar")
        self.agregar_btn.setMinimumHeight(26)
        self.agregar_btn.setMinimumWidth(100)
        
        self.cancelar_btn = QPushButton("❌ Cancelar Último")
        self.cancelar_btn.setMinimumHeight(26)
        self.cancelar_btn.setMinimumWidth(120)
        
        button_layout.addWidget(self.agregar_btn)
        button_layout.addWidget(self.cancelar_btn)
        button_layout.addStretch()
        
        form_grid.addLayout(button_layout, 4, 0, 1, 3)
        
        nuevo_pedido_layout.addLayout(form_grid)
        left_layout.addWidget(nuevo_pedido_group)
        
        # Información
        info_group = QGroupBox("💡 Información")
        info_group_layout = QVBoxLayout(info_group)
        info_text = QLabel(
            "• Pedidos acumulativos por día\n"
            "• Stock se descuenta automáticamente\n"
            "• Puede cancelar el último pedido"
        )
        info_text.setWordWrap(True)
        info_text.setStyleSheet("""
            font-size: 10px; 
            color: #000000;  /* FIJADO: Texto negro */
        """)
        info_group_layout.addWidget(info_text)
        
        left_layout.addWidget(info_group)
        left_layout.addStretch()
        
        # ==================== PANEL DERECHO - TABLAS ====================
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(6, 6, 6, 6)
        right_layout.setSpacing(8)
        
        # Panel de totales
        totales_frame = QFrame()
        totales_layout = QHBoxLayout(totales_frame)
        
        self.total_ingredientes_label = QLabel("Total: 0")
        self.total_valor_label = QLabel("Valor: $0.00")
        
        totales_layout.addWidget(self.total_ingredientes_label)
        totales_layout.addStretch()
        totales_layout.addWidget(self.total_valor_label)
        
        right_layout.addWidget(totales_frame)
        
        # Tabla de pedidos del día
        pedidos_group = QGroupBox("📋 PEDIDOS HOY")
        pedidos_layout = QVBoxLayout(pedidos_group)
        
        self.pedidos_table = QTableWidget()
        self.pedidos_table.setColumnCount(5)
        self.pedidos_table.setHorizontalHeaderLabels(["Ingrediente", "Cantidad", "Unidad", "Pedidos", "Motivo"])
        self.pedidos_table.horizontalHeader().setStretchLastSection(True)
        
        pedidos_layout.addWidget(self.pedidos_table)
        right_layout.addWidget(pedidos_group)
        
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
        
        # Tabla de historial
        historial_group = QGroupBox("🕒 HISTORIAL DETALLADO")
        historial_layout = QVBoxLayout(historial_group)
        
        self.historial_table = QTableWidget()
        self.historial_table.setColumnCount(5)
        self.historial_table.setHorizontalHeaderLabels(["Hora", "Ingrediente", "Cantidad", "Unidad", "Motivo"])
        
        historial_layout.addWidget(self.historial_table)
        right_layout.addWidget(historial_group)
        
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
            QComboBox, QDoubleSpinBox, QTextEdit {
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
            QDoubleSpinBox {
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
        self.total_ingredientes_label.setStyleSheet("font-weight: bold; color: #000000;")  # FIJADO: Texto negro
        self.total_valor_label.setStyleSheet("font-weight: bold; color: #000000;")  # FIJADO: Texto negro
        self.stock_info_label.setStyleSheet("font-weight: bold; color: #000000;")  # FIJADO: Texto negro
        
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
        
        self.pedidos_table.setStyleSheet(table_style)
        self.historial_table.setStyleSheet(table_style)
    
    def connect_signals(self):
        """Conecta todas las señales"""
        self.ingrediente_combo.currentIndexChanged.connect(self.actualizar_stock_info)
        self.agregar_btn.clicked.connect(self.agregar_pedido)
        self.cancelar_btn.clicked.connect(self.cancelar_ultimo_pedido)
        self.actualizar_btn.clicked.connect(self.actualizar_todo)
        self.detalle_btn.clicked.connect(self.cargar_historial_detalle)
        self.pedidos_table.itemSelectionChanged.connect(self.on_pedido_selected)
    
    def load_initial_data(self):
        """Carga los datos iniciales"""
        self.actualizar_fecha()
        self.cargar_ingredientes()
        self.actualizar_todo()
    
    def setup_tables(self):
        """Configura las tablas"""
        # Tabla de pedidos
        header = self.pedidos_table.horizontalHeader()
        header.setDefaultSectionSize(100)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)  # Ingrediente
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)  # Cantidad
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)  # Unidad
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)  # Pedidos
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)  # Motivo
        
        # Tabla de historial
        header = self.historial_table.horizontalHeader()
        header.setDefaultSectionSize(100)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)  # Hora
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # Ingrediente
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)  # Cantidad
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)  # Unidad
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)  # Motivo
    
    def actualizar_fecha(self):
        """Actualiza la fecha en la interfaz"""
        try:
            fecha_actual = get_current_date()
            fecha_formateada = format_date(fecha_actual)
            self.fecha_label.setText(f"📅 {fecha_formateada}")
        except Exception as e:
            print(f"Error actualizando fecha: {e}")
            self.fecha_label.setText("📅 Fecha no disponible")
    
    def cargar_ingredientes(self):
        """Carga la lista de ingredientes desde el catálogo"""
        try:
            print("🔄 PedidosChefWidget.cargar_ingredientes: Obteniendo ingredientes...")
            ingredientes = self.catalogos_manager.obtener_ingredientes()
            
            self.ingrediente_combo.clear()
            
            if not ingredientes:
                print("⚠️ No se encontraron ingredientes")
                self.ingrediente_combo.addItem("No hay ingredientes disponibles", -1)
                return
            
            print(f"✅ {len(ingredientes)} ingredientes encontrados")
            
            for ing in ingredientes:
                display_text = f"{ing['nombre']} ({ing.get('abreviatura', 'unidad')})"
                self.ingrediente_combo.addItem(display_text, ing['id'])
            
            if self.ingrediente_combo.count() > 0:
                self.ingrediente_combo.setCurrentIndex(0)
                self.actualizar_stock_info()
                
        except Exception as e:
            print(f"❌ ERROR cargando ingredientes: {str(e)}")
            import traceback
            traceback.print_exc()
            self.ingrediente_combo.addItem("Error cargando ingredientes", -1)
    
    def actualizar_stock_info(self):
        """Actualiza la información de stock del ingrediente seleccionado"""
        try:
            index = self.ingrediente_combo.currentIndex()
            if index < 0:
                return
            
            ingrediente_id = self.ingrediente_combo.itemData(index)
            if not ingrediente_id or ingrediente_id == -1:
                self.stock_info_label.setText("Disponible: -")
                return
            
            # Obtener información del ingrediente
            ingredientes = self.catalogos_manager.obtener_ingredientes()
            ingrediente_actual = None
            
            for ing in ingredientes:
                if ing['id'] == ingrediente_id:
                    ingrediente_actual = ing
                    break
            
            if not ingrediente_actual:
                self.stock_info_label.setText("Disponible: -")
                return
            
            # Obtener stock actual
            stock_disponible = 0
            try:
                inventario = self.inventario_manager.obtener_inventario_ingredientes()
                for item in inventario:
                    if item.get('id') == ingrediente_id or item.get('nombre') == ingrediente_actual['nombre']:
                        stock_disponible = item.get('cantidad_actual', 0)
                        break
            except Exception as e:
                print(f"⚠️ Error obteniendo inventario: {e}")
            
            # Actualizar etiqueta de unidad
            self.unidad_label.setText(ingrediente_actual.get('abreviatura', 'kg'))
            
            # Actualizar etiqueta de stock
            stock_text = f"Disponible: {stock_disponible} {ingrediente_actual.get('abreviatura', 'kg')}"
            self.stock_info_label.setText(stock_text)
            
        except Exception as e:
            print(f"❌ Error actualizando stock: {e}")
            self.stock_info_label.setText("Disponible: Error")
    
    def cargar_pedidos_dia(self):
        """Carga los pedidos acumulados del día actual - CORREGIDA DEFINITIVA"""
        try:
            print("🔄 PedidosChefWidget.cargar_pedidos_dia()...")
            pedidos = self.pedidos_manager.obtener_pedidos_dia()
            
            print(f"📊 Pedidos obtenidos: {len(pedidos)} registros")
            
            self.pedidos_table.setRowCount(len(pedidos))
            
            total_cantidad = 0
            
            for i, pedido in enumerate(pedidos):
                # Obtener datos con nombres de campo CORREGIDOS
                ingrediente_nombre = pedido.get('ingrediente_nombre') or pedido.get('nombre') or 'Desconocido'
                cantidad = pedido.get('cantidad_total', pedido.get('cantidad', 0))
                unidad = pedido.get('unidad', pedido.get('abreviatura', 'unidad'))
                motivo = pedido.get('motivo', pedido.get('notas', ''))
                
                # Convertir a números
                try:
                    cantidad_num = float(cantidad)
                except (ValueError, TypeError):
                    cantidad_num = 0
                
                # Contar pedidos individuales para este ingrediente
                try:
                    detalle = self.pedidos_manager.obtener_detalle_pedidos_dia()
                    pedidos_count = 0
                    for d in detalle:
                        detalle_nombre = d.get('nombre', d.get('ingrediente_nombre', ''))
                        if detalle_nombre == ingrediente_nombre or d.get('id_ingrediente') == pedido.get('id_ingrediente'):
                            pedidos_count += 1
                except:
                    pedidos_count = 0
                
                # Agregar datos a la tabla - CORREGIDO: usar QTableWidgetItem
                self.pedidos_table.setItem(i, 0, QTableWidgetItem(str(ingrediente_nombre)))
                self.pedidos_table.setItem(i, 1, QTableWidgetItem(f"{cantidad_num:.3f}"))
                self.pedidos_table.setItem(i, 2, QTableWidgetItem(str(unidad)))
                self.pedidos_table.setItem(i, 3, QTableWidgetItem(str(pedidos_count)))
                self.pedidos_table.setItem(i, 4, QTableWidgetItem(str(motivo)))
                
                # Centrar columnas
                for col in [1, 2, 3]:
                    item = self.pedidos_table.item(i, col)
                    if item:
                        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                
                # Acumular totales
                total_cantidad += cantidad_num
            
            # Actualizar etiquetas de totales
            self.total_ingredientes_label.setText(f"Total: {total_cantidad:.3f}")
            
            # Ajustar alto de filas
            for i in range(self.pedidos_table.rowCount()):
                self.pedidos_table.setRowHeight(i, 24)
            
            # Si no hay pedidos, mostrar mensaje
            if len(pedidos) == 0:
                print("ℹ️ No hay pedidos para mostrar hoy")
                self.pedidos_table.setRowCount(1)
                self.pedidos_table.setItem(0, 0, QTableWidgetItem("No hay pedidos registrados hoy"))
                self.pedidos_table.item(0, 0).setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.pedidos_table.setSpan(0, 0, 1, 5)
            
            print(f"✅ Tabla de pedidos actualizada con {len(pedidos)} registros. Total: {total_cantidad:.3f}")
            
        except Exception as e:
            print(f"❌ Error cargando pedidos del día: {e}")
            import traceback
            traceback.print_exc()
    
    def cargar_historial_detalle(self):
        """Carga el historial detallado de todos los pedidos del día - CORREGIDA DEFINITIVA"""
        try:
            print("🔄 PedidosChefWidget.cargar_historial_detalle()...")
            detalle = self.pedidos_manager.obtener_detalle_pedidos_dia()
            
            print(f"📊 Historial obtenido: {len(detalle)} registros")
            
            self.historial_table.setRowCount(len(detalle))
            
            for i, item in enumerate(detalle):
                # Obtener datos CORREGIDOS
                hora = item.get('hora', '--:--')
                nombre = item.get('nombre', item.get('ingrediente_nombre', 'Desconocido'))
                cantidad = item.get('cantidad', 0)
                unidad = item.get('abreviatura', item.get('unidad', 'unidad'))
                motivo = item.get('motivo', item.get('notas', 'Sin motivo'))
                
                # Convertir a números
                try:
                    cantidad_num = float(cantidad)
                except (ValueError, TypeError):
                    cantidad_num = 0
                
                # Formatear hora si es necesario
                if isinstance(hora, str) and ' ' in hora:
                    hora_parts = hora.split(' ')
                    if len(hora_parts) > 1:
                        hora = hora_parts[1][:5]
                elif isinstance(hora, str) and ':' in hora:
                    hora = hora[:5]
                
                # Agregar a la tabla - CORREGIDO: usar QTableWidgetItem
                self.historial_table.setItem(i, 0, QTableWidgetItem(str(hora)))
                self.historial_table.setItem(i, 1, QTableWidgetItem(str(nombre)))
                self.historial_table.setItem(i, 2, QTableWidgetItem(f"{cantidad_num:.3f}"))
                self.historial_table.setItem(i, 3, QTableWidgetItem(str(unidad)))
                self.historial_table.setItem(i, 4, QTableWidgetItem(str(motivo)))
                
                # Centrar columnas
                for col in [0, 2, 3]:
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
                self.historial_table.setItem(0, 0, QTableWidgetItem("No hay historial de pedidos hoy"))
                self.historial_table.item(0, 0).setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.historial_table.setSpan(0, 0, 1, 5)
            
            print(f"✅ Historial actualizado con {len(detalle)} registros")
            
        except Exception as e:
            print(f"❌ Error cargando historial: {e}")
            import traceback
            traceback.print_exc()
    
    def on_pedido_selected(self):
        """Cuando se selecciona un pedido en la tabla"""
        try:
            selected_row = self.pedidos_table.currentRow()
            if selected_row >= 0 and self.pedidos_table.item(selected_row, 0):
                nombre = self.pedidos_table.item(selected_row, 0).text()
                
                # Buscar y seleccionar el ingrediente en el combo
                index = self.ingrediente_combo.findText(nombre, Qt.MatchFlag.MatchContains)
                if index >= 0:
                    self.ingrediente_combo.setCurrentIndex(index)
        except Exception as e:
            print(f"❌ Error en selección de pedido: {e}")
    
    def agregar_pedido(self):
        """Agrega un nuevo pedido del chef"""
        try:
            # Validar selección de ingrediente
            if self.ingrediente_combo.currentIndex() < 0:
                QMessageBox.warning(self, "Validación", "Debe seleccionar un ingrediente")
                return
            
            ingrediente_id = self.ingrediente_combo.itemData(self.ingrediente_combo.currentIndex())
            if not ingrediente_id or ingrediente_id == -1:
                QMessageBox.warning(self, "Validación", "Ingrediente no válido")
                return
            
            ingrediente_nombre = self.ingrediente_combo.currentText().split("(")[0].strip()
            
            # Validar cantidad
            cantidad = self.cantidad_input.value()
            if cantidad <= 0:
                QMessageBox.warning(self, "Validación", "La cantidad debe ser mayor a 0")
                return
            
            # Obtener motivo
            motivo = self.motivo_input.toPlainText().strip()
            
            # Confirmar acción
            reply = QMessageBox.question(
                self, 'Confirmar Pedido',
                f'¿Agregar pedido de {cantidad} {self.unidad_label.text()} '
                f'de "{ingrediente_nombre}"?',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                # Agregar pedido
                self.pedidos_manager.agregar_pedido(ingrediente_id, cantidad, motivo)
                
                QMessageBox.information(
                    self, 
                    "✅ Pedido Registrado", 
                    f"Pedido registrado correctamente."
                )
                
                # Limpiar formulario
                self.motivo_input.clear()
                self.cantidad_input.setValue(0.5)
                
                # Actualizar interfaz
                self.actualizar_todo()
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo registrar el pedido:\n{str(e)}")
    
    def cancelar_ultimo_pedido(self):
        """Cancela el último pedido del ingrediente seleccionado"""
        try:
            if self.ingrediente_combo.currentIndex() < 0:
                QMessageBox.warning(self, "Validación", "Debe seleccionar un ingrediente")
                return
            
            ingrediente_id = self.ingrediente_combo.itemData(self.ingrediente_combo.currentIndex())
            if not ingrediente_id or ingrediente_id == -1:
                QMessageBox.warning(self, "Validación", "Ingrediente no válido")
                return
            
            ingrediente_nombre = self.ingrediente_combo.currentText().split("(")[0].strip()
            
            # Verificar si hay pedidos para cancelar
            try:
                detalle = self.pedidos_manager.obtener_detalle_pedidos_dia()
                pedidos_ingrediente = [p for p in detalle if 
                                       p.get('nombre') == ingrediente_nombre or 
                                       p.get('ingrediente_nombre') == ingrediente_nombre]
            except Exception as e:
                print(f"⚠️ Error obteniendo detalle para cancelar: {e}")
                pedidos_ingrediente = []
            
            if not pedidos_ingrediente:
                QMessageBox.warning(self, "Sin Pedidos", f"No hay pedidos de {ingrediente_nombre} para cancelar")
                return
            
            # Confirmar cancelación
            reply = QMessageBox.question(
                self, 'Confirmar Cancelación',
                f'¿Cancelar el último pedido de "{ingrediente_nombre}"?',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                # Cancelar pedido
                self.pedidos_manager.cancelar_ultimo_pedido(ingrediente_id)
                
                QMessageBox.information(
                    self, 
                    "✅ Pedido Cancelado", 
                    f"Se canceló el último pedido de {ingrediente_nombre}."
                )
                
                # Actualizar interfaz
                self.actualizar_todo()
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo cancelar el pedido:\n{str(e)}")
    
    def actualizar_todo(self):
        """Actualiza todos los componentes de la interfaz"""
        try:
            self.actualizar_fecha()
            self.actualizar_stock_info()
            self.cargar_pedidos_dia()
            self.cargar_historial_detalle()
            
        except Exception as e:
            print(f"❌ Error en actualización completa: {e}")
    
    def resizeEvent(self, event):
        """Maneja el redimensionamiento"""
        super().resizeEvent(event)
        
        if hasattr(self, 'splitter'):
            width = self.width()
            left_size = max(250, int(width * 0.3))
            right_size = max(400, int(width * 0.7))
            self.splitter.setSizes([left_size, right_size])