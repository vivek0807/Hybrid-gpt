from pathlib import Path

from app.core.memory_source_config import PROJECT_ROOT

expected_path = PROJECT_ROOT / "config" / "memory_sources.yaml"

print("PROJECT_ROOT:", PROJECT_ROOT)
print("Expected config path:", expected_path)
print("Config exists:", expected_path.exists())

print("\nProject root contents:")
for item in PROJECT_ROOT.iterdir():
    print("-", item.name)

config_dir = PROJECT_ROOT / "config"
print("\nConfig dir exists:", config_dir.exists())

if config_dir.exists():
    print("Config dir contents:")
    for item in config_dir.iterdir():
        print("-", repr(item.name), "full path:", item)