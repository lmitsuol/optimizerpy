# ⚡ MitsuoBooster

**MitsuoBooster** é um utilitário de otimização e limpeza para Windows desenvolvido em Python com interface moderna em modo escuro. O foco do projeto é aplicar ajustes seguros, nativos e 100% reversíveis para melhorar a estabilidade de FPS, reduzir processos em segundo plano e diminuir a latência em jogos.

**Preview do MitsuoBooster**<img width="1054" height="695" alt="preview" src="https://github.com/user-attachments/assets/424021fe-7ab2-4edf-b7e1-3341b0458f3d" />
---

## 🚀 Funcionalidades

### ⚡ Otimizações de Desempenho e Gaming
* **Plano de Energia:** Desbloqueia e ativa o perfil oculto *Desempenho Máximo* (`Ultimate Performance`).
* **Prioridade MMCSS:** Reserva recursos de CPU e GPU prioritariamente para jogos em tela cheia.
* **Desativação do GameDVR:** Impede gravações e processos da Xbox Game Bar em segundo plano.
* **Rede (Network Throttling):** Remove a limitação de pacotes de rede do Windows para evitar picos de ping.
* **Aceleração do Mouse:** Garante resposta linear 1:1 (*Raw Input*) desativando o aprimoramento de ponteiro.
* **Privacidade e Processos:** Desativa telemetria básica, apps da Microsoft Store em segundo plano e o serviço `SysMain` (ideal para SSD/NVMe).
* **Persistência Automática:** Salva o estado dos interruptores ativados em `%APPDATA%\MitsuoBooster\state.json`.

### 🧹 Limpeza do Sistema
* Remoção de arquivos temporários (`%TEMP%` e `Windows\Temp`).
* Limpeza de cache DNS (`ipconfig /flushdns`).
* Limpeza de cache de miniaturas do Explorador de Arquivos, Prefetch, cache do Windows Update e Lixeira.

### 🛡️ Segurança e Restauração
* **Criação de Ponto de Restauração:** Habilita a proteção no disco `C:` e cria um ponto de backup no Windows antes de qualquer alteração.
* **Reversão Rápida:** Todos os ajustes podem ser desfeitos diretamente pelos switches da interface ou via restauração do sistema (`rstrui.exe`).

---

## 🛠️ Tecnologias Utilizadas

* **Python 3**
* **CustomTkinter** — Interface gráfica moderna em modo escuro
* **Pillow (PIL)** — Geração e manipulação de ícones e logotipo
* **PyInstaller** — Empacotamento em executável único (`.exe`)

---

## 💻 Como Executar

### Rodando pelo código-fonte
1. Clone este repositório:
   ```bash
   git clone [https://github.com/SEU-USUARIO/MitsuoBooster.git](https://github.com/SEU-USUARIO/MitsuoBooster.git)
   cd MitsuoBooster
