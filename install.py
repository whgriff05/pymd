import os
from pathlib import Path
import shutil
import sys

# Title
print("pymd install script")
print("-------------------")
print("")

# Get install location
install_location = input("Path to install: ")
install_path = Path(f"{install_location}")
while not install_path.exists() and not install_path.is_dir():
    print(f"Error: {install_location} not found")
    install_location = input("Path to install: ")
    install_path = Path(f"{install_location}")

print("")
result = input(f"Install pymd to {install_location}? (y/N) ")
if result.lower() != "y":
    print("Exiting installer")
    sys.exit(0)
else:
    python_path = shutil.which("python3", mode=os.F_OK | os.X_OK)
    
    with open("pymd", "a") as f:
        print(f"#!{python_path}", file=f)
        with open("pymd.py", "r") as sc:
            for line in sc:
                if line[-1] == "\n":
                    line = line[:-1]
                print(line, file=f)


    source_file = Path("pymd")
    install_path = Path(f"{install_location}/pymd")
    
    try:
        shutil.copy(source_file, install_path)
        os.remove("pymd")
    except FileNotFoundError:
        print("Error: file 'pymd.py' not found")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

print("Installed pymd successfully!")
print("Be sure to add the install folder to your path!")

