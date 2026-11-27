from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
from sqlalchemy import Column, Integer, DateTime, Text, DECIMAL, TIMESTAMP, CHAR,  ForeignKey
from sqlalchemy.dialects.mysql import TINYINT
from sqlalchemy.orm import relationship

db = SQLAlchemy()

class ParentModel:
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    uniqueid = Column(CHAR(36), nullable=False, server_default=text('(UUID())'), unique=True)
   
    creado_por = Column(Integer, nullable=True)
    modificado_por = Column(Integer, nullable=True)
    
    # Usamos default y onupdate con funciones de Python o SQL
    creado = Column(DateTime, default=datetime.utcnow, nullable=False)
    modificado = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

class OperacionConfiguracion(db.Model, ParentModel):
    __tablename__ = 'operacion_configuracion'
    
    nombre = Column(Text(255, collation='utf8mb3_general_ci'), nullable=False)
    valor = Column(Text(255, collation='utf8mb3_general_ci'), nullable=False)
    codigo = Column(Text(255, collation='utf8mb3_general_ci'), nullable=False)




class Personeria(db.Model, ParentModel):
    __tablename__ = 'personeria'    
    
    razon_social = db.Column(db.Text, nullable=False)
    nombre_comercial = db.Column(db.Text, nullable=False)
    tipo_doc = db.Column(db.String(255))
    numero_doc = db.Column(db.String(255), unique=True)
    personeria_tipo = db.Column(db.Integer)
    contacto = db.Column(db.Text)
    telefono = db.Column(db.Text)
    direccion = db.Column(db.Text)
    ubigeo = db.Column(db.String(50))
    email = db.Column(db.Text)
    cuenta_detraccion = db.Column(db.Text)
    cuenta_cci = db.Column(db.Text)
    password = db.Column(db.String(50))
    
    # Relaciones
    # Una personeria tiene muchas direcciones
    direcciones = db.relationship(
        'PersoneriaDireccion', 
        back_populates='personeria',
        #lazy='dynamic',
        cascade='all, delete-orphan'
    )
    
    # Una personeria (como transportista) tiene muchas órdenes
    ordenes_como_transportista = db.relationship(
        'Orden',
        back_populates='transportista',
        lazy='dynamic',
        foreign_keys='Orden.transportista_id'
    )
    
    # Una personeria (como cliente) tiene muchos servicios
    servicios_como_cliente = db.relationship(
        'OrdenServicio',
        back_populates='cliente',
        lazy='dynamic',
        foreign_keys='OrdenServicio.cliente_id'
    )
    
    # Relación inversa
    archivos = relationship(
        "PersoneriaFile",
        back_populates="personeria",
        cascade="all, delete-orphan"
    )

class PersoneriaFile(db.Model, ParentModel):
    __tablename__ = 'personeria_file'

    personeria_id = Column(Integer, ForeignKey('personeria.id', ondelete="NO ACTION", onupdate="NO ACTION"), nullable=True)
    archivo_nombre = Column(Text(collation='utf8mb4_unicode_ci'), nullable=True)
    ruta = Column(Text(collation='utf8mb4_unicode_ci'), nullable=True)

    # Relación
    personeria = relationship("Personeria", back_populates="archivos")

class PersoneriaDireccion(db.Model):
    """Direcciones de las personas jurídicas"""
    __tablename__ = 'personeria_direccion'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    uniqueid = db.Column(
        db.CHAR(36), 
        nullable=False, 
        unique=True, 
        server_default=text('(UUID())')
    )
    personeria_id = db.Column(
        db.Integer, 
        db.ForeignKey('personeria.id', ondelete='SET NULL')
    )
    direccion = db.Column(db.Text, nullable=False)
    departamento = db.Column(db.String(255))
    provincia = db.Column(db.String(255))
    ciudad = db.Column(db.String(255))
    ubigeo = db.Column(db.String(255))
    creado_por = db.Column(db.Integer)
    creado = db.Column(db.DateTime, default=datetime.utcnow)
    modificado_por = db.Column(db.Integer)
    modificado = db.Column(
        db.TIMESTAMP, 
        onupdate=datetime.utcnow
    )
    
    # Relaciones
    # Una dirección pertenece a una personeria
    personeria = db.relationship(
        'Personeria',
        back_populates='direcciones'
    )
    
    # Una dirección puede estar en muchos servicios
    servicios = db.relationship(
        'OrdenServicio',
        back_populates='cliente_direccion',
        lazy='dynamic'
    )
    
    def __repr__(self):
        return f'<PersoneriaDireccion {self.direccion}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'uniqueid': self.uniqueid,
            'personeria_id': self.personeria_id,
            'direccion': self.direccion,
            'departamento': self.departamento,
            'provincia': self.provincia,
            'ciudad': self.ciudad,
            'ubigeo': self.ubigeo
        }

