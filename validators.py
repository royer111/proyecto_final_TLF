"""
=============================================================
 VALIDADORES DE PATRONES
 Proyecto: Búsqueda y validación de patrones en textos
=============================================================
 NOTA: Este módulo NO usa la librería 're' de Python.
 Cada patrón se implementa como un Autómata Finito (FunctionDFA).

 Patrones implementados:
   1.  Correo electrónico
   2.  Teléfono colombiano (móvil)
   3.  Fecha DD/MM/YYYY
   4.  Fecha YYYY-MM-DD (ISO 8601)
   5.  URL (http / https)
   6.  Placa vehicular colombiana
   7.  Cédula colombiana (CC)
   8.  Dirección IPv4 (con validación 0-255)
   9.  Nombre de usuario
   10. Contraseña segura (validador compuesto)
=============================================================
"""

from automata_engine import FunctionDFA, DFA, NFA, DEAD


# ══════════════════════════════════════════════════════════════
# CONJUNTOS DE CARACTERES COMUNES
# ══════════════════════════════════════════════════════════════

_LOCAL  = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
              '0123456789_%+-')
_ALNUM  = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789')
_ALPHA  = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ')
_DIGITS = set('0123456789')
_UPPER  = set('ABCDEFGHIJKLMNOPQRSTUVWXYZ')
_SPECIAL = set('!@#$%^&*()_+-=[]{}|;\':\",./<>?\\`~')


# ══════════════════════════════════════════════════════════════
# 1. CORREO ELECTRÓNICO
# ══════════════════════════════════════════════════════════════
#
# Patrón: local@dominio.tld
#
# Diagrama de estados:
#   q0: inicio — espera primer char local (no puede ser punto)
#   q1: en parte local
#   q2: punto en parte local (sigue con local)
#   q3: después del '@' — espera primer char de dominio
#   q4: cuerpo del dominio
#   q5: punto en dominio — espera inicio de TLD
#   q6: primer char del TLD (aún no acepta)
#   q7: TLD completo (≥2 chars) — ACCEPT, también acepta multi-nivel .co.uk
#
#   Transiciones clave:
#     q0─[LOCAL_CHAR]──►q1
#     q1─[LOCAL_CHAR]──►q1  │  q1─[.]──►q2  │  q1─[@]──►q3
#     q2─[LOCAL_CHAR]──►q1
#     q3─[ALNUM]───────►q4
#     q4─[ALNUM|-]─────►q4  │  q4─[.]──►q5
#     q5─[ALPHA]───────►q6
#     q6─[ALPHA]───────►q7
#     q7─[ALPHA]───────►q7  │  q7─[.]──►q5  (multi-nivel)

def _email_delta(q, c):
    if q == 0:   return 1 if c in _LOCAL else DEAD
    if q == 1:
        if c in _LOCAL: return 1
        if c == '.':    return 2
        if c == '@':    return 3
        return DEAD
    if q == 2:   return 1 if c in _LOCAL else DEAD
    if q == 3:   return 4 if c in _ALNUM else DEAD
    if q == 4:
        if c in _ALNUM or c == '-': return 4
        if c == '.':                return 5
        return DEAD
    if q == 5:   return 6 if c in _ALPHA else DEAD
    if q == 6:   return 7 if c in _ALPHA else DEAD
    if q == 7:
        if c in _ALPHA: return 7
        if c == '.':    return 5
        return DEAD
    return DEAD

email_automaton = FunctionDFA(
    _email_delta, start=0,
    is_accept_fn=lambda q: q == 7,
    name="Correo electrónico"
)


