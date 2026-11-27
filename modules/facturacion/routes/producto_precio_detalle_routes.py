from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, send_from_directory

from modules.db.producto_precio_detalle_repository import ProductoPrecioDetalleRepository
from modules.db.producto_repository import ProductoRepository
from modules.db.producto_unidad_repository import ProductoUnidadRepository



from werkzeug.utils import secure_filename
import os
import uuid

from .. import bp


@bp.route('/producto_precio_detalle_index/<string:uniqueid>', methods=['GET','POST'])
def producto_precio_detalle_index(uniqueid): 
    if request.method == 'POST':
        try:
            # print(request.form.get('precios', '').strip())
            # precios_enviados = request.form.getlist('precios[]')
            # print(request.form.items())
            ProductoPrecioDetalleRepository.update_grupo(request.form.get('uniqueid', '').strip(), request.form)
        except Exception as error:
            flash('Error: '+str(error), 'error')   

    result2 = ProductoPrecioDetalleRepository.get_productos_con_precio_o_no(uniqueid)
    return render_template('/facturacion/producto_precio_detalle/index.html', list = result2, uniqueid=uniqueid)

@bp.route('/producto_precio_detalle_create/<string:uniqueid>', methods=['GET','POST'])
def producto_precio_detalle_create(uniqueid):    
    if request.method == 'POST':
        try:
            ProductoPrecioDetalleRepository.create(request.form)
            flash('Precio creado')
            return redirect(url_for('facturacion.producto_precio_detalle_index', uniqueid = request.form.get('producto_precio_uniqueid')))
        except Exception as error:
            flash('Error: '+str(error), 'error')
    result = ProductoPrecioDetalleRepository.get_all()
    productos = ProductoRepository.get_all()
    unidades = ProductoUnidadRepository.get_all()
    return render_template('/facturacion/producto_precio_detalle/create.html', list = result, productos=productos, unidades=unidades, uniqueid=uniqueid)

