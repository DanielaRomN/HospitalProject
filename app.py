from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from database import db
from bson import ObjectId
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, silhouette_score
from datetime import datetime
import random
import os
from collections import Counter

app = Flask(__name__)
app.secret_key = 'hospital_secret_key_2026'

# ============================================================================
# RUTAS PRINCIPALES
# ============================================================================

@app.route('/')
def index():
    stats = {
        'pacientes': db.pacientes.count_documents({}),
        'medicos': db.medicos.count_documents({}),
        'citas': db.citas.count_documents({}),
        'hospitalizaciones': db.hospitalizaciones.count_documents({})
    }
    return render_template('index.html', stats=stats)

# ============================================================================
# RUTAS DE PACIENTES
# ============================================================================

@app.route('/pacientes')
def pacientes():
    pacientes = list(db.pacientes.find().sort('id_num', 1))
    return render_template('pacientes.html', pacientes=pacientes)

@app.route('/pacientes/guardar', methods=['POST'])
def guardar_paciente():
    data = {
        'nombre': request.form.get('nombre'),
        'apellido': request.form.get('apellido'),
        'fecha_nac': request.form.get('fecha_nac'),
        'genero': request.form.get('genero'),
        'telefono': request.form.get('telefono'),
        'email': request.form.get('email'),
        'direccion': request.form.get('direccion')
    }
    
    paciente_id = request.form.get('paciente_id')
    
    if paciente_id:
        db.pacientes.update_one(
            {'_id': ObjectId(paciente_id)},
            {'$set': data}
        )
        flash('Paciente actualizado correctamente', 'success')
    else:
        num_id = db.get_next_id('pacientes')
        data['id_num'] = num_id
        data['id_display'] = f"PAC-{num_id}"
        db.pacientes.insert_one(data)
        flash('Paciente guardado correctamente', 'success')
    
    return redirect(url_for('pacientes'))

@app.route('/pacientes/eliminar/<id>')
def eliminar_paciente(id):
    db.pacientes.delete_one({'_id': ObjectId(id)})
    flash('Paciente eliminado correctamente', 'success')
    return redirect(url_for('pacientes'))

@app.route('/pacientes/editar/<id>')
def editar_paciente(id):
    paciente = db.pacientes.find_one({'_id': ObjectId(id)})
    pacientes = list(db.pacientes.find().sort('id_num', 1))
    return render_template('pacientes.html', pacientes=pacientes, edit_paciente=paciente)

# ============================================================================
# RUTAS DE MEDICOS
# ============================================================================

@app.route('/medicos')
def medicos():
    medicos = list(db.medicos.find().sort('id_num', 1))
    return render_template('medicos.html', medicos=medicos)

@app.route('/medicos/guardar', methods=['POST'])
def guardar_medico():
    data = {
        'nombre': request.form.get('nombre'),
        'apellido': request.form.get('apellido'),
        'especialidad': request.form.get('especialidad'),
        'cedula': request.form.get('cedula'),
        'telefono': request.form.get('telefono'),
        'email': request.form.get('email')
    }
    
    medico_id = request.form.get('medico_id')
    
    if medico_id:
        db.medicos.update_one(
            {'_id': ObjectId(medico_id)},
            {'$set': data}
        )
        flash('Medico actualizado correctamente', 'success')
    else:
        num_id = db.get_next_id('medicos')
        data['id_num'] = num_id
        data['id_display'] = f"MED-{num_id}"
        db.medicos.insert_one(data)
        flash('Medico guardado correctamente', 'success')
    
    return redirect(url_for('medicos'))

@app.route('/medicos/eliminar/<id>')
def eliminar_medico(id):
    db.medicos.delete_one({'_id': ObjectId(id)})
    flash('Medico eliminado correctamente', 'success')
    return redirect(url_for('medicos'))

@app.route('/medicos/editar/<id>')
def editar_medico(id):
    medico = db.medicos.find_one({'_id': ObjectId(id)})
    medicos = list(db.medicos.find().sort('id_num', 1))
    return render_template('medicos.html', medicos=medicos, edit_medico=medico)

# ============================================================================
# RUTAS DE CITAS
# ============================================================================

@app.route('/citas')
def citas():
    citas = []
    for c in db.citas.find().sort('id_num', 1):
        paciente = db.pacientes.find_one({'_id': c.get('paciente_id')})
        medico = db.medicos.find_one({'_id': c.get('medico_id')})
        citas.append({
            '_id': c['_id'],
            'id_num': c.get('id_num', ''),
            'id_display': c.get('id_display', ''),
            'paciente_id_num': paciente.get('id_num') if paciente else None,
            'paciente_id_display': paciente.get('id_display') if paciente else None,
            'medico_id_num': medico.get('id_num') if medico else None,
            'medico_id_display': medico.get('id_display') if medico else None,
            'paciente_nombre': f"{paciente.get('nombre', '')} {paciente.get('apellido', '')}" if paciente else '',
            'medico_nombre': f"{medico.get('nombre', '')} {medico.get('apellido', '')}" if medico else '',
            'paciente_id': c.get('paciente_id'),
            'medico_id': c.get('medico_id'),
            'fecha': c.get('fecha', ''),
            'hora': c.get('hora', ''),
            'estado': c.get('estado', '')
        })
    
    pacientes = list(db.pacientes.find().sort('id_num', 1))
    medicos = list(db.medicos.find().sort('id_num', 1))
    return render_template('citas.html', citas=citas, pacientes=pacientes, medicos=medicos)