# ══════════════════════════════════════════════════════════════
# 2. TELÉFONO COLOMBIANO (MÓVIL)
# ══════════════════════════════════════════════════════════════
#
# Formatos reconocidos:
#   A) 3XXXXXXXXX          (10 dígitos locales)
#   B) +573XXXXXXXXX       (con +57 sin espacio)
#   C) +57 3XXXXXXXXX      (con +57 y espacio)
#   D) 573XXXXXXXXX        (con 57 sin +)
#
# Estados (sin colisiones):
#   q0        : inicio
#   q1        : leyó '+'
#   q2        : leyó '+5'
#   q3        : leyó '+57'   → espera '3' o separador
#   q4        : leyó separador (+57[sep]) → espera '3'
#   q20       : leyó '5' (sin +) → espera '7'
#   q21       : leyó '57' (sin +) → espera '3' o separador
#   q5        : leyó el '3' inicial del número local (1/10)
#   q6-q14    : dígitos locales 2-10 (q14 = ACCEPT)
#
#   Diagrama:
#   q0─[+]──►q1─[5]──►q2─[7]──►q3──[3]──────────────────►q5
#                               └─[esp]──►q4──[3]──────►q5
#   q0─[5]──►q20─[7]──►q21──[3]──────────────────────────►q5
#                        └─[esp]──►q4
#   q0─[3]──────────────────────────────────────────────►q5
#
#   q5─[D]►q6─[D]►q7─...►q14(F)   (9 dígitos adicionales)

_SEP = {' ', '-'}

def _phone_delta(q, c):
    if q == 0:
        if c == '+': return 1
        if c == '5': return 20     # posible prefijo 57 sin +
        if c == '3': return 5      # número local directo
        return DEAD

    # ── Camino B/C: +57...
    if q == 1:  return 2  if c == '5' else DEAD
    if q == 2:  return 3  if c == '7' else DEAD
    if q == 3:
        if c == '3':    return 5   # +573...
        if c in _SEP:   return 4   # +57 3... ó +57-3...
        return DEAD
    if q == 4:  return 5  if c == '3' else DEAD   # tras separador

    # ── Camino D: 57... (sin +)
    if q == 20: return 21 if c == '7' else DEAD
    if q == 21:
        if c == '3':    return 5   # 573...
        if c in _SEP:   return 4   # 57 3...
        return DEAD

    # ── Número local: '3' + 9 dígitos → estados q5..q14
    if q == 5:           return 6  if c in _DIGITS else DEAD
    if 6 <= q <= 13:     return (q + 1) if c in _DIGITS else DEAD
    # q14 = 10.° dígito (ACCEPT) — carácter extra → DEAD

    return DEAD

phone_automaton = FunctionDFA(
    _phone_delta, start=0,
    is_accept_fn=lambda q: q == 14,
    name="Teléfono colombiano"
)


# ══════════════════════════════════════════════════════════════
# 3. FECHA DD/MM/YYYY  y  DD-MM-YYYY
# ══════════════════════════════════════════════════════════════
#
# Valida rango de día (01-31) y mes (01-12).
#
# Diagrama de estados:
#   q0─[1-3]──►q1a  │  q0─[0]──►q1b
#   q1a─[0-9]──►q2  (día 10-39, luego se filtra por lógica adicional)
#   q1b─[1-9]──►q2  (día 01-09)
#
# Implementación con verificación semántica integrada en la función delta:
# El truco: guardamos el "primer dígito del día" y "primer dígito del mes"
# en rangos de estados distintos.
#
# Arquitectura simplificada con validación real:
#
#   DÍAS válidos: 01-09 (q0=0, q1=1-9)
#                 10-29 (q0=1 o 2, q1=0-9)
#                 30-31 (q0=3, q1=0-1)
#
#   MESES válidos: 01-09 (q0=0, q1=1-9)
#                  10-12 (q0=1, q1=0-2)
#
# Codificación de estados:
#   q0          : inicio
#   q1          : leído primer dígito del día
#   q2          : leído segundo dígito del día (día completo)
#   q3          : leído separador 1
#   q4          : leído primer dígito del mes
#   q5          : leído segundo dígito del mes (mes completo)
#   q6          : leído separador 2
#   q7-q10      : 4 dígitos del año (q10 = ACCEPT)

_DATE_SEP = {'/', '-'}

