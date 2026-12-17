from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from auth import crear_token, obtener_usuario_actual, verificar_password
from database import get_db
from models import Usuario

app = FastAPI()


class DatosLogin(BaseModel):
    username: str
    password: str


class DatosMultiplicacion(BaseModel):
    matriz_a: list[list[float]]
    matriz_b: list[list[float]]


def validar_matriz(matriz: list[list[float]], nombre: str) -> tuple[int, int]:
    if not matriz or not matriz[0]:
        raise HTTPException(
            status_code=400, detail=f"{nombre} no puede estar vacía"
        )
    filas = len(matriz)
    cols = len(matriz[0])
    if any(len(fila) != cols for fila in matriz):
        raise HTTPException(
            status_code=400,
            detail=f"Todas las filas de {nombre} deben tener la misma longitud",
        )
    return filas, cols


@app.post("/login")
def login(datos: DatosLogin, db: Session = Depends(get_db)):
    usuario = db.query(Usuario).filter(Usuario.username == datos.username).first()
    if usuario is None:
        raise HTTPException(status_code=401, detail="Usuario incorrecto")
    if not verificar_password(datos.password, usuario.password):
        raise HTTPException(status_code=401, detail="Contrasena incorrecta")

    token = crear_token(usuario.username)
    return {
        "mensaje": "Inicio de sesion correcto",
        "access_token": token,
        "token_type": "bearer",
    }


@app.get("/credenciales")
def leer_credenciales(usuario_actual: str = Depends(obtener_usuario_actual)):
    return {
        "usuario": usuario_actual,
        "autenticado": True,
    }


@app.post("/multiplica")
def multiplica(
    datos: DatosMultiplicacion,
    usuario_actual: str = Depends(obtener_usuario_actual),
):
    filas_a, cols_a = validar_matriz(datos.matriz_a, "matriz_a")
    filas_b, cols_b = validar_matriz(datos.matriz_b, "matriz_b")

    if cols_a != filas_b:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Dimensiones incompatibles: matriz_a es {filas_a}x{cols_a} "
                f"y matriz_b es {filas_b}x{cols_b}"
            ),
        )

    resultado = [
        [
            sum(datos.matriz_a[i][k] * datos.matriz_b[k][j] for k in range(cols_a))
            for j in range(cols_b)
        ]
        for i in range(filas_a)
    ]

    return {
        "usuario": usuario_actual,
        "dimensiones_resultado": f"{filas_a}x{cols_b}",
        "resultado": resultado,
    }