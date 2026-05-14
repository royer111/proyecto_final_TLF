"""
=============================================================
 ANALIZADOR DE TEXTO
 Proyecto: Búsqueda y validación de patrones en textos
=============================================================
 Usa los autómatas de validators.py para encontrar patrones
 en texto libre (documentos, cadenas, archivos).
=============================================================
"""

from validators import (
    email_automaton,
    phone_automaton,
    date_ddmmyyyy,
    date_iso,
    url_automaton,
    plate_automaton,
    cedula_automaton,
    ipv4_automaton,
)


class TextAnalyzer:
    """
    Analiza texto libre en busca de patrones predefinidos.

    Uso:
        analyzer = TextAnalyzer()
        results = analyzer.analyze(texto, ['Correos electrónicos', 'URLs'])
        print(analyzer.format_results(results))
    """

    # Registro de autómatas disponibles
    PATTERNS = {
        'Correos electrónicos':    email_automaton,
        'Teléfonos colombianos':   phone_automaton,
        'Fechas DD/MM/YYYY':       date_ddmmyyyy,
        'Fechas YYYY-MM-DD (ISO)': date_iso,
        'URLs (http/https)':       url_automaton,
        'Placas vehiculares':      plate_automaton,
        'Cédulas colombianas':     cedula_automaton,
        'Direcciones IPv4':        ipv4_automaton,
    }

    # Íconos para cada patrón (uso en la GUI)
    ICONS = {
        'Correos electrónicos':    '✉',
        'Teléfonos colombianos':   '📞',
        'Fechas DD/MM/YYYY':       '📅',
        'Fechas YYYY-MM-DD (ISO)': '📅',
        'URLs (http/https)':       '🌐',
        'Placas vehiculares':      '🚗',
        'Cédulas colombianas':     '🪪',
        'Direcciones IPv4':        '🖥',
    }

    def analyze(self, text: str, selected_patterns: list = None) -> dict:
        """
        Busca todos los patrones seleccionados en el texto.

        Args:
            text              : cadena de texto a analizar
            selected_patterns : lista de nombres de patrones; si es None, usa todos

        Returns:
            { nombre_patron: [(inicio, fin, subcadena), ...] }
        """
        if selected_patterns is None:
            selected_patterns = list(self.PATTERNS.keys())

        results = {}
        for name in selected_patterns:
            if name in self.PATTERNS:
                automaton = self.PATTERNS[name]
                results[name] = automaton.find_all(text)

        return results

    def analyze_all(self, text: str) -> dict:
        """Analiza el texto con TODOS los patrones disponibles."""
        return self.analyze(text)

    def format_results(self, results: dict) -> str:
        """
        Formatea los resultados como texto legible para consola.

        Returns:
            Cadena con el reporte de coincidencias.
        """
        lines = ["", "=" * 62, "  RESULTADOS DEL ANÁLISIS", "=" * 62]
        total = 0

        for name, matches in results.items():
            icon = self.ICONS.get(name, '•')
            if matches:
                lines.append(f"\n  {icon} {name}  [{len(matches)} coincidencia(s)]")
                lines.append("  " + "─" * 50)
                for i, (start, end, match) in enumerate(matches, 1):
                    lines.append(f"    [{i:2d}] pos {start:>4d}-{end:<4d}  \"{match}\"")
                total += len(matches)
            else:
                lines.append(f"\n  {icon} {name}:  sin coincidencias")

        lines.append(f"\n{'─' * 62}")
        lines.append(f"  Total de coincidencias: {total}")
        lines.append("=" * 62)
        return "\n".join(lines)

    def get_stats(self, results: dict) -> dict:
        """
        Retorna estadísticas resumidas del análisis.

        Returns:
            { nombre_patron: cantidad }
        """
        return {name: len(matches) for name, matches in results.items()}