class ProductoGrupo(db.Model):
    """Grupos de productos"""
    __tablename__ = 'producto_grupo'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nombre = db.Column(db.String(255), nullable=False)
    parent_id = db.Column(
        db.Integer, 
        db.ForeignKey('producto_grupo.id', ondelete='SET NULL')  # ✅ Correcto
    )
    # Relaciones
    # Un grupo tiene muchos productos
    productos = db.relationship(
        'Producto',
        back_populates='grupo',
        lazy='dynamic'
    )

    parent = db.relationship(
        'ProductoGrupo',
        back_populates='hijos',
        remote_side=[id]  # 👈 necesario para recursión
    )
    
    hijos = db.relationship(
        'ProductoGrupo',
        back_populates='parent',
        lazy='dynamic'
    )
    
    
    def __repr__(self):
        return f'<ProductoGrupo {self.nombre}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre
        }

# class ProductoGrupo(db.Model):
#     __tablename__ = 'producto_grupo'

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     uniqueid = Column(CHAR(36), nullable=False, server_default=text("uuid()"))
#     nombre = Column(Text(255, collation='utf8mb3_general_ci'), nullable=False)
#     parent_id = Column(Integer, ForeignKey('producto_grupo.id', ondelete='SET NULL'), nullable=True)
#     creado_por = Column(Integer, nullable=True)
#     creado = Column(DateTime, server_default=text("CURRENT_TIMESTAMP"))
#     modificado_por = Column(Integer, nullable=True)
#     modificado = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))

#     # Autoreferencia
#     parent = relationship("ProductoGrupo", remote_side=[id], back_populates="children")
#     children = relationship("ProductoGrupo", back_populates="parent")

#     # Relación inversa con Producto
#     productos = relationship("Producto", back_populates="grupo")

# class Producto(db.Model):
#     __tablename__ = 'producto'
    
#     id = db.Column(db.Integer, primary_key=True, autoincrement=True)
#     uniqueid = db.Column(
#         db.CHAR(36), 
#         nullable=False, 
#         unique=True, 
#         server_default=text('(UUID())')
#     )
#     nombre = db.Column(db.String(255), nullable=False)
#     enlace = db.Column(db.Text, nullable=False)
#     abreviatura = db.Column(db.String(255))
#     producto_grupo_id = db.Column(
#         db.Integer, 
#         db.ForeignKey('producto_grupo.id', ondelete='SET NULL')
#     )
#     producto_unidad_id = db.Column(db.Integer)
#     codigo = db.Column(db.String(255))
#     habilitado = db.Column(db.Boolean, default=True)
#     creado_por = db.Column(db.Integer)
#     creado = db.Column(db.DateTime, default=datetime.utcnow)
#     modificado_por = db.Column(db.Integer)
#     modificado = db.Column(
#         db.TIMESTAMP, 
#         onupdate=datetime.utcnow
#     )
    
#     # Relaciones
#     # Un producto pertenece a un grupo
#     grupo = db.relationship(
#         'ProductoGrupo',
#         back_populates='productos'
#     )
    
#     # Un producto puede estar en muchas órdenes (a través de OrdenProducto)
#     ordenes_producto = db.relationship(
#         'OrdenProducto',
#         back_populates='producto',
#         lazy='dynamic'
#     )


