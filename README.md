# Keyboard Remapper

Remapeador experimental em Python 3 para Windows e Linux nativo. Usa um JSON compartilhado, home-row mods, tap-hold e uma camada momentânea de navegação. Não grava teclas digitadas.

## Arquivos

- `main.py`: carrega o JSON e seleciona o backend.
- `engine.py`: regras de tap-hold, camada e alternância.
- `windows.py`: captura e emissão via ctypes/user32.
- `linux.py`: captura via evdev e emissão via uinput.
- `config.json`: configuração do usuário.

## Windows 11

Python 3 instalado nativamente; não executar pelo WSL. Não há dependências pip no Windows. Extraia em uma pasta permanente. No PowerShell:

```powershell
$project = "$HOME\YOUR_PATH\keyboard-remapper"
Set-Location $project
python main.py
```

Teste em um editor de texto antes de configurar a inicialização. Encerre pelo Gerenciador de Tarefas se necessário; Ctrl+C pode não encerrar o loop de mensagens imediatamente. Não execute duas instâncias. Respeite as políticas corporativas; aplicações elevadas podem não aceitar eventos sintéticos de um processo comum.

### Inicialização após login
Para habilidar a inicialização automática ao fazer login
```powershell
$project = "$HOME\Documents\ws-dev\keyboard-remapper"
$python = (Get-Command pythonw.exe -ErrorAction Stop).Source
$startup = [Environment]::GetFolderPath('Startup')
if (!(Test-Path "$project\main.py")) { throw 'main.py nao encontrado' }
$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut("$startup\KeyboardRemapper.lnk")
$shortcut.TargetPath = $python
$shortcut.Arguments = '"' + $project + '\main.py"'
$shortcut.WorkingDirectory = $project
$shortcut.Save()
```

Para desabilitar a inicialização (não encerra o processo atual):
```powershell
Remove-Item "$startup\KeyboardRemapper.lnk"
```

## Linux nativo

Exemplo Ubuntu, projeto em `~/keyboard-remapper`:

```bash
cd ~/keyboard-remapper
python3 -m venv .venv
.venv/bin/python -m pip install evdev
sudo modprobe uinput
sudo .venv/bin/python main.py
```

Se faltar suporte a venv ou compilação de evdev, instale os pacotes apropriados da distribuição (Ubuntu: python3-venv, python3-dev, build-essential). Teste com Ctrl+C ou encerre por outro terminal. O acesso aos dispositivos de entrada é sensível: não use chmod 666 nem conceda acesso indiscriminado. Para execução sem sudo, um administrador deve autorizar acesso aos dispositivos de teclado relevantes e a /dev/uinput. A configuração depende da distribuição e das políticas locais. O backend atual tenta abrir todos os dispositivos enumerados, podendo exigir permissões adicionais ou falhar.

### Inicialização após login (systemd de usuário)

Somente após confirmar que `.venv/bin/python main.py` funciona sem sudo. Crie `~/.config/systemd/user/keyboard-remapper.service` (crie o diretório com `mkdir -p ~/.config/systemd/user`):

```ini
[Unit]
Description=Keyboard Remapper

[Service]
Type=simple
WorkingDirectory=%h/keyboard-remapper
ExecStart=%h/keyboard-remapper/.venv/bin/python main.py
Restart=on-failure
RestartSec=3

[Install]
WantedBy=default.target
```

```bash
systemctl --user daemon-reload
systemctl --user enable --now keyboard-remapper
systemctl --user status keyboard-remapper
journalctl --user -u keyboard-remapper -f
```

Gerenciamento: `systemctl --user stop keyboard-remapper`, `systemctl --user restart keyboard-remapper`, `systemctl --user disable --now keyboard-remapper`.

## Configuração

Edite `config.json` e reinicie o processo. Os exemplos abaixo são trechos para substituir ou editar campos existentes, não arquivos completos. Mantenha os quatro campos obrigatórios: `hold_ms`, `mods`, `layer_key`, `navigation`.

### 1. Tempo de tap-hold

```json
{"hold_ms": 250}
```

