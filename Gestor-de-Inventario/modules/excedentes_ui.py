# modules/excedentes_ui.py - VERSIÓN COMPLETA CORREGIDA CON COLORES FIJADOS
import os
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
    QTableWidgetItem, QPushButton, QLabel, QGroupBox,
    QHeaderView, QMessageBox, QFrame, QFormLayout,
    QLineEdit, QSpinBox, QComboBox, QTextEdit,
    QSplitter, QCheckBox, QDialog, QDialogButtonBox,
    QInputDialog, QSizePolicy, QDoubleSpinBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor, QPalette
from PyQt6 import uic

class UsarExcedenteDialog(QDialog):
    """Diálogo para usar excedentes - VERSIÓN ESTÁNDAR WINDOWS"""
    def __init__(self, parent=None, producto_id=None, producto_nombre="", disponible=0):
        super().__init__(parent)
        self.producto_id = producto_id
        self.producto_nombre = producto_nombre
        self.disponible = disponible
        
        self.setWindowTitle(f"🔄 Usar Excedentes - {producto_nombre}")
        self.setModal(True)
        self.setMinimumWidth(400)
        self.setMinimumHeight(300)
        
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(10)  # Más compacto
        layout.setContentsMargins(12, 12, 12, 12)
        
        # Información del producto
        info_group = QGroupBox("📋 Información del Producto")
        info_group.setMaximumHeight(100)
        
        info_layout = QVBoxLayout()
        
        lbl_nombre = QLabel(f"<b>Producto:</b> {self.producto_nombre}")
        lbl_nombre.setStyleSheet("font-size: 11px; color: #000000;")  # FIJADO: Texto negro
        lbl_nombre.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        
        lbl_disponible = QLabel(f"<b>Excedentes disponibles:</b> {self.disponible} unidades")
        lbl_disponible.setStyleSheet("font-size: 11px; color: #000000;")  # FIJADO: Texto negro
        lbl_disponible.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        
        info_layout.addWidget(lbl_nombre)
        info_layout.addWidget(lbl_disponible)
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)
        
        # Formulario para usar excedente
        form_group = QGroupBox("📝 Detalles del Uso")
        
        form_layout = QFormLayout()
        form_layout.setSpacing(8)  # Más compacto
        form_layout.setContentsMargins(8, 8, 8, 8)
        
        # Cantidad - TAMAÑO WINDOWS ESTÁNDAR
        lbl_cantidad = QLabel("Cantidad a usar:")
        lbl_cantidad.setProperty("fieldLabel", "true")
        lbl_cantidad.setStyleSheet("color: #000000;")  # FIJADO: Texto negro
        
        self.cantidad_input = QSpinBox()
        self.cantidad_input.setRange(1, self.disponible)
        self.cantidad_input.setValue(1)
        self.cantidad_input.setMinimumHeight(28)  # Windows estándar
        self.cantidad_input.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.cantidad_input.setStyleSheet("color: #000000;")  # FIJADO: Texto negro
        
        # Motivo
        lbl_motivo = QLabel("Motivo del uso:")
        lbl_motivo.setProperty("fieldLabel", "true")
        lbl_motivo.setStyleSheet("color: #000000;")  # FIJADO: Texto negro
        
        self.motivo_input = QTextEdit()
        self.motivo_input.setMinimumHeight(60)
        self.motivo_input.setMaximumHeight(80)
        self.motivo_input.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.motivo_input.setPlaceholderText("Ej: Para venta de hoy, para promoción, etc.")
        self.motivo_input.setStyleSheet("color: #000000;")  # FIJADO: Texto negro
        
        form_layout.addRow(lbl_cantidad, self.cantidad_input)
        form_layout.addRow(lbl_motivo, self.motivo_input)
        
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        # Botones - TAMAÑO WINDOWS ESTÁNDAR
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.setStyleSheet("""
            QPushButton {
                min-width: 70px;
                min-height: 28px;
                padding: 4px 12px;
                border-radius: 4px;
                font-weight: 500;
                font-size: 11px;
                border: 1px solid #bdc3c7;
                background-color: #f0f0f0;
                color: #000000;  /* FIJADO: Texto negro */
            }
            QPushButton:hover {
                background-color: #e0e0e0;
                border-color: #3498db;
                color: #000000;  /* FIJADO: Texto negro en hover */
            }
            QPushButton:pressed {
                background-color: #d0d0d0;
                color: #000000;  /* FIJADO: Texto negro cuando presionado */
            }
            QDialogButtonBox QPushButton[text="OK"], 
            QDialogButtonBox QPushButton[text="Aceptar"] {
                background-color: #27ae60;
                color: #000000;  /* FIJADO: Texto negro */
                border: none;
            }
            QDialogButtonBox QPushButton[text="OK"]:hover, 
            QDialogButtonBox QPushButton[text="Aceptar"]:hover {
                background-color: #219653;
                color: #000000;  /* FIJADO: Texto negro en hover */
            }
            QDialogButtonBox QPushButton[text="Cancel"], 
            QDialogButtonBox QPushButton[text="Cancelar"] {
                background-color: #e74c3c;
                color: #000000;  /* FIJADO: Texto negro */
                border: none;
            }
            QDialogButtonBox QPushButton[text="Cancel"]:hover, 
            QDialogButtonBox QPushButton[text="Cancelar"]:hover {
                background-color: #c0392b;
                color: #000000;  /* FIJADO: Texto negro en hover */
            }
        """)
        
        # Aplicar tamaño estándar a botones
        for button in button_box.buttons():
            button.setMinimumHeight(28)
            button.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        
        layout.addWidget(button_box)
    
    def get_data(self):
        return {
            'cantidad': self.cantidad_input.value(),
            'motivo': self.motivo_input.toPlainText().strip()
        }