class Producto(db.Model):
    __tablename__ = 'producto'

    id = Column(Integer, primary_key=True, autoincrement=True)
    uniqueid = Column(CHAR(36), nullable=False, server_default=text("uuid()"))
    nombre = Column(Text(255, collation='utf8mb3_general_ci'), nullable=False)
    enlace = Column(Text(collation='utf8mb4_general_ci'), nullable=False)
    abreviatura = Column(Text(255, collation='utf8mb3_general_ci'), nullable=True)
    producto_grupo_id = Column(Integer, ForeignKey('producto_grupo.id', ondelete='SET NULL'), nullable=True)
    producto_unidad_id = Column(Integer, ForeignKey('producto_unidad.id', ondelete='NO ACTION'), nullable=True)
    codigo = Column(Text(255, collation='utf8mb3_general_ci'), nullable=True)
    habilitado = Column(TINYINT(1), nullable=True, default=1)
    creado_por = Column(Integer, nullable=True)
    creado = Column(DateTime, server_default=text("CURRENT_TIMESTAMP"))
    modificado_por = Column(Integer, nullable=True)
    modificado = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))

    # Relaciones
    grupo = relationship("ProductoGrupo", back_populates="productos")
    unidad = relationship("ProductoUnidad", back_populates="productos")
    detalles = relationship("OperacionDetalle", back_populates="producto")

    ordenes_producto = db.relationship(
        'OrdenProducto',
        back_populates='producto',
        lazy='dynamic'
    )

    


class Orden(db.Model):
    """Órdenes principales del sistema"""
    __tablename__ = 'orden'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    uniqueid = db.Column(
        db.CHAR(36), 
        nullable=False, 
        unique=True, 
        server_default=text('(UUID())')
    )
    ticket = db.Column(db.String(50))
    fecha_recepcion = db.Column(db.DateTime)
    hora_ingreso = db.Column(db.DateTime)
    hora_salida = db.Column(db.DateTime)
    guia_remision = db.Column(db.String(255))
    guia_transportista = db.Column(db.String(255))
    constancia_numero = db.Column(db.String(255))
    certificado_numero = db.Column(db.String(50))
    creado_por = db.Column(db.Integer)
    creado = db.Column(db.DateTime, default=datetime.utcnow)
    modificado_por = db.Column(db.Integer)
    modificado = db.Column(
        db.TIMESTAMP, 
        onupdate=datetime.utcnow
    )
    transportista_id = db.Column(
        db.Integer, 
        db.ForeignKey('personeria.id')
    )
    transportista_placa_id = db.Column(db.Integer)
    placa_tracto = db.Column(db.Text)
    placa_carreta = db.Column(db.Text)
    placa_tracto_servicio = db.Column(db.String(500))
    placa_carreta_servicio = db.Column(db.String(500))
    conductor_licencia = db.Column(db.Text)
    conductor_nombre = db.Column(db.Text)
    facturado = db.Column(db.Integer, default=0)
    peso_final = db.Column(db.Text)
    peso_neto = db.Column(db.Text)
    peso_inicial = db.Column(db.Text)
    sede = db.Column(db.Text)
    producto_id = db.Column(db.Integer)
    estado = db.Column(db.Integer, default=0)
    fecha_programacion = db.Column(db.DateTime)
    transportista_servicio_id = db.Column(
        db.Integer, 
        db.ForeignKey('personeria.id')
    )
    operacion_id = db.Column(
        db.Integer, 
        db.ForeignKey('operacion.id')
    )
    
    # Relaciones
    # Una orden pertenece a un transportista (Personeria)
    transportista = db.relationship(
        'Personeria',
        back_populates='ordenes_como_transportista',
        foreign_keys=[transportista_id]
    )

    transportista_servicio = db.relationship(
        'Personeria',
        back_populates='ordenes_como_transportista',
        foreign_keys=[transportista_servicio_id]
    )
    
    # Una orden tiene muchos productos (a través de OrdenProducto)
    productos = db.relationship(
        'OrdenProducto',
        back_populates='orden',
        lazy='dynamic',
        cascade='all, delete-orphan'
    )
    
    # Una orden tiene muchos servicios
    servicios = db.relationship(
        'OrdenServicio',
        back_populates='orden',
        lazy='dynamic',
        cascade='all, delete-orphan'
    )
    
    def __repr__(self):
        return f'<Orden {self.ticket}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'uniqueid': self.uniqueid,
            'ticket': self.ticket,
            'fecha_recepcion': self.fecha_recepcion.isoformat() if self.fecha_recepcion else None,
            'guia_remision': self.guia_remision,
            'estado': self.estado,
            'transportista_id': self.transportista_id,
            'conductor_nombre': self.conductor_nombre,
            'placa_tracto': self.placa_tracto
        }