def _date_ddmmyyyy_delta(q, c):
    # --- Día ---
    if q == 0:   # primer dígito del día: 0, 1, 2, 3
        if c == '0':              return 10   # día 0x → sub-estado 10
        if c in {'1', '2'}:       return 11   # día 1x o 2x → sub-estado 11
        if c == '3':              return 12   # día 3x → sub-estado 12
        return DEAD
    if q == 10:  # día 0x: segundo dígito 1-9
        return 2 if c in {'1','2','3','4','5','6','7','8','9'} else DEAD
    if q == 11:  # día 1x o 2x: segundo dígito 0-9
        return 2 if c in _DIGITS else DEAD
    if q == 12:  # día 3x: segundo dígito 0-1
        return 2 if c in {'0','1'} else DEAD

    if q == 2:   return 3 if c in _DATE_SEP else DEAD   # separador 1

    # --- Mes ---
    if q == 3:   # primer dígito del mes: 0 o 1
        if c == '0':  return 20   # mes 0x → sub-estado 20
        if c == '1':  return 21   # mes 1x → sub-estado 21
        return DEAD
    if q == 20:  # mes 0x: segundo dígito 1-9
        return 5 if c in {'1','2','3','4','5','6','7','8','9'} else DEAD
    if q == 21:  # mes 1x: segundo dígito 0-2 (oct, nov, dic)
        return 5 if c in {'0','1','2'} else DEAD

    if q == 5:   return 6 if c in _DATE_SEP else DEAD   # separador 2

    # --- Año (4 dígitos) ---
    if q == 6:   return 7  if c in _DIGITS else DEAD
    if q == 7:   return 8  if c in _DIGITS else DEAD
    if q == 8:   return 9  if c in _DIGITS else DEAD
    if q == 9:   return 10 if c in _DIGITS else DEAD   # ← ACCEPT (reutilizamos q10?? No!)

    # PROBLEMA: colisión con q10 del día! Usar q30 para el año final
    return DEAD

# Rediseñamos con nombres de estado sin colisión:
def _date_ddmmyyyy_delta_v2(q, c):
    # q0: inicio
    # Día: estados 1-5
    # Separador1: estado 6
    # Mes: estados 7-11
    # Separador2: estado 12
    # Año: estados 13-16 (q16 = ACCEPT)

    if q == 0:   # 1.° dígito del día
        if c == '0':            return 1   # día 01-09
        if c in {'1','2'}:      return 2   # día 10-29
        if c == '3':            return 3   # día 30-31
        return DEAD
    if q == 1:   # día 0x: 2.° dígito 1-9
        return 4 if c in {'1','2','3','4','5','6','7','8','9'} else DEAD
    if q == 2:   # día 1x-2x: 2.° dígito 0-9
        return 4 if c in _DIGITS else DEAD
    if q == 3:   # día 3x: 2.° dígito 0-1
        return 4 if c in {'0','1'} else DEAD
    if q == 4:   # separador 1
        return 5 if c in _DATE_SEP else DEAD
    if q == 5:   # 1.° dígito del mes
        if c == '0':  return 6   # mes 01-09
        if c == '1':  return 7   # mes 10-12
        return DEAD
    if q == 6:   # mes 0x: 2.° dígito 1-9
        return 8 if c in {'1','2','3','4','5','6','7','8','9'} else DEAD
    if q == 7:   # mes 1x: 2.° dígito 0-2
        return 8 if c in {'0','1','2'} else DEAD
    if q == 8:   # separador 2
        return 9 if c in _DATE_SEP else DEAD
    # 4 dígitos del año
    if q == 9:   return 10 if c in _DIGITS else DEAD
    if q == 10:  return 11 if c in _DIGITS else DEAD
    if q == 11:  return 12 if c in _DIGITS else DEAD
    if q == 12:  return 13 if c in _DIGITS else DEAD
    return DEAD

date_ddmmyyyy = FunctionDFA(
    _date_ddmmyyyy_delta_v2, start=0,
    is_accept_fn=lambda q: q == 13,
    name="Fecha DD/MM/YYYY"
)


