# modules/main_window.py - Ventana principal de la aplicación - VERSIÓN FINAL CORREGIDA
import sys
import os
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QStackedWidget, QStatusBar,
    QMessageBox, QFrame, QSizePolicy, QGridLayout
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QIcon, QPixmap
from PyQt6 import uic

# Importar módulos de interfaz
from modules.catalogos_ui import CatalogosWidget
from modules.inventario_ui import InventarioWidget
from modules.compras_ui import ComprasWidget
from modules.pedidos_chef_ui import PedidosChefWidget
from modules.produccion_ui import ProduccionWidget
from modules.ventas_ui import VentasWidget
from modules.excedentes_ui import ExcedentesWidget

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # Configurar ventana
        self.setWindowTitle("🍽️ Control de Producción y Ventas")
        self.setGeometry(100, 50, 1300, 750)
        self.setMinimumSize(1100, 650)  # Tamaño mínimo responsivo
        
        # Inicializar interfaz
        self.init_ui()
        
        # Inicializar módulos
        self.init_modules()
        
    def init_ui(self):
        """Inicializa la interfaz de usuario con diseño responsivo y estándar Windows"""
        # Widget central
        central_widget = QWidget()
        central_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setCentralWidget(central_widget)
        
        # Layout principal
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        central_widget.setLayout(main_layout)
        
        # ===== BARRA LATERAL IZQUIERDA =====
        sidebar = QFrame()
        sidebar.setMinimumWidth(200)
        sidebar.setMaximumWidth(250)
        sidebar.setStyleSheet("""
            QFrame {
                background-color: #2c3e50;
                border-right: 2px solid #34495e;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 6px 12px;
                text-align: left;
                font-size: 12px;
                font-weight: 600;
                border-radius: 4px;
                margin: 3px 5px;
                min-height: 32px;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #1c6ea4;
                padding-top: 7px;
                padding-bottom: 5px;
            }
            QPushButton:checked {
                background-color: #1abc9c;
                border: 1px solid #16a085;
                font-weight: bold;
            }
            QLabel {
                color: white;
                font-size: 11px;
                font-weight: 500;
            }
        """)
        
        sidebar_layout = QVBoxLayout()
        sidebar_layout.setSpacing(8)  # Reducido de 10px
        sidebar_layout.setContentsMargins(10, 15, 10, 15)  # Reducido de 10,20,10,20
        
        # Título de la barra lateral
        title_label = QLabel("📊 MENÚ PRINCIPAL")
        title_label.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 14px;
                font-weight: bold;
                padding: 8px;
                text-align: center;
                border-bottom: 1px solid #3498db;
                margin-bottom: 12px;
            }
        """)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        title_label.setMinimumHeight(35)  # Reducido de 40px
        sidebar_layout.addWidget(title_label)
        
        # Botones de navegación
        self.nav_buttons = {}  # Diccionario para almacenar referencias a botones
        self.btn_inventario = self.create_nav_button("📦 INVENTARIO", "inventario")
        self.btn_compras = self.create_nav_button("🛒 COMPRAS", "compras")
        self.btn_pedidos_chef = self.create_nav_button("👨‍🍳 PEDIDOS CHEF", "pedidos_chef")
        self.btn_produccion = self.create_nav_button("🍽️ PRODUCCIÓN", "produccion")
        self.btn_ventas = self.create_nav_button("💰 VENTAS", "ventas")
        self.btn_excedentes = self.create_nav_button("📊 EXCEDENTES", "excedentes")
        self.btn_catalogos = self.create_nav_button("⚙️ CATÁLOGOS", "catalogos")
        
        # Almacenar referencias en diccionario
        self.nav_buttons = {
            "inventario": self.btn_inventario,
            "compras": self.btn_compras,
            "pedidos_chef": self.btn_pedidos_chef,
            "produccion": self.btn_produccion,
            "ventas": self.btn_ventas,
            "excedentes": self.btn_excedentes,
            "catalogos": self.btn_catalogos
        }
        
        # Agregar botones a la barra lateral
        sidebar_layout.addWidget(self.btn_inventario)
        sidebar_layout.addWidget(self.btn_compras)
        sidebar_layout.addWidget(self.btn_pedidos_chef)
        sidebar_layout.addWidget(self.btn_produccion)
        sidebar_layout.addWidget(self.btn_ventas)
        sidebar_layout.addWidget(self.btn_excedentes)
        sidebar_layout.addWidget(self.btn_catalogos)
        
        # Espacio flexible
        sidebar_layout.addStretch()
        
        # Información de la aplicación
        info_label = QLabel("Versión 1.0.0\n© 2024")
        info_label.setStyleSheet("""
            QLabel {
                color: #95a5a6;
                font-size: 10px;
                text-align: center;
                padding: 8px;
            }
        """)
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        info_label.setMinimumHeight(40)  # Reducido de 50px
        sidebar_layout.addWidget(info_label)
        
        sidebar.setLayout(sidebar_layout)
        main_layout.addWidget(sidebar)
        
        # ===== ÁREA DE CONTENIDO PRINCIPAL =====
        content_area = QFrame()
        content_area.setStyleSheet("""
            QFrame {
                background-color: #ecf0f1;
            }
        """)
        content_area.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        
        # Barra superior con título del módulo
        self.top_bar = QFrame()
        self.top_bar.setMinimumHeight(50)  # Reducido de 60px
        self.top_bar.setMaximumHeight(65)  # Reducido de 80px
        self.top_bar.setStyleSheet("""
            QFrame {
                background-color: #34495e;
                border-bottom: 2px solid #3498db;
            }
            QLabel {
                color: white;
                font-size: 16px;
                font-weight: bold;
                padding: 12px 15px;
            }
        """)
        
        top_bar_layout = QHBoxLayout()
        top_bar_layout.setContentsMargins(12, 0, 12, 0)  # Reducido de 15
        top_bar_layout.setSpacing(10)  # Reducido de 15
        
        self.current_module_label = QLabel("🏠 PANEL PRINCIPAL")
        self.current_module_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.current_module_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.current_module_label.setMinimumHeight(35)  # Reducido de 40px
        
        # Fecha actual
        try:
            from utils.date_utils import format_date, get_current_date
            fecha_actual = get_current_date()
            fecha_formateada = format_date(fecha_actual)
            fecha_text = f"📅 {fecha_formateada}"
        except Exception as e:
            print(f"⚠️ Error cargando fecha: {e}")
            fecha_text = "📅 Fecha no disponible"
        
        self.date_label = QLabel(fecha_text)
        self.date_label.setStyleSheet("color: #bdc3c7; font-size: 12px; font-weight: 500;")
        self.date_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.date_label.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.date_label.setMinimumWidth(180)  # Reducido de 200px
        
        top_bar_layout.addWidget(self.current_module_label)
        top_bar_layout.addStretch()
        top_bar_layout.addWidget(self.date_label)
        
        self.top_bar.setLayout(top_bar_layout)
        content_layout.addWidget(self.top_bar)
        
        # Widget apilado para los módulos
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setStyleSheet("""
            QStackedWidget {
                background-color: white;
                border: none;
            }
        """)
        self.stacked_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        content_layout.addWidget(self.stacked_widget)
        
        content_area.setLayout(content_layout)
        main_layout.addWidget(content_area, 1)  # Factor de estiramiento 1
        
        # ===== BARRA DE ESTADO =====
        self.status_bar = QStatusBar()
        self.status_bar.setStyleSheet("""
            QStatusBar {
                background-color: #2c3e50;
                color: white;
                font-size: 11px;
                min-height: 22px;
                padding: 2px 8px;
            }
        """)
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("✅ Sistema listo - Bienvenido al Control de Producción y Ventas")
    
    def create_nav_button(self, text, module_name):
        """Crea un botón de navegación con diseño estándar Windows"""
        button = QPushButton(text)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        button.setMinimumHeight(32)  # Estándar Windows (reducido de 45px)
        button.setCheckable(True)  # Hacer que sea checkable para mostrar selección
        button.clicked.connect(lambda: self.show_module(module_name))
        return button
    
    def init_modules(self):
        """Inicializa todos los módulos de la aplicación"""
        try:
            print("🔄 Cargando módulos de la aplicación...")
            
            # Crear instancias de los widgets - con manejo de errores
            modules_load_order = [
                ("inventario", InventarioWidget),
                ("compras", ComprasWidget),
                ("pedidos_chef", PedidosChefWidget),
                ("produccion", ProduccionWidget),
                ("ventas", VentasWidget),
                ("excedentes", ExcedentesWidget),
                ("catalogos", CatalogosWidget),
            ]
            
            for module_name, widget_class in modules_load_order:
                try:
                    widget = widget_class()
                    self.stacked_widget.addWidget(widget)
                    print(f"✅ Módulo '{module_name}' cargado correctamente")
                except Exception as e:
                    print(f"❌ Error cargando módulo '{module_name}': {e}")
                    # Crear un widget de error como placeholder
                    error_widget = QLabel(f"Error cargando módulo {module_name}")
                    error_widget.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    error_widget.setStyleSheet("font-size: 14px; color: red;")
                    self.stacked_widget.addWidget(error_widget)
            
            # Mostrar inventario por defecto
            self.show_module("inventario")
            
            print("✅ Todos los módulos inicializados")
            
        except Exception as e:
            error_msg = f"Error crítico al cargar módulos:\n{str(e)}"
            print(f"❌ {error_msg}")
            QMessageBox.critical(self, "Error", error_msg)
    
    def show_module(self, module_name):
        """Muestra el módulo especificado con feedback visual"""
        module_index_map = {
            "inventario": 0,
            "compras": 1,
            "pedidos_chef": 2,
            "produccion": 3,
            "ventas": 4,
            "excedentes": 5,
            "catalogos": 6,
        }
        
        module_titles = {
            "inventario": "📦 INVENTARIO ACTUAL",
            "compras": "🛒 REGISTRAR COMPRAS",
            "pedidos_chef": "👨‍🍳 PEDIDOS DEL CHEF",
            "produccion": "🍽️ REGISTRAR PRODUCCIÓN",
            "ventas": "💰 REGISTRAR VENTAS",
            "excedentes": "📊 CONTROL DE EXCEDENTES",
            "catalogos": "⚙️ GESTIÓN DE CATÁLOGOS",
        }
        
        if module_name in module_index_map:
            index = module_index_map[module_name]
            
            # Cambiar al módulo solicitado
            self.stacked_widget.setCurrentIndex(index)
            self.current_module_label.setText(module_titles[module_name])
            
            # Actualizar estado de los botones de navegación
            for btn_name, btn_widget in self.nav_buttons.items():
                btn_widget.setChecked(btn_name == module_name)
            
            # Actualizar barra de estado
            status_messages = {
                "inventario": "✅ Viendo inventario actual de ingredientes y productos",
                "compras": "✅ Registrando nuevas compras de ingredientes",
                "pedidos_chef": "✅ Registrando pedidos acumulativos del chef",
                "produccion": "✅ Registrando producción de productos finales",
                "ventas": "✅ Registrando ventas acumulativas del día",
                "excedentes": "✅ Gestionando excedentes e inventario de productos",
                "catalogos": "✅ Gestionando catálogos de ingredientes y productos",
            }
            
            if module_name in status_messages:
                self.status_bar.showMessage(status_messages[module_name])
            
            # Actualizar fecha
            try:
                from utils.date_utils import format_date, get_current_date
                fecha_actual = get_current_date()
                fecha_formateada = format_date(fecha_actual)
                self.date_label.setText(f"📅 {fecha_formateada}")
            except Exception as e:
                print(f"⚠️ Error actualizando fecha: {e}")
                self.date_label.setText("📅 Fecha no disponible")
    
    def resizeEvent(self, event):
        """Maneja el redimensionamiento de la ventana"""
        super().resizeEvent(event)
        
        # Ajustar altura de la barra superior dinámicamente
        height = self.height()
        if height < 700:
            self.top_bar.setMaximumHeight(55)
        else:
            self.top_bar.setMaximumHeight(65)
        
        # Ajustar ancho de la barra lateral
        width = self.width()
        if width < 1200:
            sidebar = self.centralWidget().findChild(QFrame)
            if sidebar:
                sidebar.setMaximumWidth(220)
        else:
            sidebar = self.centralWidget().findChild(QFrame)
            if sidebar:
                sidebar.setMaximumWidth(250)
    
    def closeEvent(self, event):
        """Maneja el evento de cierre de la ventana"""
        reply = QMessageBox.question(
            self, 'Salir',
            '¿Estás seguro de que quieres salir de la aplicación?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # Limpiar recursos si es necesario
            print("👋 Cerrando aplicación...")
            
            # Detener cualquier timer en módulos (aunque ya los eliminamos)
            for i in range(self.stacked_widget.count()):
                widget = self.stacked_widget.widget(i)
                try:
                    # Intentar limpiar recursos del widget si tiene método cleanup
                    if hasattr(widget, 'cleanup'):
                        widget.cleanup()
                except:
                    pass
            
            event.accept()
        else:
            event.ignore()