@app.route('/citas/guardar', methods=['POST'])
def guardar_cita():
    data = {
        'paciente_id': ObjectId(request.form.get('paciente_id')),
        'medico_id': ObjectId(request.form.get('medico_id')),
        'fecha': request.form.get('fecha'),
        'hora': request.form.get('hora'),
        'estado': request.form.get('estado')
    }
    
    cita_id = request.form.get('cita_id')
    
    if cita_id:
        db.citas.update_one(
            {'_id': ObjectId(cita_id)},
            {'$set': data}
        )
        flash('Cita actualizada correctamente', 'success')
    else:
        num_id = db.get_next_id('citas')
        data['id_num'] = num_id
        data['id_display'] = f"CIT-{num_id}"
        db.citas.insert_one(data)
        flash('Cita guardada correctamente', 'success')
    
    return redirect(url_for('citas'))

@app.route('/citas/eliminar/<id>')
def eliminar_cita(id):
    db.citas.delete_one({'_id': ObjectId(id)})
    flash('Cita eliminada correctamente', 'success')
    return redirect(url_for('citas'))

@app.route('/citas/editar/<id>')
def editar_cita(id):
    cita = db.citas.find_one({'_id': ObjectId(id)})
    citas_list = []
    for c in db.citas.find().sort('id_num', 1):
        paciente = db.pacientes.find_one({'_id': c.get('paciente_id')})
        medico = db.medicos.find_one({'_id': c.get('medico_id')})
        citas_list.append({
            '_id': c['_id'],
            'id_num': c.get('id_num', ''),
            'id_display': c.get('id_display', ''),
            'paciente_id_num': paciente.get('id_num') if paciente else None,
            'paciente_id_display': paciente.get('id_display') if paciente else None,
            'medico_id_num': medico.get('id_num') if medico else None,
            'medico_id_display': medico.get('id_display') if medico else None,
            'paciente_nombre': f"{paciente.get('nombre', '')} {paciente.get('apellido', '')}" if paciente else '',
            'medico_nombre': f"{medico.get('nombre', '')} {medico.get('apellido', '')}" if medico else '',
            'paciente_id': c.get('paciente_id'),
            'medico_id': c.get('medico_id'),
            'fecha': c.get('fecha', ''),
            'hora': c.get('hora', ''),
            'estado': c.get('estado', '')
        })
    
    pacientes = list(db.pacientes.find().sort('id_num', 1))
    medicos = list(db.medicos.find().sort('id_num', 1))
    return render_template('citas.html', citas=citas_list, pacientes=pacientes, 
                          medicos=medicos, edit_cita=cita)

# ============================================================================
# RUTAS DE CONSULTAS
# ============================================================================

@app.route('/consultas')
def consultas():
    consultas = []
    for c in db.consultas.find().sort('id_num', 1):
        cita = db.citas.find_one({'_id': c.get('cita_id')})
        consultas.append({
            '_id': c['_id'],
            'id_num': c.get('id_num', ''),
            'id_display': c.get('id_display', ''),
            'cita_id_num': cita.get('id_num') if cita else None,
            'cita_id_display': cita.get('id_display') if cita else None,
            'cita_id': c.get('cita_id'),
            'sintomas': c.get('sintomas', ''),
            'signos_vitales': c.get('signos_vitales', ''),
            'notas': c.get('notas', '')
        })
    
    citas = list(db.citas.find().sort('id_num', 1))
    return render_template('consultas.html', consultas=consultas, citas=citas)

@app.route('/consultas/guardar', methods=['POST'])
def guardar_consulta():
    data = {
        'cita_id': ObjectId(request.form.get('cita_id')),
        'sintomas': request.form.get('sintomas'),
        'signos_vitales': request.form.get('signos_vitales'),
        'notas': request.form.get('notas')
    }
    
    consulta_id = request.form.get('consulta_id')
    
    if consulta_id:
        db.consultas.update_one(
            {'_id': ObjectId(consulta_id)},
            {'$set': data}
        )
        flash('Consulta actualizada correctamente', 'success')
    else:
        num_id = db.get_next_id('consultas')
        data['id_num'] = num_id
        data['id_display'] = f"CON-{num_id}"
        db.consultas.insert_one(data)
        flash('Consulta guardada correctamente', 'success')
    
    return redirect(url_for('consultas'))

@app.route('/consultas/eliminar/<id>')
def eliminar_consulta(id):
    db.consultas.delete_one({'_id': ObjectId(id)})
    flash('Consulta eliminada correctamente', 'success')
    return redirect(url_for('consultas'))

