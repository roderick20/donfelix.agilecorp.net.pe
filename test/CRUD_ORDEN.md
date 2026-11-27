# CRUD de Órdenes - Documentación

## 📋 Resumen

Se ha implementado un CRUD completo para la tabla `orden` con las siguientes características:

- **Modelo**: `modules/ordenes/models/orden_model.py`
- **Rutas**: `modules/ordenes/routes/orden_routes.py`
- **Vistas**: `templates/ordenes/orden/`
- **Prefijo URL**: `/ordenes`

---

## 🗂️ Estructura de la Tabla

```sql
CREATE TABLE `orden` (
    `id` int NOT NULL AUTO_INCREMENT,
    `uniqueid` char(36) NOT NULL DEFAULT 'uuid()' DEFAULT_GENERATED,
    `ticket` varchar(50) NULL,
    `fecha_recepcion` datetime NULL,
    `hora_ingreso` datetime NULL,
    `hora_salida` datetime NULL,
    `guia_remision` varchar(255) NULL,
    `guia_transportista` varchar(255) NULL,
    `constancia_numero` varchar(255) NULL,
    `certificado_numero` varchar(50) NULL,
    `creado_por` int NULL,
    `creado` datetime NULL DEFAULT CURRENT_TIMESTAMP DEFAULT_GENERATED,
    `modificado_por` int NULL,
    `modificado` timestamp NULL ON UPDATE CURRENT_TIMESTAMP,
    `transportista_id` int NULL,
    `transportista_placa_id` int NULL,
    `placa_tracto` text NULL,
    `placa_carreta` text NULL,
    `placa_tracto_servicio` varchar(500) NULL,
    `placa_carreta_servicio` varchar(500) NULL,
    `conductor_licencia` text NULL,
    `conductor_nombre` text NULL,
    `facturado` int NULL DEFAULT '0',
    `peso_final` text NULL,
    `peso_neto` text NULL,
    `peso_inicial` text NULL,
    `sede` text NULL,
    `producto_id` int NULL,
    `estado` int NULL DEFAULT '0',
    `fecha_programacion` datetime NULL,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_uniqueid` (`uniqueid`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

---

## 🔌 Endpoints API

### 1. **Listar Órdenes** (GET)
```
GET /ordenes_index
```
**Descripción**: Muestra la vista HTML con el listado de todas las órdenes activas (estado >= 2).

**Respuesta**: Renderiza `templates/ordenes/orden/index.html`

---

### 2. **Crear Orden** (GET/POST)

**Vista de Formulario**:
```
GET /ordenes_create
```
**Descripción**: Muestra el formulario para crear una nueva orden.

**Respuesta**: Renderiza `templates/ordenes/orden/create.html`

**Crear Orden**:
```
POST /ordenes/create
Content-Type: application/json
```

**Payload de ejemplo**:
```json
{
  "ticket": "001234",
  "fecha_recepcion": "2024-01-09",
  "hora_ingreso": "08:00",
  "hora_salida": "12:00",
  "guia_remision": "GR-001",
  "guia_transportista": "GT-001",
  "constancia_numero": "CONST-001",
  "certificado_numero": "CERT-001",
  "transportista_id": 1,
  "transportista_placa_id": 1,
  "placa_tracto": "ABC-123",
  "placa_carreta": "XYZ-456",
  "placa_tracto_servicio": "Servicio ABC",
  "placa_carreta_servicio": "Servicio XYZ",
  "conductor_licencia": "Q12345678",
  "conductor_nombre": "Juan Pérez",
  "facturado": 0,
  "peso_inicial": "1000",
  "peso_final": "900",
  "peso_neto": "100",
  "sede": "Lima",
  "producto_id": 1,
  "estado": 2,
  "fecha_programacion": "2024-01-10 10:00:00"
}
```

**Respuesta exitosa**:
```json
{
  "success": true,
  "message": "Orden creada exitosamente",
  "id": 123
}
```

---

### 3. **Actualizar Orden** (GET/POST)

**Vista de Formulario**:
```
GET /ordenes_update/<uniqueid>
```
**Descripción**: Muestra el formulario de edición con los datos precargados.

**Parámetros**:
- `uniqueid`: UUID de la orden (ej: `550e8400-e29b-41d4-a716-446655440000`)

**Respuesta**: Renderiza `templates/ordenes/orden/update.html`

**Actualizar Orden**:
```
POST /ordenes/update
Content-Type: application/json
```

**Payload de ejemplo**:
```json
{
  "uniqueid": "550e8400-e29b-41d4-a716-446655440000",
  "ticket": "001234",
  "fecha_recepcion": "2024-01-09",
  "hora_ingreso": "08:00",
  "hora_salida": "12:00",
  "guia_remision": "GR-001-MOD",
  "guia_transportista": "GT-001-MOD",
  "constancia_numero": "CONST-001",
  "certificado_numero": "CERT-001",
  "transportista_id": 1,
  "transportista_placa_id": 1,
  "placa_tracto": "ABC-123",
  "placa_carreta": "XYZ-456",
  "placa_tracto_servicio": "Servicio ABC",
  "placa_carreta_servicio": "Servicio XYZ",
  "conductor_licencia": "Q12345678",
  "conductor_nombre": "Juan Pérez",
  "facturado": 1,
  "peso_inicial": "1000",
  "peso_final": "900",
  "peso_neto": "100",
  "sede": "Lima",
  "producto_id": 1,
  "estado": 2,
  "fecha_programacion": "2024-01-10 10:00:00"
}
```

**Respuesta exitosa**:
```json
{
  "success": true,
  "message": "Orden actualizada exitosamente"
}
```

---

### 4. **Obtener Orden por ID** (GET)
```
GET /ordenes/get/<id>
```

**Parámetros**:
- `id`: ID numérico de la orden (ej: `123`)

**Respuesta exitosa**:
```json
{
  "success": true,
  "data": {
    "id": 123,
    "uniqueid": "550e8400-e29b-41d4-a716-446655440000",
    "ticket": "001234",
    "fecha_recepcion": "2024-01-09",
    "hora_ingreso": "08:00:00",
    "hora_salida": "12:00:00",
    "transportista_nombre": "Transportes ABC S.A.C.",
    // ... resto de campos
  }
}
```

---

### 5. **Obtener Orden por UniqueID** (GET)
```
GET /ordenes/getbyuniqueid/<uniqueid>
```

**Parámetros**:
- `uniqueid`: UUID de la orden

**Respuesta exitosa**:
```json
{
  "orden": {
    "id": 123,
    "uniqueid": "550e8400-e29b-41d4-a716-446655440000",
    // ... campos de la orden
  },
  "servicios": [
    // ... array de servicios asociados
  ],
  "productos": [
    // ... array de productos asociados
  ]
}
```

---

### 6. **Eliminar Orden** (DELETE)
```
DELETE /ordenes/delete/<uniqueid>
```

**Parámetros**:
- `uniqueid`: UUID de la orden

**Respuesta exitosa**:
```json
{
  "success": true,
  "message": "Orden eliminada exitosamente"
}
```

---

## 🎨 Vistas HTML

### 1. **index.html**
- Listado de órdenes con DataTables
- Paginación, búsqueda y ordenamiento
- Botones de acción: Editar y Eliminar
- Badges de estado y facturación
- Confirmación con SweetAlert2 para eliminación

### 2. **create.html**
- Formulario completo con todos los campos
- Select2 para transportistas
- Validación del lado del cliente
- Envío por AJAX
- Feedback con SweetAlert2

### 3. **update.html**
- Formulario precargado con datos existentes
- Select2 para transportistas
- Campo oculto con uniqueid
- Envío por AJAX
- Feedback con SweetAlert2

---

## 📦 Métodos del Modelo

### `Orden.get_all()`
Retorna todas las órdenes con estado >= 2 con información del transportista.

### `Orden.get_by_id(id_)`
Retorna una orden específica por su ID numérico.

### `Orden.get_by_guid(uniqueid)`
Retorna orden completa con servicios y productos asociados.

### `Orden.create(orden)`
Crea una nueva orden. Auto-genera UUID si no se proporciona.

**Valores por defecto**:
- `facturado`: 0
- `estado`: 0
- `creado_por`: ID del usuario en sesión

### `Orden.update(orden)`
Actualiza una orden existente por su `uniqueid`.

### `Orden.delete(uniqueid)`
Elimina una orden por su `uniqueid`.

### `Orden.get_orden_data_table()`
Retorna datos formateados para DataTables con paginación y búsqueda.

---

## 🔐 Seguridad

- **Autenticación**: Todas las rutas requieren login (configurado en `app.py`)
- **Usuario en sesión**: Se obtiene de `session['user_id']`
- **Auditoría**: Campos `creado_por`, `creado`, `modificado_por`, `modificado`
- **UUID**: Identificador único universal para evitar predicción de IDs

---

## 📝 Estados de la Orden

```python
0 = Pendiente (Badge amarillo)
1 = Cerrado (Badge rojo)
2 = Activo (Badge verde)
```

## 💰 Estados de Facturación

```python
0 = No facturado (Badge gris)
1 = Facturado (Badge verde)
```

---

## 🚀 Uso

### Acceder al listado:
```
http://localhost:5001/ordenes_index
```

### Crear nueva orden:
```
http://localhost:5001/ordenes_create
```

### Editar orden:
```
http://localhost:5001/ordenes_update/<uniqueid>
```

---

## 📌 Notas Importantes

1. **UUID Auto-generado**: Si no se proporciona un `uniqueid`, se genera automáticamente usando `uuid.uuid4()`

2. **Formato de fechas**:
   - `fecha_recepcion`: `YYYY-MM-DD`
   - `fecha_programacion`: `YYYY-MM-DD HH:MM:SS`
   - `hora_ingreso` y `hora_salida`: `HH:MM`

3. **Valores NULL**: Los campos pueden ser NULL excepto `id` y `uniqueid`

4. **Relaciones**:
   - `transportista_id` → `personeria.id`
   - `producto_id` → `producto.producto_id`
   - `creado_por` / `modificado_por` → `usuario.id`

5. **DataTables**: La tabla en index.html usa DataTables para paginación y búsqueda

6. **Select2**: Los selects de transportista usan Select2 para mejor UX

7. **SweetAlert2**: Todas las notificaciones y confirmaciones usan SweetAlert2

---

## 🔧 Mejoras Futuras Sugeridas

1. ✅ Agregar endpoint para cargar transportistas dinámicamente en Select2
2. ✅ Implementar validaciones más robustas en el backend
3. ✅ Agregar búsqueda avanzada por rango de fechas
4. ✅ Exportar a Excel/PDF
5. ✅ Historial de cambios (audit trail)
6. ✅ Subida de archivos adjuntos
7. ✅ Vista detallada de la orden (read-only)
8. ✅ Filtros por estado y facturado

---

## 📞 Soporte

Para consultas o reportar bugs, revisar el código en:
- Modelo: `modules/ordenes/models/orden_model.py`
- Rutas: `modules/ordenes/routes/orden_routes.py`
- Vistas: `templates/ordenes/orden/`
