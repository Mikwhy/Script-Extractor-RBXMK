import os
import sys
import subprocess
import re
import time

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
RBXMK_PATH = os.path.join(SCRIPT_DIR, "rbxmk.exe")
INPUT_DIR = os.path.join(SCRIPT_DIR, "input")
OUTPUT_DIR = os.path.join(SCRIPT_DIR, "output")
TEMP_LUA = os.path.join(SCRIPT_DIR, "_temp_extract.lua")

CLASS_SUFFIX = {
    "Script": ".server.lua",
    "LocalScript": ".local.lua",
    "ModuleScript": ".module.lua",
}

# stdout markers for parsing
MARKER_SCRIPT = "===SCRIPT_ENTRY==="
MARKER_SOURCE_START = "===SOURCE_START==="
MARKER_SOURCE_END = "===SOURCE_END==="


def check_prerequisites():
    if not os.path.isfile(RBXMK_PATH):
        print(f"[ERROR] rbxmk.exe not found at: {RBXMK_PATH}")
        print("        Place rbxmk.exe next to this script.")
        sys.exit(1)
    os.makedirs(INPUT_DIR, exist_ok=True)
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def get_rbxl_files():
    return sorted(f for f in os.listdir(INPUT_DIR) if f.lower().endswith(".rbxl"))


def generate_lua_script(rbxl_path_for_lua: str) -> str:
    escaped_path = rbxl_path_for_lua.replace("\\", "/")

    return f'''
local place = fs.read("{escaped_path}", "rbxl")
local scriptCount = 0

local function extractRecursive(instance)
    if instance.ClassName == "Script" or
       instance.ClassName == "LocalScript" or
       instance.ClassName == "ModuleScript" then

        local source = instance.Source or ""
        local fullName = instance:GetFullName()
        scriptCount = scriptCount + 1

        print("{MARKER_SCRIPT}")
        print("PATH:" .. fullName)
        print("CLASS:" .. instance.ClassName)
        print("NAME:" .. instance.Name)
        print("{MARKER_SOURCE_START}")
        print(source)
        print("{MARKER_SOURCE_END}")
    end

    for _, child in ipairs(instance:GetChildren()) do
        extractRecursive(child)
    end
end

extractRecursive(place)
print("TOTAL_SCRIPTS:" .. scriptCount)
'''


def sanitize_name(name: str) -> str:
    name = re.sub(r'[<>:"/\\|?*]', '_', name)
    name = re.sub(r'_+', '_', name)
    name = name.strip(' .')
    return name or "unnamed"


def path_to_folders(full_name: str):
    # turns "game.ServerScriptService.Folder.Script" into folder list + script name
    parts = full_name.split(".")
    if parts and parts[0].lower() in ("game", "datamodel"):
        parts = parts[1:]
    if not parts:
        return [], "unnamed"
    return [sanitize_name(p) for p in parts[:-1]], sanitize_name(parts[-1])


def resolve_unique_path(filepath: str) -> str:
    # handles duplicate names by appending _2, _3 etc
    if not os.path.exists(filepath):
        return filepath

    base, ext = filepath, ""
    for suffix in [".server.lua", ".local.lua", ".module.lua"]:
        if filepath.endswith(suffix):
            base = filepath[:-len(suffix)]
            ext = suffix
            break
    if not ext and filepath.endswith(".lua"):
        base, ext = filepath[:-4], ".lua"

    counter = 2
    while True:
        candidate = f"{base}_{counter}{ext}"
        if not os.path.exists(candidate):
            return candidate
        counter += 1