# ══════════════════════════════════════════════════════════════
# 4. FECHA ISO 8601 — YYYY-MM-DD
# ══════════════════════════════════════════════════════════════
#
# Valida: YYYY-MM-DD con mes 01-12 y día 01-31
#
# Estados:
#   q0-q3 : 4 dígitos del año
#   q4    : guión tras el año
#   q5,q6 : mes (1.° dígito: 0 ó 1)
#   q7    : guión tras el mes
#   q8,q9 : día (1.° dígito: 0, 1, 2 ó 3)
#   q10   : ACCEPT

def _date_iso_delta(q, c):
    # 4 dígitos de año
    if 0 <= q <= 2: return (q+1) if c in _DIGITS else DEAD
    if q == 3:      return 4     if c in _DIGITS else DEAD
    if q == 4:      return 5     if c == '-'     else DEAD
    # Mes
    if q == 5:
        if c == '0': return 6   # mes 01-09
        if c == '1': return 7   # mes 10-12
        return DEAD
    if q == 6: return 8 if c in {'1','2','3','4','5','6','7','8','9'} else DEAD
    if q == 7: return 8 if c in {'0','1','2'} else DEAD
    if q == 8:  return 9 if c == '-' else DEAD
    # Día
    if q == 9:
        if c == '0':            return 10
        if c in {'1','2'}:      return 11
        if c == '3':            return 12
        return DEAD
    if q == 10: return 13 if c in {'1','2','3','4','5','6','7','8','9'} else DEAD
    if q == 11: return 13 if c in _DIGITS else DEAD
    if q == 12: return 13 if c in {'0','1'} else DEAD
    return DEAD

date_iso = FunctionDFA(
    _date_iso_delta, start=0,
    is_accept_fn=lambda q: q == 13,
    name="Fecha YYYY-MM-DD"
)


# ══════════════════════════════════════════════════════════════
# 5. URL (http / https)
# ══════════════════════════════════════════════════════════════
#
# Patrón: (http|https)://dominio.tld[/ruta]

_URL_ALNUM = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789')
_PATH_CHARS = _URL_ALNUM | set('-._~:/?#[]@!$&\'()*+,;=%')

def _url_delta(q, c):
    _prefix = {0:'h', 1:'t', 2:'t', 3:'p'}
    if q in _prefix:  return (q+1) if c == _prefix[q] else DEAD
    if q == 4:
        if c == ':':  return 6
        if c == 's':  return 5
        return DEAD
    if q == 5:        return 6  if c == ':'        else DEAD
    if q == 6:        return 7  if c == '/'        else DEAD
    if q == 7:        return 8  if c == '/'        else DEAD
    if q == 8:        return 9  if c in _URL_ALNUM else DEAD
    if q == 9:
        if c in _URL_ALNUM or c == '-': return 9
        if c == '.':  return 10
        return DEAD
    if q == 10:       return 11 if c in _ALPHA     else DEAD
    if q == 11:
        if c in _URL_ALNUM or c == '-': return 11
        if c == '.':  return 10
        if c in {'/', '?', '#'}: return 12
        return DEAD
    if q == 12:       return 12 if c in _PATH_CHARS else DEAD
    return DEAD

url_automaton = FunctionDFA(
    _url_delta, start=0,
    is_accept_fn=lambda q: q in {11, 12},
    name="URL (http/https)"
)


# ══════════════════════════════════════════════════════════════
# 6. PLACA VEHICULAR COLOMBIANA
# ══════════════════════════════════════════════════════════════
#
# Formatos:
#   Antiguo: ABC-123  (3 letras + guión + 3 dígitos)
#   Nuevo:   ABC-12D  (3 letras + guión + 2 dígitos + 1 letra)

def _plate_delta(q, c):
    if q == 0: return 1 if c in _UPPER   else DEAD
    if q == 1: return 2 if c in _UPPER   else DEAD
    if q == 2: return 3 if c in _UPPER   else DEAD
    if q == 3: return 4 if c == '-'      else DEAD
    if q == 4: return 5 if c in _DIGITS  else DEAD
    if q == 5: return 6 if c in _DIGITS  else DEAD
    if q == 6:
        if c in _DIGITS: return 7   # ABC-123 (ACCEPT)
        if c in _UPPER:  return 8   # ABC-12D (ACCEPT)
        return DEAD
    return DEAD