class OrdenProducto(db.Model):
    __tablename__ = 'orden_producto'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    uniqueid = db.Column(
        db.CHAR(36), 
        nullable=False, 
        unique=True, 
        server_default=text('(UUID())')
    )
    producto_id = db.Column(
        db.Integer, 
        db.ForeignKey('producto.id')
    )
    cantidad = db.Column(db.Text)
    creado_por = db.Column(db.Integer)
    creado = db.Column(db.DateTime, default=datetime.utcnow)
    modificado_por = db.Column(db.Integer)
    modificado = db.Column(
        db.TIMESTAMP, 
        onupdate=datetime.utcnow
    )
    orden_id = db.Column(
        db.Integer, 
        db.ForeignKey('orden.id')
    )
    
    # Relaciones
    # Un OrdenProducto pertenece a una orden
    orden = db.relationship(
        'Orden',
        back_populates='productos'
    )
    
    # Un OrdenProducto pertenece a un producto
    producto = db.relationship(
        'Producto',
        back_populates='ordenes_producto'
    )

class OrdenServicio(db.Model):
    """Servicios asociados a cada orden"""
    __tablename__ = 'orden_servicio'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    uniqueid = db.Column(
        db.CHAR(36), 
        nullable=False, 
        unique=True, 
        server_default=text('(UUID())')
    )
    ubicacion = db.Column(db.Text)
    descripcion = db.Column(db.Text)
    codigo = db.Column(db.Text)
    peligrosidad = db.Column(db.Text)
    metodo = db.Column(db.Text)
    tratamiento = db.Column(db.Text)
    recipiente = db.Column(db.String(255))
    recipiente_material = db.Column(db.String(255))
    peso = db.Column(db.String(255))
    manifiesto_codigo = db.Column(db.String(255))
    guia_remision = db.Column(db.String(255))
    guia_transportista = db.Column(db.String(255))
    constancia_numero = db.Column(db.String(255))
    certificado_numero = db.Column(db.String(255))
    observaciones = db.Column(db.Text)
    ticket = db.Column(db.String(255))
    cliente_id = db.Column(
        db.Integer, 
        db.ForeignKey('personeria.id')
    )
    cliente_direccion_id = db.Column(
        db.Integer, 
        db.ForeignKey('personeria_direccion.id')
    )
    creado_por = db.Column(db.Integer)
    creado = db.Column(db.DateTime, default=datetime.utcnow)
    modificado_por = db.Column(db.Integer)
    modificado = db.Column(
        db.TIMESTAMP, 
        onupdate=datetime.utcnow
    )
    item = db.Column(db.Integer)
    url = db.Column(db.Text)
    volumen = db.Column(db.Text)
    tipo = db.Column(db.Text)
    producto_id = db.Column(db.Integer)
    orden_id = db.Column(
        db.Integer, 
        db.ForeignKey('orden.id')
    )
    
    # Relaciones
    # Un servicio pertenece a una orden
    orden = db.relationship(
        'Orden',
        back_populates='servicios'
    )
    
    # Un servicio pertenece a un cliente (Personeria)
    cliente = db.relationship(
        'Personeria',
        back_populates='servicios_como_cliente',
        foreign_keys=[cliente_id]
    )
    
    # Un servicio tiene una dirección del cliente
    cliente_direccion = db.relationship(
        'PersoneriaDireccion',
        back_populates='servicios',
        foreign_keys=[cliente_direccion_id]
    )
    
    # Un servicio tiene muchos archivos
    archivos = db.relationship(
        'OrdenServicioFile',
        back_populates='orden_servicio',
        lazy='dynamic',
        cascade='all, delete-orphan'
    )
    
    def __repr__(self):
        return f'<OrdenServicio {self.ticket}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'uniqueid': self.uniqueid,
            'ticket': self.ticket,
            'descripcion': self.descripcion,
            'codigo': self.codigo,
            'peso': self.peso,
            'cliente_id': self.cliente_id,
            'orden_id': self.orden_id
        }

