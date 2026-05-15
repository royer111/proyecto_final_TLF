"""
main.py — Punto de entrada del proyecto
========================================
Proyecto: Búsqueda y validación de patrones en textos y sistemas interactivos
Lenguajes Formales y Autómatas

Uso:
  python main.py           → Inicia la interfaz gráfica (GUI)
  python main.py --test    → Ejecuta los casos de prueba en consola
  python main.py --help    → Muestra este mensaje
"""

import sys
import os


def main():
    args = sys.argv[1:]

    if "--help" in args or "-h" in args:
        print(__doc__)
        return

    if "--test" in args or "-t" in args:
        # Modo pruebas: ejecutar casos de prueba en consola
        print("Iniciando casos de prueba...\n")
        from test_cases import main as run_tests
        run_tests()
        return

    # Modo por defecto: lanzar GUI
    try:
        import tkinter
    except ImportError:
        print("Error: tkinter no está disponible en este entorno.")
        print("Para ejecutar las pruebas en consola use: python main.py --test")
        sys.exit(1)

    print("Iniciando interfaz gráfica...")
    import tkinter as tk
    from gui import PatternApp
    root = tk.Tk()
    app = PatternApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
