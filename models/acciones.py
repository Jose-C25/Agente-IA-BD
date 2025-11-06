#PRIMERAS ACCIONES REGISTRADAS (IGNORAR)
from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime
from config.settings import DB_PATH

#Conectamos a la base de datos SQLite usando SQLAlchemy
engine = create_engine(f"sqlite:///{DB_PATH}", echo=True)
#Creamos una clase para definir los modelos
Base = declarative_base()

#Definimos la tabla acciones como una clase

class Accion(Base):
    __tablename__ = "acciones"

    id = Column(Integer, primary_key=True)
    descripcion = Column(String, nullable = False)
    fecha = Column(DateTime, default=datetime.now)

    def __repr__(self):
        return f"<Accion(id={self.id}, descripcion ='{self.descripcion}', fecha={self.fecha})>"

Base.metadata.create_all(engine)

#creamos una sesión
Session = sessionmaker(bind=engine)
session = Session()

#Ejemplo: insertar un registro (Solo la primera vez)
if not session.query(Accion).first():
    nueva_accion = Accion(descripcion =  "Primera acción registrada automaticamente")
    session.add(nueva_accion)
    session.commit()
    print("Registro de ejemplo insertado")

acciones = session.query(Accion).all()
for accion in acciones:
    print(accion)