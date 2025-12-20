# modules/catalogos_ui.py - VERSIÓN CORREGIDA - SOLO DATOS REALES
import os
import traceback
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTabWidget,
    QTableWidget, QTableWidgetItem, QPushButton, QLabel,
    QLineEdit, QComboBox, QDoubleSpinBox, QTextEdit,
    QMessageBox, QHeaderView, QFormLayout, QGroupBox,
    QSpinBox, QFrame, QScrollArea, QSplitter, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QPalette, QColor
from PyQt6 import uic

class CatalogosWidget(QWidget):
    def __init__(self, db_manager=None):
        super().__init__()
        
        # Inicializar managers
        try:
            from modules.catalogos import CatalogoManager
            self.catalogo_manager = CatalogoManager()
            print("✅ Manager de catálogos inicializado")
        except Exception as e:
            print(f"❌ Error inicializando catalogo_manager: {e}")
            self.catalogo_manager = None
        
        # Cargar interfaz desde archivo .ui
        ui_path = os.path.join("ui", "catalogos.ui")
        if os.path.exists(ui_path):
            try:
                uic.loadUi(ui_path, self)
                self.setup_ui_loaded()
                print(f"✅ Interfaz cargada desde: {ui_path}")
            except Exception as e:
                print(f"⚠️ Error cargando UI: {e}")
                self.create_ui_programmatically()
        else:
            # Si no existe el .ui, crear interfaz programáticamente
            print("🛠️ Creando interfaz programáticamente...")
            self.create_ui_programmatically()
        
        # Configurar conexiones
        self.connect_signals()
        
        # Cargar datos iniciales
        self.load_initial_data()
        
        # Configurar estilos
        self.setup_styles()
        
        # Configurar diseño responsivo
        self.setup_responsive_design()
    
    def setup_responsive_design(self):
        """Configura el diseño responsivo para todos los widgets"""
        # Configurar política de tamaño del widget principal
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
    
    def setup_ui_loaded(self):
        """Configurar interfaz cuando se carga desde .ui"""
        # Configurar tablas si existen
        if hasattr(self, 'ingredientes_table'):
            self.setup_table_ingredientes()
        if hasattr(self, 'productos_table'):
            self.setup_table_productos()
        
        # Aplicar diseño responsivo a los widgets cargados desde .ui
        self.apply_responsive_design_to_ui()
    
    def apply_responsive_design_to_ui(self):
        """Aplica diseño responsivo a widgets cargados desde .ui"""
        # Lista de todos los widgets a los que aplicar diseño responsivo
        widgets_to_style = []
        
        # Buscar y agregar widgets por nombre/patrón
        for attr_name in dir(self):
            if not attr_name.startswith('_'):
                widget = getattr(self, attr_name)
                if isinstance(widget, (QLineEdit, QComboBox, QDoubleSpinBox, QSpinBox)):
                    widgets_to_style.append(widget)
                elif isinstance(widget, QPushButton):
                    widgets_to_style.append(widget)
                elif isinstance(widget, QTextEdit):
                    widgets_to_style.append(widget)
                elif isinstance(widget, QLabel):
                    # Aplicar estilo a etiquetas que probablemente sean de formularios
                    if widget.text() and ":" in widget.text():  # Etiquetas como "Nombre:", "Precio:"
                        widgets_to_style.append(widget)
        
        # Aplicar estilos responsivos
        for widget in widgets_to_style:
            if isinstance(widget, (QLineEdit, QComboBox, QDoubleSpinBox, QSpinBox)):
                widget.setMinimumHeight(28)  # Reducido de 35px a 28px (estándar Windows)
                widget.setMaximumHeight(32)
                widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            elif isinstance(widget, QPushButton):
                widget.setMinimumHeight(30)  # Reducido de 40px a 30px
                widget.setMaximumHeight(32)
                widget.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
                widget.setMinimumWidth(80)  # Ancho mínimo estándar
            elif isinstance(widget, QTextEdit):
                widget.setMinimumHeight(60)
                widget.setMaximumHeight(100)
                widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            elif isinstance(widget, QLabel):
                # Hacer las etiquetas más visibles
                widget.setStyleSheet("""
                    QLabel {
                        font-size: 11px;
                        font-weight: 500;
                        color: #000000;  /* FIJADO: Texto negro */
                        min-height: 22px;
                    }
                """)
    
    def create_ui_programmatically(self):
        """Crea la interfaz programáticamente si no existe el .ui"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)  # Reducido de 15px
        main_layout.setSpacing(10)  # Reducido de 15px
        
        # Título
        title_label = QLabel("⚙️ GESTIÓN DE CATÁLOGOS")
        title_label.setStyleSheet("""
            QLabel {
                font-size: 16px;  # Reducido de 18px
                font-weight: bold;
                color: #000000;  /* FIJADO: Texto negro */
                padding: 8px;  # Reducido de 10px
                background-color: #ecf0f1;
                border-radius: 4px;
                text-align: center;
            }
        """)
        title_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        title_label.setMinimumHeight(40)
        main_layout.addWidget(title_label)
        
        # Widget de pestañas
        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #bdc3c7;
                border-radius: 4px;
                background-color: white;
            }
            QTabBar::tab {
                background-color: #ecf0f1;
                color: #000000;  /* FIJADO: Texto negro */
                padding: 6px 12px;  # Reducido de 8px 16px
                margin-right: 2px;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                font-weight: 500;  # Cambiado de bold a 500
                font-size: 11px;
                min-height: 26px;
            }
            QTabBar::tab:selected {
                background-color: #3498db;
                color: white;  /* Texto blanco cuando está seleccionado */
            }
            QTabBar::tab:hover:!selected {
                background-color: #bdc3c7;
            }
        """)
        
        # Pestaña 1: Ingredientes
        self.ingredientes_tab = QWidget()
        self.setup_ingredientes_tab_programmatically()
        self.tab_widget.addTab(self.ingredientes_tab, "📦 Ingredientes")
        
        # Pestaña 2: Productos
        self.productos_tab = QWidget()
        self.setup_productos_tab_programmatically()
        self.tab_widget.addTab(self.productos_tab, "🍽️ Productos")
        
        main_layout.addWidget(self.tab_widget, 1)
    
    def setup_ingredientes_tab_programmatically(self):
        """Configura la pestaña de ingredientes programáticamente"""
        # Layout principal con Splitter para mejor distribución
        main_layout = QVBoxLayout(self.ingredientes_tab)
        main_layout.setContentsMargins(8, 8, 8, 8)  # Reducido de 10px
        main_layout.setSpacing(8)  # Reducido de 10px
        
        # Splitter horizontal para dividir formulario y tabla
        splitter = QSplitter(Qt.Orientation.Vertical)
        
        # --- FORMULARIO (30% del espacio) ---
        form_container = QWidget()
        form_layout = QVBoxLayout(form_container)
        form_layout.setContentsMargins(4, 4, 4, 4)  # Reducido de 5px
        form_layout.setSpacing(8)  # Reducido de 10px
        
        form_group = QGroupBox("Agregar/Editar Ingrediente")
        form_group.setStyleSheet("""
            QGroupBox {
                font-weight: 500;  # Cambiado de bold a 500
                font-size: 12px;  # Reducido de 13px
                color: #000000;  /* FIJADO: Texto negro */
                border: 1px solid #3498db;  # Reducido de 2px
                border-radius: 5px;  # Reducido de 8px
                margin-top: 8px;
                padding-top: 8px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top center;
                padding: 0 8px;  # Reducido de 10px
                background-color: #3498db;
                color: white;
                border-radius: 3px;  # Reducido de 4px
            }
        """)
        form_group.setMaximumHeight(350)  # Reducido de 450px
        
        form_inner_layout = QFormLayout()
        form_inner_layout.setSpacing(8)  # Reducido de 15px
        form_inner_layout.setContentsMargins(10, 10, 10, 10)  # Reducido de 15px
        
        # Estilo para etiquetas de formulario
        label_style = """
            QLabel {
                font-size: 11px;
                font-weight: 500;
                color: #000000;  /* FIJADO: Texto negro */
                min-height: 22px;
            }
        """
        
        # Nombre
        nombre_label = QLabel("Nombre:")
        nombre_label.setStyleSheet(label_style)
        self.ing_nombre_input = QLineEdit()
        self.ing_nombre_input.setPlaceholderText("Ej: Harina de Trigo")
        self.ing_nombre_input.setMinimumHeight(28)
        self.ing_nombre_input.setMaximumHeight(32)
        self.ing_nombre_input.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.ing_nombre_input.setStyleSheet("""
            QLineEdit {
                padding: 4px 8px;
                border: 1px solid #bdc3c7;
                border-radius: 3px;
                font-size: 12px;
                color: #000000;  /* FIJADO: Texto negro */
            }
        """)
        
        # Unidad de medida
        unidad_label = QLabel("Unidad de medida:")
        unidad_label.setStyleSheet(label_style)
        self.ing_unidad_combo = QComboBox()
        self.ing_unidad_combo.setMinimumHeight(28)
        self.ing_unidad_combo.setMaximumHeight(32)
        self.ing_unidad_combo.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.ing_unidad_combo.setStyleSheet("""
            QComboBox {
                padding: 4px 8px;
                border: 1px solid #bdc3c7;
                border-radius: 3px;
                font-size: 12px;
                color: #000000;  /* FIJADO: Texto negro */
            }
        """)
        
        # Stock mínimo
        stock_label = QLabel("Stock mínimo:")
        stock_label.setStyleSheet(label_style)
        self.ing_stock_min_spin = QDoubleSpinBox()
        self.ing_stock_min_spin.setRange(0, 10000)
        self.ing_stock_min_spin.setSuffix(" unidades")
        self.ing_stock_min_spin.setValue(10)
        self.ing_stock_min_spin.setMinimumHeight(28)
        self.ing_stock_min_spin.setMaximumHeight(32)
        self.ing_stock_min_spin.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.ing_stock_min_spin.setStyleSheet("""
            QDoubleSpinBox {
                padding: 4px 8px;
                border: 1px solid #bdc3c7;
                border-radius: 3px;
                font-size: 12px;
                color: #000000;  /* FIJADO: Texto negro */
            }
        """)
        
        # Notas
        notas_label = QLabel("Notas:")
        notas_label.setStyleSheet(label_style)
        self.ing_notas_text = QTextEdit()
        self.ing_notas_text.setMinimumHeight(60)
        self.ing_notas_text.setMaximumHeight(80)
        self.ing_notas_text.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.ing_notas_text.setPlaceholderText("Notas adicionales...")
        self.ing_notas_text.setStyleSheet("""
            QTextEdit {
                padding: 4px 8px;
                border: 1px solid #bdc3c7;
                border-radius: 3px;
                font-size: 12px;
                color: #000000;  /* FIJADO: Texto negro */
            }
        """)
        
        form_inner_layout.addRow(nombre_label, self.ing_nombre_input)
        form_inner_layout.addRow(unidad_label, self.ing_unidad_combo)
        form_inner_layout.addRow(stock_label, self.ing_stock_min_spin)
        form_inner_layout.addRow(notas_label, self.ing_notas_text)
        
        # Botones del formulario
        button_layout = QHBoxLayout()
        button_layout.setSpacing(8)  # Reducido de 15px
        
        self.ing_agregar_btn = QPushButton("➕ Agregar")
        self.ing_agregar_btn.setObjectName("btn_agregar")
        self.ing_agregar_btn.setMinimumHeight(30)
        self.ing_agregar_btn.setMaximumHeight(32)
        self.ing_agregar_btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.ing_agregar_btn.setMinimumWidth(80)
        
        self.ing_limpiar_btn = QPushButton("🗑️ Limpiar")
        self.ing_limpiar_btn.setMinimumHeight(30)
        self.ing_limpiar_btn.setMaximumHeight(32)
        self.ing_limpiar_btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.ing_limpiar_btn.setMinimumWidth(80)
        
        self.ing_actualizar_btn = QPushButton("🔄 Actualizar")
        self.ing_actualizar_btn.setMinimumHeight(30)
        self.ing_actualizar_btn.setMaximumHeight(32)
        self.ing_actualizar_btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.ing_actualizar_btn.setMinimumWidth(80)
        
        button_layout.addWidget(self.ing_agregar_btn)
        button_layout.addWidget(self.ing_limpiar_btn)
        button_layout.addStretch()
        button_layout.addWidget(self.ing_actualizar_btn)
        
        form_inner_layout.addRow(button_layout)
        form_group.setLayout(form_inner_layout)
        form_layout.addWidget(form_group)
        
        splitter.addWidget(form_container)
        
        # --- TABLA (70% del espacio) ---
        table_container = QWidget()
        table_layout = QVBoxLayout(table_container)
        table_layout.setContentsMargins(4, 4, 4, 4)  # Reducido de 5px
        
        table_group = QGroupBox("Lista de Ingredientes")
        table_group.setStyleSheet("""
            QGroupBox {
                font-weight: 500;  # Cambiado de bold a 500
                font-size: 12px;  # Reducido de 13px
                color: #000000;  /* FIJADO: Texto negro */
                border: 1px solid #3498db;  # Reducido de 2px
                border-radius: 5px;  # Reducido de 8px
                margin-top: 8px;
                padding-top: 8px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top center;
                padding: 0 8px;  # Reducido de 10px
                background-color: #3498db;
                color: white;
                border-radius: 3px;  # Reducido de 4px
            }
        """)
        
        table_inner_layout = QVBoxLayout()
        table_inner_layout.setContentsMargins(4, 4, 4, 4)  # Reducido de 5px
        
        # Tabla de ingredientes
        self.ingredientes_table = QTableWidget()
        self.ingredientes_table.setColumnCount(6)
        self.ingredientes_table.setHorizontalHeaderLabels([
            "ID", "Nombre", "Unidad", "Stock Mín", "Notas", "Estado"
        ])
        
        # Configurar tabla
        self.setup_table_ingredientes()
        
        table_inner_layout.addWidget(self.ingredientes_table, 1)
        table_group.setLayout(table_inner_layout)
        table_layout.addWidget(table_group, 1)
        
        splitter.addWidget(table_container)
        
        # Configurar proporciones del splitter (30% formulario, 70% tabla)
        splitter.setSizes([250, 750])  # Reducido de [300, 700]
        
        main_layout.addWidget(splitter, 1)
    
    def setup_productos_tab_programmatically(self):
        """Configura la pestaña de productos programáticamente"""
        # Layout principal con Splitter
        main_layout = QVBoxLayout(self.productos_tab)
        main_layout.setContentsMargins(8, 8, 8, 8)  # Reducido de 10px
        main_layout.setSpacing(8)  # Reducido de 10px
        
        # Splitter horizontal
        splitter = QSplitter(Qt.Orientation.Vertical)
        
        # --- FORMULARIO (30% del espacio) ---
        form_container = QWidget()
        form_layout = QVBoxLayout(form_container)
        form_layout.setContentsMargins(4, 4, 4, 4)  # Reducido de 5px
        form_layout.setSpacing(8)  # Reducido de 10px
        
        form_group = QGroupBox("Agregar/Editar Producto")
        form_group.setStyleSheet("""
            QGroupBox {
                font-weight: 500;  # Cambiado de bold a 500
                font-size: 12px;  # Reducido de 13px
                color: #000000;  /* FIJADO: Texto negro */
                border: 1px solid #3498db;  # Reducido de 2px
                border-radius: 5px;  # Reducido de 8px
                margin-top: 8px;
                padding-top: 8px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top center;
                padding: 0 8px;  # Reducido de 10px
                background-color: #3498db;
                color: white;
                border-radius: 3px;  # Reducido de 4px
            }
        """)
        form_group.setMaximumHeight(350)  # Reducido de 450px
        
        form_inner_layout = QFormLayout()
        form_inner_layout.setSpacing(8)  # Reducido de 15px
        form_inner_layout.setContentsMargins(10, 10, 10, 10)  # Reducido de 15px
        
        # Estilo para etiquetas de formulario
        label_style = """
            QLabel {
                font-size: 11px;
                font-weight: 500;
                color: #000000;  /* FIJADO: Texto negro */
                min-height: 22px;
            }
        """
        
        # Nombre
        nombre_label = QLabel("Nombre:")
        nombre_label.setStyleSheet(label_style)
        self.prod_nombre_input = QLineEdit()
        self.prod_nombre_input.setPlaceholderText("Ej: Empanada de Carne")
        self.prod_nombre_input.setMinimumHeight(28)
        self.prod_nombre_input.setMaximumHeight(32)
        self.prod_nombre_input.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.prod_nombre_input.setStyleSheet("""
            QLineEdit {
                padding: 4px 8px;
                border: 1px solid #bdc3c7;
                border-radius: 3px;
                font-size: 12px;
                color: #000000;  /* FIJADO: Texto negro */
            }
        """)
        
        # Precio
        precio_label = QLabel("Precio:")
        precio_label.setStyleSheet(label_style)
        self.prod_precio_spin = QDoubleSpinBox()
        self.prod_precio_spin.setRange(0, 10000)
        self.prod_precio_spin.setPrefix("$ ")
        self.prod_precio_spin.setDecimals(2)
        self.prod_precio_spin.setValue(0)
        self.prod_precio_spin.setMinimumHeight(28)
        self.prod_precio_spin.setMaximumHeight(32)
        self.prod_precio_spin.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.prod_precio_spin.setStyleSheet("""
            QDoubleSpinBox {
                padding: 4px 8px;
                border: 1px solid #bdc3c7;
                border-radius: 3px;
                font-size: 12px;
                color: #000000;  /* FIJADO: Texto negro */
            }
        """)
        
        # Unidad de venta
        unidad_label = QLabel("Unidad de venta:")
        unidad_label.setStyleSheet(label_style)
        self.prod_unidad_combo = QComboBox()
        self.prod_unidad_combo.setMinimumHeight(28)
        self.prod_unidad_combo.setMaximumHeight(32)
        self.prod_unidad_combo.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.prod_unidad_combo.setStyleSheet("""
            QComboBox {
                padding: 4px 8px;
                border: 1px solid #bdc3c7;
                border-radius: 3px;
                font-size: 12px;
                color: #000000;  /* FIJADO: Texto negro */
            }
        """)
        
        # Descripción
        desc_label = QLabel("Descripción:")
        desc_label.setStyleSheet(label_style)
        self.prod_desc_text = QTextEdit()
        self.prod_desc_text.setMinimumHeight(60)
        self.prod_desc_text.setMaximumHeight(80)
        self.prod_desc_text.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.prod_desc_text.setPlaceholderText("Descripción del producto...")
        self.prod_desc_text.setStyleSheet("""
            QTextEdit {
                padding: 4px 8px;
                border: 1px solid #bdc3c7;
                border-radius: 3px;
                font-size: 12px;
                color: #000000;  /* FIJADO: Texto negro */
            }
        """)
        
        form_inner_layout.addRow(nombre_label, self.prod_nombre_input)
        form_inner_layout.addRow(precio_label, self.prod_precio_spin)
        form_inner_layout.addRow(unidad_label, self.prod_unidad_combo)
        form_inner_layout.addRow(desc_label, self.prod_desc_text)
        
        # Botones del formulario
        button_layout = QHBoxLayout()
        button_layout.setSpacing(8)  # Reducido de 15px
        
        self.prod_agregar_btn = QPushButton("➕ Agregar")
        self.prod_agregar_btn.setObjectName("btn_agregar")
        self.prod_agregar_btn.setMinimumHeight(30)
        self.prod_agregar_btn.setMaximumHeight(32)
        self.prod_agregar_btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.prod_agregar_btn.setMinimumWidth(80)
        
        self.prod_limpiar_btn = QPushButton("🗑️ Limpiar")
        self.prod_limpiar_btn.setMinimumHeight(30)
        self.prod_limpiar_btn.setMaximumHeight(32)
        self.prod_limpiar_btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.prod_limpiar_btn.setMinimumWidth(80)
        
        self.prod_actualizar_btn = QPushButton("🔄 Actualizar")
        self.prod_actualizar_btn.setMinimumHeight(30)
        self.prod_actualizar_btn.setMaximumHeight(32)
        self.prod_actualizar_btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.prod_actualizar_btn.setMinimumWidth(80)
        
        button_layout.addWidget(self.prod_agregar_btn)
        button_layout.addWidget(self.prod_limpiar_btn)
        button_layout.addStretch()
        button_layout.addWidget(self.prod_actualizar_btn)
        
        form_inner_layout.addRow(button_layout)
        form_group.setLayout(form_inner_layout)
        form_layout.addWidget(form_group)
        
        splitter.addWidget(form_container)
        
        # --- TABLA (70% del espacio) ---
        table_container = QWidget()
        table_layout = QVBoxLayout(table_container)
        table_layout.setContentsMargins(4, 4, 4, 4)  # Reducido de 5px
        
        table_group = QGroupBox("Lista de Productos")
        table_group.setStyleSheet("""
            QGroupBox {
                font-weight: 500;  # Cambiado de bold a 500
                font-size: 12px;  # Reducido de 13px
                color: #000000;  /* FIJADO: Texto negro */
                border: 1px solid #3498db;  # Reducido de 2px
                border-radius: 5px;  # Reducido de 8px
                margin-top: 8px;
                padding-top: 8px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top center;
                padding: 0 8px;  # Reducido de 10px
                background-color: #3498db;
                color: white;
                border-radius: 3px;  # Reducido de 4px
            }
        """)
        
        table_inner_layout = QVBoxLayout()
        table_inner_layout.setContentsMargins(4, 4, 4, 4)  # Reducido de 5px
        
        # Tabla de productos
        self.productos_table = QTableWidget()
        self.productos_table.setColumnCount(6)
        self.productos_table.setHorizontalHeaderLabels([
            "ID", "Nombre", "Precio", "Unidad", "Descripción", "Estado"
        ])
        
        # Configurar tabla
        self.setup_table_productos()
        
        table_inner_layout.addWidget(self.productos_table, 1)
        table_group.setLayout(table_inner_layout)
        table_layout.addWidget(table_group, 1)
        
        splitter.addWidget(table_container)
        
        # Configurar proporciones del splitter (30% formulario, 70% tabla)
        splitter.setSizes([250, 750])  # Reducido de [300, 700]
        
        main_layout.addWidget(splitter, 1)
    
    def setup_table_ingredientes(self):
        """Configura la tabla de ingredientes"""
        if hasattr(self, 'ingredientes_table'):
            # Configurar comportamiento de selección
            self.ingredientes_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
            self.ingredientes_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
            self.ingredientes_table.setAlternatingRowColors(True)
            self.ingredientes_table.verticalHeader().setVisible(False)
            
            # Configurar header
            header = self.ingredientes_table.horizontalHeader()
            header.setStretchLastSection(True)
            header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft)
            
            # Configurar ancho de columnas
            if self.ingredientes_table.columnCount() >= 6:
                self.ingredientes_table.setColumnWidth(0, 50)   # ID
                self.ingredientes_table.setColumnWidth(1, 200)  # Nombre
                self.ingredientes_table.setColumnWidth(2, 80)   # Unidad
                self.ingredientes_table.setColumnWidth(3, 80)   # Stock Mín
                self.ingredientes_table.setColumnWidth(4, 150)  # Notas
                self.ingredientes_table.setColumnWidth(5, 70)   # Estado
            
            # Habilitar scroll suave
            self.ingredientes_table.setVerticalScrollMode(QTableWidget.ScrollMode.ScrollPerPixel)
            self.ingredientes_table.setHorizontalScrollMode(QTableWidget.ScrollMode.ScrollPerPixel)
            
            # Estilo para la tabla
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
            
            self.ingredientes_table.setStyleSheet(table_style)
    
    def setup_table_productos(self):
        """Configura la tabla de productos con edición de precios habilitada"""
        if hasattr(self, 'productos_table'):
            # Configurar comportamiento de selección
            self.productos_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
            self.productos_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
            self.productos_table.setAlternatingRowColors(True)
            self.productos_table.verticalHeader().setVisible(False)
            
            # Configurar header
            header = self.productos_table.horizontalHeader()
            header.setStretchLastSection(True)
            header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft)
            
            # Configurar ancho de columnas
            if self.productos_table.columnCount() >= 6:
                self.productos_table.setColumnWidth(0, 50)   # ID
                self.productos_table.setColumnWidth(1, 200)  # Nombre
                self.productos_table.setColumnWidth(2, 80)   # Precio
                self.productos_table.setColumnWidth(3, 80)   # Unidad
                self.productos_table.setColumnWidth(4, 150)  # Descripción
                self.productos_table.setColumnWidth(5, 70)   # Estado
            
            # Habilitar scroll suave
            self.productos_table.setVerticalScrollMode(QTableWidget.ScrollMode.ScrollPerPixel)
            self.productos_table.setHorizontalScrollMode(QTableWidget.ScrollMode.ScrollPerPixel)
            
            # Estilo para la tabla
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
            
            self.productos_table.setStyleSheet(table_style)
            
            # ✅ CONEXIÓN NUEVA: Habilitar edición de precio al hacer doble clic
            self.productos_table.cellDoubleClicked.connect(self.on_producto_price_double_clicked)
    
    def connect_signals(self):
        """Conecta todas las señales y slots"""
        # Ingredientes
        if hasattr(self, 'ing_agregar_btn'):
            self.ing_agregar_btn.clicked.connect(self.agregar_ingrediente)
        if hasattr(self, 'ing_limpiar_btn'):
            self.ing_limpiar_btn.clicked.connect(self.limpiar_formulario_ingrediente)
        if hasattr(self, 'ing_actualizar_btn'):
            self.ing_actualizar_btn.clicked.connect(self.cargar_ingredientes)
        
        # Productos
        if hasattr(self, 'prod_agregar_btn'):
            self.prod_agregar_btn.clicked.connect(self.agregar_producto)
        if hasattr(self, 'prod_limpiar_btn'):
            self.prod_limpiar_btn.clicked.connect(self.limpiar_formulario_producto)
        if hasattr(self, 'prod_actualizar_btn'):
            self.prod_actualizar_btn.clicked.connect(self.cargar_productos)
        
        # Selección en tablas
        if hasattr(self, 'ingredientes_table'):
            self.ingredientes_table.itemSelectionChanged.connect(self.on_ingrediente_selected)
        if hasattr(self, 'productos_table'):
            self.productos_table.itemSelectionChanged.connect(self.on_producto_selected)
        
        # ✅ CONEXIÓN NUEVA: Manejar cambio de precio al presionar Enter
        if hasattr(self, 'productos_table'):
            self.productos_table.cellChanged.connect(self.on_producto_price_changed)
    
    def load_initial_data(self):
        """Carga los datos iniciales"""
        # Cargar unidades de medida
        self.cargar_unidades_medida()
        
        # Cargar listas
        self.cargar_ingredientes()
        self.cargar_productos()
    
    def cargar_unidades_medida(self):
        """Carga las unidades de medida REALES desde la base de datos"""
        try:
            print("🔄 Cargando unidades de medida REALES...")
            
            if not self.catalogo_manager:
                print("⚠️ No hay manager de catálogo disponible")
                return
            
            # Obtener unidades de medida REALES
            try:
                unidades = self.catalogo_manager.obtener_unidades_medida()
                if not unidades:
                    print("⚠️ No se encontraron unidades de medida en la BD")
                    return
            except Exception as e:
                print(f"⚠️ Error obteniendo unidades de medida: {e}")
                return
            
            # Unidades para ingredientes
            if hasattr(self, 'ing_unidad_combo'):
                self.ing_unidad_combo.clear()
                for unidad in unidades:
                    nombre = unidad.get('nombre', '')
                    abrev = unidad.get('abreviatura', '')
                    if nombre and abrev:
                        self.ing_unidad_combo.addItem(f"{nombre} ({abrev})", abrev)
                if self.ing_unidad_combo.count() > 0:
                    self.ing_unidad_combo.setCurrentIndex(0)
            
            # Unidades para productos
            if hasattr(self, 'prod_unidad_combo'):
                self.prod_unidad_combo.clear()
                for unidad in unidades:
                    nombre = unidad.get('nombre', '')
                    abrev = unidad.get('abreviatura', '')
                    if nombre and abrev:
                        self.prod_unidad_combo.addItem(f"{nombre} ({abrev})", abrev)
                if self.prod_unidad_combo.count() > 0:
                    self.prod_unidad_combo.setCurrentIndex(0)
                    
            print(f"✅ {len(unidades)} unidades de medida cargadas")
                    
        except Exception as e:
            print(f"Error cargando unidades: {e}")
    
    def cargar_ingredientes(self):
        """Carga la lista de ingredientes REALES desde la base de datos"""
        try:
            print("🔄 Cargando ingredientes REALES...")
            
            if not hasattr(self, 'ingredientes_table'):
                print("⚠️ No hay tabla de ingredientes")
                return
            
            # Limpiar tabla primero
            self.ingredientes_table.setRowCount(0)
            
            # Si no hay manager, la tabla se queda vacía
            if not self.catalogo_manager:
                print("⚠️ No hay manager de catálogo disponible")
                return
                
            # Obtener ingredientes REALES
            try:
                ingredientes = self.catalogo_manager.obtener_ingredientes()
                if not ingredientes:
                    print("⚠️ No se encontraron ingredientes en la base de datos")
                    return
            except Exception as e:
                print(f"⚠️ Error obteniendo ingredientes: {e}")
                return
            
            print(f"✅ {len(ingredientes)} ingredientes REALES cargados")
            
            self.ingredientes_table.setRowCount(len(ingredientes))
            
            for i, ing in enumerate(ingredientes):
                # Extraer datos según estructura de la base de datos
                ing_id = ing.get('id', 0)
                nombre = ing.get('nombre', '')
                unidad = ing.get('abreviatura', '')  # La abreviatura viene del JOIN
                stock_min = ing.get('stock_minimo', 0)
                notas = ing.get('notas', '')
                activo = ing.get('activo', 1)
                
                # Mostrar en tabla
                self.ingredientes_table.setItem(i, 0, QTableWidgetItem(str(ing_id)))
                self.ingredientes_table.setItem(i, 1, QTableWidgetItem(str(nombre)))
                self.ingredientes_table.setItem(i, 2, QTableWidgetItem(str(unidad)))
                self.ingredientes_table.setItem(i, 3, QTableWidgetItem(f"{float(stock_min):.2f}" if stock_min else "0.00"))
                self.ingredientes_table.setItem(i, 4, QTableWidgetItem(str(notas)[:50]))  # Limitar longitud
                
                # Estado
                estado_item = QTableWidgetItem('Activo' if activo else 'Inactivo')
                estado_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                
                # Color para estado
                if activo:
                    estado_item.setBackground(QColor(46, 204, 113))  # Verde
                    estado_item.setForeground(QColor(255, 255, 255))
                else:
                    estado_item.setBackground(QColor(231, 76, 60))  # Rojo
                    estado_item.setForeground(QColor(255, 255, 255))
                
                self.ingredientes_table.setItem(i, 5, estado_item)
                
                # Centrar algunas columnas
                for col in [0, 2, 3]:
                    item = self.ingredientes_table.item(i, col)
                    if item:
                        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Ajustar alto de filas
            for i in range(self.ingredientes_table.rowCount()):
                self.ingredientes_table.setRowHeight(i, 24)
            
            print("✅ Tabla de ingredientes actualizada con datos REALES")
                    
        except Exception as e:
            print(f"❌ Error cargando ingredientes: {e}")
            traceback.print_exc()
    
    def cargar_productos(self):
        """Carga la lista de productos REALES desde la base de datos"""
        try:
            print("🔄 Cargando productos REALES...")
            
            if not hasattr(self, 'productos_table'):
                print("⚠️ No hay tabla de productos")
                return
            
            # Limpiar tabla primero
            self.productos_table.setRowCount(0)
            
            if not self.catalogo_manager:
                print("⚠️ No hay manager de catálogo disponible")
                return
                
            # Obtener productos REALES
            try:
                productos = self.catalogo_manager.obtener_productos()
                if not productos:
                    print("⚠️ No se encontraron productos en la base de datos")
                    return
            except Exception as e:
                print(f"⚠️ Error obteniendo productos: {e}")
                return
            
            print(f"✅ {len(productos)} productos REALES cargados")
            
            # Desactivar señales temporalmente para evitar eventos de celda cambiada
            self.productos_table.blockSignals(True)
            self.productos_table.setRowCount(len(productos))
            
            for i, prod in enumerate(productos):
                # Extraer datos según estructura de la base de datos
                prod_id = prod.get('id', 0)
                nombre = prod.get('nombre', '')
                precio = prod.get('precio_venta', 0)
                unidad = prod.get('unidad_venta', 'unidad')
                descripcion = prod.get('descripcion', '')
                activo = prod.get('activo', 1)
                
                # Mostrar en tabla
                self.productos_table.setItem(i, 0, QTableWidgetItem(str(prod_id)))
                self.productos_table.setItem(i, 1, QTableWidgetItem(str(nombre)))
                
                # ✅ PRECIO: hacer editable
                precio_item = QTableWidgetItem(f"${float(precio):.2f}" if precio else "$0.00")
                precio_item.setData(Qt.ItemDataRole.UserRole, float(precio) if precio else 0.0)  # Guardar precio original
                self.productos_table.setItem(i, 2, precio_item)
                
                self.productos_table.setItem(i, 3, QTableWidgetItem(str(unidad)))
                self.productos_table.setItem(i, 4, QTableWidgetItem(str(descripcion)[:50]))  # Limitar longitud
                
                # Estado
                estado_item = QTableWidgetItem('Activo' if activo else 'Inactivo')
                estado_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                
                # Color para estado
                if activo:
                    estado_item.setBackground(QColor(46, 204, 113))  # Verde
                    estado_item.setForeground(QColor(255, 255, 255))
                else:
                    estado_item.setBackground(QColor(231, 76, 60))  # Rojo
                    estado_item.setForeground(QColor(255, 255, 255))
                
                self.productos_table.setItem(i, 5, estado_item)
                
                # Centrar algunas columnas
                for col in [0, 2, 3]:
                    item = self.productos_table.item(i, col)
                    if item:
                        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Ajustar alto de filas
            for i in range(self.productos_table.rowCount()):
                self.productos_table.setRowHeight(i, 24)
            
            # Reactivar señales
            self.productos_table.blockSignals(False)
            
            print("✅ Tabla de productos actualizada con datos REALES")
                    
        except Exception as e:
            print(f"❌ Error cargando productos: {e}")
            traceback.print_exc()
            self.productos_table.blockSignals(False)
    
    def on_ingrediente_selected(self):
        """Cuando se selecciona un ingrediente en la tabla"""
        if hasattr(self, 'ingredientes_table') and hasattr(self, 'ing_nombre_input'):
            selected_row = self.ingredientes_table.currentRow()
            if selected_row >= 0:
                # Verificar que los items existan antes de acceder a ellos
                if (self.ingredientes_table.item(selected_row, 1) and 
                    self.ingredientes_table.item(selected_row, 2) and 
                    self.ingredientes_table.item(selected_row, 3) and 
                    self.ingredientes_table.item(selected_row, 4)):
                    
                    # Cargar datos del ingrediente seleccionado en el formulario
                    nombre = self.ingredientes_table.item(selected_row, 1).text()
                    unidad = self.ingredientes_table.item(selected_row, 2).text()
                    stock_min = self.ingredientes_table.item(selected_row, 3).text().replace(" unidades", "")
                    notas = self.ingredientes_table.item(selected_row, 4).text()
                    
                    self.ing_nombre_input.setText(nombre)
                    try:
                        self.ing_stock_min_spin.setValue(float(stock_min))
                    except:
                        self.ing_stock_min_spin.setValue(0)
                    self.ing_notas_text.setText(notas)
                    
                    # Seleccionar unidad en combo
                    index = self.ing_unidad_combo.findText(unidad, Qt.MatchFlag.MatchContains)
                    if index >= 0:
                        self.ing_unidad_combo.setCurrentIndex(index)
                else:
                    # Si alguno de los items no existe, limpiar el formulario
                    self.limpiar_formulario_ingrediente()
    
    def on_producto_selected(self):
        """Cuando se selecciona un producto en la tabla"""
        if hasattr(self, 'productos_table') and hasattr(self, 'prod_nombre_input'):
            selected_row = self.productos_table.currentRow()
            if selected_row >= 0:
                # Verificar que los items existan antes de acceder a ellos
                if (self.productos_table.item(selected_row, 1) and 
                    self.productos_table.item(selected_row, 2) and 
                    self.productos_table.item(selected_row, 3) and 
                    self.productos_table.item(selected_row, 4)):
                    
                    # Cargar datos del producto seleccionado en el formulario
                    nombre = self.productos_table.item(selected_row, 1).text()
                    precio = self.productos_table.item(selected_row, 2).text().replace("$", "").strip()
                    unidad = self.productos_table.item(selected_row, 3).text()
                    desc = self.productos_table.item(selected_row, 4).text()
                    
                    self.prod_nombre_input.setText(nombre)
                    try:
                        self.prod_precio_spin.setValue(float(precio))
                    except:
                        self.prod_precio_spin.setValue(0)
                    self.prod_desc_text.setText(desc)
                    
                    # Seleccionar unidad en combo
                    index = self.prod_unidad_combo.findText(unidad)
                    if index >= 0:
                        self.prod_unidad_combo.setCurrentIndex(index)
                else:
                    # Si alguno de los items no existe, limpiar el formulario
                    self.limpiar_formulario_producto()
    
    # ✅ FUNCIONES NUEVAS PARA EDITAR PRECIO EN TABLA
    
    def on_producto_price_double_clicked(self, row, column):
        """Cuando se hace doble clic en la celda de precio"""
        if column == 2:  # Columna de precio
            item = self.productos_table.item(row, column)
            if item:
                # Obtener el precio sin formato
                precio_sin_formato = item.data(Qt.ItemDataRole.UserRole)
                if precio_sin_formato:
                    # Mostrar el precio sin símbolo de dólar para edición
                    item.setText(f"{precio_sin_formato:.2f}")
                    self.productos_table.editItem(item)
    
    def on_producto_price_changed(self, row, column):
        """Cuando se cambia el precio en la tabla"""
        if column != 2:  # Solo procesar cambios en columna de precio
            return
        
        try:
            item = self.productos_table.item(row, column)
            if not item:
                return
            
            # Obtener ID del producto
            id_item = self.productos_table.item(row, 0)
            if not id_item:
                return
            
            producto_id = int(id_item.text())
            nuevo_precio_texto = item.text().strip()
            
            # Limpiar el texto del precio (quitar símbolos de moneda)
            import re
            match = re.search(r'[\d\.]+', nuevo_precio_texto)
            if not match:
                # Restaurar precio anterior
                precio_anterior = item.data(Qt.ItemDataRole.UserRole)
                item.setText(f"${precio_anterior:.2f}")
                QMessageBox.warning(self, "Error", "Formato de precio inválido")
                return
            
            nuevo_precio = float(match.group())
            
            # Validar que sea un precio válido
            if nuevo_precio < 0:
                precio_anterior = item.data(Qt.ItemDataRole.UserRole)
                item.setText(f"${precio_anterior:.2f}")
                QMessageBox.warning(self, "Error", "El precio no puede ser negativo")
                return
            
            if nuevo_precio > 1000000:  # Límite máximo
                precio_anterior = item.data(Qt.ItemDataRole.UserRole)
                item.setText(f"${precio_anterior:.2f}")
                QMessageBox.warning(self, "Error", "El precio es demasiado alto")
                return
            
            # Actualizar en la base de datos
            if self.catalogo_manager:
                try:
                    self.catalogo_manager.actualizar_precio_producto(producto_id, nuevo_precio)
                    
                    # Actualizar el dato en UserRole
                    item.setData(Qt.ItemDataRole.UserRole, nuevo_precio)
                    
                    # Formatear el precio con símbolo de dólar
                    item.setText(f"${nuevo_precio:.2f}")
                    
                    # Actualizar también el formulario si este producto está seleccionado
                    if self.productos_table.currentRow() == row:
                        self.prod_precio_spin.setValue(nuevo_precio)
                    
                    print(f"✅ Precio actualizado: ID {producto_id} = ${nuevo_precio:.2f}")
                    
                except Exception as e:
                    # Restaurar precio anterior en caso de error
                    precio_anterior = item.data(Qt.ItemDataRole.UserRole)
                    item.setText(f"${precio_anterior:.2f}")
                    QMessageBox.critical(self, "Error", f"No se pudo actualizar el precio:\n{str(e)}")
            else:
                precio_anterior = item.data(Qt.ItemDataRole.UserRole)
                item.setText(f"${precio_anterior:.2f}")
                QMessageBox.critical(self, "Error", "No hay conexión a la base de datos")
                
        except Exception as e:
            print(f"❌ Error procesando cambio de precio: {e}")
            traceback.print_exc()
            # Restaurar precio anterior en caso de error general
            if item:
                precio_anterior = item.data(Qt.ItemDataRole.UserRole)
                item.setText(f"${precio_anterior:.2f}")
    
    def agregar_ingrediente(self):
        """Agrega un nuevo ingrediente a la base de datos"""
        try:
            # Obtener datos del formulario
            nombre = self.ing_nombre_input.text().strip()
            unidad_text = self.ing_unidad_combo.currentText()
            unidad = unidad_text.split('(')[-1].replace(')', '').strip() if '(' in unidad_text else unidad_text
            stock_min = self.ing_stock_min_spin.value()
            notas = self.ing_notas_text.toPlainText().strip()
            
            # Validar
            if not nombre:
                QMessageBox.warning(self, "Error", "El nombre del ingrediente es obligatorio")
                return
            
            # Validar nombre
            if len(nombre) < 2:
                QMessageBox.warning(self, "Error", "El nombre debe tener al menos 2 caracteres")
                return
            
            # Validar stock mínimo
            if stock_min < 0:
                QMessageBox.warning(self, "Error", "El stock mínimo no puede ser negativo")
                return
            
            if not self.catalogo_manager:
                QMessageBox.warning(self, "Error", "No hay conexión a la base de datos")
                return
            
            # Agregar ingrediente a la base de datos
            try:
                # Obtener ID de la unidad de medida
                unidades = self.catalogo_manager.obtener_unidades_medida()
                unidad_id = None
                for u in unidades:
                    if u.get('abreviatura') == unidad or u.get('nombre') == unidad:
                        unidad_id = u.get('id')
                        break
                
                if not unidad_id:
                    QMessageBox.warning(self, "Error", f"Unidad de medida '{unidad}' no encontrada")
                    return
                
                # Llamar al método del catalogo_manager
                nuevo_id = self.catalogo_manager.agregar_ingrediente(
                    nombre=nombre,
                    unidad_medida_id=unidad_id,
                    stock_minimo=stock_min,
                    notas=notas
                )
                
                print(f"✅ Ingrediente agregado con ID: {nuevo_id}")
                
            except Exception as e:
                QMessageBox.critical(self, "Error", f"No se pudo agregar el ingrediente:\n{str(e)}")
                return
            
            # Mostrar mensaje de éxito
            QMessageBox.information(self, "Éxito", f"Ingrediente '{nombre}' agregado correctamente")
            
            # Limpiar formulario y actualizar lista
            self.limpiar_formulario_ingrediente()
            self.cargar_ingredientes()  # Recargar para mostrar el nuevo ingrediente
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo agregar el ingrediente:\n{str(e)}")
    
    def agregar_producto(self):
        """Agrega un nuevo producto a la base de datos"""
        try:
            # Obtener datos del formulario
            nombre = self.prod_nombre_input.text().strip()
            precio = self.prod_precio_spin.value()
            unidad_text = self.prod_unidad_combo.currentText()
            unidad = unidad_text.split('(')[-1].replace(')', '').strip() if '(' in unidad_text else unidad_text
            descripcion = self.prod_desc_text.toPlainText().strip()
            
            # Validar
            if not nombre:
                QMessageBox.warning(self, "Error", "El nombre del producto es obligatorio")
                return
            
            # Validar precio
            if precio <= 0:
                QMessageBox.warning(self, "Error", "El precio debe ser mayor a 0")
                return
            
            # Validar nombre
            if len(nombre) < 2:
                QMessageBox.warning(self, "Error", "El nombre debe tener al menos 2 caracteres")
                return
            
            if not self.catalogo_manager:
                QMessageBox.warning(self, "Error", "No hay conexión a la base de datos")
                return
            
            # Agregar producto a la base de datos
            try:
                # Llamar al método del catalogo_manager
                nuevo_id = self.catalogo_manager.agregar_producto(
                    nombre=nombre,
                    precio_venta=precio,
                    unidad_venta=unidad,
                    descripcion=descripcion
                )
                
                print(f"✅ Producto agregado con ID: {nuevo_id}")
                
            except Exception as e:
                QMessageBox.critical(self, "Error", f"No se pudo agregar el producto:\n{str(e)}")
                return
            
            # Mostrar mensaje de éxito
            QMessageBox.information(self, "Éxito", f"Producto '{nombre}' agregado correctamente")
            
            # Limpiar formulario y actualizar lista
            self.limpiar_formulario_producto()
            self.cargar_productos()  # Recargar para mostrar el nuevo producto
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo agregar el producto:\n{str(e)}")
    
    def limpiar_formulario_ingrediente(self):
        """Limpia el formulario de ingrediente"""
        if hasattr(self, 'ing_nombre_input'):
            self.ing_nombre_input.clear()
            self.ing_stock_min_spin.setValue(10.0)
            self.ing_notas_text.clear()
            if hasattr(self, 'ing_unidad_combo'):
                self.ing_unidad_combo.setCurrentIndex(0)
            
            # Deseleccionar tabla
            if hasattr(self, 'ingredientes_table'):
                self.ingredientes_table.clearSelection()
    
    def limpiar_formulario_producto(self):
        """Limpia el formulario de producto"""
        if hasattr(self, 'prod_nombre_input'):
            self.prod_nombre_input.clear()
            self.prod_precio_spin.setValue(0.0)
            self.prod_desc_text.clear()
            if hasattr(self, 'prod_unidad_combo'):
                self.prod_unidad_combo.setCurrentIndex(0)
            
            # Deseleccionar tabla
            if hasattr(self, 'productos_table'):
                self.productos_table.clearSelection()
    
    def setup_styles(self):
        """Configura estilos adicionales"""
        # Estilo para botones - REDUCIDO para estándar Windows
        button_style = """
            QPushButton {
                background-color: #3498db;
                color: #000000;  /* FIJADO: Texto negro */
                border: none;
                padding: 4px 12px;  /* Reducido de 10px 15px */
                border-radius: 4px;  /* Reducido de 5px */
                font-weight: 500;
                font-size: 12px;  /* Añadido tamaño de fuente */
                min-height: 30px;
                max-height: 32px;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #2980b9;
                color: #000000;  /* FIJADO: Texto negro en hover */
            }
            QPushButton:pressed {
                background-color: #1c6ea4;
                color: #000000;  /* FIJADO: Texto negro cuando presionado */
            }
            QPushButton#btn_agregar {
                background-color: #27ae60;
                color: #000000;  /* FIJADO: Texto negro */
            }
            QPushButton#btn_agregar:hover {
                background-color: #219653;
                color: #000000;  /* FIJADO: Texto negro en hover */
            }
        """
        
        self.setStyleSheet(button_style)
        
        # Configurar fuente global - REDUCIDA
        font = QFont("Segoe UI", 9)  # Reducido de 10
        self.setFont(font)