from minio import Minio
from minio.error import S3Error
from io import BytesIO
import subprocess
import sys
import os

# Configuración
MINIO_ENDPOINT = "155.117.43.66:9000"  # Cambia si es remoto: "tu-vps:9000"
ACCESS_KEY = "minioadmin"
SECRET_KEY = "minioadmin"
BUCKET_NAME = "testing"


MINIO_HOST = "155.117.43.66:9000"
ROOT_USER = "admin"
ROOT_PASS = "admin123456"

NUEVO_USUARIO = "usuario_app"
NUEVO_PASSWORD = "clave-segura-123!"
NUEVO_BUCKET = "mi-bucket-app"


# Cambia esto si guardaste mc.exe en otra carpeta
MC_PATH = r"C:\minio\mc.exe"  # ← Ajusta esta ruta


# === Verificar que mc.exe existe ===
if not os.path.isfile(MC_PATH):
    print(f"❌ Error: No se encontró mc.exe en {MC_PATH}")
    print("Descarga mc.exe desde https://dl.min.io/client/mc/release/windows-amd64/mc.exe")
    sys.exit(1)

# === 1. Configurar alias de mc ===
def configurar_mc_alias():
    try:
        result = subprocess.run(
            [MC_PATH, "alias", "list"],
            capture_output=True,
            text=True,
            check=True
        )
        if "minio-local" not in result.stdout:
            subprocess.run([
                MC_PATH, "alias", "set", "minio-local",
                f"http://{MINIO_HOST}", ROOT_USER, ROOT_PASS
            ], check=True)
            print("✅ Alias 'minio-local' configurado en mc.")
        else:
            print("ℹ️ Alias 'minio-local' ya existe.")
    except subprocess.CalledProcessError as e:
        print("❌ Error al configurar mc alias:", e.stderr)
        sys.exit(1)

# === 2. Crear usuario ===
def crear_usuario():
    try:
        subprocess.run([
            MC_PATH, "admin", "user", "add", "minio-local",
            NUEVO_USUARIO, NUEVO_PASSWORD
        ], check=True, capture_output=True)
        print(f"✅ Usuario '{NUEVO_USUARIO}' creado.")
    except subprocess.CalledProcessError as e:
        if "already exists" in e.stderr:
            print(f"ℹ️ Usuario '{NUEVO_USUARIO}' ya existe.")
        else:
            print("❌ Error al crear usuario:", e.stderr)
            sys.exit(1)

def crear_politica():
    politica = f'''{{
  "Version": "2012-10-17",
  "Statement": [
    {{
      "Effect": "Allow",
      "Action": [
        "s3:GetBucketLocation",
        "s3:ListBucket"
      ],
      "Resource": "arn:aws:s3:::{NUEVO_BUCKET}"
    }},
    {{
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:PutObject",
        "s3:DeleteObject"
      ],
      "Resource": "arn:aws:s3:::{NUEVO_BUCKET}/*"
    }}
  ]
}}'''
    politica_path = r"C:\temp\politica-app.json"
    os.makedirs(os.path.dirname(politica_path), exist_ok=True)
    with open(politica_path, "w") as f:
        f.write(politica)

    try:
        # ✅ Usar 'policy create' en lugar de 'policy add'
        subprocess.run([
            MC_PATH, "admin", "policy", "create", "minio-local",
            f"politica-{NUEVO_BUCKET}", politica_path
        ], check=True, capture_output=True)
        print(f"✅ Política 'politica-{NUEVO_BUCKET}' creada.")
    except subprocess.CalledProcessError as e:
        print("❌ Error al crear política:", e.stderr.decode())
        sys.exit(1)


# === 4. Asignar política ===
def asignar_politica():
    try:
        subprocess.run([
            MC_PATH, "admin", "policy", "attach", "minio-local",
            f"politica-{NUEVO_BUCKET}", "--user", NUEVO_USUARIO
        ], check=True, capture_output=True)
        print(f"✅ Política asignada al usuario '{NUEVO_USUARIO}'.")
    except subprocess.CalledProcessError as e:
        print("❌ Error al asignar política:", e.stderr.decode())
        sys.exit(1)

# === 5. Crear bucket ===
def crear_bucket():
    client = Minio(MINIO_HOST, access_key=ROOT_USER, secret_key=ROOT_PASS, secure=False)
    try:
        if not client.bucket_exists(NUEVO_BUCKET):
            client.make_bucket(NUEVO_BUCKET)
            print(f"✅ Bucket '{NUEVO_BUCKET}' creado.")
        else:
            print(f"ℹ️ Bucket '{NUEVO_BUCKET}' ya existe.")
    except S3Error as e:
        print("❌ Error al crear bucket:", e)
        sys.exit(1)

# === EJECUCIÓN ===
if __name__ == "__main__":
    print("🔧 Configurando alias de mc...")
    configurar_mc_alias()

    print("\n👤 Creando usuario...")
    crear_usuario()

    print("\n🛡️ Creando política de permisos...")
    crear_politica()

    print("\n🔗 Asignando política al usuario...")
    asignar_politica()

    print("\n🗂️ Creando bucket...")
    crear_bucket()

    print("\n✅ ¡Todo listo!")
    print(f" - Usuario: {NUEVO_USUARIO}")
    print(f" - Contraseña: {NUEVO_PASSWORD}")
    print(f" - Bucket: {NUEVO_BUCKET}")
    print(f" - Permisos: lectura y escritura en el bucket")