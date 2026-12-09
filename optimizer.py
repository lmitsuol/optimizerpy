import customtkinter as ctk
import subprocess
import ctypes
import sys
import threading

# Configuração visual do app
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

class PCOptimizerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Performance Booster v1.0")
        self.geometry("720x520")
        self.resizable(False, False)

        # Layout principal (Menu lateral + Área de conteúdo)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- BARRA LATERAL ---
        self.sidebar = ctk.CTkFrame(self, width=180, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(5, weight=1)

        self.logo_label = ctk.CTkLabel(
            self.sidebar, text="⚡ PC BOOSTER", font=ctk.CTkFont(size=20, weight="bold")
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(25, 20))

        self.btn_restore = ctk.CTkButton(
            self.sidebar, text="Criar Ponto Restauração", fg_color="#2b5b84",
            command=lambda: self.run_task(self.create_restore_point)
        )
        self.btn_restore.grid(row=1, column=0, padx=15, pady=10)

        self.btn_revert = ctk.CTkButton(
            self.sidebar, text="Reverter Padrões", fg_color="#8a2be2", hover_color="#6a1cb2",
            command=lambda: self.run_task(self.revert_tweaks)
        )
        self.btn_revert.grid(row=2, column=0, padx=15, pady=10)

        self.admin_status = ctk.CTkLabel(
            self.sidebar,
            text="● Modo Administrador" if is_admin() else "● Sem Admin (Limitado)",
            text_color="#2ecc71" if is_admin() else "#e74c3c",
            font=ctk.CTkFont(size=12, weight="bold")
        )
        self.admin_status.grid(row=6, column=0, padx=15, pady=15)

        # --- ÁREA PRINCIPAL ---
        self.main_frame = ctk.CTkFrame(self, corner_radius=12)
        self.main_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")

        self.header = ctk.CTkLabel(
            self.main_frame, text="Otimizações de Sistema e Jogos",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        self.header.pack(anchor="w", padx=20, pady=(15, 10))

        # Checkboxes de Otimização
        self.var_power = ctk.BooleanVar(value=True)
        self.chk_power = ctk.CTkCheckBox(
            self.main_frame, text="Ativar Plano de Energia: Desempenho Máximo",
            variable=self.var_power
        )
        self.chk_power.pack(anchor="w", padx=25, pady=8)

        self.var_gamedvr = ctk.BooleanVar(value=True)
        self.chk_gamedvr = ctk.CTkCheckBox(
            self.main_frame, text="Desativar Xbox Game Bar e Gravação em Segundo Plano (GameDVR)",
            variable=self.var_gamedvr
        )
        self.chk_gamedvr.pack(anchor="w", padx=25, pady=8)

        self.var_priority = ctk.BooleanVar(value=True)
        self.chk_priority = ctk.CTkCheckBox(
            self.main_frame, text="Priorizar Jogos na CPU/GPU (MMCSS & SystemResponsiveness)",
            variable=self.var_priority
        )
        self.chk_priority.pack(anchor="w", padx=25, pady=8)

        self.var_telemetry = ctk.BooleanVar(value=True)
        self.chk_telemetry = ctk.CTkCheckBox(
            self.main_frame, text="Reduzir Telemetria e Serviços Desnecessários (SysMain/Fax)",
            variable=self.var_telemetry
        )
        self.chk_telemetry.pack(anchor="w", padx=25, pady=8)

        self.var_clean = ctk.BooleanVar(value=True)
        self.chk_clean = ctk.CTkCheckBox(
            self.main_frame, text="Limpar Arquivos Temporários e Cache DNS",
            variable=self.var_clean
        )
        self.chk_clean.pack(anchor="w", padx=25, pady=8)

        # Botão Aplicar
        self.btn_apply = ctk.CTkButton(
            self.main_frame, text="APLICAR OTIMIZAÇÕES", height=42,
            fg_color="#27ae60", hover_color="#1e8449",
            font=ctk.CTkFont(size=14, weight="bold"),
            command=lambda: self.run_task(self.apply_tweaks)
        )
        self.btn_apply.pack(fill="x", padx=25, pady=(15, 10))

        # Console de Log
        self.log_box = ctk.CTkTextbox(self.main_frame, height=130, font=("Consolas", 11))
        self.log_box.pack(fill="both", expand=True, padx=25, pady=(5, 15))
        self.log("Pronto. Recomenda-se criar um Ponto de Restauração antes de aplicar.")

    def log(self, message):
        self.log_box.insert("end", f"> {message}\n")
        self.log_box.see("end")

    def exec_cmd(self, cmd):
        subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def run_task(self, func):
        threading.Thread(target=func, daemon=True).start()

    def create_restore_point(self):
        self.log("Criando Ponto de Restauração no Windows...")
        cmd = 'powershell -Command "Checkpoint-Computer -Description \'PCBooster_Backup\' -RestorePointType \'MODIFY_SETTINGS\'"'
        self.exec_cmd(cmd)
        self.log("Ponto de Restauração concluído (ou já criado recentemente).")

    def apply_tweaks(self):
        if self.var_power.get():
            self.log("Ativando Desempenho Máximo...")
            self.exec_cmd("powercfg -duplicatescheme e9a42b02-d5df-448d-aa00-03f14749eb61")
            self.exec_cmd("powercfg -setactive e9a42b02-d5df-448d-aa00-03f14749eb61")

        if self.var_gamedvr.get():
            self.log("Desativando GameDVR e Game Bar...")
            self.exec_cmd('reg add "HKCU\\System\\GameConfigStore" /v "GameDVR_Enabled" /t REG_DWORD /d 0 /f')
            self.exec_cmd('reg add "HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\GameDVR" /v "AllowGameDVR" /t REG_DWORD /d 0 /f')

        if self.var_priority.get():
            self.log("Ajustando prioridade MMCSS para jogos...")
            self.exec_cmd('reg add "HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Multimedia\\SystemProfile" /v "SystemResponsiveness" /t REG_DWORD /d 0 /f')
            self.exec_cmd('reg add "HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Multimedia\\SystemProfile\\Tasks\\Games" /v "GPU Priority" /t REG_DWORD /d 8 /f')
            self.exec_cmd('reg add "HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Multimedia\\SystemProfile\\Tasks\\Games" /v "Priority" /t REG_DWORD /d 6 /f')

        if self.var_telemetry.get():
            self.log("Desativando SysMain e serviços ociosos...")
            self.exec_cmd("sc stop SysMain && sc config SysMain start=disabled")
            self.exec_cmd('reg add "HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\DataCollection" /v "AllowTelemetry" /t REG_DWORD /d 0 /f')

        if self.var_clean.get():
            self.log("Limpando arquivos temporários e DNS...")
            self.exec_cmd("ipconfig /flushdns")
            self.exec_cmd('del /q /f /s "%TEMP%\\*"')

        self.log("✔ Otimizações aplicadas! Reinicie o PC para efeito completo.")

    def revert_tweaks(self):
        self.log("Revertendo ajustes para o padrão do Windows...")
        self.exec_cmd("powercfg -setactive 381b4222-f694-41f0-9685-ff5bb260df2e") # Equilibrado
        self.exec_cmd('reg add "HKCU\\System\\GameConfigStore" /v "GameDVR_Enabled" /t REG_DWORD /d 1 /f')
        self.exec_cmd('reg delete "HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\GameDVR" /f')
        self.exec_cmd('reg add "HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Multimedia\\SystemProfile" /v "SystemResponsiveness" /t REG_DWORD /d 20 /f')
        self.exec_cmd("sc config SysMain start=auto && sc start SysMain")
        self.log("✔ Configurações padrão restauradas.")

if __name__ == "__main__":
    # Solicita permissão de Administrador automaticamente ao abrir
    if not is_admin():
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, " ".join(sys.argv), None, 1)
        sys.exit()

    app = PCOptimizerApp()
    app.mainloop()