"""
test_cases.py — Casos de Prueba del Sistema de Validación de Patrones
======================================================================
Proyecto: Búsqueda y validación de patrones en textos y sistemas interactivos
Lenguajes Formales y Autómatas

Ejecutar: python test_cases.py
"""

from validators import (
    email_automaton    as email_dfa,
    phone_automaton    as phone_dfa,
    date_ddmmyyyy      as date_dfa,
    date_iso           as iso_date_dfa,
    url_automaton      as url_dfa,
    plate_automaton    as plate_dfa,
    cedula_automaton   as cedula_dfa,
    ipv4_automaton     as ipv4_dfa,
    username_automaton as username_dfa,
    validate_password,
    nfa_ends_ab,
    dfa_binary_div3,
)

# ─── Colores para terminal ───────────────────────────────────────────────────
GREEN  = "\033[92m"
RED    = "\033[91m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
BOLD   = "\033[1m"
RESET  = "\033[0m"
DIM    = "\033[2m"

# ─── Definición de casos de prueba ──────────────────────────────────────────

TEST_SUITE = [
    {
        "name": "CORREOS ELECTRÓNICOS",
        "icon": "✉",
        "automata": "FunctionDFA (email_dfa)",
        "description": "Valida la estructura usuario@dominio.tld con soporte multi-nivel",
        "cases": [
            # (entrada, resultado_esperado, descripción)
            ("andres.gomez@empresa.com.co", True,  "Correo con subdominio .com.co"),
            ("lrios@dev.empresa.co",        True,  "Correo con subdominio dev"),
            ("usuario@correo.org",          True,  "Dominio .org estándar"),
            ("f.martinez@soporte.tech.co",  True,  "Múltiples puntos en local y dominio"),
            ("user123@mail.net",            True,  "Con dígitos en local"),
            ("user_name@domain.io",         True,  "Guión bajo en local"),
            ("a@b.co",                      True,  "Correo mínimo válido"),
            ("soporte@helpdesk.empresa.com",True,  "Tres niveles de dominio"),
            ("usuario@@dominio.com",        False, "Doble arroba"),
            ("sin-arroba.com",              False, "Sin arroba"),
            ("@sinusuario.co",              False, "Sin usuario"),
            ("usuario@.dominio.com",        False, "Punto inmediatamente tras arroba"),
            ("usuario@dominio.",            False, "Termina en punto"),
            ("us..er@dominio.com",          False, "Doble punto en local"),
            ("usuario@",                    False, "Sin dominio"),
            ("",                            False, "Cadena vacía"),
        ]
    },
    {
        "name": "TELÉFONOS COLOMBIANOS",
        "icon": "📱",
        "automata": "FunctionDFA (phone_dfa)",
        "description": "Acepta formatos: 3XXXXXXXXX, +573XXXXXXXXX, 573XXXXXXXXX, +57 3XXXXXXXXX",
        "cases": [
            ("3201456789",     True,  "10 dígitos locales (3+9)"),
            ("3154987621",     True,  "10 dígitos locales (3+9)"),
            ("3001234567",     True,  "10 dígitos locales (3+9)"),
            ("+573209871234",  True,  "Prefijo +57 sin espacio"),
            ("+57 3201456789", True,  "Prefijo +57 con espacio"),
            ("573201456789",   True,  "Prefijo 57 sin +"),
            ("3112345678",     True,  "Número celular válido"),
            ("123456789",      False, "Solo 9 dígitos, no empieza en 3"),
            ("9999999999",     False, "No empieza en 3"),
            ("+1 3201234567",  False, "Prefijo de país incorrecto (+1)"),
            ("320145678",      False, "Solo 9 dígitos locales"),
            ("32014567890",    False, "11 dígitos locales (excede)"),
            ("",               False, "Cadena vacía"),
            ("abcdefghij",     False, "Solo letras"),
        ]
    },
    {
        "name": "FECHAS DD/MM/YYYY",
        "icon": "📅",
        "automata": "FunctionDFA (date_dfa)",
        "description": "Formato DD/MM/YYYY o DD-MM-YYYY con validación básica de rangos",
        "cases": [
            ("15/03/2024",  True,  "Fecha con barras"),
            ("01/01/2025",  True,  "Primero de enero"),
            ("30/11/2023",  True,  "30 de noviembre"),
            ("31/12/2099",  True,  "Último día del año"),
            ("20-05-2025",  True,  "Con guiones"),
            ("01-01-2000",  True,  "Con guiones año 2000"),
            ("32/13/2025",  False, "Día 32 y mes 13 inválidos"),
            ("00/05/2025",  False, "Día 00 inválido"),
            ("15/00/2025",  False, "Mes 00 inválido"),
            ("abc/def/ghij",False, "Letras en lugar de números"),
            ("1/1/2025",    False, "Sin ceros iniciales"),
            ("15-13-2025",  False, "Mes 13 con guiones"),
            ("",            False, "Cadena vacía"),
        ]
    },
    {
        "name": "FECHAS ISO (YYYY-MM-DD)",
        "icon": "🗓",
        "automata": "FunctionDFA (iso_date_dfa)",
        "description": "Formato ISO 8601: YYYY-MM-DD",
        "cases": [
            ("2024-03-15",  True,  "Fecha ISO válida"),
            ("2025-07-22",  True,  "Fecha ISO válida"),
            ("2023-12-01",  True,  "Primer día diciembre"),
            ("2025-01-01",  True,  "Año nuevo"),
            ("2025-05-31",  True,  "31 de mayo"),
            ("2025-15-40",  False, "Mes 15 y día 40"),
            ("2025-00-01",  False, "Mes 00"),
            ("25-05-2025",  False, "Formato DD-MM-YY confundido"),
            ("2025/05/20",  False, "Con barras en lugar de guiones"),
            ("",            False, "Cadena vacía"),
        ]
    },
    {
        "name": "DIRECCIONES URL",
        "icon": "🌐",
        "automata": "FunctionDFA (url_dfa)",
        "description": "URLs http:// y https:// con dominio obligatorio",
        "cases": [
            ("https://www.empresa.com.co",          True,  "HTTPS con www"),
            ("http://docs.empresa.co/manual/v2",    True,  "HTTP con ruta"),
            ("https://github.com/empresa/proyecto", True,  "GitHub con ruta"),
            ("https://api.empresa.co/v1/usuarios",  True,  "API con versión"),
            ("http://wiki.interno.empresa.co/inicio",True, "Wiki interna con ruta"),
            ("https://soporte.empresa.com/tickets/nuevo", True, "Con ruta multi-nivel"),
            ("https://seguridad.empresa.co/2fa/configuracion", True, "Ruta con número"),
            ("ftp://files.empresa.com",             False, "Protocolo FTP no válido"),
            ("http://",                             False, "Sin dominio"),
            ("www.empresa.com",                     False, "Sin protocolo"),
            ("https://",                            False, "Solo protocolo"),
            ("",                                    False, "Cadena vacía"),
        ]
    },
    {
        "name": "PLACAS VEHICULARES COLOMBIANAS",
        "icon": "🚗",
        "automata": "FunctionDFA (plate_dfa)",
        "description": "Formato antiguo ABC-123 y nuevo ABC-12D",
        "cases": [
            ("TKD-847",  True,  "Placa antigua (3 letras - 3 dígitos)"),
            ("ABC-12D",  True,  "Placa nueva (3 letras - 2 dígitos - 1 letra)"),
            ("QWE-456",  True,  "Placa antigua"),
            ("ZZZ-99X",  True,  "Placa nueva"),
            ("MNO-234",  True,  "Placa antigua"),
            ("XYZ-78A",  True,  "Placa nueva"),
            ("AB-123",   False, "Solo 2 letras iniciales"),
            ("ABCD-12",  False, "4 letras iniciales"),
            ("123-ABC",  False, "Dígitos antes que letras"),
            ("TKD847",   False, "Sin guión"),
            ("TKD-84",   False, "Solo 2 dígitos (antiguo incompleto)"),
            ("TKD-84DD", False, "2 letras finales (nuevo excedido)"),
            ("",         False, "Cadena vacía"),
        ]
    },
    {
        "name": "CÉDULAS DE CIUDADANÍA",
        "icon": "🪪",
        "automata": "FunctionDFA (cedula_dfa)",
        "description": "Número de cédula colombiana: 6 a 10 dígitos",
        "cases": [
            ("1023456789", True,  "10 dígitos"),
            ("98765432",   True,  "8 dígitos"),
            ("1098234567", True,  "10 dígitos"),
            ("52489631",   True,  "8 dígitos"),
            ("79854123",   True,  "8 dígitos"),
            ("123456",     True,  "6 dígitos (mínimo válido)"),
            ("12345",      False, "5 dígitos (insuficiente)"),
            ("12345678901",False, "11 dígitos (excede)"),
            ("1234567A",   False, "Contiene letra"),
            ("",           False, "Cadena vacía"),
            ("0",          False, "Un solo dígito"),
        ]
    },
    {
        "name": "DIRECCIONES IPv4",
        "icon": "🖥",
        "automata": "FunctionDFA (ipv4_dfa)",
        "description": "4 octetos separados por puntos (0-255 cada uno)",
        "cases": [
            ("192.168.1.10",  True,  "IP privada clase C"),
            ("10.0.0.254",    True,  "IP privada clase A"),
            ("172.16.0.1",    True,  "IP privada clase B"),
            ("192.168.10.5",  True,  "IP privada"),
            ("10.10.10.10",   True,  "IP privada"),
            ("203.0.113.42",  True,  "IP de documentación"),
            ("8.8.8.8",       True,  "DNS Google"),
            ("0.0.0.0",       True,  "IP origen"),
            ("255.255.255.255",True, "Broadcast"),
            ("999.168.1.1",   False, "Octeto > 255"),
            ("192.168.1",     False, "Solo 3 octetos"),
            ("1.2.3.4.5",     False, "5 octetos"),
            ("192.168.1.",    False, "Termina en punto"),
            (".192.168.1.1",  False, "Empieza con punto"),
            ("192.168.1.256", False, "Último octeto 256"),
            ("",              False, "Cadena vacía"),
        ]
    },
    {
        "name": "NOMBRES DE USUARIO",
        "icon": "👤",
        "automata": "FunctionDFA (username_dfa)",
        "description": "3-20 caracteres, debe iniciar con letra, sin espacios",
        "cases": [
            ("andres_dev",    True,  "Letras y guión bajo"),
            ("Laura123",      True,  "Letras y números"),
            ("user",          True,  "4 letras"),
            ("abc",           True,  "Exactamente 3 caracteres (mínimo)"),
            ("usuario_sistema_2025", True, "20 caracteres (máximo)"),
            ("a1b2c3d4e5f6g7", True, "Alfanumérico variado"),
            ("ab",            False, "Solo 2 caracteres"),
            ("123usuario",    False, "Inicia con dígito"),
            ("_usuario",      False, "Inicia con guión bajo"),
            ("usuario del sistema", False, "Contiene espacios"),
            ("",              False, "Cadena vacía"),
            ("a" * 21,        False, "21 caracteres (excede máximo)"),
        ]
    },
    {
        "name": "CONTRASEÑAS SEGURAS",
        "icon": "🔒",
        "automata": "Composición de 5 FunctionDFAs",
        "description": "Mín. 8 chars, mayúscula, minúscula, dígito y carácter especial",
        "cases": [
            ("MiPass#2025",   True,  "Contiene todo lo requerido"),
            ("Segura_123!",   True,  "Con guión bajo y signo"),
            ("A1b2C3d4@",     True,  "Alternancia completa"),
            ("Admin@2024",    True,  "Contraseña típica segura"),
            ("P@ssw0rd",      True,  "Clásico seguro"),
            ("password",      False, "Sin mayúscula, dígito ni especial"),
            ("PASSWORD1",     False, "Sin minúscula ni especial"),
            ("Pass1",         False, "Menos de 8 caracteres"),
            ("Password1",     False, "Sin carácter especial"),
            ("password@1",    False, "Sin mayúscula"),
            ("PASSWORD@1",    False, "Sin minúscula"),
            ("",              False, "Cadena vacía"),
        ]
    },
    {
        "name": "NFA — CADENAS QUE TERMINAN EN 'ab'",
        "icon": "🔵",
        "automata": "NFA (nfa_ends_ab)",
        "description": "NFA con ε-transiciones que acepta Σ* seguido de 'ab'",
        "cases": [
            ("ab",       True,  "Solo 'ab'"),
            ("cab",      True,  "Termina en 'ab'"),
            ("xyzab",    True,  "Prefijo arbitrario + ab"),
            ("aab",      True,  "Doble a luego b"),
            ("abab",     True,  "Termina en ab"),
            ("a",        False, "Solo 'a'"),
            ("b",        False, "Solo 'b'"),
            ("ba",       False, "Terminación incorrecta"),
            ("abc",      False, "Tiene 'c' al final"),
            ("",         False, "Cadena vacía"),
        ]
    },
    {
        "name": "DFA — BINARIOS DIVISIBLES POR 3",
        "icon": "🔢",
        "automata": "DFA (dfa_binary_div3)",
        "description": "DFA de 3 estados que reconoce representaciones binarias de múltiplos de 3",
        "cases": [
            ("0",    True,  "0 = 0, div por 3"),
            ("11",   True,  "11₂ = 3, div por 3"),
            ("110",  True,  "110₂ = 6, div por 3"),
            ("1001", True,  "1001₂ = 9, div por 3"),
            ("1100", True,  "1100₂ = 12, div por 3"),
            ("1111", True,  "1111₂ = 15, div por 3"),
            ("1",    False, "1₂ = 1, NO div por 3"),
            ("10",   False, "10₂ = 2, NO div por 3"),
            ("100",  False, "100₂ = 4, NO div por 3"),
            ("101",  False, "101₂ = 5, NO div por 3"),
            ("111",  False, "111₂ = 7, NO div por 3"),
            ("",     False, "Cadena vacía"),
        ]
    },
]

