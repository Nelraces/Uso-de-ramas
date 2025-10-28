from app import db
from datetime import datetime

# tabla de asociación proyecto <-> persona (colaboradores)
proyecto_persona = db.Table(
    'proyecto_persona',
    db.Column('proyecto_id', db.Integer, db.ForeignKey('proyecto.id'), primary_key=True),
    db.Column('persona_id', db.Integer, db.ForeignKey('persona.id'), primary_key=True)
)

# Clase Proyecto: Mapea a la tabla 'proyecto' en la base de datos
class Proyecto(db.Model):
    
    __tablename__ = 'proyecto' 
    
    # Definición de las columnas de la tabla
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(128), nullable=False)
    descripcion = db.Column(db.Text, nullable=True)
    estado = db.Column(db.String(50), default='Pendiente', nullable=False) # Estado del proyecto
    fecha_creacion = db.Column(db.DateTime, default=db.func.now()) # Fecha y hora de creación

    # Relaciones
    hitos = db.relationship('Hito', backref='proyecto', cascade='all, delete-orphan', lazy='dynamic')
    colaboradores = db.relationship('Persona', secondary=proyecto_persona, back_populates='proyectos', lazy='dynamic')

    # Método para serializar el objeto a un diccionario Python (esencial para JSON)
    def a_diccionario(self, with_nested=False):
        base = {
            "id": self.id,
            "nombre": self.nombre,
            "descripcion": self.descripcion,
            "estado": self.estado,
            "fecha_creacion": self.fecha_creacion.strftime("%Y-%m-%d %H:%M:%S") if self.fecha_creacion else None
        }
        if with_nested:
            # incluir hitos y colaboradores (listas completas)
            base['hitos'] = [h.a_diccionario(with_nested=True) for h in self.hitos.order_by(Hito.orden).all()]
            base['colaboradores'] = [p.a_diccionario() for p in self.colaboradores.order_by(Persona.id).all()]
        else:
            # resumen: contar elementos
            base['hitos_count'] = self.hitos.count()
            base['colaboradores_count'] = self.colaboradores.count()
        return base

    # Representación de cadena
    def __repr__(self):
        return f'<Proyecto {self.id}: {self.nombre}>'

class Hito(db.Model):
    __tablename__ = 'hito'

    id = db.Column(db.Integer, primary_key=True)
    proyecto_id = db.Column(db.Integer, db.ForeignKey('proyecto.id'), nullable=False)
    titulo = db.Column(db.String(150), nullable=False)
    descripcion = db.Column(db.Text, nullable=True)
    estado = db.Column(db.String(50), default='Pendiente', nullable=False)
    orden = db.Column(db.Integer, default=0)
    fecha_inicio = db.Column(db.DateTime, nullable=True)
    fecha_fin = db.Column(db.DateTime, nullable=True)
    fecha_creacion = db.Column(db.DateTime, default=db.func.now())

    avances = db.relationship('Avance', backref='hito', cascade='all, delete-orphan', lazy='dynamic')

    def a_diccionario(self, with_nested=True):
        base = {
            "id": self.id,
            "proyecto_id": self.proyecto_id,
            "titulo": self.titulo,
            "descripcion": self.descripcion,
            "estado": self.estado,
            "orden": self.orden,
            "fecha_inicio": self.fecha_inicio.strftime("%Y-%m-%d %H:%M:%S") if self.fecha_inicio else None,
            "fecha_fin": self.fecha_fin.strftime("%Y-%m-%d %H:%M:%S") if self.fecha_fin else None,
            "fecha_creacion": self.fecha_creacion.strftime("%Y-%m-%d %H:%M:%S") if self.fecha_creacion else None
        }
        if with_nested:
            base['avances'] = [a.a_diccionario() for a in self.avances.order_by(db.desc(Avance.fecha_creacion)).all()]
        else:
            base['avances_count'] = self.avances.count()
        return base

    def __repr__(self):
        return f'<Hito {self.id}: {self.titulo}>'

class Avance(db.Model):
    __tablename__ = 'avance'

    id = db.Column(db.Integer, primary_key=True)
    hito_id = db.Column(db.Integer, db.ForeignKey('hito.id'), nullable=False)
    autor_id = db.Column(db.Integer, db.ForeignKey('persona.id'), nullable=True)
    contenido = db.Column(db.Text, nullable=False)
    fecha_creacion = db.Column(db.DateTime, default=db.func.now())
    # metadata -> atributo renombrado metadata_json; columna en BD seguirá llamándose 'metadata'
    metadata_json = db.Column('metadata', db.Text, nullable=True)

    def a_diccionario(self):
        return {
            "id": self.id,
            "hito_id": self.hito_id,
            "autor_id": self.autor_id,
            "contenido": self.contenido,
            "fecha_creacion": self.fecha_creacion.strftime("%Y-%m-%d %H:%M:%S") if self.fecha_creacion else None,
            "metadata": self.metadata_json
        }

    def __repr__(self):
        return f'<Avance {self.id} hito:{self.hito_id}>'

class Persona(db.Model):
    __tablename__ = 'persona'

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(180), unique=True, nullable=False)
    role = db.Column(db.String(80), nullable=True)
    fecha_creacion = db.Column(db.DateTime, default=db.func.now())

    # relaciones
    proyectos = db.relationship('Proyecto', secondary='proyecto_persona', back_populates='colaboradores', lazy='dynamic')
    avances = db.relationship('Avance', backref='autor', lazy='dynamic')

    def a_diccionario(self):
        return {
            "id": self.id,
            "nombre": self.nombre,
            "email": self.email,
            "role": self.role,
            "fecha_creacion": self.fecha_creacion.strftime("%Y-%m-%d %H:%M:%S") if self.fecha_creacion else None
        }

    def __repr__(self):
        return f'<Persona {self.id}: {self.nombre}>'