plate_automaton = FunctionDFA(
    _plate_delta, start=0,
    is_accept_fn=lambda q: q in {7, 8},
    name="Placa vehicular colombiana"
)


# ══════════════════════════════════════════════════════════════
# 7. CÉDULA COLOMBIANA (CC)
# ══════════════════════════════════════════════════════════════
#
# Secuencia de 6 a 10 dígitos.

def _cedula_delta(q, c):
    if 0 <= q <= 9: return (q+1) if c in _DIGITS else DEAD
    return DEAD

cedula_automaton = FunctionDFA(
    _cedula_delta, start=0,
    is_accept_fn=lambda q: 6 <= q <= 10,
    name="Cédula colombiana"
)


# ══════════════════════════════════════════════════════════════
# 8. DIRECCIÓN IPv4 (con validación semántica 0-255)
# ══════════════════════════════════════════════════════════════
#
# Valida 4 octetos separados por puntos.
# Cada octeto debe ser 0-255 (validación real de rango).
#
# Estrategia de estados para cada octeto:
#   Un octeto puede ser:
#     1 dígito  : 0-9
#     2 dígitos : 10-99 (cualquier combinación)
#     3 dígitos : 100-199 (1xx), 200-249 (2[0-4]x), 250-255 (25[0-5])
#
# Para cada octeto usamos 7 sub-estados:
#   A: leído un dígito 0 (primer)
#   B: leído un dígito 1 (primer)
#   C: leído un dígito 2 (primer)
#   D: leído un dígito 3-9 (primer) → solo 1 dígito válido (30-90... pero espera punto)
#   Wait, 30-99 son 2 dígitos válidos.
#
# Simplificado: usamos 6 estados por octeto.
# Estado X_0: esperando dígito
# Estado X_1: leyó primer dígito 0     → acepta punto | + segundo dígito cualquiera
# Estado X_2: leyó primer dígito 1     → acepta punto | + segundo dígito cualquiera
# Estado X_3: leyó primer dígito 2     → acepta punto | + segundo dígito 0-5 (para 200-255) o 6-9 solo si eran 26-29
# Estado X_4: leyó "20-24" (dos dígitos, empieza 2[0-4]) → acepta punto | + tercer dígito
# Estado X_5: leyó "25" (dos dígitos) → acepta punto | + tercer dígito 0-5
# Estado X_6: leyó primer dígito 3-9  → acepta punto | + segundo dígito cualquiera
#
# Para simplificar, implementamos con estados numerados.
# 4 octetos × (6 sub-estados) + separadores = ~30 estados.
#
# Nomenclatura: estados del octeto N van del rango [N*7, N*7+6]
# Separadores: estados 28-30

def _make_octet_delta(base, next_sep):
    """
    Genera la función de transición para un octeto IPv4.
    base     : número de estado base del octeto
    next_sep : estado al que ir al leer '.' (final de octeto)
    Retorna una función parcial a incorporar en el delta global.
    """
    # sub-estados dentro del octeto (base + offset):
    # base+0 = inicial del octeto
    # base+1 = leído '0' → válido como octeto completo
    # base+2 = leído '1-9' (1 dígito)
    # base+3 = leído 1x o 2x o 3x-9x (2 dígitos, comienzo con 1 o 3-9)
    # base+4 = leído 2[0-4]x (primer='2', segundo='0-4')
    # base+5 = leído 25 (primer='2', segundo='5')
    # base+6 = leído 2[6-9] (primer='2', segundo='6-9', válido como 2 dígitos)
    pass