# ─── Motor de pruebas ────────────────────────────────────────────────────────

def run_automata(automata_name: str, entrada: str) -> bool:
    """Decide qué autómata usar según el nombre del test."""
    mapping = {
        "email_dfa":      lambda s: email_dfa.accepts(s),
        "phone_dfa":      lambda s: phone_dfa.accepts(s),
        "date_dfa":       lambda s: date_dfa.accepts(s),
        "iso_date_dfa":   lambda s: iso_date_dfa.accepts(s),
        "url_dfa":        lambda s: url_dfa.accepts(s),
        "plate_dfa":      lambda s: plate_dfa.accepts(s),
        "cedula_dfa":     lambda s: cedula_dfa.accepts(s),
        "ipv4_dfa":       lambda s: ipv4_dfa.accepts(s),
        "username_dfa":   lambda s: username_dfa.accepts(s),
        "password":       lambda s: validate_password(s),
        "nfa_ends_ab":    lambda s: nfa_ends_ab.accepts(s),
        "dfa_binary_div3":lambda s: dfa_binary_div3.accepts(s),
    }
    # Detectar cuál usar
    key = automata_name.split("(")[1].rstrip(")") if "(" in automata_name else automata_name
    if key == "validate_password" or "Composición" in automata_name:
        key = "password"
    runner = mapping.get(key)
    if runner is None:
        return None
    return runner(entrada)


