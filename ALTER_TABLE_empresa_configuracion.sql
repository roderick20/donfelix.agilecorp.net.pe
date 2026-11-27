-- Agregar columnas faltantes a la tabla empresa_configuracion
ALTER TABLE `empresa_configuracion`
ADD COLUMN `orden` INT NULL DEFAULT '0' COMMENT 'Orden de visualización' AFTER `grupo`;

ALTER TABLE `empresa_configuracion`
ADD COLUMN `requerido` TINYINT(1) NULL DEFAULT '0' COMMENT 'Si el campo es obligatorio' AFTER `orden`;

ALTER TABLE `empresa_configuracion`
ADD COLUMN `fecha_creacion` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP AFTER `requerido`;

-- Opcional: Agregar índice para mejorar rendimiento
ALTER TABLE `empresa_configuracion`
ADD INDEX `idx_grupo` (`grupo`);
