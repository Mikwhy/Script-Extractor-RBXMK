<div align="center">

<img src="https://img.shields.io/badge/Roblox-Script_Extractor-ff4444?style=for-the-badge&logo=robloxstudio&logoColor=white" alt="Roblox Script Extractor" />

# Script Extractor RBXMK

**Pull every script out of any `.rbxl` file - organized into proper folders.**

<br />

[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![RBXMK](https://img.shields.io/badge/RBXMK-Powered-E34F26?style=for-the-badge&logo=lua&logoColor=white)](https://github.com/anaminus/rbxmk)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](#license)
[![Windows](https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)](#)
[![No Dependencies](https://img.shields.io/badge/Dependencies-None-orange?style=for-the-badge)](#)

<br />

`Drop .rbxl` &rarr; `python extract.py` &rarr; `Organized .lua files`

<br />

<img src="https://img.shields.io/badge/Scripts-Server%20%7C%20Local%20%7C%20Module-blue?style=flat-square" />
<img src="https://img.shields.io/badge/Speed-270%20scripts%20in%202s-brightgreen?style=flat-square" />
<img src="https://img.shields.io/badge/Services-All%20including%20Workspace-purple?style=flat-square" />

</div>

<br />

---

## What is this

Takes any Roblox place file (`.rbxl`) and extracts **every script** inside it - `Script`, `LocalScript`, `ModuleScript` - from all services including Workspace. Saves them as `.lua` files in a folder structure that mirrors the Roblox hierarchy.

One command. All scripts. Organized.

---

## Output

```
output/
  my_game/
    ServerScriptService/
      Main.server.lua
      Main/
        Modules/
          DataStore.module.lua
          Combat.module.lua
    ReplicatedStorage/
      SharedUtils.module.lua
    StarterPlayer/
      StarterPlayerScripts/
        ClientMain.local.lua
    Workspace/
      NPC/
        AI.server.lua
    StarterGui/
      ShopUI.local.lua
```

Each script gets a type suffix:

| Roblox Class | File Suffix | Example |
|:---|:---|:---|
| `Script` | `.server.lua` | `Main.server.lua` |
| `LocalScript` | `.local.lua` | `PlayerUI.local.lua` |
| `ModuleScript` | `.module.lua` | `Utils.module.lua` |

---

## Quick Start

### 1. Get RBXMK

> Download **rbxmk.exe** from [github.com/anaminus/rbxmk/releases](https://github.com/anaminus/rbxmk/releases) and drop it next to `extract.py`

### 2. Add your files

Put `.rbxl` files in the **`input/`** folder.

### 3. Run

```bash
python extract.py
```

Done. Scripts are in **`output/`**.

---

## How it works

```
 input/game.rbxl
        |
        v
  +-----------+    generates    +------------+
  |  Python   | -------------> |  Lua temp   |
  +-----------+                +------------+
        |                            |
        |       runs rbxmk          |
        | <--------------------------
        |
        |  parses stdout (metadata + source)
        |
        v
  output/game/
    ServerScriptService/
      Main.server.lua
    ReplicatedStorage/
      Utils.module.lua
    ...
```

1. Generates a Lua script that walks the entire `.rbxl` tree
2. Runs it through `rbxmk` in a **single pass** - no slow per-script calls
3. Parses output and saves each script to the right folder
4. Duplicates get auto-renamed (`Script.server.lua` -> `Script_2.server.lua`)

---

## Features

| Feature | Description |
|:---|:---|
| **Single-pass** | One rbxmk call extracts everything |
| **Full hierarchy** | All services including Workspace |
| **Type suffixes** | `.server.lua` / `.local.lua` / `.module.lua` |
| **Duplicate handling** | Auto-renames collisions |
| **Zero dependencies** | Pure Python stdlib |
| **Batch mode** | Drop multiple `.rbxl` files at once |

---

## Requirements

| Requirement | Details |
|:---|:---|
| Python | 3.8+ (no packages needed) |
| rbxmk.exe | [Download here](https://github.com/anaminus/rbxmk/releases) |
| OS | Windows 10/11 |

---

## License

MIT - do whatever you want with it.

---

<div align="center">

<br />

Made by **[Mikwhy](https://github.com/Mikwhy)**

</div>
