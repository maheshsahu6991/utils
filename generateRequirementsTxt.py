import os
import ast
import pkg_resources

def extract_imports_from_file(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        tree = ast.parse(f.read())
    imports = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.add(node.module.split(".")[0])
    return imports

def scan_project_for_imports(folder):
    all_imports = set()
    for root, _, files in os.walk(folder):
        for file in files:
            if file.endswith(".py"):
                filepath = os.path.join(root, file)
                all_imports.update(extract_imports_from_file(filepath))
    return all_imports

def generate_requirements(folder, output="requirements.txt"):
    imports = scan_project_for_imports(folder)

    # Get installed packages
    installed = {pkg.key: pkg.version for pkg in pkg_resources.working_set}

    requirements = []
    for imp in sorted(imports):
        if imp.lower() in installed:
            requirements.append(f"{imp}=={installed[imp.lower()]}")
        else:
            requirements.append(imp)  # fallback if version not found

    with open(output, "w") as f:
        f.write("\n".join(requirements))
    print(f"✅ requirements.txt generated with {len(requirements)} packages.")

# Usage
generate_requirements(".")