# Alternativa más directa: usamos estados lineales por octeto
# y codificamos la lógica de rango explícitamente.
#
# Para cada octeto, tenemos los estados:
#   Ox_a: leído 0 dígitos → espera primer dígito
#   Ox_b: leído primer dígito (distinto de 0)
#   Ox_0: leído '0' solo → puede recibir punto (completo) o más dígitos (00x inválido)
#   ... demasiado complejo con estados explícitos.
#
# Solución práctica: usamos estados que rastrean el valor numérico del octeto.
# Como el DFA debe ser finito y determinista, usamos una función Python que
# mantiene el valor acumulado en el estado (codificado como número de estado).
#
# Codificación: estado = (octeto_idx * 1000) + valor_acumulado
# Esto es académicamente válido: el estado es un entero que codifica el valor.
#
# Separadores entre octetos: estados 10000, 10001, 10002 (tras octeto 1, 2, 3)
# Estado final: 10003 si el 4.° octeto terminó con valor válido.
#
# NOTA: Esto genera "infinitos" estados virtualmente, pero el autómata es
# determinista y finito en la práctica (los valores de octeto van de 0 a 999,
# solo son válidos 0-255).

# Para mantenerlo más académico y legible, implementamos una versión
# con estados explícitos que valida correctamente.

# Estado de codificación:
# q = (num_octeto, digitos_leidos, valor_acumulado)
# Representado como: num_octeto * 10000 + digitos_leidos * 1000 + valor_acumulado

# Definimos 4 grupos de estados, cada uno con sub-estados para el valor:
# GRUPO k (octeto k, 0-indexed):
#   Estado "en octeto k con valor v y d dígitos": k*10000 + d*1000 + v
# Estado SEPARADOR_k (después de octeto k): 50000 + k
# Estado DEAD: -1

_OCT_START = [k * 10000 for k in range(4)]   # inicio de cada octeto
_SEP_STATE = [50000 + k for k in range(3)]    # separador entre octetos k y k+1

def _encode_oct(k, d, v):
    """k=octeto 0-3, d=dígitos leídos 1-3, v=valor acumulado."""
    return k * 10000 + d * 1000 + v

def _decode_oct(state):
    """Retorna (k, d, v) o None si no es estado de octeto."""
    if 0 <= state < 40000:
        k = state // 10000
        remainder = state % 10000
        d = remainder // 1000
        v = remainder % 1000
        return k, d, v
    return None

def _ipv4_delta(q, c):
    # Estado inicial = 0 = octeto 0, 0 dígitos leídos, valor 0
    # Reemplazamos: inicio real es -2 (especial)
    # Para evitar ambigüedad, usamos q=99999 como estado inicial
    pass

# Implementación directa y clara con estados explícitos bien diseñados:
# Usamos 16 estados (4 por octeto) + 3 separadores = 19 estados.
# Cada octeto tiene estados para: inicio, 1 dígito, 2 dígitos, 3 dígitos.
# La validación de rango se hace en las transiciones.

#  Octeto k tiene estados: 4k, 4k+1, 4k+2, 4k+3
#  4k   : inicio del octeto (0 dígitos)  [no es aceptación]
#  4k+1 : 1 dígito leído
#  4k+2 : 2 dígitos leídos
#  4k+3 : 3 dígitos leídos
#  Separador entre octeto k y k+1: estado 16+k (k=0,1,2)

# Pero necesitamos conocer el VALOR del octeto para validar 0-255.
# Con solo 4 estados por octeto no podemos rastrear el valor.
#
# SOLUCIÓN FINAL: FunctionDFA con estado compuesto (k, d, v) codificado.
# k ∈ {0,1,2,3}: índice del octeto actual
# d ∈ {0,1,2,3}: dígitos leídos en el octeto actual
# v ∈ {0..999}: valor acumulado del octeto actual
#
# Codificación: estado = k * 100000 + d * 1000 + v
# Estado especial: 999999 (separador — espera dígito del siguiente octeto)

def _ip_state(k, d, v):    return k * 100000 + d * 1000 + v
def _ip_decode(s):
    if 0 <= s < 400000:
        k = s // 100000; r = s % 100000; d = r // 1000; v = r % 1000
        return k, d, v
    return None

_IP_START = _ip_state(0, 0, 0)  # = 0