def parse_and_save_scripts(stdout_text: str, game_output_dir: str) -> int:
    lines = stdout_text.split("\n")
    saved_count = 0
    i = 0

    while i < len(lines):
        line = lines[i]

        if line.strip() == MARKER_SCRIPT:
            full_path = ""
            class_name = ""
            script_name = ""

            i += 1
            while i < len(lines) and lines[i].strip() != MARKER_SOURCE_START:
                stripped = lines[i].strip()
                if stripped.startswith("PATH:"):
                    full_path = stripped[5:]
                elif stripped.startswith("CLASS:"):
                    class_name = stripped[6:]
                elif stripped.startswith("NAME:"):
                    script_name = stripped[5:]
                i += 1

            i += 1  # skip SOURCE_START
            source_lines = []
            while i < len(lines) and lines[i].strip() != MARKER_SOURCE_END:
                source_lines.append(lines[i])
                i += 1

            source_content = "\n".join(source_lines)
            if source_content.endswith("\n"):
                source_content = source_content[:-1]

            folder_parts, name_from_path = path_to_folders(full_path)
            final_name = sanitize_name(script_name) if script_name else name_from_path

            suffix = CLASS_SUFFIX.get(class_name, ".lua")
            filename = final_name + suffix

            target_dir = game_output_dir
            for part in folder_parts:
                target_dir = os.path.join(target_dir, part)
            os.makedirs(target_dir, exist_ok=True)

            filepath = resolve_unique_path(os.path.join(target_dir, filename))

            with open(filepath, "w", encoding="utf-8") as f:
                f.write(source_content)

            saved_count += 1
            rel_path = os.path.relpath(filepath, game_output_dir)
            print(f"    [{saved_count}] {rel_path}  ({class_name}, {len(source_content)} chars)")

        i += 1

    return saved_count


def extract_rbxl(rbxl_filename: str):
    rbxl_path = os.path.join(INPUT_DIR, rbxl_filename)
    game_name = os.path.splitext(rbxl_filename)[0]
    game_output_dir = os.path.join(OUTPUT_DIR, sanitize_name(game_name))

    print(f"\n{'='*60}")
    print(f"  Extracting: {rbxl_filename}")
    print(f"  Output:     {game_output_dir}")
    print(f"{'='*60}")

    lua_code = generate_lua_script(rbxl_path)
    with open(TEMP_LUA, "w", encoding="utf-8") as f:
        f.write(lua_code)

    start_time = time.time()
    try:
        result = subprocess.run(
            [RBXMK_PATH, "run", TEMP_LUA],
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            cwd=SCRIPT_DIR,
            timeout=300,
        )
    except subprocess.TimeoutExpired:
        print("  [ERROR] rbxmk timed out after 300 seconds")
        return 0
    except FileNotFoundError:
        print(f"  [ERROR] Could not run rbxmk at: {RBXMK_PATH}")
        return 0
    finally:
        if os.path.exists(TEMP_LUA):
            os.remove(TEMP_LUA)

    elapsed = time.time() - start_time

    if result.returncode != 0:
        print(f"  [ERROR] rbxmk exited with code {result.returncode}")
        if result.stderr:
            for err_line in result.stderr.strip().split("\n")[:10]:
                print(f"    stderr: {err_line}")
        return 0

    print(f"\n  Scripts found:")
    saved = parse_and_save_scripts(result.stdout, game_output_dir)
    print(f"\n  Done: {saved} scripts extracted in {elapsed:.1f}s")
    return saved


def main():
    print("=" * 60)
    print("  MundyExtractor - Roblox Script Extractor")
    print("=" * 60)

    check_prerequisites()
    rbxl_files = get_rbxl_files()

    if not rbxl_files:
        print(f"\n  No .rbxl files found in: {INPUT_DIR}")
        print("  Drop your .rbxl files there and run again.")
        sys.exit(0)

    print(f"\n  Found {len(rbxl_files)} file(s) in input/:")
    for f in rbxl_files:
        size_mb = os.path.getsize(os.path.join(INPUT_DIR, f)) / (1024 * 1024)
        print(f"    - {f}  ({size_mb:.1f} MB)")

    total_scripts = 0
    for rbxl_file in rbxl_files:
        count = extract_rbxl(rbxl_file)
        total_scripts += count

    print(f"\n{'='*60}")
    print(f"  TOTAL: {total_scripts} scripts from {len(rbxl_files)} file(s)")
    print(f"  Output directory: {OUTPUT_DIR}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