class ExcedentesWidget(QWidget):
    def __init__(self, db_manager=None):
        super().__init__()
        self.db_manager = db_manager
        
        # Cargar interfaz desde archivo .ui
        ui_path = os.path.join("ui", "excedentes.ui")
        if os.path.exists(ui_path):
            try:
                uic.loadUi(ui_path, self)
                self.setup_ui_loaded()
                print(f"✅ Interfaz cargada desde: {ui_path}")
                # Aplicar diseño responsivo a widgets cargados desde .ui
                self.apply_responsive_design_to_ui()
            except Exception as e:
                print(f"⚠️ Error cargando UI: {e}")
                self.create_ui_programmatically()
        else:
            # Si no existe el .ui, crear interfaz programáticamente
            print("🛠️ Creando interfaz programáticamente...")
            self.create_ui_programmatically()
        
        # Conectar señales
        self.connect_signals()
        
        # Cargar datos iniciales
        self.load_initial_data()
        
        # Configurar estilos Windows estándar
        self.setup_windows_styles()
        
        # Configurar diseño responsivo
        self.setup_responsive_design()
    
    def apply_responsive_design_to_ui(self):
        """Aplica diseño responsivo a widgets cargados desde .ui"""
        # Aplicar tamaños estándar Windows
        for widget in self.findChildren(QLineEdit):
            widget.setMinimumHeight(28)
            widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        
        for widget in self.findChildren(QSpinBox):
            widget.setMinimumHeight(28)
            widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        
        for widget in self.findChildren(QComboBox):
            widget.setMinimumHeight(28)
            widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        
        for widget in self.findChildren(QDoubleSpinBox):
            widget.setMinimumHeight(28)
            widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        
        for widget in self.findChildren(QPushButton):
            widget.setMinimumHeight(28)  # REDUCIDO de 40px a 28px
            widget.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
            widget.setMinimumWidth(80)
        
        for widget in self.findChildren(QTextEdit):
            widget.setMinimumHeight(60)
            widget.setMaximumHeight(100)
            widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
    
    def setup_ui_loaded(self):
        """Configurar interfaz cuando se carga desde .ui"""
        # Configurar tablas si existen
        if hasattr(self, 'excedentes_table'):
            self.setup_table_excedentes()
        if hasattr(self, 'inventario_table'):
            self.setup_table_inventario()
    
    def create_ui_programmatically(self):
        """Crea la interfaz programáticamente con estándar Windows"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)  # Márgenes compactos
        main_layout.setSpacing(10)
        
        # Título principal - tamaño estándar
        title_label = QLabel("📊 CONTROL DE EXCEDENTES")
        title_label.setStyleSheet("""
            QLabel {
                font-size: 14px;
                font-weight: bold;
                color: #000000;  /* FIJADO: Texto negro */
                padding: 8px;
                background-color: #f0f0f0;
                border-radius: 4px;
                text-align: center;
                border: 1px solid #bdc3c7;
            }
        """)
        title_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        title_label.setMinimumHeight(40)
        main_layout.addWidget(title_label)
        
        # Splitter principal para las dos tablas
        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.setHandleWidth(3)
        splitter.setStyleSheet("""
            QSplitter::handle:vertical {
                background-color: #dee2e6;
                height: 2px;
                border-radius: 1px;
            }
        """)
        
        # --- PANEL SUPERIOR: Excedentes del día (40% del espacio) ---
        excedentes_container = QWidget()
        excedentes_layout = QVBoxLayout(excedentes_container)
        excedentes_layout.setContentsMargins(8, 8, 8, 8)
        excedentes_layout.setSpacing(8)
        
        # Grupo de excedentes del día
        excedentes_group = QGroupBox("📈 EXCEDENTES DEL DÍA")
        excedentes_group.setMaximumHeight(350)
        
        excedentes_inner_layout = QVBoxLayout()
        excedentes_inner_layout.setSpacing(8)
        
        # Información sobre cálculo
        info_frame = QFrame()
        info_frame.setFrameStyle(QFrame.Shape.Box)
        info_frame.setStyleSheet("""
            QFrame {
                background-color: #e8f4fc;
                border: 1px solid #3498db;
                border-radius: 4px;
                padding: 8px;
                margin-bottom: 8px;
            }
        """)
        info_frame.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        info_frame.setMinimumHeight(70)
        
        info_layout = QVBoxLayout()
        info_label = QLabel(
            "💡 <b>Cálculo:</b> Excedente = Producción - Ventas<br>"
            "Los excedentes positivos se acumulan en el inventario."
        )
        info_label.setWordWrap(True)
        info_label.setStyleSheet("color: #000000; font-size: 10px; line-height: 130%;")  # FIJADO: Texto negro
        info_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        info_layout.addWidget(info_label)
        info_frame.setLayout(info_layout)
        
        excedentes_inner_layout.addWidget(info_frame)
        
        # Tabla de excedentes del día
        self.excedentes_table = QTableWidget()
        self.excedentes_table.setColumnCount(6)
        self.excedentes_table.setHorizontalHeaderLabels([
            "ID", "Producto", "Producido", "Vendido", "Excedente", "Valor"
        ])
        
        self.setup_table_excedentes()
        excedentes_inner_layout.addWidget(self.excedentes_table, 1)
        
        # Botones del panel superior
        top_buttons = QHBoxLayout()
        top_buttons.setSpacing(10)
        
        self.calcular_btn = QPushButton("🧮 Calcular")
        self.calcular_btn.setMinimumHeight(28)
        self.calcular_btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.calcular_btn.setStyleSheet("""
            QPushButton {
                background-color: #9b59b6;
                color: #000000;  /* FIJADO: Texto negro */
                font-weight: bold;
                border-radius: 4px;
                padding: 4px 12px;
                font-size: 11px;
                min-width: 90px;
            }
            QPushButton:hover {
                background-color: #8e44ad;
                color: #000000;  /* FIJADO: Texto negro en hover */
            }
        """)
        
        self.actualizar_btn = QPushButton("🔄 Actualizar")
        self.actualizar_btn.setMinimumHeight(28)
        self.actualizar_btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.actualizar_btn.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: #000000;  /* FIJADO: Texto negro */
                font-weight: bold;
                border-radius: 4px;
                padding: 4px 12px;
                font-size: 11px;
                min-width: 90px;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
                color: #000000;  /* FIJADO: Texto negro en hover */
            }
        """)
        
        top_buttons.addWidget(self.calcular_btn)
        top_buttons.addStretch()
        top_buttons.addWidget(self.actualizar_btn)
        
        excedentes_inner_layout.addLayout(top_buttons)
        excedentes_group.setLayout(excedentes_inner_layout)
        excedentes_layout.addWidget(excedentes_group, 1)
        
        splitter.addWidget(excedentes_container)
        
        # --- PANEL INFERIOR: Inventario acumulado (60% del espacio) ---
        inventario_container = QWidget()
        inventario_layout = QVBoxLayout(inventario_container)
        inventario_layout.setContentsMargins(8, 8, 8, 8)
        inventario_layout.setSpacing(8)
        
        # Grupo de inventario acumulado
        inventario_group = QGroupBox("📦 INVENTARIO ACUMULADO")
        
        inventario_inner_layout = QVBoxLayout()
        inventario_inner_layout.setSpacing(8)
        
        # Totales del inventario
        totales_layout = QHBoxLayout()
        totales_layout.setSpacing(10)
        
        self.total_excedentes_label = QLabel("📊 Total: 0 unidades")
        self.total_excedentes_label.setStyleSheet("""
            QLabel {
                font-size: 11px;
                font-weight: 500;
                color: #000000;  /* FIJADO: Texto negro */
            }
        """)
        self.total_excedentes_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        
        self.valor_total_label = QLabel("💰 Valor: $0.00")
        self.valor_total_label.setStyleSheet("""
            QLabel {
                font-size: 11px;
                font-weight: 500;
                color: #000000;  /* FIJADO: Texto negro */
            }
        """)
        self.valor_total_label.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        
        totales_layout.addWidget(self.total_excedentes_label)
        totales_layout.addStretch()
        totales_layout.addWidget(self.valor_total_label)
        
        inventario_inner_layout.addLayout(totales_layout)
        
        # Tabla de inventario
        self.inventario_table = QTableWidget()
        self.inventario_table.setColumnCount(7)
        self.inventario_table.setHorizontalHeaderLabels([
            "ID", "Producto", "Disponible", "Unidad", "Precio", "Valor Total", "Acciones"
        ])
        
        self.setup_table_inventario()
        inventario_inner_layout.addWidget(self.inventario_table, 1)
        
        # Botones del panel inferior - TAMAÑO ESTÁNDAR
        bottom_buttons = QHBoxLayout()
        bottom_buttons.setSpacing(10)
        
        self.usar_btn = QPushButton("🔄 Usar")
        self.usar_btn.setMinimumHeight(28)
        self.usar_btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.usar_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: #000000;  /* FIJADO: Texto negro */
                font-weight: bold;
                border-radius: 4px;
                padding: 4px 12px;
                font-size: 11px;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #2980b9;
                color: #000000;  /* FIJADO: Texto negro en hover */
            }
        """)
        
        self.descartar_btn = QPushButton("🗑️ Descartar")
        self.descartar_btn.setMinimumHeight(28)
        self.descartar_btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.descartar_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: #000000;  /* FIJADO: Texto negro */
                font-weight: bold;
                border-radius: 4px;
                padding: 4px 12px;
                font-size: 11px;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #c0392b;
                color: #000000;  /* FIJADO: Texto negro en hover */
            }
        """)
        
        self.transferir_btn = QPushButton("📦 Transferir")
        self.transferir_btn.setMinimumHeight(28)
        self.transferir_btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.transferir_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: #000000;  /* FIJADO: Texto negro */
                font-weight: bold;
                border-radius: 4px;
                padding: 4px 12px;
                font-size: 11px;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #27ae60;
                color: #000000;  /* FIJADO: Texto negro en hover */
            }
        """)
        
        bottom_buttons.addWidget(self.usar_btn)
        bottom_buttons.addWidget(self.descartar_btn)
        bottom_buttons.addWidget(self.transferir_btn)
        bottom_buttons.addStretch()
        
        inventario_inner_layout.addLayout(bottom_buttons)
        inventario_group.setLayout(inventario_inner_layout)
        inventario_layout.addWidget(inventario_group, 1)
        
        splitter.addWidget(inventario_container)
        
        # Configurar proporciones del splitter (40% superior, 60% inferior)
        splitter.setSizes([350, 450])
        
        main_layout.addWidget(splitter, 1)
        
        # Configurar tamaño mínimo de la ventana
        self.setMinimumSize(800, 600)
        
        # Guardar referencia del splitter
        self.splitter = splitter
        
        # Aplicar estilos globales
        self.apply_global_styles()
    
    def setup_table_excedentes(self):
        """Configura la tabla de excedentes del día"""
        if hasattr(self, 'excedentes_table'):
            # Configurar comportamiento de selección
            self.excedentes_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
            self.excedentes_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
            self.excedentes_table.setAlternatingRowColors(True)
            self.excedentes_table.verticalHeader().setVisible(False)
            
            # Estilo de la tabla
            self.excedentes_table.setStyleSheet("""
                QTableWidget {
                    background-color: white;
                    alternate-background-color: #f8f9fa;
                    gridline-color: #dee2e6;
                    border: 1px solid #dee2e6;
                    border-radius: 4px;
                    font-size: 11px;
                    color: #000000;  /* FIJADO: Texto negro */
                }
                QTableWidget::item {
                    padding: 6px;
                }
                QTableWidget::item:selected {
                    background-color: #3498db;
                    color: white;
                }
                QHeaderView::section {
                    background-color: #2c3e50;
                    color: white;  /* Texto blanco en encabezados para contraste */
                    font-weight: bold;
                    padding: 8px 6px;
                    border: none;
                    font-size: 11px;
                }
            """)
            
            # Configurar header
            header = self.excedentes_table.horizontalHeader()
            header.setStretchLastSection(True)
            header.setDefaultAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Configurar ancho de columnas
            if self.excedentes_table.columnCount() >= 6:
                self.excedentes_table.setColumnWidth(0, 40)   # ID
                self.excedentes_table.setColumnWidth(1, 180)  # Producto
                self.excedentes_table.setColumnWidth(2, 70)   # Producido
                self.excedentes_table.setColumnWidth(3, 70)   # Vendido
                self.excedentes_table.setColumnWidth(4, 70)   # Excedente
                self.excedentes_table.setColumnWidth(5, 80)   # Valor
            
            # Habilitar scroll suave
            self.excedentes_table.setVerticalScrollMode(QTableWidget.ScrollMode.ScrollPerPixel)
            self.excedentes_table.setHorizontalScrollMode(QTableWidget.ScrollMode.ScrollPerPixel)
            
            # Ajustar alto de filas
            self.excedentes_table.verticalHeader().setDefaultSectionSize(25)
    
    def setup_table_inventario(self):
        """Configura la tabla de inventario acumulado"""
        if hasattr(self, 'inventario_table'):
            # Configurar comportamiento de selección
            self.inventario_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
            self.inventario_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
            self.inventario_table.setAlternatingRowColors(True)
            self.inventario_table.verticalHeader().setVisible(False)
            
            # Estilo de la tabla
            self.inventario_table.setStyleSheet("""
                QTableWidget {
                    background-color: white;
                    alternate-background-color: #f8f9fa;
                    gridline-color: #dee2e6;
                    border: 1px solid #dee2e6;
                    border-radius: 4px;
                    font-size: 11px;
                    color: #000000;  /* FIJADO: Texto negro */
                }
                QTableWidget::item {
                    padding: 6px;
                }
                QTableWidget::item:selected {
                    background-color: #3498db;
                    color: white;
                }
                QHeaderView::section {
                    background-color: #2c3e50;
                    color: white;  /* Texto blanco en encabezados para contraste */
                    font-weight: bold;
                    padding: 8px 6px;
                    border: none;
                    font-size: 11px;
                }
            """)
            
            # Configurar header
            header = self.inventario_table.horizontalHeader()
            header.setStretchLastSection(True)
            header.setDefaultAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Configurar ancho de columnas
            if self.inventario_table.columnCount() >= 7:
                self.inventario_table.setColumnWidth(0, 40)   # ID
                self.inventario_table.setColumnWidth(1, 180)  # Producto
                self.inventario_table.setColumnWidth(2, 70)   # Disponible
                self.inventario_table.setColumnWidth(3, 60)   # Unidad
                self.inventario_table.setColumnWidth(4, 70)   # Precio
                self.inventario_table.setColumnWidth(5, 90)   # Valor Total
                self.inventario_table.setColumnWidth(6, 80)   # Acciones
            
            # Habilitar scroll suave
            self.inventario_table.setVerticalScrollMode(QTableWidget.ScrollMode.ScrollPerPixel)
            self.inventario_table.setHorizontalScrollMode(QTableWidget.ScrollMode.ScrollPerPixel)
            
            # Ajustar alto de filas
            self.inventario_table.verticalHeader().setDefaultSectionSize(25)
    
    def connect_signals(self):
        """Conecta todas las señales"""
        # Botones superiores
        if hasattr(self, 'calcular_btn'):
            self.calcular_btn.clicked.connect(self.calcular_excedentes)
        if hasattr(self, 'actualizar_btn'):
            self.actualizar_btn.clicked.connect(self.cargar_todos_datos)
        
        # Botones inferiores
        if hasattr(self, 'usar_btn'):
            self.usar_btn.clicked.connect(self.usar_excedente)
        if hasattr(self, 'descartar_btn'):
            self.descartar_btn.clicked.connect(self.descartar_excedente)
        if hasattr(self, 'transferir_btn'):
            self.transferir_btn.clicked.connect(self.transferir_excedente)
        
        # Selección en tabla de inventario
        if hasattr(self, 'inventario_table'):
            self.inventario_table.itemSelectionChanged.connect(self.on_inventario_selected)
    
    def load_initial_data(self):
        """Carga los datos iniciales"""
        self.cargar_todos_datos()
    
    def cargar_todos_datos(self):
        """Carga todos los datos necesarios"""
        self.cargar_excedentes_dia()
        self.cargar_inventario_acumulado()
        self.calcular_totales()
    
    def cargar_excedentes_dia(self):
        """Carga los excedentes del día"""
        try:
            # Datos simulados para pruebas
            excedentes_simulados = [
                {
                    'id': 1,
                    'nombre': 'Empanada de Carne',
                    'producido': 100,
                    'vendido': 85,
                    'excedente': 15,
                    'unidad_venta': 'unidad',
                    'precio_venta': 1.50
                },
                {
                    'id': 2,
                    'nombre': 'Torta de Chocolate',
                    'producido': 10,
                    'vendido': 8,
                    'excedente': 2,
                    'unidad_venta': 'unidad',
                    'precio_venta': 25.00
                },
                {
                    'id': 3,
                    'nombre': 'Pan Francés',
                    'producido': 150,
                    'vendido': 140,
                    'excedente': 10,
                    'unidad_venta': 'unidad',
                    'precio_venta': 0.80
                },
                {
                    'id': 4,
                    'nombre': 'Galletas de Avena',
                    'producido': 50,
                    'vendido': 45,
                    'excedente': 5,
                    'unidad_venta': 'ración',
                    'precio_venta': 2.00
                },
                {
                    'id': 5,
                    'nombre': 'Jugo Natural',
                    'producido': 80,
                    'vendido': 75,
                    'excedente': 5,
                    'unidad_venta': 'vaso',
                    'precio_venta': 3.50
                }
            ]
            
            if hasattr(self, 'excedentes_table'):
                self.excedentes_table.setRowCount(len(excedentes_simulados))
                
                for i, exc in enumerate(excedentes_simulados):
                    # Calcular valor del excedente
                    valor_excedente = exc['excedente'] * exc['precio_venta']
                    
                    self.excedentes_table.setItem(i, 0, QTableWidgetItem(str(exc['id'])))
                    self.excedentes_table.setItem(i, 1, QTableWidgetItem(exc['nombre']))
                    self.excedentes_table.setItem(i, 2, QTableWidgetItem(str(exc['producido'])))
                    self.excedentes_table.setItem(i, 3, QTableWidgetItem(str(exc['vendido'])))
                    self.excedentes_table.setItem(i, 4, QTableWidgetItem(str(exc['excedente'])))
                    self.excedentes_table.setItem(i, 5, QTableWidgetItem(f"${valor_excedente:.2f}"))
                    
                    # Colorear según el excedente
                    if exc['excedente'] > 0:
                        color = QColor(46, 204, 113, 50)  # Verde claro
                    elif exc['excedente'] < 0:
                        color = QColor(231, 76, 60, 50)   # Rojo claro
                    else:
                        color = QColor(241, 196, 15, 50)  # Amarillo claro
                    
                    for col in range(6):
                        item = self.excedentes_table.item(i, col)
                        if item:
                            if exc['excedente'] != 0:
                                item.setBackground(color)
                            item.setForeground(QColor(0, 0, 0))  # FIJADO: Texto negro
                            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    
                    # Alinear la columna de producto a la izquierda
                    item = self.excedentes_table.item(i, 1)
                    if item:
                        item.setTextAlignment(Qt.AlignmentFlag.AlignLeft)
                
                print(f"✅ {len(excedentes_simulados)} excedentes del día cargados")
                
        except Exception as e:
            print(f"❌ Error cargando excedentes: {e}")
            QMessageBox.warning(self, "Error", f"No se pudieron cargar los excedentes: {e}")
    
    def cargar_inventario_acumulado(self):
        """Carga el inventario de excedentes acumulados"""
        try:
            # Datos simulados para pruebas
            inventario_simulado = [
                {
                    'id': 1,
                    'nombre': 'Empanada de Carne',
                    'cantidad_disponible': 25,
                    'unidad_venta': 'unidad',
                    'precio_venta': 1.50
                },
                {
                    'id': 2,
                    'nombre': 'Torta de Chocolate',
                    'cantidad_disponible': 3,
                    'unidad_venta': 'unidad',
                    'precio_venta': 25.00
                },
                {
                    'id': 3,
                    'nombre': 'Pan Francés',
                    'cantidad_disponible': 15,
                    'unidad_venta': 'unidad',
                    'precio_venta': 0.80
                },
                {
                    'id': 4,
                    'nombre': 'Galletas de Avena',
                    'cantidad_disponible': 8,
                    'unidad_venta': 'ración',
                    'precio_venta': 2.00
                },
                {
                    'id': 5,
                    'nombre': 'Jugo Natural',
                    'cantidad_disponible': 10,
                    'unidad_venta': 'vaso',
                    'precio_venta': 3.50
                }
            ]
            
            if hasattr(self, 'inventario_table'):
                self.inventario_table.setRowCount(len(inventario_simulado))
                
                for i, item in enumerate(inventario_simulado):
                    # Calcular valor total
                    valor_total = item['cantidad_disponible'] * item['precio_venta']
                    
                    self.inventario_table.setItem(i, 0, QTableWidgetItem(str(item['id'])))
                    self.inventario_table.setItem(i, 1, QTableWidgetItem(item['nombre']))
                    self.inventario_table.setItem(i, 2, QTableWidgetItem(str(item['cantidad_disponible'])))
                    self.inventario_table.setItem(i, 3, QTableWidgetItem(item['unidad_venta']))
                    self.inventario_table.setItem(i, 4, QTableWidgetItem(f"${item['precio_venta']:.2f}"))
                    self.inventario_table.setItem(i, 5, QTableWidgetItem(f"${valor_total:.2f}"))
                    
                    # Botón de acción simulado
                    acciones_item = QTableWidgetItem("🔄")
                    acciones_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    acciones_item.setFlags(Qt.ItemFlag.ItemIsEnabled)
                    self.inventario_table.setItem(i, 6, acciones_item)
                    
                    # Centrar columnas numéricas
                    for col in [0, 2, 3, 4, 5, 6]:
                        item_widget = self.inventario_table.item(i, col)
                        if item_widget:
                            item_widget.setForeground(QColor(0, 0, 0))  # FIJADO: Texto negro
                            item_widget.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    
                    # Alinear la columna de producto a la izquierda
                    item_widget = self.inventario_table.item(i, 1)
                    if item_widget:
                        item_widget.setForeground(QColor(0, 0, 0))  # FIJADO: Texto negro
                        item_widget.setTextAlignment(Qt.AlignmentFlag.AlignLeft)
                    
                    # Colorear según cantidad disponible
                    cantidad = item['cantidad_disponible']
                    if cantidad > 10:
                        color = QColor(46, 204, 113, 30)  # Verde claro
                    elif cantidad > 5:
                        color = QColor(241, 196, 15, 30)  # Amarillo claro
                    else:
                        color = QColor(230, 126, 34, 30)  # Naranja claro
                    
                    for col in range(6):
                        cell_item = self.inventario_table.item(i, col)
                        if cell_item:
                            cell_item.setBackground(color)
                
                print(f"✅ {len(inventario_simulado)} items de inventario cargados")
                
        except Exception as e:
            print(f"❌ Error cargando inventario: {e}")
            QMessageBox.warning(self, "Error", f"No se pudo cargar el inventario: {e}")
    
    def calcular_totales(self):
        """Calcula los totales de excedentes"""
        try:
            # Datos simulados
            inventario_simulado = [
                {'cantidad_disponible': 25, 'precio_venta': 1.50},
                {'cantidad_disponible': 3, 'precio_venta': 25.00},
                {'cantidad_disponible': 15, 'precio_venta': 0.80},
                {'cantidad_disponible': 8, 'precio_venta': 2.00},
                {'cantidad_disponible': 10, 'precio_venta': 3.50}
            ]
            
            total_unidades = sum(item['cantidad_disponible'] for item in inventario_simulado)
            total_valor = sum(item['cantidad_disponible'] * item['precio_venta'] for item in inventario_simulado)
            
            if hasattr(self, 'total_excedentes_label'):
                self.total_excedentes_label.setText(
                    f"📊 Total: {total_unidades} unidades"
                )
            
            if hasattr(self, 'valor_total_label'):
                self.valor_total_label.setText(
                    f"💰 Valor: ${total_valor:.2f}"
                )
                
        except Exception as e:
            print(f"❌ Error calculando totales: {e}")
            QMessageBox.warning(self, "Error", f"No se pudieron calcular los totales: {e}")
    
    def on_inventario_selected(self):
        """Cuando se selecciona un item en el inventario"""
        if hasattr(self, 'inventario_table'):
            selected_row = self.inventario_table.currentRow()
            if selected_row >= 0:
                # Habilitar botones
                if hasattr(self, 'usar_btn'):
                    self.usar_btn.setEnabled(True)
                if hasattr(self, 'descartar_btn'):
                    self.descartar_btn.setEnabled(True)
                if hasattr(self, 'transferir_btn'):
                    self.transferir_btn.setEnabled(True)
            else:
                # Deshabilitar botones si no hay selección
                if hasattr(self, 'usar_btn'):
                    self.usar_btn.setEnabled(False)
                if hasattr(self, 'descartar_btn'):
                    self.descartar_btn.setEnabled(False)
                if hasattr(self, 'transferir_btn'):
                    self.transferir_btn.setEnabled(False)
    
    def calcular_excedentes(self):
        """Calcula los excedentes del día manualmente"""
        try:
            # Simular cálculo de excedentes
            print("🧮 Calculando excedentes del día...")
            
            # Mostrar diálogo de progreso simulado
            QMessageBox.information(self, "Éxito", 
                f"✅ Excedentes calculados correctamente\n\n"
                f"Se generaron 5 registros de excedentes\n"
                f"Total de excedentes del día: 37 unidades\n"
                f"Valor total: $45.50")
            
            # Actualizar datos
            self.cargar_todos_datos()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudieron calcular los excedentes:\n{str(e)}")
    
    def usar_excedente(self):
        """Usa excedentes del inventario"""
        if hasattr(self, 'inventario_table'):
            selected_row = self.inventario_table.currentRow()
            if selected_row < 0:
                QMessageBox.warning(self, "Advertencia", "Selecciona un producto del inventario")
                return
            
            try:
                # Obtener datos del producto seleccionado
                producto_id = int(self.inventario_table.item(selected_row, 0).text())
                producto_nombre = self.inventario_table.item(selected_row, 1).text()
                disponible = int(self.inventario_table.item(selected_row, 2).text())
                
                if disponible <= 0:
                    QMessageBox.warning(self, "Sin stock", "No hay excedentes disponibles para este producto.")
                    return
                
                # Mostrar diálogo para usar excedente
                dialog = UsarExcedenteDialog(self, producto_id, producto_nombre, disponible)
                
                if dialog.exec():
                    data = dialog.get_data()
                    
                    if not data['motivo']:
                        QMessageBox.warning(self, "Advertencia", "Debe especificar un motivo para el uso.")
                        return
                    
                    # Simular uso de excedentes
                    print(f"🔄 Usando {data['cantidad']} excedentes de {producto_nombre}")
                    print(f"   Motivo: {data['motivo']}")
                    
                    # Mostrar mensaje de éxito
                    QMessageBox.information(self, "Éxito",
                        f"✅ Se usaron {data['cantidad']} excedentes de {producto_nombre}\n\n"
                        f"<b>Motivo:</b> {data['motivo']}\n"
                        f"<b>Nuevo disponible:</b> {disponible - data['cantidad']} unidades")
                    
                    # Actualizar datos
                    self.cargar_todos_datos()
                    
            except Exception as e:
                QMessageBox.critical(self, "Error", f"No se pudo usar el excedente:\n{str(e)}")
    
    def descartar_excedente(self):
        """Descarta excedentes (pérdida)"""
        if hasattr(self, 'inventario_table'):
            selected_row = self.inventario_table.currentRow()
            if selected_row < 0:
                QMessageBox.warning(self, "Advertencia", "Selecciona un producto del inventario")
                return
            
            try:
                # Obtener datos del producto seleccionado
                producto_id = int(self.inventario_table.item(selected_row, 0).text())
                producto_nombre = self.inventario_table.item(selected_row, 1).text()
                disponible = int(self.inventario_table.item(selected_row, 2).text())
                
                if disponible <= 0:
                    QMessageBox.warning(self, "Sin stock", "No hay excedentes disponibles para descartar.")
                    return
                
                # Diálogo para cantidad a descartar
                cantidad, ok = QInputDialog.getInt(
                    self, "Descartar Excedentes",
                    f"Cantidad a descartar de {producto_nombre} (disponible: {disponible}):",
                    min=1, max=disponible, value=1, step=1
                )
                
                if ok and cantidad > 0:
                    # Diálogo para motivo
                    motivo, ok2 = QInputDialog.getText(
                        self, "Motivo del descarte",
                        "Motivo del descarte (ej: Vencimiento, daño, etc.):",
                        text="Vencimiento"
                    )
                    
                    if ok2 and motivo.strip():
                        # Confirmar descarte
                        reply = QMessageBox.question(
                            self, 'Confirmar Descartar',
                            f'¿Está seguro de descartar {cantidad} excedentes de "{producto_nombre}"?\n\n'
                            f'<b>Motivo:</b> {motivo}\n\n'
                            'Esta acción no se puede deshacer.',
                            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                            QMessageBox.StandardButton.No
                        )
                        
                        if reply == QMessageBox.StandardButton.Yes:
                            # Simular descarte de excedentes
                            print(f"🗑️ Descartando {cantidad} excedentes de {producto_nombre}")
                            print(f"   Motivo: {motivo}")
                            
                            QMessageBox.information(self, "Éxito",
                                f"✅ Se descartaron {cantidad} excedentes de {producto_nombre}\n\n"
                                f"<b>Motivo:</b> {motivo}\n"
                                f"<b>Nuevo disponible:</b> {disponible - cantidad} unidades")
                            
                            # Actualizar datos
                            self.cargar_todos_datos()
                    
            except Exception as e:
                QMessageBox.critical(self, "Error", f"No se pudo descartar el excedente:\n{str(e)}")
    
    def transferir_excedente(self):
        """Transfiere excedentes entre productos"""
        try:
            QMessageBox.information(self, "🚧 En desarrollo",
                "La funcionalidad de transferencia de excedentes está actualmente en desarrollo.\n\n"
                "Próximamente podrás transferir excedentes entre diferentes productos\n"
                "o ubicaciones dentro del inventario.\n\n"
                "<b>Fecha estimada de implementación:</b> Próxima actualización")
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo acceder a la transferencia:\n{str(e)}")
    
    def setup_windows_styles(self):
        """Configura estilos adicionales Windows estándar"""
        # Estilo para grupos
        group_style = """
            QGroupBox {
                font-weight: bold;
                font-size: 12px;
                border: 1px solid #bdc3c7;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 15px;
                background-color: #f9f9f9;
                color: #000000;  /* FIJADO: Texto negro */
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 8px 0 8px;
                color: #000000;  /* FIJADO: Texto negro */
            }
        """
        
        self.setStyleSheet(group_style)
        
        # Configurar fuente global
        font = QFont("Segoe UI", 9)
        self.setFont(font)
    
    def apply_global_styles(self):
        """Aplica estilos CSS globales para Windows estándar"""
        # Estilos para botones
        button_style = """
            QPushButton {
                min-height: 28px;
                min-width: 80px;
                padding: 4px 12px;
                font-size: 11px;
                border-radius: 4px;
                border: 1px solid #bdc3c7;
                background-color: #f0f0f0;
                color: #000000;  /* FIJADO: Texto negro */
            }
            QPushButton:hover {
                background-color: #e0e0e0;
                border-color: #3498db;
                color: #000000;  /* FIJADO: Texto negro en hover */
            }
            QPushButton:pressed {
                background-color: #d0d0d0;
                color: #000000;  /* FIJADO: Texto negro cuando presionado */
            }
        """
        
        # Estilos para campos de formulario
        field_style = """
            QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
                min-height: 28px;
                padding: 4px 8px;
                font-size: 11px;
                border: 1px solid #bdc3c7;
                border-radius: 4px;
                background-color: white;
                color: #000000;  /* FIJADO: Texto negro */
            }
            QLineEdit:hover, QComboBox:hover, QSpinBox:hover, QDoubleSpinBox:hover {
                border-color: #3498db;
            }
        """
        
        # Estilos para etiquetas
        label_style = """
            QLabel {
                font-size: 11px;
                font-weight: 500;
                color: #000000;  /* FIJADO: Texto negro */
                min-height: 22px;
            }
            QLabel[fieldLabel="true"] {
                font-weight: 600;
                color: #000000;  /* FIJADO: Texto negro */
            }
        """
        
        # Aplicar estilos
        self.setStyleSheet(button_style + field_style + label_style)
    
    def setup_responsive_design(self):
        """Configura el diseño responsivo"""
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
    
    def resizeEvent(self, event):
        """Maneja el redimensionamiento de la ventana"""
        super().resizeEvent(event)
        
        # Ajustar el splitter cuando cambia el tamaño
        if hasattr(self, 'splitter'):
            height = self.height()
            # Mantener proporción 40%/60% aproximadamente
            top_size = max(250, int(height * 0.40))
            bottom_size = max(350, int(height * 0.60))
            self.splitter.setSizes([top_size, bottom_size])