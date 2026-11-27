from minio import Minio
from minio.error import S3Error
from io import BytesIO

# Configuración
MINIO_ENDPOINT = "155.117.43.66:9000"  # Cambia si es remoto: "tu-vps:9000"
ACCESS_KEY = "minioadmin"
SECRET_KEY = "minioadmin"
BUCKET_NAME = "testing"

# Cliente MinIO
client = Minio(
    MINIO_ENDPOINT,
    access_key=ACCESS_KEY,
    secret_key=SECRET_KEY,
    secure=False  # Cambia a True si usas HTTPS
)

# Asegurarse de que el bucket exista
found = client.bucket_exists(BUCKET_NAME)
if not found:
    client.make_bucket(BUCKET_NAME)
    print(f"Bucket '{BUCKET_NAME}' creado.")
else:
    print(f"Bucket '{BUCKET_NAME}' ya existe.")

# ----------------------------
# 1. Crear "carpeta" → simplemente usa un prefijo al subir
#    No se crea nada explícitamente; la carpeta aparece al subir un archivo dentro.
# ----------------------------

carpeta = "documentos/"
archivo_nombre = "ejemplo.txt"
contenido = b"Este es un archivo de prueba."

# Subir archivo dentro de la "carpeta"
try:
    client.put_object(
        BUCKET_NAME,
        carpeta + archivo_nombre,
        data=BytesIO(contenido),
        length=len(contenido),
        content_type="text/plain"
    )
    print(f"Archivo '{carpeta}{archivo_nombre}' subido.")
except S3Error as e:
    print("Error al subir:", e)

# ----------------------------
# 2. Subir otro archivo (opcional, para probar eliminación de carpeta)
# ----------------------------
archivo2 = "reporte.pdf"
contenido2 = b"%PDF-1.4..."  # Simulación de PDF
client.put_object(
    BUCKET_NAME,
    carpeta + archivo2,
    data=BytesIO(contenido2),
    length=len(contenido2),
    content_type="application/pdf"
)
print(f"Archivo '{carpeta}{archivo2}' subido.")

# # ----------------------------
# # 3. Eliminar un archivo
# # ----------------------------
# try:
#     client.remove_object(BUCKET_NAME, carpeta + archivo_nombre)
#     print(f"Archivo '{carpeta}{archivo_nombre}' eliminado.")
# except S3Error as e:
#     print("Error al eliminar archivo:", e)

# # ----------------------------
# # 4. Eliminar "carpeta" → eliminar todos los objetos con prefijo "documentos/"
# # ----------------------------
# try:
#     # Listar y eliminar todos los objetos con ese prefijo
#     objects = client.list_objects(BUCKET_NAME, prefix=carpeta, recursive=True)
#     for obj in objects:
#         print(f"Eliminando: {obj.object_name}")
#         client.remove_object(BUCKET_NAME, obj.object_name)
#     print(f"'Carpeta' '{carpeta}' eliminada (todos sus archivos borrados).")
# except S3Error as e:
#     print("Error al eliminar carpeta:", e)

def listar_contenido(bucket, prefix="", recursive=False):
    """
    Lista objetos en un bucket (o "carpeta" si se da un prefijo).
    
    :param bucket: Nombre del bucket
    :param prefix: Prefijo (simula una carpeta, ej: "documentos/")
    :param recursive: Si es True, lista recursivamente (incluye subcarpetas)
    """
    try:
        objects = client.list_objects(bucket, prefix=prefix, recursive=recursive)
        carpetas = set()
        archivos = []

        for obj in objects:
            # Detectar "carpetas virtuales"
            if obj.object_name.endswith('/'):
                # Carpeta explícita (poco común)
                carpetas.add(obj.object_name)
            else:
                # Dividir ruta para detectar carpetas implícitas
                parts = obj.object_name.split('/')
                if len(parts) > 1 and prefix == "":
                    # Extraer carpeta raíz
                    carpetas.add(parts[0] + '/')
                elif obj.object_name.startswith(prefix):
                    # Dentro de una "carpeta"
                    relative = obj.object_name[len(prefix):]
                    if '/' in relative:
                        subcarpeta = relative.split('/')[0] + '/'
                        carpetas.add(prefix + subcarpeta)
                    else:
                        archivos.append(obj.object_name)

        # Mostrar carpetas
        if carpetas:
            print("📁 Carpetas:")
            for carpeta in sorted(carpetas):
                print(f"  {carpeta}")
        
        # Mostrar archivos
        if archivos:
            print("\n📄 Archivos:")
            for archivo in sorted(archivos):
                print(f"  {archivo}")
        elif not carpetas:
            print("El bucket o carpeta está vacío.")

    except S3Error as e:
        print("Error al listar:", e)

# -----------------------------
# Uso
# -----------------------------

# 1. Listar todo el bucket
print("=== Contenido del bucket completo ===")
listar_contenido(BUCKET_NAME)

print("\n" + "="*50 + "\n")

# 2. Listar dentro de una "carpeta"
carpeta = "documentos/"
print(f"=== Contenido de '{carpeta}' ===")
listar_contenido(BUCKET_NAME, prefix=carpeta, recursive=False)