def _ipv4_delta_real(q, c):
    info = _ip_decode(q)
    if info is None:
        return DEAD
    k, d, v = info

    if c in _DIGITS:
        digit = int(c)
        if d == 0:   # primer dígito del octeto
            new_v = digit
            return _ip_state(k, 1, new_v)
        elif d == 1:  # segundo dígito
            new_v = v * 10 + digit
            if new_v > 255: return DEAD   # imposible, máx sería 9*10+9=99 aquí... pero con 3 dígitos sí
            # Con 2 dígitos: valor va de 0 a 99 (si primer dígito era 0-9)
            # Pero v puede ser hasta 9, new_v hasta 99 → siempre ≤ 255 con solo 2 dígitos
            return _ip_state(k, 2, new_v)
        elif d == 2:  # tercer dígito
            new_v = v * 10 + digit
            if new_v > 255: return DEAD
            return _ip_state(k, 3, new_v)
        else:  # d == 3 → ya tenemos 3 dígitos, no puede haber más
            return DEAD

    elif c == '.':
        if k < 3 and d >= 1 and 0 <= v <= 255:
            # pasar al siguiente octeto
            return _ip_state(k + 1, 0, 0)
        return DEAD

    return DEAD

# El estado inicial _IP_START = 0 tiene d=0, v=0 → espera primer dígito
# Aceptación: k=3 (último octeto), d≥1, v≤255

ipv4_automaton = FunctionDFA(
    _ipv4_delta_real, start=_IP_START,
    is_accept_fn=lambda q: (
        _ip_decode(q) is not None and
        _ip_decode(q)[0] == 3 and
        _ip_decode(q)[1] >= 1 and
        0 <= _ip_decode(q)[2] <= 255
    ),
    name="Dirección IPv4"
)


# ══════════════════════════════════════════════════════════════
# 9. NOMBRE DE USUARIO
# ══════════════════════════════════════════════════════════════
#
# Reglas: 3-20 chars, inicia con letra, resto letras/dígitos/guión_bajo

_ALNUM_ = _ALNUM | {'_'}

def _username_delta(q, c):
    if q == 0:        return 1    if c in _ALPHA   else DEAD
    if q == 1:        return 2    if c in _ALNUM_  else DEAD
    if 2 <= q <= 19:  return (q+1) if c in _ALNUM_ else DEAD
    return DEAD

username_automaton = FunctionDFA(
    _username_delta, start=0,
    is_accept_fn=lambda q: 3 <= q <= 20,
    name="Nombre de usuario"
)


# ══════════════════════════════════════════════════════════════
# 10. VALIDADOR DE CONTRASEÑA SEGURA (compuesto)
# ══════════════════════════════════════════════════════════════
#
# 4 FunctionDFAs "contiene al menos X" + verificación de longitud.
# Cada DFA tiene 2 estados: q0 (no encontrado) y q1 (encontrado, ACCEPT).

def _make_has_char_dfa(char_set, name):
    def delta(q, c):
        if q == 0: return 1 if c in char_set else 0
        return 1
    return FunctionDFA(delta, start=0, is_accept_fn=lambda q: q == 1, name=name)

_has_upper   = _make_has_char_dfa(set('ABCDEFGHIJKLMNOPQRSTUVWXYZ'), "Contiene mayúscula")
_has_lower   = _make_has_char_dfa(set('abcdefghijklmnopqrstuvwxyz'), "Contiene minúscula")
_has_digit   = _make_has_char_dfa(_DIGITS,   "Contiene dígito")
_has_special = _make_has_char_dfa(_SPECIAL,  "Contiene carácter especial")


def validate_password(password: str) -> bool:
    """
    Valida una contraseña usando múltiples FunctionDFAs (uno por regla).
    Retorna True si cumple todos los criterios, False en caso contrario.
    """
    if len(password) < 8:                    return False
    if not _has_upper.accepts(password):     return False
    if not _has_lower.accepts(password):     return False
    if not _has_digit.accepts(password):     return False
    if not _has_special.accepts(password):   return False
    return True