Um toque solto antes do limite emite a tecla original. Atingir o limite ou pressionar outra tecla antes de soltar ativa o hold. Por exemplo, 180 torna o hold por tempo mais rápido; 300 dá mais tempo para soltar. Não existe tap-hold-release nem tempo separado por tecla.

### 2. Home-row mods e tap-hold
```json
```
```json
{"mods": {"a":"left_meta","s":"left_alt","d":"left_ctrl","f":"left_shift","j":"right_shift","k":"right_ctrl","l":"right_alt","semicolon":"right_meta"}}
```
```
```
```
```

Toque D: d; segure D e pressione C: Ctrl+C. Toque F: f; segure F e pressione T: Shift+T. Para remover um home-row mod, remova sua entrada. Para desabilitar todos, use `"mods": {}`. O tap sempre é a tecla original; o hold emite uma única tecla, normalmente um modificador. Exemplo alternativo: `"mods": {"a":"left_ctrl"}` substitui todos os mods pelo A/Ctrl. Não use a mesma tecla em mods e layer_key.

### 3. Ativador da camada

```json
{"layer_key":"space"}
```

Toque: espaço. Hold: camada ativa até soltar. Pode trocar por outra tecla reconhecida, por exemplo `"layer_key":"tab"` não é portável nesta versão (tab não está no mapa Windows); use `"layer_key":"g"` como alternativa compatível. Não há layers adicionais ou persistentes.

### 4. Remapeamento na camada

```json
{"navigation":{"h":"left","j":"down","k":"up","l":"right","o":"enter","slash":"backspace","e":"esc"}}
```

Este exemplo reduz a camada a sete entradas. Para manter as outras, edite apenas as entradas desejadas. Teclas ausentes herdam o comportamento base, inclusive home-row mods. Para deixar a camada vazia, use `"navigation": {}`. Não há remapeamento simples na base, macros, combos configuráveis ou no-op.

### Layout atual

| Tecla com Space | Saída |
|---|---|
| H/J/K/L | Esquerda/baixo/cima/direita |
| N/M/,/. | Home/Page Down/Page Up/End |
| / | Backspace |
| O | Enter |
| E | Escape |
| Q/W/R/T/Y/U/I/P | 1/2/4/5/6/7/8/0 |

3 e 9 continuam disponíveis nas teclas numéricas físicas.

### 5. Nomes de teclas compartilhados

Letras `a` a `z`, números `0` a `9`, `space`, `semicolon`, `comma`, `dot`, `slash`, `enter`, `backspace`, `esc`, `left`, `right`, `up`, `down`, `home`, `end`, `page_up`, `page_down`, `delete`, `f12`, `left_ctrl`, `right_ctrl`, `left_shift`, `right_shift`, `left_alt`, `right_alt`, `left_meta`, `right_meta`. Meta equivale a Win/Super. Use nomes minúsculos. Pontuação pode depender do layout físico e lógico; teste em ABNT2. F12 é reservado para alternância quando combinado com Ctrl+Alt.

### 6. Ativar/desativar

Ctrl+Alt+F12 usando os modificadores físicos. Solte as demais teclas antes de alternar. O programa inicia ativo; o atalho não é configurável pelo JSON. Mesmo desativado, o backend ainda intercepta e reemite eventos. Para recarregar, encerre e inicie novamente.

## Validação e limitações

`python -m json.tool config.json` verifica a sintaxe JSON, não os nomes das teclas. `python -m compileall main.py engine.py windows.py linux.py` verifica a sintaxe Python.

Versão experimental: não há testes de integração com teclado físico nesta entrega. O motor promove hold ao pressionar outra tecla, o que pode interferir na digitação rápida. Há limitações na repetição, modificadores compartilhados, múltiplos teclados simultâneos, layout ABNT2, hot-plug no Linux e eventos especiais. O backend Linux não preserva corretamente todos os eventos de repetição. O backend Windows não verifica o resultado de SendInput e pode ocultar exceções no hook. Não há atalho de encerramento emergencial, recarga dinâmica, proteção contra instâncias duplicadas ou validação semântica do JSON. Mantenha o mouse disponível e teste manualmente antes de habilitar a inicialização automática.