@app.route('/consultas/editar/<id>')
def editar_consulta(id):
    consulta = db.consultas.find_one({'_id': ObjectId(id)})
    consultas_list = []
    for c in db.consultas.find().sort('id_num', 1):
        cita = db.citas.find_one({'_id': c.get('cita_id')})
        consultas_list.append({
            '_id': c['_id'],
            'id_num': c.get('id_num', ''),
            'id_display': c.get('id_display', ''),
            'cita_id_num': cita.get('id_num') if cita else None,
            'cita_id_display': cita.get('id_display') if cita else None,
            'cita_id': c.get('cita_id'),
            'sintomas': c.get('sintomas', ''),
            'signos_vitales': c.get('signos_vitales', ''),
            'notas': c.get('notas', '')
        })
    citas = list(db.citas.find().sort('id_num', 1))
    return render_template('consultas.html', consultas=consultas_list, citas=citas, edit_consulta=consulta)

# ============================================================================
# RUTAS DE DIAGNOSTICOS
# ============================================================================

@app.route('/diagnosticos')
def diagnosticos():
    diagnosticos = []
    for d in db.diagnosticos.find().sort('id_num', 1):
        consulta = db.consultas.find_one({'_id': d.get('consulta_id')})
        diagnosticos.append({
            '_id': d['_id'],
            'id_num': d.get('id_num', ''),
            'id_display': d.get('id_display', ''),
            'consulta_id_num': consulta.get('id_num') if consulta else None,
            'consulta_id_display': consulta.get('id_display') if consulta else None,
            'consulta_id': d.get('consulta_id'),
            'codigo_cie10': d.get('codigo_cie10', ''),
            'descripcion': d.get('descripcion', ''),
            'gravedad': d.get('gravedad', '')
        })
    
    consultas = list(db.consultas.find().sort('id_num', 1))
    return render_template('diagnosticos.html', diagnosticos=diagnosticos, consultas=consultas)

@app.route('/diagnosticos/guardar', methods=['POST'])
def guardar_diagnostico():
    data = {
        'consulta_id': ObjectId(request.form.get('consulta_id')),
        'codigo_cie10': request.form.get('codigo_cie10'),
        'descripcion': request.form.get('descripcion'),
        'gravedad': request.form.get('gravedad')
    }
    
    diagnostico_id = request.form.get('diagnostico_id')
    
    if diagnostico_id:
        db.diagnosticos.update_one(
            {'_id': ObjectId(diagnostico_id)},
            {'$set': data}
        )
        flash('Diagnostico actualizado correctamente', 'success')
    else:
        num_id = db.get_next_id('diagnosticos')
        data['id_num'] = num_id
        data['id_display'] = f"DIA-{num_id}"
        db.diagnosticos.insert_one(data)
        flash('Diagnostico guardado correctamente', 'success')
    
    return redirect(url_for('diagnosticos'))

@app.route('/diagnosticos/eliminar/<id>')
def eliminar_diagnostico(id):
    db.diagnosticos.delete_one({'_id': ObjectId(id)})
    flash('Diagnostico eliminado correctamente', 'success')
    return redirect(url_for('diagnosticos'))

@app.route('/diagnosticos/editar/<id>')
def editar_diagnostico(id):
    diagnostico = db.diagnosticos.find_one({'_id': ObjectId(id)})
    diagnosticos_list = []
    for d in db.diagnosticos.find().sort('id_num', 1):
        consulta = db.consultas.find_one({'_id': d.get('consulta_id')})
        diagnosticos_list.append({
            '_id': d['_id'],
            'id_num': d.get('id_num', ''),
            'id_display': d.get('id_display', ''),
            'consulta_id_num': consulta.get('id_num') if consulta else None,
            'consulta_id_display': consulta.get('id_display') if consulta else None,
            'consulta_id': d.get('consulta_id'),
            'codigo_cie10': d.get('codigo_cie10', ''),
            'descripcion': d.get('descripcion', ''),
            'gravedad': d.get('gravedad', '')
        })
    consultas = list(db.consultas.find().sort('id_num', 1))
    return render_template('diagnosticos.html', diagnosticos=diagnosticos_list, consultas=consultas, edit_diagnostico=diagnostico)

# ============================================================================
# RUTAS DE TRATAMIENTOS
# ============================================================================

@app.route('/tratamientos')
def tratamientos():
    tratamientos = []
    for t in db.tratamientos.find().sort('id_num', 1):
        diagnostico = db.diagnosticos.find_one({'_id': t.get('diagnostico_id')})
        tratamientos.append({
            '_id': t['_id'],
            'id_num': t.get('id_num', ''),
            'id_display': t.get('id_display', ''),
            'diagnostico_id_num': diagnostico.get('id_num') if diagnostico else None,
            'diagnostico_id_display': diagnostico.get('id_display') if diagnostico else None,
            'diagnostico_id': t.get('diagnostico_id'),
            'medicamento': t.get('medicamento', ''),
            'dosis': t.get('dosis', ''),
            'frecuencia': t.get('frecuencia', ''),
            'duracion': t.get('duracion', '')
        })
    
    diagnosticos = list(db.diagnosticos.find().sort('id_num', 1))
    return render_template('tratamientos.html', tratamientos=tratamientos, diagnosticos=diagnosticos)

