"""
=============================================================
 MOTOR DE AUTÓMATAS FINITOS
 Proyecto: Búsqueda y validación de patrones en textos
=============================================================
 NOTA: Este módulo NO usa la librería 're' de Python.
 Toda la lógica de reconocimiento de patrones se implementa
 mediante autómatas finitos construidos desde cero.

 Implementa:
   - DFA  (Autómata Finito Determinista)
   - NFA  (Autómata Finito No Determinista con épsilon)
   - FunctionDFA (DFA con función de transición Python)
=============================================================
"""

DEAD = -1  # Estado trampa/muerto (rechazo)


# ─────────────────────────────────────────────────────────────
# CLASE DFA — Autómata Finito Determinista
# ─────────────────────────────────────────────────────────────
class DFA:
    """
    Autómata Finito Determinista (DFA).

    Definición formal: M = (Q, Σ, δ, q0, F)
      Q  : conjunto finito de estados (enteros)
      Σ  : alfabeto (conjunto de caracteres)
      δ  : función de transición  δ: Q × Σ → Q  (tabla dict)
      q0 : estado inicial
      F  : conjunto de estados de aceptación

    La función de transición se representa como un diccionario:
        transitions = { (estado, caracter): siguiente_estado }

    Si no existe la clave (q, c), se va al DEAD state (-1).
    """

    def __init__(self, transitions: dict, start: int, accept: set):
        """
        Args:
            transitions : {(q, c): q'} — tabla de transición δ
            start       : estado inicial q0
            accept      : conjunto F ⊆ Q de estados de aceptación
        """
        self.transitions = transitions
        self.start = start
        self.accept = set(accept)

    def delta(self, state: int, char: str) -> int:
        """Aplica la función de transición δ(q, c) → q'."""
        return self.transitions.get((state, char), DEAD)

    def accepts(self, s: str) -> bool:
        """
        Ejecuta el DFA sobre la cadena s.
        Retorna True si s ∈ L(M), i.e., el DFA termina en un estado de aceptación.
        """
        q = self.start
        for c in s:
            q = self.delta(q, c)
            if q == DEAD:
                return False
        return q in self.accept

    def find_all(self, text: str) -> list:
        """
        Encuentra todas las subcadenas de 'text' aceptadas por el DFA.
        Estrategia: greedy (coincidencia más larga en cada posición).
        No retorna coincidencias solapadas.

        Returns:
            [(inicio, fin, subcadena), ...]
        """
        matches = []
        i = 0
        while i < len(text):
            best_j = -1
            q = self.start
            for j in range(i, len(text)):
                q = self.delta(q, text[j])
                if q == DEAD:
                    break
                if q in self.accept:
                    best_j = j + 1
            if best_j > i:
                matches.append((i, best_j, text[i:best_j]))
                i = best_j
            else:
                i += 1
        return matches


