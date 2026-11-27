-- Tabla de configuración de la empresa
CREATE TABLE `empresa_configuracion` (
	`id` INT NOT NULL AUTO_INCREMENT,
	`clave` VARCHAR(100) NOT NULL COMMENT 'Clave de configuración (ej: nombre_empresa, logo, ruc)' COLLATE 'utf8mb4_unicode_ci',
	`valor` TEXT NULL COMMENT 'Valor de la configuración' COLLATE 'utf8mb4_unicode_ci',
	`tipo` ENUM('texto','imagen','numero','boolean','color','email','url','textarea') NOT NULL DEFAULT 'texto' COMMENT 'Tipo de dato',
	`descripcion` VARCHAR(255) NULL COMMENT 'Descripción del campo' COLLATE 'utf8mb4_unicode_ci',
	`grupo` VARCHAR(50) NULL DEFAULT 'general' COMMENT 'Agrupación (ej: empresa, sistema, facturacion, apariencia)' COLLATE 'utf8mb4_unicode_ci',
	`orden` INT NULL DEFAULT '0' COMMENT 'Orden de visualización',
	`requerido` TINYINT(1) NULL DEFAULT '0' COMMENT 'Si el campo es obligatorio',
	`fecha_creacion` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
	`fecha_actualizacion` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
	PRIMARY KEY (`id`) USING BTREE,
	UNIQUE INDEX `clave` (`clave`) USING BTREE,
	INDEX `idx_grupo` (`grupo`) USING BTREE
)
COLLATE='utf8mb4_unicode_ci'
ENGINE=InnoDB
;

-- Insertar configuraciones iniciales
INSERT INTO `empresa_configuracion` (`clave`, `valor`, `tipo`, `descripcion`, `grupo`, `orden`, `requerido`) VALUES
('nombre_empresa', '', 'texto', 'Nombre de la empresa', 'empresa', 1, 1),
('ruc', '', 'texto', 'RUC de la empresa', 'empresa', 2, 1),
('razon_social', '', 'texto', 'Razón Social', 'empresa', 3, 1),
('direccion', '', 'textarea', 'Dirección fiscal', 'empresa', 4, 0),
('telefono', '', 'texto', 'Teléfono principal', 'empresa', 5, 0),
('email', '', 'email', 'Email de contacto', 'empresa', 6, 0),
('web', '', 'url', 'Sitio web', 'empresa', 7, 0),
('logo', '', 'imagen', 'Logo principal', 'apariencia', 1, 0),
('logo_small', '', 'imagen', 'Logo pequeño', 'apariencia', 2, 0),
('favicon', '', 'imagen', 'Favicon', 'apariencia', 3, 0),
('color_primario', '#0d6efd', 'color', 'Color primario', 'apariencia', 4, 0),
('color_secundario', '#6c757d', 'color', 'Color secundario', 'apariencia', 5, 0),
('moneda', 'PEN', 'texto', 'Moneda por defecto', 'facturacion', 1, 1),
('igv_porcentaje', '18.00', 'numero', 'Porcentaje de IGV', 'facturacion', 2, 1);
