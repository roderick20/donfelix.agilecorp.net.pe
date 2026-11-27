# routes/categorias.py
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from database import db
from modules.tutorial.models.tutorial_model import TutorialModel
from datetime import date
#task_bp = Blueprint('task', __name__)

from .. import bp 

@bp.route('/tutorial')
def tutorial_index():
    result = TutorialModel.get_all()    
    print('task_index')
    print(result)
    if result['success']:
        return render_template('/tutorial/tutorial/index.html', tareas = result['data'], hoy=date.today())
    else:
        return render_template('error.html', error = result['error'])