def print_header():
    print()
    print(BOLD + CYAN + "=" * 72 + RESET)
    print(BOLD + CYAN + "  SISTEMA DE VALIDACIÓN DE PATRONES — CASOS DE PRUEBA" + RESET)
    print(BOLD + CYAN + "  Lenguajes Formales y Autómatas | Python" + RESET)
    print(BOLD + CYAN + "=" * 72 + RESET)
    print()


def print_section(test: dict, section_num: int) -> tuple[int, int]:
    """Imprime una sección de pruebas y retorna (passed, total)."""
    passed = 0
    failed = 0
    errors  = []

    print(BOLD + f"  {test['icon']}  [{section_num}] {test['name']}" + RESET)
    print(DIM + f"      Autómata: {test['automata']}" + RESET)
    print(DIM + f"      {test['description']}" + RESET)
    print()

    # Cabecera de tabla
    print(f"  {'#':>3}  {'Entrada':<30} {'Esperado':<10} {'Obtenido':<10} {'Estado'}")
    print("  " + "─" * 65)

    for i, (entrada, esperado, desc) in enumerate(test["cases"], 1):
        obtenido = run_automata(test["automata"], entrada)

        if obtenido is None:
            estado_str = YELLOW + "  ? ERROR" + RESET
            failed += 1
        elif obtenido == esperado:
            estado_str = GREEN + "  ✓ PASS " + RESET + DIM + f"← {desc}" + RESET
            passed += 1
        else:
            estado_str = RED + "  ✗ FAIL " + RESET + DIM + f"← {desc}" + RESET
            failed += 1
            errors.append((entrada, esperado, obtenido, desc))

        entrada_display = repr(entrada) if len(entrada) <= 28 else repr(entrada[:25] + "...")
        esp_str  = GREEN + "ACEPTA" + RESET if esperado else RED + "RECHAZA" + RESET
        obt_str  = (GREEN + "ACEPTA" + RESET if obtenido else RED + "RECHAZA" + RESET) if obtenido is not None else YELLOW + "ERROR" + RESET

        print(f"  {i:>3}  {entrada_display:<30} {esp_str:<18} {obt_str:<18} {estado_str}")

    total = passed + failed
    color = GREEN if failed == 0 else (YELLOW if passed > failed else RED)
    print()
    print(f"      {color}Resultado: {passed}/{total} pruebas pasaron{RESET}")

    if errors:
        print(f"      {RED}Fallos:{RESET}")
        for entrada, esp, obt, desc in errors:
            print(f"        {RED}✗{RESET} {repr(entrada)!s:<28} esperado={'ACEPTA' if esp else 'RECHAZA'}, obtenido={'ACEPTA' if obt else 'RECHAZA'} — {desc}")

    print()
    print("  " + "─" * 65)
    print()

    return passed, total