class OrdenServicioFile(db.Model):
    """Archivos asociados a servicios"""
    __tablename__ = 'orden_servicio_file'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    uniqueid = db.Column(
        db.CHAR(36), 
        nullable=False, 
        unique=True, 
        server_default=text('(UUID())')
    )
    orden_service_id = db.Column(
        db.Integer, 
        db.ForeignKey('orden_servicio.id')
    )
    archivo_nombre = db.Column(db.Text)
    ruta = db.Column(db.Text)
    creado_por = db.Column(db.Integer)
    creado = db.Column(db.DateTime, default=datetime.utcnow)
    modificado_por = db.Column(db.Integer)
    modificado = db.Column(
        db.TIMESTAMP, 
        onupdate=datetime.utcnow
    )
    
    # Relaciones
    # Un archivo pertenece a un servicio
    orden_servicio = db.relationship(
        'OrdenServicio',
        back_populates='archivos'
    )
    
    def __repr__(self):
        return f'<OrdenServicioFile {self.archivo_nombre}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'uniqueid': self.uniqueid,
            'orden_service_id': self.orden_service_id,
            'archivo_nombre': self.archivo_nombre,
            'ruta': self.ruta
        }

class ProductoUnidad(db.Model):
    __tablename__ = 'producto_unidad'
    id = Column(Integer, primary_key=True, autoincrement=True)
    uniqueid = Column(CHAR(36), nullable=False, server_default=text("uuid()"))
    nombre = Column(Text(255, collation='utf8mb3_general_ci'), nullable=False)
    abreviatura = Column(Text(255, collation='utf8mb3_general_ci'), nullable=True)
    visible = Column(TINYINT(1), nullable=True, default=1)
    creado_por = Column(Integer, nullable=True)
    creado = Column(DateTime, server_default=text("CURRENT_TIMESTAMP"))
    modificado_por = Column(Integer, nullable=True)
    modificado = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))

    # Relaciones inversas
    productos = relationship("Producto", back_populates="unidad")

class OperacionDetalle(db.Model):
    __tablename__ = 'operacion_detalle'

    id = Column(Integer, primary_key=True, autoincrement=True)
    uniqueid = Column(CHAR(36), nullable=False, server_default=text("uuid()"))
    operacion_id = Column(Integer, ForeignKey('operacion.id', ondelete='SET NULL'), nullable=True)
    producto_id = Column(Integer, ForeignKey('producto.id', ondelete='SET NULL'), nullable=True)
    cantidad = Column(DECIMAL(12, 4), nullable=True)
    precio = Column(DECIMAL(12, 4), nullable=True)
    total = Column(DECIMAL(12, 4), nullable=True)
    creado_por = Column(Integer, nullable=True)
    creado = Column(DateTime, server_default=text("CURRENT_TIMESTAMP"))
    modificado_por = Column(Integer, nullable=True)
    modificado = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))

    # Relaciones
    operacion = relationship("Operacion", back_populates="detalles")
    producto = relationship("Producto", back_populates="detalles")

