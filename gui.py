"""
=============================================================
 INTERFAZ GRÁFICA DE USUARIO (tkinter)
 Proyecto: Búsqueda y validación de patrones en textos
=============================================================
 Pestañas:
   1. Analizador de Texto — encuentra patrones en texto libre
   2. Validador de Formularios — validación en tiempo real
=============================================================
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext

from text_analyzer import TextAnalyzer
from validators import (
    email_automaton, phone_automaton, date_ddmmyyyy,
    url_automaton, plate_automaton, cedula_automaton,
    ipv4_automaton, username_automaton,
    validate_password, password_strength, password_details,
)


# ──────────────────────────────────────────────────────────────
# PALETA DE COLORES
# ──────────────────────────────────────────────────────────────
C = {
    'bg':        '#F8F9FA',
    'card':      '#FFFFFF',
    'primary':   '#1565C0',
    'accent':    '#1976D2',
    'success':   '#2E7D32',
    'error':     '#C62828',
    'warn':      '#E65100',
    'neutral':   '#616161',
    'border':    '#CFD8DC',
    'highlight': {
        'Correos electrónicos':    '#B3E5FC',
        'Teléfonos colombianos':   '#C8E6C9',
        'Fechas DD/MM/YYYY':       '#FFE0B2',
        'Fechas YYYY-MM-DD (ISO)': '#FFECB3',
        'URLs (http/https)':       '#E1BEE7',
        'Placas vehiculares':      '#FFCDD2',
        'Cédulas colombianas':     '#F0F4C3',
        'Direcciones IPv4':        '#B2EBF2',
    }
}

# Colores de la barra de fortaleza de contraseña
PWD_COLORS = ['#EF5350', '#FF7043', '#FFA726', '#66BB6A', '#43A047', '#2E7D32']


class PatternApp:
    """Aplicación principal de búsqueda y validación de patrones."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Validador de Patrones · Teoría de Lenguajes Formales")
        self.root.geometry("1050x720")
        self.root.minsize(860, 620)
        self.root.configure(bg=C['bg'])

        self._setup_style()

        # Notebook principal
        nb = ttk.Notebook(root)
        nb.pack(fill='both', expand=True, padx=12, pady=8)

        # Pestaña 1: Analizador
        self.tab_a = ttk.Frame(nb, style='Tab.TFrame')
        nb.add(self.tab_a, text='  📄 Analizador de Texto  ')
        self._build_analyzer(self.tab_a)

        # Pestaña 2: Formulario
        self.tab_f = ttk.Frame(nb, style='Tab.TFrame')
        nb.add(self.tab_f, text='  📋 Validador de Formularios  ')
        self._build_form(self.tab_f)

        self.analyzer = TextAnalyzer()

    # ──────────────────────────────────────────────────────────
    # ESTILOS
    # ──────────────────────────────────────────────────────────
    def _setup_style(self):
        s = ttk.Style()
        s.theme_use('clam')

        s.configure('Tab.TFrame',    background=C['bg'])
        s.configure('TFrame',        background=C['bg'])
        s.configure('Card.TFrame',   background=C['card'], relief='flat')

        s.configure('TLabel',        background=C['bg'],   font=('Segoe UI', 10))
        s.configure('Card.TLabel',   background=C['card'], font=('Segoe UI', 10))
        s.configure('H1.TLabel',     background=C['bg'],   font=('Segoe UI', 14, 'bold'),
                    foreground=C['primary'])
        s.configure('H2.TLabel',     background=C['card'], font=('Segoe UI', 11, 'bold'),
                    foreground=C['primary'])
        s.configure('Valid.TLabel',  background=C['card'], font=('Segoe UI', 9),
                    foreground=C['success'])
        s.configure('Error.TLabel',  background=C['card'], font=('Segoe UI', 9),
                    foreground=C['error'])
        s.configure('Neutral.TLabel',background=C['card'], font=('Segoe UI', 9),
                    foreground=C['neutral'])

        s.configure('TButton',       font=('Segoe UI', 10))
        s.configure('Primary.TButton', font=('Segoe UI', 10, 'bold'))
        s.configure('TCheckbutton',  background=C['bg'],   font=('Segoe UI', 9))
        s.configure('TLabelframe',   background=C['bg'],   font=('Segoe UI', 10))
        s.configure('TLabelframe.Label', background=C['bg'], font=('Segoe UI', 10, 'bold'),
                    foreground=C['primary'])
        s.configure('TEntry',        font=('Courier', 10))
        s.configure('TNotebook',     background=C['bg'])
        s.configure('TNotebook.Tab', font=('Segoe UI', 10), padding=[8, 4])

    # ══════════════════════════════════════════════════════════
    # PESTAÑA 1: ANALIZADOR DE TEXTO
    # ══════════════════════════════════════════════════════════
    def _build_analyzer(self, parent):
        parent.columnconfigure(0, weight=3)
        parent.columnconfigure(1, weight=2)
        parent.rowconfigure(1, weight=1)

        # ── Encabezado ──
        hdr = ttk.Frame(parent)
        hdr.grid(row=0, column=0, columnspan=2, sticky='ew', padx=10, pady=(10, 5))
        ttk.Label(hdr, text="Analizador de Patrones en Texto Libre",
                  style='H1.TLabel').pack(side='left')
        ttk.Label(hdr,
                  text="Sin librería re · Autómatas Finitos",
                  font=('Segoe UI', 9), foreground=C['neutral'],
                  background=C['bg']).pack(side='left', padx=12, pady=3)

        # ── Panel izquierdo: entrada ──
        left = ttk.LabelFrame(parent, text="Texto de entrada")
        left.grid(row=1, column=0, sticky='nsew', padx=(10, 5), pady=5)
        left.rowconfigure(1, weight=1)
        left.columnconfigure(0, weight=1)

        # Botones de acción
        btn_row = ttk.Frame(left)
        btn_row.grid(row=0, column=0, sticky='ew', pady=(5, 0))
        ttk.Button(btn_row, text="📂 Cargar archivo",
                   command=self._load_file).pack(side='left', padx=3)
        ttk.Button(btn_row, text="📋 Texto ejemplo",
                   command=self._load_example).pack(side='left', padx=3)
        ttk.Button(btn_row, text="🗑 Limpiar",
                   command=self._clear_all).pack(side='left', padx=3)

        self.txt_in = scrolledtext.ScrolledText(
            left, font=('Courier New', 10), wrap='word',
            bg='white', fg='black', relief='flat', bd=2,
            insertbackground='black')
        self.txt_in.grid(row=1, column=0, sticky='nsew', padx=5, pady=5)

        # Selección de patrones
        pf = ttk.LabelFrame(left, text="Patrones a buscar")
        pf.grid(row=2, column=0, sticky='ew', padx=5, pady=5)

        self._pvars = {}
        patterns = list(TextAnalyzer.PATTERNS.keys())
        icons = list(TextAnalyzer.ICONS.values())
        for i, (p, ico) in enumerate(zip(patterns, icons)):
            var = tk.BooleanVar(value=True)
            self._pvars[p] = var
            cb = ttk.Checkbutton(pf, text=f"{ico} {p}", variable=var)
            cb.grid(row=i // 2, column=i % 2, sticky='w', padx=8, pady=2)

        ttk.Button(left, text="🔍  Analizar texto", style='Primary.TButton',
                   command=self._analyze).grid(row=3, column=0, pady=10)

        # ── Panel derecho: resultados ──
        right = ttk.LabelFrame(parent, text="Resultados")
        right.grid(row=1, column=1, sticky='nsew', padx=(5, 10), pady=5)
        right.rowconfigure(0, weight=1)
        right.columnconfigure(0, weight=1)

        self.txt_out = scrolledtext.ScrolledText(
            right, font=('Courier New', 9), wrap='word',
            state='disabled', bg='#FAFAFA', relief='flat')
        self.txt_out.grid(row=0, column=0, sticky='nsew', padx=5, pady=5)

        # Tags para el área de resultados
        self.txt_out.tag_config('header',  font=('Courier New', 10, 'bold'),
                                foreground=C['primary'])
        self.txt_out.tag_config('match',   font=('Courier New', 9, 'bold'),
                                foreground='#1A237E')
        self.txt_out.tag_config('count',   foreground=C['success'])
        self.txt_out.tag_config('empty',   foreground=C['neutral'])
        self.txt_out.tag_config('total',   font=('Courier New', 9, 'bold'),
                                foreground=C['primary'])
        self.txt_out.tag_config('sep',     foreground=C['border'])

        # Tags para resaltar en el texto de entrada
        for pname, color in C['highlight'].items():
            self.txt_in.tag_config(f'hl_{pname}', background=color)

    # ══════════════════════════════════════════════════════════
    # PESTAÑA 2: VALIDADOR DE FORMULARIOS
    # ══════════════════════════════════════════════════════════
    def _build_form(self, parent):
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(1, weight=1)

        ttk.Label(parent, text="Validador de Formularios en Tiempo Real",
                  style='H1.TLabel').grid(row=0, column=0, sticky='w',
                                          padx=15, pady=(10, 5))

        # Canvas + scrollbar para el formulario largo
        canvas = tk.Canvas(parent, bg=C['bg'], highlightthickness=0)
        canvas.grid(row=1, column=0, sticky='nsew', padx=10)
        sb = ttk.Scrollbar(parent, orient='vertical', command=canvas.yview)
        sb.grid(row=1, column=1, sticky='ns')
        canvas.configure(yscrollcommand=sb.set)

        inner = ttk.Frame(canvas)
        inner.bind('<Configure>',
                   lambda e: canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.create_window((0, 0), window=inner, anchor='nw')

        self._entries = {}   # key → (Entry, validator_fn)
        self._status  = {}   # key → Label

        # Definición de campos
        fields = [
            ("Nombre completo",               'name',        None,                 "Mínimo 3 caracteres"),
            ("Correo electrónico",            'email',       email_automaton,      "usuario@dominio.com"),
            ("Contraseña",                    'password',    'pwd',                "Mín. 8 chars, mayúsc., minúsc., dígito, especial"),
            ("Confirmar contraseña",          'confirm',     'confirm',            "Repite la contraseña"),
            ("Número de teléfono (celular)",  'phone',       phone_automaton,      "3XXXXXXXXX  o  +57 3XXXXXXXXX"),
            ("Fecha de nacimiento",           'birth',       date_ddmmyyyy,        "DD/MM/YYYY"),
            ("Nombre de usuario",             'username',    username_automaton,   "3-20 chars, empieza con letra, solo letras/números/_"),
            ("Cédula / Documento",            'cedula',      cedula_automaton,     "6 a 10 dígitos"),
            ("Sitio web personal (opcional)", 'website',     url_automaton,        "https://..."),
            ("Placa vehicular (opcional)",    'plate',       plate_automaton,      "ABC-123  o  ABC-12D"),
        ]

        form_card = ttk.LabelFrame(inner, text="Formulario de Registro", padding=15)
        form_card.pack(fill='x', padx=15, pady=5)

        for idx, (label, key, validator, hint) in enumerate(fields):
            row_f = ttk.Frame(form_card, style='Card.TFrame')
            row_f.pack(fill='x', pady=4)

            # Etiqueta
            lbl = ttk.Label(row_f, text=label + ":", width=28, anchor='w',
                            style='Card.TLabel', font=('Segoe UI', 10))
            lbl.grid(row=0, column=0, sticky='w', padx=(0, 10))

            # Entry
            show = '*' if key in ('password', 'confirm') else ''
            entry = ttk.Entry(row_f, width=32, show=show)
            entry.grid(row=0, column=1, sticky='ew')

            # Hint
            ttk.Label(row_f, text=hint, font=('Segoe UI', 8),
                      foreground=C['neutral'],
                      background=C['bg']).grid(row=1, column=1, sticky='w', pady=(0, 2))

            # Estado
            status_lbl = ttk.Label(row_f, text="", width=38, anchor='w',
                                   style='Neutral.TLabel')
            status_lbl.grid(row=0, column=2, sticky='w', padx=10)

            self._entries[key] = (entry, validator)
            self._status[key]  = status_lbl

            # Barra de fortaleza (solo contraseña)
            if key == 'password':
                self._pwd_bars = []
                bar_row = ttk.Frame(form_card, style='Card.TFrame')
                bar_row.pack(fill='x', pady=(0, 4))
                ttk.Label(bar_row, text=" " * 29 + "Fortaleza:", anchor='w',
                          style='Card.TLabel',
                          font=('Segoe UI', 8)).grid(row=0, column=0, sticky='w')
                bar_frame = ttk.Frame(bar_row, style='Card.TFrame')
                bar_frame.grid(row=0, column=1, sticky='w')
                for _ in range(5):
                    seg = tk.Frame(bar_frame, width=38, height=6,
                                   bg=C['border'], relief='flat')
                    seg.pack(side='left', padx=1)
                    self._pwd_bars.append(seg)

            # Bind validación en tiempo real
            entry.bind('<KeyRelease>', lambda e, k=key: self._on_key(k))

        # Botones de formulario
        btn_frame = ttk.Frame(inner)
        btn_frame.pack(pady=15)
        ttk.Button(btn_frame, text="✅  Enviar formulario", style='Primary.TButton',
                   command=self._submit).pack(side='left', padx=8)
        ttk.Button(btn_frame, text="↺  Limpiar todo",
                   command=self._clear_form).pack(side='left', padx=8)

        self._form_msg = ttk.Label(inner, text="", font=('Segoe UI', 11),
                                   background=C['bg'])
        self._form_msg.pack(pady=5)

    # ══════════════════════════════════════════════════════════
    # LÓGICA DEL ANALIZADOR
    # ══════════════════════════════════════════════════════════
    def _analyze(self):
        text = self.txt_in.get('1.0', 'end-1c')
        if not text.strip():
            messagebox.showwarning("Advertencia", "El campo de texto está vacío.")
            return

        selected = [p for p, v in self._pvars.items() if v.get()]
        if not selected:
            messagebox.showwarning("Advertencia", "Selecciona al menos un patrón.")
            return

        results = self.analyzer.analyze(text, selected)
        self._show_results(results)
        self._highlight_text(results)

    def _show_results(self, results):
        self.txt_out.config(state='normal')
        self.txt_out.delete('1.0', 'end')
        total = 0

        self.txt_out.insert('end', "\n")
        for name, matches in results.items():
            ico = TextAnalyzer.ICONS.get(name, '•')
            if matches:
                self.txt_out.insert('end', f" {ico} {name}\n", 'header')
                self.txt_out.insert('end', f"   {len(matches)} coincidencia(s)\n", 'count')
                for i, (s, e, m) in enumerate(matches, 1):
                    self.txt_out.insert('end', f"   [{i}] ", 'sep')
                    self.txt_out.insert('end', f'"{m}"', 'match')
                    self.txt_out.insert('end', f'  (pos {s}–{e})\n')
                total += len(matches)
            else:
                self.txt_out.insert('end', f" {ico} {name}: ", 'header')
                self.txt_out.insert('end', "sin resultados\n", 'empty')
            self.txt_out.insert('end', "\n")

        self.txt_out.insert('end', "─" * 40 + "\n", 'sep')
        self.txt_out.insert('end', f" Total: {total} coincidencia(s)\n", 'total')
        self.txt_out.config(state='disabled')

    def _highlight_text(self, results):
        """Resalta las coincidencias en el texto de entrada con colores."""
        # Quitar resaltados anteriores
        for pname in C['highlight']:
            self.txt_in.tag_remove(f'hl_{pname}', '1.0', 'end')

        for pname, matches in results.items():
            tag = f'hl_{pname}'
            for start, end, _ in matches:
                s_idx = f"1.0 + {start} chars"
                e_idx = f"1.0 + {end} chars"
                self.txt_in.tag_add(tag, s_idx, e_idx)

    def _load_file(self):
        fp = filedialog.askopenfilename(
            filetypes=[("Texto", "*.txt"), ("CSV", "*.csv"),
                       ("Todos", "*.*")])
        if fp:
            try:
                with open(fp, 'r', encoding='utf-8', errors='replace') as f:
                    content = f.read()
                self.txt_in.delete('1.0', 'end')
                self.txt_in.insert('1.0', content)
            except Exception as ex:
                messagebox.showerror("Error", f"No se pudo abrir el archivo:\n{ex}")

    def _load_example(self):
        sample = """Registro de contactos corporativos - TechSolutions Colombia

Correos electrónicos:
  contacto@techsolutions.co
  soporte.tecnico@empresa.com.co
  no-reply+info@servicios.org
  usuario_invalido@@correo (inválido)

Teléfonos celulares:
  3001234567
  +57 3154987654
  573219876543
  1234567890 (inválido - no empieza en 3)

Sitios web:
  https://www.techsolutions.co
  http://api.empresa.co/v2/docs
  http://sin-punto (inválido)

Fechas importantes:
  Fundación: 15/03/2010
  Reunión:   28/11/2023
  ISO:       2024-01-15

Placas de la flota:
  ABC-123   (formato antiguo)
  XYZ-45E   (formato nuevo)
  ab-123    (inválido - minúsculas)

Documentos de empleados:
  1090512345  (10 dígitos)
  987654321   (9 dígitos)
  12345       (inválido - solo 5 dígitos)

Servidores:
  IP principal: 192.168.1.100
  DNS Google:   8.8.8.8
  Backup:       10.0.0.50
"""
        self.txt_in.delete('1.0', 'end')
        self.txt_in.insert('1.0', sample)

    def _clear_all(self):
        self.txt_in.delete('1.0', 'end')
        for pname in C['highlight']:
            self.txt_in.tag_remove(f'hl_{pname}', '1.0', 'end')
        self.txt_out.config(state='normal')
        self.txt_out.delete('1.0', 'end')
        self.txt_out.config(state='disabled')

    # ══════════════════════════════════════════════════════════
    # LÓGICA DEL FORMULARIO
    # ══════════════════════════════════════════════════════════
    def _on_key(self, key):
        """Valida el campo 'key' al presionar una tecla."""
        self._validate_field(key)
        # Si cambia la contraseña, re-validar confirmación
        if key == 'password':
            if self._entries['confirm'][0].get():
                self._validate_field('confirm')

    def _validate_field(self, key) -> bool:
        entry, validator = self._entries[key]
        value = entry.get()
        lbl   = self._status[key]

        # Campo vacío → neutral
        if not value:
            lbl.config(text="", style='Neutral.TLabel')
            return False

        # ── Nombre ──
        if key == 'name':
            if len(value) >= 3 and any(c.isalpha() for c in value):
                lbl.config(text="✓  Válido", style='Valid.TLabel')
                return True
            lbl.config(text="✗  Mínimo 3 letras", style='Error.TLabel')
            return False

        # ── Contraseña ──
        if key == 'password':
    # ✅ DESPUÉS
            valid, msg = password_details(value)
            strength = password_strength(value)
            # Actualizar barra de fortaleza
            for i, bar in enumerate(self._pwd_bars):
                bar.config(bg=PWD_COLORS[strength] if i < strength else C['border'])
            style = 'Valid.TLabel' if valid else 'Error.TLabel'
            lbl.config(text=("✓  " if valid else "✗  ") + msg, style=style)
            return valid

        # ── Confirmar contraseña ──
        if key == 'confirm':
            pwd_val = self._entries['password'][0].get()
            if value == pwd_val and value:
                lbl.config(text="✓  Contraseñas coinciden", style='Valid.TLabel')
                return True
            lbl.config(text="✗  Las contraseñas no coinciden", style='Error.TLabel')
            return False

        # ── Campos opcionales vacíos ──
        if key in ('website', 'plate') and not value:
            lbl.config(text="(Opcional)", style='Neutral.TLabel')
            return True

        # ── Validación con autómata ──
        if validator is not None:
            if validator.accepts(value):
                lbl.config(text="✓  Formato válido", style='Valid.TLabel')
                return True
            hints = {
                'email':    "✗  Ej: usuario@dominio.com",
                'phone':    "✗  Ej: 3001234567 o +57 3001234567",
                'birth':    "✗  Formato: DD/MM/YYYY",
                'username': "✗  3-20 chars, empieza con letra",
                'cedula':   "✗  6 a 10 dígitos",
                'website':  "✗  Ej: https://www.sitio.com",
                'plate':    "✗  Ej: ABC-123 o ABC-12D",
            }
            lbl.config(text=hints.get(key, "✗  Formato inválido"),
                       style='Error.TLabel')
            return False

        return True

    def _submit(self):
        """Valida todos los campos antes de enviar."""
        all_ok = True
        for key in self._entries:
            entry, _ = self._entries[key]
            # Campos opcionales: skip si vacíos
            if key in ('website', 'plate') and not entry.get():
                continue
            if not entry.get():
                self._status[key].config(
                    text="✗  Campo requerido", style='Error.TLabel')
                all_ok = False
            elif not self._validate_field(key):
                all_ok = False

        if all_ok:
            self._form_msg.config(
                text="✅  ¡Formulario enviado correctamente!",
                foreground=C['success'])
            messagebox.showinfo(
                "Formulario enviado",
                "✅ Todos los campos son válidos.\n¡Registro exitoso!")
        else:
            self._form_msg.config(
                text="❌  Corrige los errores marcados antes de enviar.",
                foreground=C['error'])

    def _clear_form(self):
        for key, (entry, _) in self._entries.items():
            entry.delete(0, 'end')
            self._status[key].config(text="", style='Neutral.TLabel')
        self._form_msg.config(text="")
        for bar in self._pwd_bars:
            bar.config(bg=C['border'])