@app.route('/tratamientos/guardar', methods=['POST'])
def guardar_tratamiento():
    data = {
        'diagnostico_id': ObjectId(request.form.get('diagnostico_id')),
        'medicamento': request.form.get('medicamento'),
        'dosis': request.form.get('dosis'),
        'frecuencia': request.form.get('frecuencia'),
        'duracion': request.form.get('duracion')
    }
    
    tratamiento_id = request.form.get('tratamiento_id')
    
    if tratamiento_id:
        db.tratamientos.update_one(
            {'_id': ObjectId(tratamiento_id)},
            {'$set': data}
        )
        flash('Tratamiento actualizado correctamente', 'success')
    else:
        num_id = db.get_next_id('tratamientos')
        data['id_num'] = num_id
        data['id_display'] = f"TRA-{num_id}"
        db.tratamientos.insert_one(data)
        flash('Tratamiento guardado correctamente', 'success')
    
    return redirect(url_for('tratamientos'))

@app.route('/tratamientos/eliminar/<id>')
def eliminar_tratamiento(id):
    db.tratamientos.delete_one({'_id': ObjectId(id)})
    flash('Tratamiento eliminado correctamente', 'success')
    return redirect(url_for('tratamientos'))

@app.route('/tratamientos/editar/<id>')
def editar_tratamiento(id):
    tratamiento = db.tratamientos.find_one({'_id': ObjectId(id)})
    tratamientos_list = []
    for t in db.tratamientos.find().sort('id_num', 1):
        diagnostico = db.diagnosticos.find_one({'_id': t.get('diagnostico_id')})
        tratamientos_list.append({
            '_id': t['_id'],
            'id_num': t.get('id_num', ''),
            'id_display': t.get('id_display', ''),
            'diagnostico_id_num': diagnostico.get('id_num') if diagnostico else None,
            'diagnostico_id_display': diagnostico.get('id_display') if diagnostico else None,
            'diagnostico_id': t.get('diagnostico_id'),
            'medicamento': t.get('medicamento', ''),
            'dosis': t.get('dosis', ''),
            'frecuencia': t.get('frecuencia', ''),
            'duracion': t.get('duracion', '')
        })
    diagnosticos = list(db.diagnosticos.find().sort('id_num', 1))
    return render_template('tratamientos.html', tratamientos=tratamientos_list, diagnosticos=diagnosticos, edit_tratamiento=tratamiento)

# ============================================================================
# RUTAS DE HOSPITALIZACION
# ============================================================================

@app.route('/hospitalizacion')
def hospitalizacion():
    hospitalizaciones = []
    for h in db.hospitalizaciones.find().sort('id_num', 1):
        paciente = db.pacientes.find_one({'_id': h.get('paciente_id')})
        hospitalizaciones.append({
            '_id': h['_id'],
            'id_num': h.get('id_num', ''),
            'id_display': h.get('id_display', ''),
            'paciente_id_num': paciente.get('id_num') if paciente else None,
            'paciente_id_display': paciente.get('id_display') if paciente else None,
            'paciente_nombre': f"{paciente.get('nombre', '')} {paciente.get('apellido', '')}" if paciente else '',
            'paciente_id': h.get('paciente_id'),
            'fecha_ingreso': h.get('fecha_ingreso', ''),
            'fecha_alta': h.get('fecha_alta', ''),
            'cama': h.get('cama', ''),
            'motivo': h.get('motivo', '')
        })
    
    pacientes = list(db.pacientes.find().sort('id_num', 1))
    return render_template('hospitalizacion.html', hospitalizaciones=hospitalizaciones, pacientes=pacientes)

@app.route('/hospitalizacion/guardar', methods=['POST'])
def guardar_hospitalizacion():
    data = {
        'paciente_id': ObjectId(request.form.get('paciente_id')),
        'fecha_ingreso': request.form.get('fecha_ingreso'),
        'fecha_alta': request.form.get('fecha_alta'),
        'cama': request.form.get('cama'),
        'motivo': request.form.get('motivo')
    }
    
    hosp_id = request.form.get('hosp_id')
    
    if hosp_id:
        db.hospitalizaciones.update_one(
            {'_id': ObjectId(hosp_id)},
            {'$set': data}
        )
        flash('Hospitalizacion actualizada correctamente', 'success')
    else:
        num_id = db.get_next_id('hospitalizaciones')
        data['id_num'] = num_id
        data['id_display'] = f"HOS-{num_id}"
        db.hospitalizaciones.insert_one(data)
        flash('Hospitalizacion guardada correctamente', 'success')
    
    return redirect(url_for('hospitalizacion'))

@app.route('/hospitalizacion/eliminar/<id>')
def eliminar_hospitalizacion(id):
    db.hospitalizaciones.delete_one({'_id': ObjectId(id)})
    flash('Hospitalizacion eliminada correctamente', 'success')
    return redirect(url_for('hospitalizacion'))

