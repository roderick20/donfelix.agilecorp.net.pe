# routes/categorias.py
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, session, send_file
from werkzeug.utils import secure_filename
import os
from datetime import datetime, date
from decimal import Decimal
from typing import Any, List, Union

from modules.db.models import db, Orden, Personeria, OrdenServicio

from modules.ordenes.models.orden_model import OrdenModel
from modules.db.ticket_repository import TicketModel
from datetime import date
from modules.db.personeria_repository import PersoneriaRepository
from modules.db.orden_repository import OrdenRepository
from modules.db.orden_producto_repository import OrdenProductoRepository
from util.database import row_to_dict, sqlalchemy_obj_to_dict
from modules.db.producto_precio_repository import ProductoPrecioRepository
from modules.db.producto_precio_detalle_repository import ProductoPrecioDetalleRepository
from .. import bp



@bp.route('/ordentofactura')
def ordentofactura_index():
    precios = ProductoPrecioRepository.get_all()
    precios_detalle = ProductoPrecioDetalleRepository.get_all()
    return render_template('/ordenes/ordentofactura/index.html', precios = precios, precios_detalle = sqlalchemy_obj_to_dict(precios_detalle,max_depth=1))

@bp.route('/ordentofactura_search_personeria')
def ordentofactura_search_personeria():
    search_term = request.args.get('q', '').strip()
    result = PersoneriaRepository.search(search_term)
        # Formatea para Select2
    formatted_results = [
        {
            "id": personeria.uniqueid,          # o personeria.PersoneriaID si usas alias
            "text": personeria.razon_social     # o personeria.Personeria
        }
        for personeria in result
    ]
    
    return jsonify({
        "results": formatted_results,
        "pagination": {"more": False}
    })

@bp.route('/ordento_by_personeria/<string:uniqueid>')
def ordento_by_personeria(uniqueid):
    ordenes = OrdenRepository.get_by_personeria(uniqueid)
    
    return jsonify(sqlalchemy_obj_to_dict(ordenes))

@bp.route('/ordento_get_productos/<string:ids>')
def ordento_get_productos(ids):
    data = OrdenProductoRepository.get_by_orden_ids(ids.split(","))
    ordenes = [row_to_dict(row) for row in data]
    return jsonify(sqlalchemy_obj_to_dict(ordenes,max_depth = 6))

@bp.route('/generar_factura', methods=['POST'])
def orden_generar_factura():
    try:

        result = OrdenRepository.generar_factura(request.get_json())

        return jsonify(result)             
    except Exception as error:
        print(error)