def print_summary(results: list[tuple[int, int]]):
    total_pass  = sum(p for p, _ in results)
    total_cases = sum(t for _, t in results)
    total_fail  = total_cases - total_pass
    pct = total_pass / total_cases * 100 if total_cases else 0

    print(BOLD + CYAN + "=" * 72 + RESET)
    print(BOLD + "  RESUMEN GLOBAL" + RESET)
    print(BOLD + CYAN + "=" * 72 + RESET)
    print()
    print(f"  Secciones evaluadas : {len(results)}")
    print(f"  Total de casos      : {total_cases}")
    print(f"  {GREEN}Pruebas pasadas     : {total_pass}{RESET}")
    print(f"  {RED}Pruebas fallidas    : {total_fail}{RESET}")
    print()

    bar_len = 40
    filled  = int(bar_len * pct / 100)
    bar     = GREEN + "█" * filled + RESET + "░" * (bar_len - filled)
    print(f"  Cobertura  [{bar}]  {pct:.1f}%")
    print()

    if total_fail == 0:
        print(f"  {GREEN}{BOLD}✓ Todos los casos pasaron exitosamente.{RESET}")
    else:
        print(f"  {YELLOW}{BOLD}⚠ Algunos casos fallaron — revisar autómatas indicados.{RESET}")
    print()
    print(BOLD + CYAN + "=" * 72 + RESET)
    print()


