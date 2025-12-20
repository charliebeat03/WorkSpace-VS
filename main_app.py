# main_app.py - VERSIÓN FINAL CORREGIDA (PyQt6 Compatible)
import sys
import os

# ========== SOLUCIÓN PARA ERROR "lost sys.stdin" EN PACKAGING ==========
# Agregar al inicio, antes de cualquier import de PyQt6
if getattr(sys, 'frozen', False):
    # Si la aplicación está empaquetada (ejecutable .exe)
    try:
        # Redirigir stdin a un dispositivo nulo para evitar el error
        sys.stdin = open(os.devnull, 'r')
    except:
        pass

# ========== CONFIGURACIÓN ORIGINAL EXISTENTE ==========
# Configuración optimizada para Windows - PyQt6
from PyQt6.QtWidgets import QApplication, QStyleFactory
from PyQt6.QtGui import QFont, QPalette, QColor
from PyQt6.QtCore import Qt, QTimer

def main():
    """Función principal con configuración optimizada para PyQt6"""
    print("=" * 50)
    print("SISTEMA DE CONTROL DE PRODUCCION Y VENTAS")
    print("=" * 50)
    
    try:
        # Verificar si existe la carpeta modules
        current_dir = os.path.dirname(os.path.abspath(__file__))
        modules_dir = os.path.join(current_dir, 'modules')
        
        if not os.path.exists(modules_dir):
            print(f"ERROR: No se encuentra la carpeta 'modules' en: {current_dir}")
            input("Presiona Enter para salir...")
            return 1
        
        # Verificar si existe main_window.py
        main_window_path = os.path.join(modules_dir, "main_window.py")
        if not os.path.exists(main_window_path):
            print(f"ERROR: No se encuentra main_window.py en: {modules_dir}")
            print("\nArchivos en carpeta 'modules/':")
            for f in os.listdir(modules_dir):
                print(f"  - {f}")
            input("\nPresiona Enter para salir...")
            return 1
        
        # Agregar ruta de módulos al path
        sys.path.insert(0, modules_dir)
        
        # Importar main_window desde la carpeta modules
        from main_window import MainWindow
        
        # CORRECCIÓN: Crear aplicación SIN configuraciones problemáticas de DPI
        app = QApplication(sys.argv)
        
        # CORRECCIÓN: Configurar High DPI para PyQt6 (SI está disponible)
        # En PyQt6, AA_EnableHighDpiScaling NO existe. Usamos solo AA_UseHighDpiPixmaps si está disponible
        try:
            # Verificar si el atributo existe antes de usarlo
            app.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps, True)
            print("High DPI pixmaps habilitado")
        except AttributeError:
            print("AA_UseHighDpiPixmaps no disponible en esta version de PyQt6")
            # Ignorar el error y continuar
        
        # CORRECCIÓN: Usar estilo Fusion que es más consistente
        app.setStyle(QStyleFactory.create("Fusion"))
        
        # CORRECCIÓN: Configurar palette profesional SIN DPI
        palette = QPalette()
        palette.setColor(QPalette.ColorRole.Window, QColor(240, 240, 240))
        palette.setColor(QPalette.ColorRole.WindowText, QColor(0, 0, 0))
        palette.setColor(QPalette.ColorRole.Base, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.AlternateBase, QColor(245, 245, 245))
        palette.setColor(QPalette.ColorRole.Button, QColor(240, 240, 240))
        palette.setColor(QPalette.ColorRole.ButtonText, QColor(0, 0, 0))
        palette.setColor(QPalette.ColorRole.Highlight, QColor(0, 120, 215))
        palette.setColor(QPalette.ColorRole.HighlightedText, QColor(255, 255, 255))
        app.setPalette(palette)
        
        # CORRECCIÓN: Configurar fuente estándar Windows
        font = QFont("Segoe UI", 9)
        app.setFont(font)
        
        # CORRECCIÓN: Estilos CSS SIMPLIFICADOS pero efectivos
        app.setStyleSheet("""
            /* ====== ESTILOS GLOBALES ====== */
            
            /* BOTONES - Estándar Windows */
            QPushButton {
                min-height: 28px;
                max-height: 32px;
                padding: 4px 12px;
                font-size: 12px;
                border: 1px solid #cccccc;
                border-radius: 3px;
                background-color: #f0f0f0;
            }
            
            QPushButton:hover {
                background-color: #e6e6e6;
                border-color: #999999;
            }
            
            QPushButton:pressed {
                background-color: #d9d9d9;
            }
            
            /* ETIQUETAS - Visibles y claras */
            QLabel {
                font-size: 11px;
                color: #2c3e50;
                padding: 2px 0px;
            }
            
            /* CAMPOS DE FORMULARIO */
            QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
                min-height: 26px;
                max-height: 28px;
                padding: 3px 6px;
                font-size: 12px;
                border: 1px solid #bdc3c7;
                border-radius: 2px;
                background-color: white;
            }
            
            QComboBox::drop-down {
                width: 20px;
                border-left: 1px solid #bdc3c7;
            }
            
            /* TABLAS */
            QTableView, QTableWidget {
                font-size: 11px;
                alternate-background-color: #f8f9fa;
            }
            
            QHeaderView::section {
                background-color: #e8e8e8;
                padding: 4px;
                border: 1px solid #d4d4d4;
                font-size: 11px;
                font-weight: bold;
            }
            
            /* GROUP BOX */
            QGroupBox {
                font-weight: bold;
                border: 1px solid #dcdcdc;
                border-radius: 4px;
                margin-top: 8px;
                padding-top: 10px;
            }
            
            /* QMessageBox - Botones más pequeños */
            QMessageBox QPushButton {
                min-width: 70px;
                min-height: 26px;
                padding: 3px 10px;
                font-size: 11px;
            }
        """)
        
        # CORRECCIÓN: Aplicar estilos con delay (opcional pero útil)
        QTimer.singleShot(100, lambda: app.setStyleSheet(app.styleSheet()))
        
        # Cargar archivo de estilos adicional si existe
        style_file = "styles.qss"
        if os.path.exists(style_file):
            try:
                with open(style_file, 'r', encoding='utf-8') as f:
                    additional_styles = f.read()
                    current_styles = app.styleSheet()
                    app.setStyleSheet(current_styles + "\n" + additional_styles)
                    print(f"Estilos cargados desde {style_file}")
            except Exception as e:
                print(f"Error cargando estilos desde {style_file}: {e}")
        else:
            print(f"Archivo de estilos {style_file} no encontrado")
        
        # Crear ventana principal
        window = MainWindow()
        window.setWindowTitle("Sistema de Control de Produccion y Ventas")
        
        # Tamaño óptimo para Windows
        window.resize(1280, 800)
        window.setMinimumSize(1024, 768)
        
        # Mostrar ventana centrada
        window.show()
        
        print("Aplicacion iniciada correctamente")
        print("Estilos Windows aplicados")
        print("Sin configuraciones problematicas de DPI")
        print("=" * 50)
        
        # Ejecutar loop principal
        return app.exec()
        
    except ImportError as e:
        print(f"\nERROR DE IMPORTACION: {e}")
        print("\nPosibles soluciones:")
        print("1. Verifica que 'main_window.py' este en la carpeta 'modules/'")
        print("2. Revisa si hay errores en main_window.py")
        input("\nPresiona Enter para salir...")
        return 1
        
    except Exception as e:
        print(f"\nERROR INESPERADO: {str(e)}")
        import traceback
        traceback.print_exc()
        input("\nPresiona Enter para salir...")
        return 1

if __name__ == "__main__":
    sys.exit(main())