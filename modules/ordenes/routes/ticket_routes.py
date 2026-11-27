# routes/categorias.py
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, session, send_file
from werkzeug.utils import secure_filename
import os
from datetime import datetime, date
from decimal import Decimal
from typing import Any, List, Union

from modules.db.models import db, Orden, Personeria, OrdenServicio


from modules.db.ticket_repository import TicketModel


from .. import bp



@bp.route('/ticket_index', methods=['GET']  )
def ticket_index():
    tickets = TicketModel.get_all()
    return render_template('/ordenes/ticket/index.html', tickets=tickets)