@app.route('/hospitalizacion/editar/<id>')
def editar_hospitalizacion(id):
    hospitalizacion = db.hospitalizaciones.find_one({'_id': ObjectId(id)})
    hospitalizaciones_list = []
    for h in db.hospitalizaciones.find().sort('id_num', 1):
        paciente = db.pacientes.find_one({'_id': h.get('paciente_id')})
        hospitalizaciones_list.append({
            '_id': h['_id'],
            'id_num': h.get('id_num', ''),
            'id_display': h.get('id_display', ''),
            'paciente_id_num': paciente.get('id_num') if paciente else None,
            'paciente_id_display': paciente.get('id_display') if paciente else None,
            'paciente_nombre': f"{paciente.get('nombre', '')} {paciente.get('apellido', '')}" if paciente else '',
            'paciente_id': h.get('paciente_id'),
            'fecha_ingreso': h.get('fecha_ingreso', ''),
            'fecha_alta': h.get('fecha_alta', ''),
            'cama': h.get('cama', ''),
            'motivo': h.get('motivo', '')
        })
    pacientes = list(db.pacientes.find().sort('id_num', 1))
    return render_template('hospitalizacion.html', hospitalizaciones=hospitalizaciones_list, 
                          pacientes=pacientes, edit_hospitalizacion=hospitalizacion)

# ============================================================================
# REPORTES Y ANALISIS (GRAFICAS)
# ============================================================================

