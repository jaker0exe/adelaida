from database import SessionLocal
from models import Usuario
from pwdlib import PasswordHash

# Preparar el sistema para proteger contraseñas
password_hash = PasswordHash.recommended()

# Conectar con la base de datos
db = SessionLocal()

# Usuarios de prueba
usuarios = [
    {
        "username": "alumno1",
        "password": "ClavePrueba123!"
    },
    {
        "username": "alumno2",
        "password": "ClavePrueba456!"
    }
]

# Registrar los usuarios
for datos in usuarios:

    existe = db.query(Usuario).filter(
        Usuario.username == datos["username"]
    ).first()

    if existe is None:
        nuevo_usuario = Usuario(
            username=datos["username"],
            password=password_hash.hash(datos["password"])
        )

        db.add(nuevo_usuario)

# Guardar cambios
db.commit()

# Cerrar conexión
db.close()

print("Usuarios registrados correctamente")