def run_find_all_demo():
    """Demostración de find_all: extracción de patrones en texto libre."""
    print(BOLD + CYAN + "=" * 72 + RESET)
    print(BOLD + "  DEMOSTRACIÓN — find_all() en texto libre" + RESET)
    print(BOLD + CYAN + "=" * 72 + RESET)
    print()

    text = (
        "Contactar a andres.gomez@empresa.com.co o lrios@dev.empresa.co. "
        "Celular: 3201456789 o +57 3154987621. IP del servidor: 192.168.1.10 "
        "y 10.0.0.254. Portal: https://www.empresa.com.co. "
        "Placa del carro: TKD-847. Cédula: 1023456789. Fecha: 15/03/2024."
    )

    print(f"  Texto de entrada:\n  {DIM}{text}{RESET}\n")

    extracciones = [
        ("Correos",   email_dfa),
        ("Teléfonos", phone_dfa),
        ("IPs",       ipv4_dfa),
        ("URLs",      url_dfa),
        ("Placas",    plate_dfa),
        ("Cédulas",   cedula_dfa),
        ("Fechas",    date_dfa),
    ]

    for nombre, dfa in extracciones:
        found = dfa.find_all(text)
        if found:
            print(f"  {GREEN}✓{RESET} {nombre:<12}: {found}")
        else:
            print(f"  {DIM}  {nombre:<12}: (ninguno encontrado){RESET}")

    print()
    print(BOLD + CYAN + "=" * 72 + RESET)
    print()


def main():
    print_header()

    results = []
    for i, test in enumerate(TEST_SUITE, 1):
        p, t = print_section(test, i)
        results.append((p, t))

    run_find_all_demo()
    print_summary(results)


if __name__ == "__main__":
    main()