# ─────────────────────────────────────────────────────────────
# CLASE NFA — Autómata Finito No Determinista
# ─────────────────────────────────────────────────────────────
class NFA:
    """
    Autómata Finito No Determinista con transiciones épsilon (ε-NFA).

    Definición formal: M = (Q, Σ, δ, q0, F)
      δ : Q × (Σ ∪ {ε}) → P(Q)   (subconjuntos de estados)

    La tabla de transición:
        transitions = { (q, c): {q1, q2, ...} }
        Para ε-transiciones, usar None como símbolo:
        transitions = { (q, None): {q1, q2} }

    La simulación usa la construcción de subconjuntos (on-the-fly):
        ε-closure(T) = cierre épsilon del conjunto de estados T
    """

    EPS = None  # Símbolo épsilon ε

    def __init__(self, transitions: dict, start: int, accept: set):
        """
        Args:
            transitions : {(q, c_o_None): {q', q'', ...}}
            start       : estado inicial q0
            accept      : conjunto F de estados de aceptación
        """
        self.transitions = transitions
        self.start = start
        self.accept = set(accept)

    def epsilon_closure(self, states) -> frozenset:
        """
        Clausura épsilon de un conjunto de estados T:
          ε-closure(T) = { q | q alcanzable desde algún p ∈ T por ε-transiciones }
        """
        closure = set(states)
        stack = list(states)
        while stack:
            q = stack.pop()
            for nq in self.transitions.get((q, self.EPS), set()):
                if nq not in closure:
                    closure.add(nq)
                    stack.append(nq)
        return frozenset(closure)

    def move(self, states, char: str) -> frozenset:
        """
        Conjunto de estados alcanzables desde 'states' con el símbolo 'char':
          move(T, c) = ∪ { δ(q, c) | q ∈ T }
        """
        result = set()
        for q in states:
            result |= self.transitions.get((q, char), set())
        return frozenset(result)

    def accepts(self, s: str) -> bool:
        """
        Ejecuta el NFA sobre 's' usando construcción de subconjuntos (on-the-fly).
        Retorna True si s ∈ L(M).
        """
        current = self.epsilon_closure(frozenset({self.start}))
        for c in s:
            current = self.epsilon_closure(self.move(current, c))
            if not current:
                return False
        return bool(current & self.accept)

    def find_all(self, text: str) -> list:
        """Encuentra todas las subcadenas aceptadas por el NFA (greedy)."""
        matches = []
        i = 0
        while i < len(text):
            best_j = -1
            current = self.epsilon_closure(frozenset({self.start}))
            for j in range(i, len(text)):
                current = self.epsilon_closure(self.move(current, text[j]))
                if not current:
                    break
                if current & self.accept:
                    best_j = j + 1
            if best_j > i:
                matches.append((i, best_j, text[i:best_j]))
                i = best_j
            else:
                i += 1
        return matches


# ─────────────────────────────────────────────────────────────
# CLASE FunctionDFA — DFA con transición como función Python
# ─────────────────────────────────────────────────────────────
class FunctionDFA:
    """
    DFA cuya función de transición δ se implementa como función Python.

    Ideal cuando el alfabeto es grande (Unicode, ASCII completo) y
    la tabla de transición explícita ocuparía demasiado espacio.

    Ejemplo de uso:
        def delta(q, c):
            if q == 0 and c.isdigit(): return 1
            if q == 1 and c.isdigit(): return 1
            return -1  # DEAD

        automaton = FunctionDFA(delta, start=0, is_accept_fn=lambda q: q == 1)

    El estado -1 (DEAD) representa rechazo inmediato.
    """

    def __init__(self, delta_fn, start: int, is_accept_fn, name: str = ""):
        """
        Args:
            delta_fn     : función (q: int, c: str) → q': int
                           Retorna DEAD (-1) si no hay transición válida.
            start        : estado inicial q0
            is_accept_fn : función (q: int) → bool
            name         : nombre descriptivo del patrón (para informes)
        """
        self.delta = delta_fn
        self.start = start
        self.is_accept = is_accept_fn
        self.name = name

    def accepts(self, s: str) -> bool:
        """
        Verifica si la cadena completa s es aceptada por el autómata.
        """
        q = self.start
        for c in s:
            q = self.delta(q, c)
            if q == DEAD:
                return False
        return self.is_accept(q)

    def find_all(self, text: str) -> list:
        """
        Encuentra todas las subcadenas de 'text' aceptadas (greedy, sin solapamiento).

        Algoritmo:
          Para cada posición i en el texto:
            - Simula el DFA desde q0
            - Registra la posición j del último estado de aceptación alcanzado
            - Si se encontró alguno, reporta text[i:j] como coincidencia
            - Avanza i al final de la última coincidencia (no solapamiento)

        Returns:
            [(inicio, fin, subcadena), ...]
        """
        matches = []
        i = 0
        n = len(text)
        while i < n:
            best_j = -1
            q = self.start
            for j in range(i, n):
                q = self.delta(q, text[j])
                if q == DEAD:
                    break
                if self.is_accept(q):
                    best_j = j + 1
            if best_j > i:
                matches.append((i, best_j, text[i:best_j]))
                i = best_j
            else:
                i += 1
        return matches