def password_details(password: str) -> tuple:
    """
    Retorna (es_válida: bool, mensaje: str) para mostrar en la GUI.
    """
    errors = []
    if len(password) < 8:                  errors.append("mínimo 8 caracteres")
    if not _has_upper.accepts(password):   errors.append("al menos una MAYÚSCULA")
    if not _has_lower.accepts(password):   errors.append("al menos una minúscula")
    if not _has_digit.accepts(password):   errors.append("al menos un dígito")
    if not _has_special.accepts(password): errors.append("al menos un carácter especial")
    if errors:
        return False, "Debe tener: " + " | ".join(errors)
    return True, "Contraseña segura ✓"


def password_strength(password: str) -> int:
    """Retorna nivel de fortaleza 0-5 para la barra visual de la GUI."""
    score = 0
    if len(password) >= 8:              score += 1
    if _has_upper.accepts(password):    score += 1
    if _has_lower.accepts(password):    score += 1
    if _has_digit.accepts(password):    score += 1
    if _has_special.accepts(password):  score += 1
    return score


# ══════════════════════════════════════════════════════════════
# EJEMPLO DE NFA — demostración académica
# ══════════════════════════════════════════════════════════════
#
# NFA que reconoce cadenas que TERMINAN en "ab":
#   L = { w ∈ Σ* | w termina en "ab" }
#
# Estados:
#   q0: inicio — bucle sobre CUALQUIER carácter (Σ*)
#   q1: vio 'a' (posible inicio de "ab")
#   q2: vio 'b' después de 'a' — ACCEPT
#
# La clave del no-determinismo:
#   δ(q0, 'a') = {q0, q1}  ← no-determinismo: ¿es este 'a' el penúltimo?
#   δ(q0,  c ) = {q0}      ← para cualquier otro char: seguir en q0
#   δ(q1, 'b') = {q2}      ← completar "ab"
#   δ(q1, 'a') = {q1}      ← 'a' consecutivas: reiniciar en q1
#   δ(q1,  c ) = {q0}      ← cualquier otro: volver a q0 (no era "ab")
#
# Para soportar alfabeto arbitrario usamos el símbolo '*' como comodín.
# El motor NFA revisará '*' si no encuentra la transición exacta.

# Implementamos con NFA extendido que soporta wildcard '*':
class NFAwildcard(NFA):
    """NFA extendido con soporte para carácter comodín '*' en transiciones.
    Si no hay transición exacta (q, c), se usa (q, '*') si existe."""

    def move(self, states, char: str) -> frozenset:
        result = set()
        for q in states:
            result |= self.transitions.get((q, char), set())
            result |= self.transitions.get((q, '*'),  set())   # comodín
        return frozenset(result)


nfa_ends_ab = NFAwildcard(
    transitions={
        (0, 'a'): {0, 1},   # no-determinismo: puede ser el 'a' de "ab"
        (0, '*'): {0},       # cualquier otro carácter: permanecer en q0
        (1, 'b'): {2},       # completar "ab" → ACCEPT
        (1, 'a'): {0, 1},    # otra 'a': puede reiniciar (no-det.)
        (1, '*'): {0},       # cualquier otro: volver a q0
    },
    start=0,
    accept={2}
)


# ══════════════════════════════════════════════════════════════
# EJEMPLO DE DFA (tabla explícita) — divisibilidad por 3 en binario
# ══════════════════════════════════════════════════════════════
#
# Reconoce cadenas binarias NO VACÍAS cuyo valor es divisible por 3.
# Estados = residuo mod 3:  0 (accept), 1, 2
# Estado especial 3: vacío (rechazar cadena vacía)
#
# δ(r, '0') = 2r mod 3
# δ(r, '1') = (2r + 1) mod 3

dfa_binary_div3 = DFA(
    transitions={
        (3,'0'):0, (3,'1'):1,       # desde estado inicial (3)
        (0,'0'):0, (0,'1'):1,
        (1,'0'):2, (1,'1'):0,
        (2,'0'):1, (2,'1'):2,
    },
    start=3,           # estado inicial especial (cadena vacía → no acepta)
    accept={0}         # residuo 0 → divisible por 3
)
