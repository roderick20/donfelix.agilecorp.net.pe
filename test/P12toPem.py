from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.serialization import pkcs12
import sys

def p12_to_pem(p12_path, pem_path, password=None):
    """
    Convierte un archivo .p12 a .pem (incluye clave privada y certificados).
    
    :param p12_path: Ruta al archivo .p12
    :param pem_path: Ruta de salida para el archivo .pem
    :param password: Contraseña del archivo .p12 (str o bytes, opcional)
    """
    # Leer el archivo .p12
    with open(p12_path, "rb") as f:
        p12_data = f.read()

    # Si la contraseña es string, convertirla a bytes
    if isinstance(password, str):
        password = password.encode("utf-8")
    elif password is None:
        password = b""  # Algunos archivos .p12 no tienen contraseña

    # Cargar el archivo PKCS#12
    try:
        private_key, certificate, additional_certificates = pkcs12.load_key_and_certificates(
            p12_data, password
        )
    except ValueError as e:
        raise ValueError(f"Error al cargar el archivo .p12: {e}. ¿Contraseña correcta?")

    # Serializar clave privada
    pem_parts = []
    if private_key:
        pem_parts.append(
            private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption(),  # Sin contraseña en .pem
            )
        )

    # Serializar certificado principal
    if certificate:
        pem_parts.append(
            certificate.public_bytes(serialization.Encoding.PEM)
        )

    # Serializar certificados adicionales (cadena de confianza)
    if additional_certificates:
        for cert in additional_certificates:
            pem_parts.append(cert.public_bytes(serialization.Encoding.PEM))

    # Guardar todo en un solo archivo .pem
    with open(pem_path, "wb") as f:
        f.write(b"".join(pem_parts))

    print(f"Archivo .pem guardado en: {pem_path}")


# Ejemplo de uso
if __name__ == "__main__":
    p12_file = "10410285172.p12"
    pem_file = "10410285172.pem"
    passwd = "7216Felix"  # o None si no tiene    USERCPE8      Aladino09

    p12_to_pem(p12_file, pem_file, password=passwd)