class Operacion(db.Model):
    __tablename__ = 'operacion'

    id = Column(Integer, primary_key=True, autoincrement=True)
    uniqueid = Column(CHAR(36), nullable=False, server_default=text("uuid()"))
    serie_id = Column(Text(255, collation='utf8mb3_general_ci'), nullable=True)
    correlativo = Column(Text(255, collation='utf8mb3_general_ci'), nullable=True)
    fecha_emision = Column(DateTime, server_default=text("CURRENT_TIMESTAMP"))
    fecha_vencimiento = Column(DateTime, nullable=True)
    medio_pago = Column(Text(255, collation='utf8mb3_general_ci'), nullable=True)
    tipo_moneda = Column(Text(255, collation='utf8mb3_general_ci'), nullable=True)
    forma_pago = Column(Text(255, collation='utf8mb4_general_ci'), nullable=True)
    personeria_id = Column(Integer, ForeignKey('personeria.id', ondelete='SET NULL'), nullable=True)
    mto_oper_gravadas = Column(DECIMAL(12, 4), nullable=True)
    mto_igv = Column(DECIMAL(12, 4), nullable=True)
    total_impuestos = Column(DECIMAL(12, 4), nullable=True)
    valor_venta = Column(DECIMAL(12, 4), nullable=True)
    sub_total = Column(DECIMAL(12, 4), nullable=True)
    mto_imp_venta = Column(DECIMAL(12, 4), nullable=True)

    detraccion_tiene = Column(TINYINT(1), nullable=True)
    detraccion_cod_bien = Column(Text(255, collation='utf8mb3_general_ci'), nullable=True)
    detraccion_cod_medio_pago = Column(Text(255, collation='utf8mb3_general_ci'), nullable=True)
    detraccion_cta_banco = Column(Text(255, collation='utf8mb3_general_ci'), nullable=True)
    detraccion_porcentaje = Column(DECIMAL(12, 4), nullable=True)    
    detraccion_mto = Column(DECIMAL(12, 4), nullable=True)

    creado_por = Column(Integer, nullable=True)
    creado = Column(DateTime, server_default=text("CURRENT_TIMESTAMP"))
    modificado_por = Column(Integer, nullable=True)
    modificado = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))
    estado = Column(Text(50, collation='utf8mb4_general_ci'), nullable=True)
    cdr_result = Column(Text(collation='utf8mb4_general_ci'), nullable=True)
    operation_id = Column(Integer, nullable=True)
    anulado = Column(TINYINT(1), nullable=True)
    validado = Column(Text(50, collation='utf8mb4_general_ci'), nullable=True)

    # Relaciones
    detalles = relationship("OperacionDetalle", back_populates="operacion")
    # Asume que ya tienes el modelo Personeria definido
    # personeria = relationship("Personeria", back_populates="operaciones")

class ProductoPrecio(db.Model):
    __tablename__ = 'producto_precio'

    id = Column(Integer, primary_key=True)
    uniqueid = Column(CHAR(36), nullable=False, unique=True, server_default=text("(UUID())"))
    nombre = Column(Text(255), nullable=False)  # utf8mb3_general_ci → SQLAlchemy usa utf8mb4 por defecto en MySQL; ajusta si es crítico
    creado_por = Column(Integer, nullable=True)
    creado = Column(DateTime, server_default=text("CURRENT_TIMESTAMP"))
    modificado_por = Column(Integer, nullable=True)
    modificado = Column(DateTime, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))

    # Relación inversa (opcional)
    detalles = relationship("ProductoPrecioDetalle", back_populates="producto_precio")

class ProductoPrecioDetalle(db.Model):
    __tablename__ = "producto_precio_detalle"

    id = Column(Integer, primary_key=True, autoincrement=True)
    uniqueid = Column(CHAR(36), nullable=False, unique=True, server_default=text("(UUID())"))
    
    producto_id = Column(
        Integer,
        ForeignKey("producto.id", ondelete="NO ACTION", onupdate="NO ACTION"),
        nullable=True
    )
    producto_precio_id = Column(
        Integer,
        ForeignKey("producto_precio.id", ondelete="NO ACTION", onupdate="NO ACTION"),
        nullable=True
    )
    producto_unidad_id = Column(
        Integer,
        ForeignKey("producto_unidad.id", ondelete="NO ACTION", onupdate="NO ACTION"),
        nullable=True
    )

    precio_soles = Column(DECIMAL(10, 2), nullable=True)
    precio_dolar = Column(DECIMAL(10, 2), nullable=True)
    habilitado = Column(TINYINT, nullable=True, default=True)

    creado_por = Column(Integer, nullable=True)
    creado = Column(DateTime, server_default=text("NOW()"))

    modificado_por = Column(Integer, nullable=True)
    modificado = Column(TIMESTAMP, server_default=text("NULL"), onupdate=text("CURRENT_TIMESTAMP"))

    # Relaciones
    producto_precio = relationship("ProductoPrecio", back_populates="detalles")
    producto = relationship("Producto")
    producto_unidad = relationship("ProductoUnidad")

