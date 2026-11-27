import subprocess
import sys
import os

# === CONFIGURACIÓN ===
MC_PATH = r"C:\minio\mc.exe"
ALIAS = "minio-local"


MINIO_HOST = "155.117.43.66:9000"
ROOT_USER = "admin"
ROOT_PASS = "admin123456"

# Verificar mc.exe
if not os.path.isfile(MC_PATH):
    print(f"❌ mc.exe no encontrado en {MC_PATH}")
    sys.exit(1)

# Configurar alias si es necesario
def configurar_alias():
    try:
        result = subprocess.run([MC_PATH, "alias", "list"], capture_output=True, text=True)
        if ALIAS not in result.stdout:
            subprocess.run([
                MC_PATH, "alias", "set", ALIAS,
                f"http://{MINIO_HOST}", ROOT_USER, ROOT_PASS
            ], check=True)
    except Exception as e:
        print("❌ Error al configurar alias:", e)
        sys.exit(1)

# Listar usuarios
def listar_usuarios():
    try:
        result = subprocess.run(
            [MC_PATH, "admin", "user", "list", ALIAS],
            capture_output=True, text=True, check=True
        )
        if result.stdout.strip():
            print("👤 Usuarios:\n" + result.stdout)
        else:
            print("ℹ️ No hay usuarios adicionales (solo el root).")
    except subprocess.CalledProcessError as e:
        print("❌ Error al listar usuarios:", e.stderr)

# Listar buckets
def listar_buckets():
    try:
        result = subprocess.run(
            [MC_PATH, "ls", ALIAS],
            capture_output=True, text=True, check=True
        )
        if result.stdout.strip():
            print("📦 Buckets:\n" + result.stdout)
        else:
            print("ℹ️ No hay buckets.")
    except subprocess.CalledProcessError as e:
        print("❌ Error al listar buckets:", e.stderr)

# Eliminar bucket (con vaciado previo)
def eliminar_bucket(nombre):
    print(f"¿Eliminar bucket '{nombre}'? (s/N): ", end="")
    if input().lower() != "s":
        return
    try:
        # Vaciar bucket
        subprocess.run([
            MC_PATH, "rm", "--recursive", "--force", f"{ALIAS}/{nombre}"
        ], check=True, capture_output=True)
        # Borrar bucket
        subprocess.run([
            MC_PATH, "rb", f"{ALIAS}/{nombre}"
        ], check=True, capture_output=True)
        print(f"✅ Bucket '{nombre}' eliminado.")
    except subprocess.CalledProcessError as e:
        print("❌ Error al eliminar bucket:", e.stderr.decode())

# Eliminar usuario
def eliminar_usuario(nombre):
    if nombre == ROOT_USER:
        print("❌ No se puede eliminar el usuario root.")
        return
    print(f"¿Eliminar usuario '{nombre}'? (s/N): ", end="")
    if input().lower() != "t":  # Usamos 's' en español, pero en tu teclado quizás sea 's'
        return
    try:
        subprocess.run([
            MC_PATH, "admin", "user", "remove", ALIAS, nombre
        ], check=True, capture_output=True)
        print(f"✅ Usuario '{nombre}' eliminado.")
    except subprocess.CalledProcessError as e:
        print("❌ Error al eliminar usuario:", e.stderr.decode())

# === MENÚ PRINCIPAL ===
def main():
    configurar_alias()
    while True:
        print("\n" + "="*40)
        print("GESTIÓN DE MINIO")
        print("1. Listar usuarios")
        print("2. Listar buckets")
        print("3. Eliminar bucket")
        print("4. Eliminar usuario")
        print("0. Salir")
        print("="*40)
        opt = input("Opción: ").strip()

        if opt == "1":
            listar_usuarios()
        elif opt == "2":
            listar_buckets()
        elif opt == "3":
            nombre = input("Nombre del bucket a eliminar: ").strip()
            if nombre:
                eliminar_bucket(nombre)
        elif opt == "4":
            nombre = input("Nombre del usuario a eliminar: ").strip()
            if nombre:
                eliminar_usuario(nombre)
        elif opt == "0":
            break
        else:
            print("Opción no válida.")

if __name__ == "__main__":
    main()