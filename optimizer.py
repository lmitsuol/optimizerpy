import customtkinter as ctk
import subprocess
import ctypes
import sys
import threading
import json
import os

try:
    from PIL import Image, ImageDraw, ImageFont
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def resource_path(relative_path):
    """Garante que imagens e ícones funcionem tanto no VS Code quanto dentro do .exe"""
    base_path = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)

def ensure_brand_assets():
    """Gera automaticamente logo.png e mitsuo.ico com um 'M' estilizado caso ainda não existam."""
    if not HAS_PIL or getattr(sys, "frozen", False):
        return

    base_dir = os.path.dirname(os.path.abspath(__file__))
    png_path = os.path.join(base_dir, "logo.png")
    ico_path = os.path.join(base_dir, "mitsuo.ico")

    if not os.path.exists(png_path) or not os.path.exists(ico_path):
        size = 256
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Fundo arredondado escuro com borda azul elétrica
        draw.rounded_rectangle(
            [(8, 8), (size - 8, size - 8)],
            radius=56,
            fill="#0f172a",
            outline="#3b82f6",
            width=10
        )

        # Desenho geométrico moderno da letra "M"
        m_points = [
            (58, 192),   # Base esquerda externa
            (58, 64),    # Topo esquerdo
            (94, 64),    # Topo interno esquerdo
            (128, 122),  # Centro V
            (162, 64),   # Topo interno direito
            (198, 64),   # Topo direito
            (198, 192),  # Base direita externa
            (166, 192),  # Base direita interna
            (166, 114),  # Subida direita
            (128, 174),  # Ponta inferior do V
            (90, 114),   # Subida esquerda
            (90, 192),   # Base esquerda interna
        ]
        draw.polygon(m_points, fill="#f8fafc")

        # Detalhe azul no centro do "M"
        draw.polygon([(114, 64), (142, 64), (128, 92)], fill="#3b82f6")

        if not os.path.exists(png_path):
            img.save(png_path, format="PNG")
        if not os.path.exists(ico_path):
            img.save(ico_path, format="ICO", sizes=[(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)])

class MitsuoBoosterApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("MitsuoBooster")
        self.geometry("1060x670")
        self.minsize(960, 600)
        self.configure(fg_color="#090d16")

        # Define o ícone da janela e barra de tarefas
        ico_file = resource_path("mitsuo.ico")
        if os.path.exists(ico_file):
            try:
                self.iconbitmap(ico_file)
            except Exception:
                pass

        # Caminho fixo em %APPDATA%\MitsuoBooster\state.json
        appdata_dir = os.path.join(os.getenv("APPDATA", os.path.expanduser("~")), "MitsuoBooster")
        os.makedirs(appdata_dir, exist_ok=True)
        self.state_file = os.path.join(appdata_dir, "state.json")

        # Lista de otimizações disponíveis (100% seguras e reversíveis)
        self.tweaks = [
            {
                "id": "power",
                "title": "Plano de Energia: Desempenho Máximo",
                "desc": "Ativa o perfil oculto de energia máxima do Windows para evitar quedas de clock.",
                "tags": ["Desempenho", "Gaming"],
                "on": 'powercfg -duplicatescheme e9a42b02-d5df-448d-aa00-03f14749eb61 && powercfg -setactive e9a42b02-d5df-448d-aa00-03f14749eb61',
                "off": 'powercfg -setactive 381b4222-f694-41f0-9685-ff5bb260df2e'
            },
            {
                "id": "gamedvr",
                "title": "Desativar GameDVR e Gravação em 2º Plano",
                "desc": "Impede a captura automática de tela do Xbox Game Bar durante jogos.",
                "tags": ["Gaming", "Desempenho"],
                "on": 'reg add "HKCU\\System\\GameConfigStore" /v "GameDVR_Enabled" /t REG_DWORD /d 0 /f && reg add "HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\GameDVR" /v "AllowGameDVR" /t REG_DWORD /d 0 /f',
                "off": 'reg add "HKCU\\System\\GameConfigStore" /v "GameDVR_Enabled" /t REG_DWORD /d 1 /f && reg delete "HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\GameDVR" /f'
            },
            {
                "id": "mmcss",
                "title": "Prioridade Máxima para Jogos (MMCSS)",
                "desc": "Reserva recursos de CPU e GPU prioritariamente para aplicações em tela cheia.",
                "tags": ["Gaming", "Desempenho"],
                "on": 'reg add "HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Multimedia\\SystemProfile" /v "SystemResponsiveness" /t REG_DWORD /d 0 /f && reg add "HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Multimedia\\SystemProfile\\Tasks\\Games" /v "GPU Priority" /t REG_DWORD /d 8 /f',
                "off": 'reg add "HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Multimedia\\SystemProfile" /v "SystemResponsiveness" /t REG_DWORD /d 20 /f && reg add "HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Multimedia\\SystemProfile\\Tasks\\Games" /v "GPU Priority" /t REG_DWORD /d 2 /f'
            },
            {
                "id": "bg_apps",
                "title": "Bloquear Apps da Loja em Segundo Plano",
                "desc": "Impede que aplicativos UWP consumam RAM e CPU enquanto estão fechados.",
                "tags": ["Desempenho", "Privacidade"],
                "on": 'reg add "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\BackgroundAccessApplications" /v "GlobalUserDisabled" /t REG_DWORD /d 1 /f',
                "off": 'reg add "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\BackgroundAccessApplications" /v "GlobalUserDisabled" /t REG_DWORD /d 0 /f'
            },
            {
                "id": "telemetry",
                "title": "Reduzir Telemetria do Windows",
                "desc": "Minimiza o envio de dados de diagnóstico em segundo plano para a Microsoft.",
                "tags": ["Privacidade", "Desempenho"],
                "on": 'reg add "HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\DataCollection" /v "AllowTelemetry" /t REG_DWORD /d 0 /f',
                "off": 'reg delete "HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\DataCollection" /v "AllowTelemetry" /f'
            },
            {
                "id": "sysmain",
                "title": "Desativar SysMain (Superfetch)",
                "desc": "Reduz leituras desnecessárias em segundo plano para sistemas com SSD ou NVMe.",
                "tags": ["Desempenho"],
                "on": 'sc stop SysMain && sc config SysMain start=disabled',
                "off": 'sc config SysMain start=auto && sc start SysMain'
            },
            {
                "id": "net_throttle",
                "title": "Remover Limitação de Banda de Rede",
                "desc": "Desativa o Network Throttling Index para evitar picos de latência em jogos online.",
                "tags": ["Rede", "Gaming"],
                "on": 'reg add "HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Multimedia\\SystemProfile" /v "NetworkThrottlingIndex" /t REG_DWORD /d 4294967295 /f',
                "off": 'reg add "HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Multimedia\\SystemProfile" /v "NetworkThrottlingIndex" /t REG_DWORD /d 10 /f'
            },
            {
                "id": "mouse_accel",
                "title": "Desativar Aceleração do Mouse",
                "desc": "Garante curva linear 1:1 (Raw Input) removendo o aprimoramento de ponteiro.",
                "tags": ["Gaming"],
                "on": 'reg add "HKCU\\Control Panel\\Mouse" /v "MouseSpeed" /t REG_SZ /d "0" /f && reg add "HKCU\\Control Panel\\Mouse" /v "MouseThreshold1" /t REG_SZ /d "0" /f && reg add "HKCU\\Control Panel\\Mouse" /v "MouseThreshold2" /t REG_SZ /d "0" /f',
                "off": 'reg add "HKCU\\Control Panel\\Mouse" /v "MouseSpeed" /t REG_SZ /d "1" /f && reg add "HKCU\\Control Panel\\Mouse" /v "MouseThreshold1" /t REG_SZ /d "6" /f && reg add "HKCU\\Control Panel\\Mouse" /v "MouseThreshold2" /t REG_SZ /d "10" /f'
            },
            {
                "id": "bsod",
                "title": "BSOD Detalhado",
                "desc": "Exibe parâmetros técnicos completos caso ocorra uma tela azul no sistema.",
                "tags": ["Desempenho"],
                "on": 'reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\CrashControl" /v "DisplayParameters" /t REG_DWORD /d 1 /f',
                "off": 'reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\CrashControl" /v "DisplayParameters" /t REG_DWORD /d 0 /f'
            }
        ]

        saved_states = self.load_state()
        self.switch_vars = {
            t["id"]: ctk.BooleanVar(value=bool(saved_states.get(t["id"], False)))
            for t in self.tweaks
        }
        self.current_category = "Todos"

        self.setup_layout()
        self.show_page("otimizacoes")

    def load_state(self):
        if os.path.exists(self.state_file):
            try:
                with open(self.state_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, OSError):
                return {}
        return {}

    def save_state(self):
        data = {t_id: var.get() for t_id, var in self.switch_vars.items()}
        try:
            with open(self.state_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4)
        except OSError:
            pass

    def setup_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- MENU LATERAL COM MARCA MITSUOBOOSTER ---
        self.sidebar = ctk.CTkFrame(self, width=230, corner_radius=0, fg_color="#0e1422")
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(7, weight=1)

        brand_box = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand_box.grid(row=0, column=0, padx=18, pady=(24, 24), sticky="ew")

        logo_path = resource_path("logo.png")
        if HAS_PIL and os.path.exists(logo_path):
            logo_img = ctk.CTkImage(
                light_image=Image.open(logo_path),
                dark_image=Image.open(logo_path),
                size=(38, 38)
            )
            ctk.CTkLabel(brand_box, image=logo_img, text="").pack(side="left", padx=(0, 10))
        else:
            # Badge de fallback caso Pillow não esteja instalado
            badge_m = ctk.CTkFrame(
                brand_box, width=38, height=38, corner_radius=10,
                fg_color="#172554", border_width=1, border_color="#3b82f6"
            )
            badge_m.pack(side="left", padx=(0, 10))
            badge_m.pack_propagate(False)
            ctk.CTkLabel(
                badge_m, text="M", font=ctk.CTkFont(size=20, weight="bold"), text_color="#f8fafc"
            ).place(relx=0.5, rely=0.5, anchor="center")

        title_stack = ctk.CTkFrame(brand_box, fg_color="transparent")
        title_stack.pack(side="left")
        ctk.CTkLabel(
            title_stack, text="MITSUO",
            font=ctk.CTkFont(size=18, weight="bold"), text_color="#f8fafc"
        ).pack(anchor="w")
        ctk.CTkLabel(
            title_stack, text="BOOSTER",
            font=ctk.CTkFont(size=11, weight="bold"), text_color="#3b82f6"
        ).pack(anchor="w")

        self.nav_buttons = {}
        nav_items = [
            ("otimizacoes", "⚡  Otimizações"),
            ("limpeza", "🧹  Limpeza"),
            ("restauracao", "🛡️  Restauração"),
        ]

        for idx, (key, label) in enumerate(nav_items, start=1):
            btn = ctk.CTkButton(
                self.sidebar, text=label, anchor="w", height=40, corner_radius=8,
                fg_color="transparent", hover_color="#192338",
                font=ctk.CTkFont(size=14, weight="bold"),
                command=lambda k=key: self.show_page(k)
            )
            btn.grid(row=idx, column=0, padx=14, pady=4, sticky="ew")
            self.nav_buttons[key] = btn

        # Status na base do menu
        status_txt = "● Admin Ativo" if is_admin() else "● Sem Admin"
        status_col = "#3fb950" if is_admin() else "#f85149"
        self.lbl_admin = ctk.CTkLabel(
            self.sidebar, text=status_txt, text_color=status_col,
            font=ctk.CTkFont(size=12, weight="bold")
        )
        self.lbl_admin.grid(row=8, column=0, padx=20, pady=(10, 4), sticky="w")

        self.lbl_feedback = ctk.CTkLabel(
            self.sidebar, text="Pronto.", text_color="#8b949e",
            font=ctk.CTkFont(size=11), wraplength=190, justify="left"
        )
        self.lbl_feedback.grid(row=9, column=0, padx=20, pady=(0, 8), sticky="w")

        ctk.CTkLabel(
            self.sidebar, text="v1.0 • by Mitsuo", text_color="#475569",
            font=ctk.CTkFont(size=10)
        ).grid(row=10, column=0, padx=20, pady=(0, 16), sticky="w")

        # --- CONTAINER PRINCIPAL ---
        self.content = ctk.CTkFrame(self, fg_color="#090d16", corner_radius=0)
        self.content.grid(row=0, column=1, sticky="nsew", padx=25, pady=20)
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(1, weight=1)

    def set_status(self, text):
        self.lbl_feedback.configure(text=text)

    def exec_cmd(self, cmd):
        subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def run_bg(self, func):
        threading.Thread(target=func, daemon=True).start()

    def show_page(self, page_name):
        for key, btn in self.nav_buttons.items():
            btn.configure(
                fg_color="#172554" if key == page_name else "transparent",
                text_color="#60a5fa" if key == page_name else "#cbd5e1"
            )

        for widget in self.content.winfo_children():
            widget.destroy()

        if page_name == "otimizacoes":
            self.build_optimizations_page()
        elif page_name == "limpeza":
            self.build_cleanup_page()
        elif page_name == "restauracao":
            self.build_restore_page()

    # ==========================================================
    # PÁGINA 1: OTIMIZAÇÕES
    # ==========================================================
    def build_optimizations_page(self):
        top_bar = ctk.CTkFrame(self.content, fg_color="transparent")
        top_bar.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        top_bar.grid_columnconfigure(0, weight=1)

        header_row = ctk.CTkFrame(top_bar, fg_color="transparent")
        header_row.grid(row=0, column=0, sticky="ew")
        header_row.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header_row, text="Ajustes de Desempenho",
            font=ctk.CTkFont(size=24, weight="bold"), text_color="#f8fafc"
        ).grid(row=0, column=0, sticky="w")

        active_count = sum(1 for v in self.switch_vars.values() if v.get())
        self.badge_active = ctk.CTkLabel(
            header_row, text=f"{active_count} Ativos", fg_color="#132e21",
            text_color="#3fb950", corner_radius=8, padx=12, pady=4,
            font=ctk.CTkFont(size=12, weight="bold")
        )
        self.badge_active.grid(row=0, column=1, sticky="e")

        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.render_cards())
        search_entry = ctk.CTkEntry(
            top_bar, textvariable=self.search_var, height=38, corner_radius=8,
            fg_color="#111827", border_color="#1e293b",
            placeholder_text="🔍  Buscar ajustes por nome ou descrição..."
        )
        search_entry.grid(row=1, column=0, sticky="ew", pady=(12, 10))

        cat_frame = ctk.CTkFrame(top_bar, fg_color="transparent")
        cat_frame.grid(row=2, column=0, sticky="w")

        self.cat_buttons = {}
        for cat in ["Todos", "Desempenho", "Gaming", "Rede", "Privacidade"]:
            btn = ctk.CTkButton(
                cat_frame, text=cat, width=90, height=30, corner_radius=8,
                font=ctk.CTkFont(size=12, weight="bold"),
                command=lambda c=cat: self.select_category(c)
            )
            btn.pack(side="left", padx=(0, 8))
            self.cat_buttons[cat] = btn

        self.cards_scroll = ctk.CTkScrollableFrame(
            self.content, fg_color="transparent", corner_radius=0
        )
        self.cards_scroll.grid(row=1, column=0, sticky="nsew")
        self.cards_scroll.grid_columnconfigure((0, 1), weight=1)

        self.select_category(self.current_category)

    def select_category(self, category):
        self.current_category = category
        for cat, btn in self.cat_buttons.items():
            btn.configure(
                fg_color="#2563eb" if cat == category else "#111827",
                hover_color="#3b82f6" if cat == category else "#1e293b"
            )
        self.render_cards()

    def render_cards(self):
        for w in self.cards_scroll.winfo_children():
            w.destroy()

        query = self.search_var.get().lower().strip()
        filtered = [
            t for t in self.tweaks
            if (self.current_category == "Todos" or self.current_category in t["tags"])
            and (query in t["title"].lower() or query in t["desc"].lower())
        ]

        for idx, tweak in enumerate(filtered):
            row, col = divmod(idx, 2)
            is_on = self.switch_vars[tweak["id"]].get()

            card = ctk.CTkFrame(
                self.cards_scroll, fg_color="#0f1624", corner_radius=12,
                border_width=1, border_color="#238636" if is_on else "#1e293b"
            )
            card.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")
            card.grid_columnconfigure(0, weight=1)

            top = ctk.CTkFrame(card, fg_color="transparent")
            top.grid(row=0, column=0, padx=16, pady=(14, 6), sticky="ew")
            top.grid_columnconfigure(0, weight=1)

            tags_box = ctk.CTkFrame(top, fg_color="transparent")
            tags_box.grid(row=0, column=0, sticky="w")
            for tag in tweak["tags"]:
                ctk.CTkLabel(
                    tags_box, text=tag, fg_color="#172554", text_color="#93c5fd",
                    corner_radius=6, padx=8, pady=2, font=ctk.CTkFont(size=11)
                ).pack(side="left", padx=(0, 6))

            sw = ctk.CTkSwitch(
                top, text="", width=42, variable=self.switch_vars[tweak["id"]],
                progress_color="#2563eb",
                command=lambda t=tweak, c=card: self.toggle_tweak(t, c)
            )
            sw.grid(row=0, column=1, sticky="e")

            ctk.CTkLabel(
                card, text=tweak["title"], font=ctk.CTkFont(size=15, weight="bold"),
                text_color="#f8fafc", anchor="w"
            ).grid(row=1, column=0, padx=16, pady=(2, 4), sticky="ew")

            ctk.CTkLabel(
                card, text=tweak["desc"], font=ctk.CTkFont(size=12),
                text_color="#94a3b8", wraplength=320, justify="left", anchor="w"
            ).grid(row=2, column=0, padx=16, pady=(0, 14), sticky="ew")

    def toggle_tweak(self, tweak, card):
        state = self.switch_vars[tweak["id"]].get()
        cmd = tweak["on"] if state else tweak["off"]
        card.configure(border_color="#238636" if state else "#1e293b")

        self.save_state()

        active_count = sum(1 for v in self.switch_vars.values() if v.get())
        self.badge_active.configure(text=f"{active_count} Ativos")
        self.set_status(f"{'Ativado' if state else 'Revertido'}: {tweak['title']}")

        self.run_bg(lambda: self.exec_cmd(cmd))

    # ==========================================================
    # PÁGINA 2: LIMPEZA DO SISTEMA
    # ==========================================================
    def build_cleanup_page(self):
        ctk.CTkLabel(
            self.content, text="Limpeza do Sistema",
            font=ctk.CTkFont(size=24, weight="bold"), text_color="#f8fafc"
        ).grid(row=0, column=0, sticky="w", pady=(0, 15))

        scroll = ctk.CTkScrollableFrame(self.content, fg_color="transparent")
        scroll.grid(row=1, column=0, sticky="nsew")
        scroll.grid_columnconfigure(0, weight=1)

        clean_tasks = [
            ("Limpar Arquivos Temporários", "Remove arquivos temporários do usuário e do Windows.", 'del /q /f /s "%TEMP%\\*" & del /q /f /s "C:\\Windows\\Temp\\*"'),
            ("Limpar Arquivos Prefetch", "Exclui caches antigos de inicialização de programas.", 'del /q /f /s "C:\\Windows\\Prefetch\\*"'),
            ("Limpar Cache DNS e Rede", "Renova o cache de resolução de endereços para melhorar conexões.", "ipconfig /flushdns"),
            ("Limpar Cache do Windows Update", "Remove pacotes de atualização já instalados.", 'net stop wuauserv & del /q /f /s "C:\\Windows\\SoftwareDistribution\\Download\\*" & net start wuauserv'),
            ("Limpar Cache de Miniaturas", "Apaga miniaturas em cache do Explorador de Arquivos.", 'del /f /s /q /a "%LocalAppData%\\Microsoft\\Windows\\Explorer\\thumbcache_*.db"'),
            ("Esvaziar Lixeira", "Remove permanentemente os itens da Lixeira do Windows.", 'powershell -Command "Clear-RecycleBin -Force -ErrorAction SilentlyContinue"')
        ]

        for idx, (title, desc, cmd) in enumerate(clean_tasks):
            row_card = ctk.CTkFrame(
                scroll, fg_color="#0f1624", corner_radius=12,
                border_width=1, border_color="#1e293b"
            )
            row_card.grid(row=idx, column=0, pady=6, sticky="ew")
            row_card.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                row_card, text=title, font=ctk.CTkFont(size=15, weight="bold"),
                text_color="#f8fafc"
            ).grid(row=0, column=0, padx=18, pady=(12, 2), sticky="w")

            ctk.CTkLabel(
                row_card, text=desc, font=ctk.CTkFont(size=12),
                text_color="#94a3b8"
            ).grid(row=1, column=0, padx=18, pady=(0, 12), sticky="w")

            ctk.CTkButton(
                row_card, text="Limpar", width=95, height=34, corner_radius=8,
                fg_color="#2563eb", hover_color="#3b82f6",
                font=ctk.CTkFont(size=13, weight="bold"),
                command=lambda c=cmd, t=title: self.run_cleanup(c, t)
            ).grid(row=0, column=1, rowspan=2, padx=18)

    def run_cleanup(self, cmd, title):
        self.set_status(f"Executando: {title}...")
        def task():
            self.exec_cmd(cmd)
            self.set_status(f"✔ Concluído: {title}")
        self.run_bg(task)

    # ==========================================================
    # PÁGINA 3: PONTO DE RESTAURAÇÃO
    # ==========================================================
    def build_restore_page(self):
        ctk.CTkLabel(
            self.content, text="Segurança e Restauração",
            font=ctk.CTkFont(size=24, weight="bold"), text_color="#f8fafc"
        ).grid(row=0, column=0, sticky="w", pady=(0, 15))

        box = ctk.CTkFrame(
            self.content, fg_color="#0f1624", corner_radius=12,
            border_width=1, border_color="#1e293b"
        )
        box.grid(row=1, column=0, sticky="new", pady=6)
        box.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            box, text="Criar Ponto de Restauração do Windows",
            font=ctk.CTkFont(size=16, weight="bold"), text_color="#f8fafc"
        ).grid(row=0, column=0, padx=20, pady=(18, 4), sticky="w")

        ctk.CTkLabel(
            box,
            text="Ativa a proteção no disco C: e salva um ponto de segurança antes de aplicar ajustes no registro.",
            font=ctk.CTkFont(size=13), text_color="#94a3b8", wraplength=550, justify="left"
        ).grid(row=1, column=0, padx=20, pady=(0, 18), sticky="w")

        btn_box = ctk.CTkFrame(box, fg_color="transparent")
        btn_box.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="w")

        ctk.CTkButton(
            btn_box, text="Criar Ponto Agora", height=38, corner_radius=8,
            fg_color="#238636", hover_color="#2ea043",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self.create_restore
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_box, text="Abrir Restauração do Windows", height=38, corner_radius=8,
            fg_color="#1e293b", hover_color="#334155",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=lambda: self.run_bg(lambda: self.exec_cmd("rstrui.exe"))
        ).pack(side="left")

    def create_restore(self):
        self.set_status("Criando Ponto de Restauração...")
        def task():
            cmd = (
                'powershell -Command "'
                'Enable-ComputerRestore -Drive \'C:\\\' -ErrorAction SilentlyContinue; '
                'Checkpoint-Computer -Description \'MitsuoBooster_Backup\' -RestorePointType \'MODIFY_SETTINGS\'"'
            )
            self.exec_cmd(cmd)
            self.set_status("✔ Ponto de Restauração criado.")
        self.run_bg(task)

if __name__ == "__main__":
    if not is_admin():
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, " ".join(sys.argv), None, 1)
        sys.exit()

    ensure_brand_assets()
    app = MitsuoBoosterApp()
    app.mainloop()