class Ticket(db.Model):
    __tablename__ = 'ticket'
    IdSalida = Column(Integer, primary_key=True, autoincrement=True)
    NroSalida = Column(Integer, nullable=False)
    Horas = Column(DateTime, nullable=True)
    Fechas = Column(DateTime, nullable=True)
    Fechai = Column(DateTime, nullable=True)
    Horai = Column(DateTime, nullable=True)
    Pesoi = Column(Integer, nullable=True)
    Pesos = Column(Integer, nullable=True)
    Bruto = Column(Integer, nullable=True)
    Tara = Column(Integer, nullable=True)
    Neto = Column(Integer, nullable=True)
    Placa = Column(Text(collation='utf8mb4_unicode_ci'), nullable=True)
    Observacion = Column(Text(collation='utf8mb4_unicode_ci'), nullable=True)
    Producto = Column(Text(collation='utf8mb4_unicode_ci'), nullable=True)
    Conductor = Column(Text(collation='utf8mb4_unicode_ci'), nullable=True)
    Transportista = Column(Text(collation='utf8mb4_unicode_ci'), nullable=True)
    RazonSocial = Column(Text(collation='utf8mb4_unicode_ci'), nullable=True)
    Operadori = Column(Text(collation='utf8mb4_unicode_ci'), nullable=True)
    Destarado = Column(TINYINT(1), nullable=True)  # Mapea a bool en Python si usas mysql.TINYINT
    Operadors = Column(Text(collation='utf8mb4_unicode_ci'), nullable=True)
    carreta = Column(Text(collation='utf8mb4_unicode_ci'), nullable=True)
    guia = Column(Text(collation='utf8mb4_unicode_ci'), nullable=True)
    obs1 = Column(Text(collation='utf8mb4_unicode_ci'), nullable=True)
    obs2 = Column(Text(collation='utf8mb4_unicode_ci'), nullable=True)
    TransportistaId = Column(Integer, nullable=True)

class SerieCorrelativo(db.Model):
    __tablename__ = "serie_correlativo"

    id = Column(Integer, primary_key=True, autoincrement=True)
    uniqueid = Column(CHAR(36), nullable=False, unique=True, server_default=text("(UUID())"))

    tipo_comprobante = Column(Text(255), nullable=True)
    serie = Column(Text(255), nullable=True)
    correlativo = Column(Integer, nullable=True)

    creado_por = Column(Integer, nullable=True)
    creado = Column(DateTime, server_default=text("CURRENT_TIMESTAMP"))

    modificado_por = Column(Integer, nullable=True)
    modificado = Column( TIMESTAMP, server_default=text("NULL"), onupdate=text("CURRENT_TIMESTAMP") )

class Ubigeo(db.Model):
    __tablename__ = 'ubigeo'

    ubigeo1 = db.Column(db.CHAR(6), primary_key=True)
    dpto = db.Column(db.String(32))
    prov = db.Column(db.String(32))
    distrito = db.Column(db.String(32))
    ubigeo2 = db.Column(db.CHAR(6))
    orden = db.Column(db.String(1), default='0')

    def __repr__(self):
        return f'<Ubigeo {self.ubigeo1} - {self.dpto}/{self.prov}/{self.distrito}>'

    def to_dict(self):
        return {
            'ubigeo1': self.ubigeo1,
            'dpto': self.dpto,
            'prov': self.prov,
            'distrito': self.distrito,
            'ubigeo2': self.ubigeo2,
            'full_address': f"{self.dpto} - {self.prov} - {self.distrito}"
        }