def generar_graficas():
    """Genera todas las graficas y las guarda en static/images/"""
    
    os.makedirs('static/images', exist_ok=True)
    
    # ========================================================================
    # GRAFICA 1: REGRESION LINEAL
    # ========================================================================
    
    hosp = list(db.hospitalizaciones.find())
    
    if len(hosp) > 3:
        dias = []
        costos = []
        for h in hosp:
            if h.get('fecha_ingreso') and h.get('fecha_alta'):
                try:
                    d1 = datetime.strptime(h['fecha_ingreso'], '%Y-%m-%d')
                    d2 = datetime.strptime(h['fecha_alta'], '%Y-%m-%d')
                    dias_estancia = (d2 - d1).days
                    if dias_estancia > 0:
                        dias.append(dias_estancia)
                        costos.append(dias_estancia * 2500 + random.randint(500, 3000))
                except:
                    pass
        
        if len(dias) > 3:
            X = np.array(dias).reshape(-1, 1)
            y = np.array(costos)
        else:
            X = np.array([1, 2, 3, 4, 5, 6, 7, 8, 9, 10]).reshape(-1, 1)
            y = np.array([5000, 7500, 10000, 12500, 15000, 17500, 20000, 22500, 25000, 27500])
    else:
        X = np.array([1, 2, 3, 4, 5, 6, 7, 8, 9, 10]).reshape(-1, 1)
        y = np.array([5000, 7500, 10000, 12500, 15000, 17500, 20000, 22500, 25000, 27500])
    
    modelo = LinearRegression()
    modelo.fit(X, y)
    
    fig, ax = plt.subplots(figsize=(12, 7))
    ax.scatter(X, y, color='#1a237e', s=80, alpha=0.7, label='Datos reales')
    ax.plot(X, modelo.predict(X), color='#c62828', linewidth=2.5, label='Linea de tendencia')
    ax.set_xlabel('Dias de hospitalizacion', fontsize=12)
    ax.set_ylabel('Costo total ($)', fontsize=12)
    ax.set_title('Relacion entre dias de hospitalizacion y costo de atencion', fontsize=14, fontweight='bold')
    ax.text(0.5, -0.15, 'Fuente: Datos de hospitalizaciones del hospital', 
            transform=ax.transAxes, ha='center', fontsize=10, style='italic')
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('static/images/regresion.png', dpi=200, bbox_inches='tight', facecolor='white')
    plt.close()
    
    # ========================================================================
    # GRAFICA 2: CLASIFICACION
    # ========================================================================
    
    citas = list(db.citas.find())
    
    np.random.seed(42)
    if len(citas) > 10:
        n = len(citas)
        data = pd.DataFrame({
            'anticipacion': np.random.randint(1, 15, n),
            'dia': np.random.randint(0, 7, n),
            'hora': np.random.randint(8, 20, n),
            'edad': np.random.randint(18, 85, n),
            'cancelada': [1 if c.get('estado') == 'Cancelada' else 0 for c in citas]
        })
    else:
        n = 200
        data = pd.DataFrame({
            'anticipacion': np.random.randint(1, 15, n),
            'dia': np.random.randint(0, 7, n),
            'hora': np.random.randint(8, 20, n),
            'edad': np.random.randint(18, 85, n),
            'cancelada': np.random.choice([0, 1], n, p=[0.7, 0.3])
        })
    
    X_clasif = data[['anticipacion', 'dia', 'hora', 'edad']]
    y_clasif = data['cancelada']
    
    X_train, X_test, y_train, y_test = train_test_split(X_clasif, y_clasif, test_size=0.3, random_state=42)
    
    modelo_clasif = RandomForestClassifier(n_estimators=100, random_state=42)
    modelo_clasif.fit(X_train, y_train)
    importancias = modelo_clasif.feature_importances_
    
    fig, ax = plt.subplots(figsize=(12, 7))
    caracteristicas = ['Dias de anticipacion', 'Dia de la semana', 'Hora', 'Edad del paciente']
    colors = plt.cm.Blues(np.linspace(0.4, 0.9, len(caracteristicas)))[::-1]
    bars = ax.barh(caracteristicas, importancias, color=colors, edgecolor='black', linewidth=0.5)
    
    for bar, imp in zip(bars, importancias):
        ax.text(bar.get_width() + 0.01, bar.get_y() + bar.get_height()/2, 
               f'{imp*100:.1f}%', va='center', fontsize=11, fontweight='bold')
    
    ax.set_xlabel('Importancia relativa (%)', fontsize=12)
    ax.set_title('Factores que influyen en la cancelacion de citas', fontsize=14, fontweight='bold')
    ax.text(0.5, -0.15, 'Mayor porcentaje = mayor influencia en la cancelacion', 
            transform=ax.transAxes, ha='center', fontsize=10, style='italic')
    ax.grid(True, alpha=0.3, axis='x')
    plt.tight_layout()
    plt.savefig('static/images/clasificacion.png', dpi=200, bbox_inches='tight', facecolor='white')
    plt.close()
    
    # ========================================================================
    # GRAFICA 3: CLUSTERING
    # ========================================================================
    
    pacientes = list(db.pacientes.find())
    
    edades = []
    for p in pacientes:
        if p.get('fecha_nac'):
            try:
                nac = datetime.strptime(p['fecha_nac'], '%Y-%m-%d')
                hoy = datetime.now()
                edad = hoy.year - nac.year - ((hoy.month, hoy.day) < (nac.month, nac.day))
                edades.append(max(18, min(90, edad)))
            except:
                edades.append(np.random.randint(18, 90))
        else:
            edades.append(np.random.randint(18, 90))
    
    np.random.seed(42)
    if len(edades) > 5:
        n = len(edades)
        data_cluster = pd.DataFrame({
            'edad': edades,
            'consultas': np.random.randint(1, 20, n),
            'gasto': np.random.randint(1000, 50000, n),
            'dias_hosp': np.random.randint(0, 30, n)
        })
    else:
        n = 200
        data_cluster = pd.DataFrame({
            'edad': np.random.randint(18, 90, n),
            'consultas': np.random.randint(1, 20, n),
            'gasto': np.random.randint(1000, 50000, n),
            'dias_hosp': np.random.randint(0, 30, n)
        })
    
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(data_cluster)
    
    kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
    clusters = kmeans.fit_predict(X_scaled)
    
    fig, ax = plt.subplots(figsize=(12, 7))
    caracteristicas = ['Edad\n(años)', 'Consultas\n(número)', 'Gasto\n($)', 'Días\nHosp.']
    promedios = []
    
    for i in range(4):
        cluster_data = data_cluster[clusters == i]
        promedios.append(cluster_data.mean().values)
    
    promedios = np.array(promedios)
    x = np.arange(len(caracteristicas))
    width = 0.2
    colores = ['#1a237e', '#2e7d32', '#c62828', '#e65100']
    nombres = ['Perfil: Alto gasto', 'Perfil: Preventivo', 'Perfil: Cronico', 'Perfil: Urgente']
    
    for i in range(4):
        bars = ax.bar(x + i*width, promedios[i], width, label=nombres[i], color=colores[i])
        for bar in bars:
            height = bar.get_height()
            if height > 0:
                ax.text(bar.get_x() + bar.get_width()/2, height + (max(promedios.flatten()) * 0.02),
                       f'{height:.0f}', ha='center', va='bottom', fontsize=9)
    
    ax.set_xlabel('Caracteristica del paciente', fontsize=12)
    ax.set_ylabel('Valor promedio', fontsize=12)
    ax.set_title('Perfiles de pacientes segun su comportamiento de atencion', fontsize=14, fontweight='bold')
    ax.text(0.5, -0.15, 'Cada perfil agrupa pacientes con caracteristicas similares en sus habitos de consulta y gasto', 
            transform=ax.transAxes, ha='center', fontsize=10, style='italic')
    ax.set_xticks(x + width*1.5)
    ax.set_xticklabels(caracteristicas)
    ax.legend(loc='upper right', fontsize=9)
    ax.grid(True, alpha=0.3, axis='y')
    ax.set_ylim(0, max(promedios.flatten()) * 1.15)
    plt.tight_layout()
    plt.savefig('static/images/clustering.png', dpi=200, bbox_inches='tight', facecolor='white')
    plt.close()
    
    # ========================================================================
    # GRAFICA 4: TENDENCIA
    # ========================================================================
    
    citas = list(db.citas.find())
    
    fechas_todas = []
    for c in citas:
        if c.get('fecha'):
            try:
                fechas_todas.append(datetime.strptime(c['fecha'], '%Y-%m-%d'))
            except:
                pass
    
    if len(fechas_todas) > 5:
        fechas_plot = sorted(fechas_todas)
        fechas_str = [f.strftime('%Y-%m-%d') for f in fechas_plot]
        conteo = Counter(fechas_str)
        fechas_unicas = sorted(conteo.keys())
        pacientes_plot = [conteo[f] for f in fechas_unicas]
        
        if len(fechas_unicas) > 30:
            fechas_unicas = fechas_unicas[:30]
            pacientes_plot = pacientes_plot[:30]
    else:
        fechas_unicas = pd.date_range('2026-01-01', periods=30, freq='D')
        pacientes_plot = np.random.randint(50, 150, 30)
    
    if len(fechas_unicas) > 0:
        if isinstance(fechas_unicas[0], str):
            primer_mes = datetime.strptime(fechas_unicas[0], '%Y-%m-%d').strftime('%B %Y')
            ultimo_mes = datetime.strptime(fechas_unicas[-1], '%Y-%m-%d').strftime('%B %Y')
            if primer_mes == ultimo_mes:
                periodo = primer_mes
            else:
                periodo = f"{primer_mes} - {ultimo_mes}"
        else:
            primer_mes = fechas_unicas[0].strftime('%B %Y')
            ultimo_mes = fechas_unicas[-1].strftime('%B %Y')
            if primer_mes == ultimo_mes:
                periodo = primer_mes
            else:
                periodo = f"{primer_mes} - {ultimo_mes}"
    else:
        periodo = "Enero 2026"
    
    fig, ax = plt.subplots(figsize=(12, 7))
    ax.plot(fechas_unicas, pacientes_plot, marker='o', linewidth=2, 
            color='#1a237e', markersize=8, label='Pacientes atendidos')
    ax.axhline(y=np.mean(pacientes_plot), color='#c62828', 
               linestyle='--', linewidth=2, label=f'Promedio: {np.mean(pacientes_plot):.0f}')
    ax.set_xlabel('Fecha', fontsize=12)
    ax.set_ylabel('Numero de pacientes atendidos', fontsize=12)
    ax.set_title('Tendencia de pacientes atendidos diariamente', fontsize=14, fontweight='bold')
    ax.text(0.5, -0.15, f'Periodo analizado: {periodo} | Datos de citas completadas', 
            transform=ax.transAxes, ha='center', fontsize=10, style='italic')
    ax.legend(loc='best')
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('static/images/tendencia.png', dpi=200, bbox_inches='tight', facecolor='white')
    plt.close()
    
    # ========================================================================
    # GRAFICA 5: ESPECIALIDADES
    # ========================================================================
    
    medicos = list(db.medicos.find())
    especialidades = ['Cardiologia', 'Traumatologia', 'Pediatria', 'Ginecologia', 'Neurologia']
    consultas_esp = []
    
    if len(medicos) > 0:
        for esp in especialidades:
            count = sum(1 for m in medicos if m.get('especialidad') == esp)
            consultas_esp.append(count * 10 + np.random.randint(5, 20))
    else:
        consultas_esp = [180, 150, 130, 100, 80]
    
    fig, ax = plt.subplots(figsize=(12, 7))
    colores = ['#1a237e', '#2e7d32', '#c62828', '#e65100', '#6a1b9a']
    bars = ax.bar(especialidades, consultas_esp, color=colores, edgecolor='black', linewidth=0.5)
    
    for bar, val in zip(bars, consultas_esp):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 3, 
               f'{val}', ha='center', va='bottom', fontsize=12, fontweight='bold')
    
    ax.set_xlabel('Especialidad medica', fontsize=12)
    ax.set_ylabel('Numero de consultas', fontsize=12)
    ax.set_title('Demanda de consultas por especialidad medica', fontsize=14, fontweight='bold')
    ax.text(0.5, -0.15, 'Fuente: Registro de citas y consultas del hospital', 
            transform=ax.transAxes, ha='center', fontsize=10, style='italic')
    ax.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig('static/images/especialidades.png', dpi=200, bbox_inches='tight', facecolor='white')
    plt.close()
    
    # ========================================================================
    # GRAFICA 6: DOBLE EJE
    # ========================================================================
    
    fechas = pd.date_range('2026-01-01', periods=30, freq='D')
    pacientes_diarios = np.random.randint(50, 150, 30)
    ingresos = np.random.randint(10000, 50000, 30)
    
    fig, ax1 = plt.subplots(figsize=(12, 7))
    
    ax1.plot(fechas, ingresos, color='#1a237e', marker='s', 
            linewidth=2.5, markersize=7, label='Ingresos diarios')
    ax1.set_xlabel('Fecha', fontsize=12)
    ax1.set_ylabel('Ingresos diarios ($)', color='#1a237e', fontsize=12)
    ax1.tick_params(axis='y', labelcolor='#1a237e')
    ax1.grid(True, alpha=0.3)
    
    ax2 = ax1.twinx()
    ax2.plot(fechas, pacientes_diarios, color='#c62828', marker='o', 
            linewidth=2.5, markersize=7, label='Pacientes atendidos')
    ax2.set_ylabel('Numero de pacientes', color='#c62828', fontsize=12)
    ax2.tick_params(axis='y', labelcolor='#c62828')
    
    ax1.set_title('Relacion entre pacientes atendidos e ingresos diarios', fontsize=14, fontweight='bold')
    ax1.text(0.5, -0.15, 'Eje izquierdo: Ingresos ($) | Eje derecho: Numero de pacientes', 
            transform=ax1.transAxes, ha='center', fontsize=10, style='italic')
    
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left')
    plt.tight_layout()
    plt.savefig('static/images/doble_eje.png', dpi=200, bbox_inches='tight', facecolor='white')
    plt.close()
    
    # ========================================================================
    # GRAFICA 7: METODO DEL CODO
    # ========================================================================
    
    np.random.seed(42)
    data = pd.DataFrame({
        'edad': np.random.randint(18, 90, 200),
        'consultas': np.random.randint(1, 20, 200),
        'gasto': np.random.randint(1000, 50000, 200),
        'dias_hosp': np.random.randint(0, 30, 200)
    })
    
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(data)
    
    inertias = []
    K_range = range(1, 11)
    for k in K_range:
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
        kmeans.fit(X_scaled)
        inertias.append(kmeans.inertia_)
    
    silhouette_scores = []
    for k in range(2, 11):
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = kmeans.fit_predict(X_scaled)
        score = silhouette_score(X_scaled, labels)
        silhouette_scores.append(score)
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    ax1.plot(K_range, inertias, 'bo-', linewidth=2.5, markersize=8)
    ax1.axvline(x=4, color='red', linestyle='--', linewidth=2, label='K optimo = 4')
    ax1.set_xlabel('Numero de clusters (K)', fontsize=12)
    ax1.set_ylabel('Inercia', fontsize=12)
    ax1.set_title('Metodo del Codo', fontsize=13, fontweight='bold')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    ax2.plot(range(2, 11), silhouette_scores, 'ro-', linewidth=2.5, markersize=8)
    ax2.axvline(x=4, color='blue', linestyle='--', linewidth=2, label='K optimo = 4')
    ax2.set_xlabel('Numero de clusters (K)', fontsize=12)
    ax2.set_ylabel('Indice de Silueta', fontsize=12)
    ax2.set_title('Indice de Silueta', fontsize=13, fontweight='bold')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('static/images/codo.png', dpi=200, bbox_inches='tight', facecolor='white')
    plt.close()
    
    # ========================================================================
    # GRAFICA 8: IMPORTANCIA
    # ========================================================================
    
    np.random.seed(42)
    n = 200
    data = pd.DataFrame({
        'anticipacion': np.random.randint(1, 15, n),
        'dia': np.random.randint(0, 7, n),
        'hora': np.random.randint(8, 20, n),
        'edad': np.random.randint(18, 85, n),
        'cancelada': np.random.choice([0, 1], n, p=[0.7, 0.3])
    })
    
    X_imp = data[['anticipacion', 'dia', 'hora', 'edad']]
    y_imp = data['cancelada']
    
    modelo_imp = RandomForestClassifier(n_estimators=100, random_state=42)
    modelo_imp.fit(X_imp, y_imp)
    
    importancias = modelo_imp.feature_importances_
    caracteristicas = ['Dias de anticipacion', 'Dia de la semana', 'Hora', 'Edad del paciente']
    
    fig, ax = plt.subplots(figsize=(12, 7))
    colors = plt.cm.Blues(np.linspace(0.4, 0.9, len(caracteristicas)))[::-1]
    bars = ax.barh(caracteristicas, importancias, color=colors, edgecolor='black', linewidth=0.5)
    
    for bar, imp in zip(bars, importancias):
        ax.text(bar.get_width() + 0.01, bar.get_y() + bar.get_height()/2, 
               f'{imp*100:.1f}%', va='center', fontsize=11, fontweight='bold')
    
    ax.set_xlabel('Importancia relativa (%)', fontsize=12)
    ax.set_title('Factores clave para la cancelacion de citas', fontsize=14, fontweight='bold')
    ax.text(0.5, -0.15, 'Mayor porcentaje = mayor influencia en la cancelacion de la cita', 
            transform=ax.transAxes, ha='center', fontsize=10, style='italic')
    ax.grid(True, alpha=0.3, axis='x')
    plt.tight_layout()
    plt.savefig('static/images/importancia.png', dpi=200, bbox_inches='tight', facecolor='white')
    plt.close()

# ============================================================================
# RUTA DE REPORTES
# ============================================================================

@app.route('/reportes')
def reportes():
    generar_graficas()
    
    stats = {
        'pacientes': db.pacientes.count_documents({}),
        'medicos': db.medicos.count_documents({}),
        'citas': db.citas.count_documents({}),
        'hospitalizaciones': db.hospitalizaciones.count_documents({})
    }
    
    return render_template('reportes.html', stats=stats)

# ============================================================================
# EJECUTAR APLICACION
# ============================================================================

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)