"""
Verificación de sintaxis Python - Billing Service
Detectar errores en las importaciones y estructura
"""

import sys
import py_compile
import os
from pathlib import Path

def check_python_syntax(directory):
    """Verificar sintaxis de todos los archivos Python"""
    errors = []
    checked = []
    
    for file_path in Path(directory).rglob("*.py"):
        if "__pycache__" in str(file_path):
            continue
        
        try:
            py_compile.compile(str(file_path), doraise=True)
            checked.append(str(file_path))
            print(f"[OK] {file_path}")
        except py_compile.PyCompileError as e:
            errors.append({
                "file": str(file_path),
                "error": str(e)
            })
            print(f"[ERROR] {file_path}")
            print(f"  Error: {e}")
    
    return checked, errors

if __name__ == "__main__":
    billing_service_path = r"C:\ERP_NEXORA\backend\billing-service"
    
    print("=" * 80)
    print("VERIFICACION DE SINTAXIS PYTHON - BILLING SERVICE")
    print("=" * 80)
    
    checked, errors = check_python_syntax(billing_service_path)
    
    print("\n" + "=" * 80)
    print(f"Archivos verificados: {len(checked)}")
    print(f"Errores encontrados: {len(errors)}")
    print("=" * 80)
    
    if errors:
        print("\nERRORES DETECTADOS:")
        for error in errors:
            print(f"\n{error['file']}:")
            print(error['error'])
        sys.exit(1)
    else:
        print("\n[OK] Todos los archivos Python son sintacticamente correctos")
        sys.exit(0)
