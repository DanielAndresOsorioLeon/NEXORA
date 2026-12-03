"""
Script para ejecutar tests del Tenant Service
Uso: python run_tests.py [opciones]
"""
import subprocess
import sys
import os


def print_header(text):
    """Imprimir encabezado"""
    print(f"\n{'='*80}")
    print(f"  {text}")
    print(f"{'='*80}\n")


def run_command(cmd, description=""):
    """Ejecutar comando y retornar resultado"""
    if description:
        print(f"▶ {description}")
    
    result = subprocess.run(cmd, shell=True)
    return result.returncode == 0


def main():
    """Función principal"""
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    if not os.path.exists("pytest.ini"):
        # Crear pytest.ini si no existe
        with open("pytest.ini", "w") as f:
            f.write("""[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = -v --strict-markers
markers =
    unit: test unitario
    integration: test de integración
    slow: test lento
""")
    
    print_header("SUITE DE TESTS - TENANT SERVICE")
    
    # Verificar si pytest está instalado
    if run_command("pytest --version", "Verificando pytest..."):
        pass
    else:
        print("❌ pytest no está instalado. Instalando...")
        run_command("pip install pytest pytest-cov pytest-html", "")
    
    # Opción por argumento
    if len(sys.argv) > 1:
        option = sys.argv[1].lower()
        
        if option == "all":
            print_header("Ejecutando TODOS los tests")
            run_command("pytest tests/ -v", "")
            
        elif option == "unit":
            print_header("Ejecutando tests UNITARIOS")
            run_command("pytest tests/ -v -m 'not integration'", "")
            
        elif option == "integration":
            print_header("Ejecutando tests de INTEGRACIÓN")
            run_command("pytest tests/ -v -m integration", "")
            
        elif option == "coverage":
            print_header("Ejecutando tests con COBERTURA")
            run_command("pytest tests/ -v --cov=app --cov-report=html --cov-report=term", "")
            print("\n✅ Reporte de cobertura generado en: htmlcov/index.html")
            
        elif option == "html":
            print_header("Ejecutando tests con REPORTE HTML")
            run_command("pytest tests/ -v --html=report.html --self-contained-html", "")
            print("\n✅ Reporte HTML generado en: report.html")
            
        elif option == "fast":
            print_header("Ejecutando tests RÁPIDOS (excluyendo lentos)")
            run_command("pytest tests/ -v -m 'not slow'", "")
            
        elif option == "cache":
            print_header("Ejecutando tests de CACHÉ")
            run_command("pytest tests/test_cache.py -v", "")
            
        elif option == "security":
            print_header("Ejecutando tests de SEGURIDAD")
            run_command("pytest tests/test_security.py -v", "")
            
        elif option == "audit":
            print_header("Ejecutando tests de AUDITORÍA")
            run_command("pytest tests/test_audit.py -v", "")
            
        elif option == "pagination":
            print_header("Ejecutando tests de PAGINACIÓN")
            run_command("pytest tests/test_pagination.py -v", "")
            
        elif option == "api":
            print_header("Ejecutando tests de API")
            run_command("pytest tests/test_api_integration.py -v", "")
            
        elif option == "help":
            print_help()
        else:
            print(f"❌ Opción desconocida: {option}")
            print_help()
    
    else:
        # Sin opciones, ejecutar suite por defecto
        print_header("Ejecutando suite de tests COMPLETA")
        
        # 1. Tests unitarios
        print("\n1️⃣  Tests unitarios")
        success = run_command("pytest tests/ -v -m 'not integration' --tb=short", "")
        
        # 2. Tests de integración
        if success:
            print("\n2️⃣  Tests de integración")
            success = run_command("pytest tests/ -v -m integration --tb=short", "")
        
        # 3. Resumen
        if success:
            print_header("✅ TODOS LOS TESTS PASARON")
        else:
            print_header("❌ ALGUNOS TESTS FALLARON")


def print_help():
    """Imprimir ayuda"""
    help_text = """
OPCIONES DISPONIBLES:

  python run_tests.py [opción]

Opciones:
  all           - Ejecutar todos los tests
  unit          - Ejecutar solo tests unitarios
  integration   - Ejecutar solo tests de integración
  coverage      - Ejecutar tests con reporte de cobertura
  html          - Ejecutar tests con reporte HTML
  fast          - Ejecutar tests rápidos (excluyendo lentos)
  cache         - Ejecutar tests de caché
  security      - Ejecutar tests de seguridad
  audit         - Ejecutar tests de auditoría
  pagination    - Ejecutar tests de paginación
  api           - Ejecutar tests de API
  help          - Mostrar esta ayuda

Ejemplos:
  python run_tests.py all       # Todos los tests
  python run_tests.py coverage  # Con cobertura
  python run_tests.py security  # Solo seguridad
  python run_tests.py           # Suite completa (defecto)

Después de ejecutar:
  - Reporte de cobertura: htmlcov/index.html
  - Reporte HTML: report.html
"""
    print(help_text)


if __name__ == "__main__":
    main()
