from app.database import engine
from app import models

print("Creando base de datos...")
models.Base.metadata.create_all(bind=engine)
print("Base de datos creada exitosamente.")
