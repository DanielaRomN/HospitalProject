from database import db
from datetime import datetime, timedelta
import random

def seed_database():
    """Poblar la base de datos con datos de ejemplo"""
    
    print("Limpiando datos existentes...")
    db.pacientes.delete_many({})
    db.medicos.delete_many({})
    db.citas.delete_many({})
    db.consultas.delete_many({})
    db.diagnosticos.delete_many({})
    db.tratamientos.delete_many({})
    db.hospitalizaciones.delete_many({})
    
    # Reiniciar contadores
    db.db.counters.delete_many({})
    db.init_counters()
    
    print("Cargando datos de ejemplo...")
    
    # ========================================================================
    # 1. PACIENTES (50 pacientes)
    # ========================================================================
    
    nombres = ['Juan', 'Maria', 'Carlos', 'Ana', 'Luis', 'Laura', 'Pedro', 'Sofia', 
               'Jose', 'Isabel', 'Miguel', 'Carmen', 'Francisco', 'Teresa', 'Antonio', 
               'Rosa', 'Manuel', 'Patricia', 'Javier', 'Monica', 'Diego', 'Andrea',
               'Ricardo', 'Fernanda', 'Alejandro', 'Valeria', 'Roberto', 'Daniela',
               'Gabriel', 'Ximena', 'Oscar', 'Claudia', 'Ramon', 'Mariana', 'Raul',
               'Silvia', 'Alberto', 'Diana', 'Arturo', 'Alicia', 'Hector', 'Paula']
    
    apellidos = ['Garcia', 'Martinez', 'Lopez', 'Gonzalez', 'Perez', 'Sanchez', 'Ramirez',
                 'Torres', 'Flores', 'Rivera', 'Morales', 'Ortiz', 'Cruz', 'Reyes',
                 'Gutierrez', 'Mendoza', 'Hernandez', 'Jimenez', 'Diaz', 'Vazquez']
    
    pacientes_ids = []
    
    for i in range(50):
        nombre = random.choice(nombres)
        apellido = random.choice(apellidos)
        ano_nac = random.randint(1940, 2015)
        mes_nac = random.randint(1, 12)
        dia_nac = random.randint(1, 28)
        fecha_nac = f"{ano_nac}-{mes_nac:02d}-{dia_nac:02d}"
        genero = random.choice(['M', 'F'])
        telefono = f"55{random.randint(1000, 9999)}{random.randint(1000, 9999)}"
        email = f"{nombre.lower()}.{apellido.lower()}@mail.com"
        direccion = f"Calle {random.randint(1, 100)} #{random.randint(1, 100)}"
        
        num_id = db.get_next_id('pacientes')
        data = {
            'nombre': nombre,
            'apellido': apellido,
            'fecha_nac': fecha_nac,
            'genero': genero,
            'telefono': telefono,
            'email': email,
            'direccion': direccion,
            'id_num': num_id,
            'id_display': f"PAC-{num_id}"  # PREFIJO PARA PACIENTES
        }
        result = db.pacientes.insert_one(data)
        pacientes_ids.append(result.inserted_id)
    
    print(f"  ✅ {len(pacientes_ids)} pacientes creados")
    
    # ========================================================================
    # 2. MEDICOS (12 medicos)
    # ========================================================================
    
    especialidades = ['Cardiologia', 'Traumatologia', 'Pediatria', 'Ginecologia', 
                      'Neurologia', 'Oftalmologia', 'Dermatologia', 'Psiquiatria',
                      'Oncologia', 'Neumologia', 'Urologia', 'Otorrinolaringologia']
    
    medicos_ids = []
    
    for i in range(12):
        nombre = random.choice(nombres)
        apellido = random.choice(apellidos)
        especialidad = especialidades[i] if i < len(especialidades) else random.choice(especialidades)
        cedula = f"MED-{random.randint(10000, 99999)}"
        telefono = f"55{random.randint(1000, 9999)}{random.randint(1000, 9999)}"
        email = f"dr.{nombre.lower()}.{apellido.lower()}@hospital.com"
        
        num_id = db.get_next_id('medicos')
        data = {
            'nombre': nombre,
            'apellido': apellido,
            'especialidad': especialidad,
            'cedula': cedula,
            'telefono': telefono,
            'email': email,
            'id_num': num_id,
            'id_display': f"MED-{num_id}"  # PREFIJO PARA MEDICOS
        }
        result = db.medicos.insert_one(data)
        medicos_ids.append(result.inserted_id)
    
    print(f"  ✅ {len(medicos_ids)} medicos creados")
    
    # ========================================================================
    # 3. CITAS (150 citas)
    # ========================================================================
    
    estados = ['Programada', 'Confirmada', 'Completada', 'Cancelada']
    pesos_estados = [0.25, 0.30, 0.30, 0.15]
    
    citas_ids = []
    
    for i in range(150):
        paciente_id = random.choice(pacientes_ids)
        medico_id = random.choice(medicos_ids)
        
        mes = random.randint(1, 12)
        dia = random.randint(1, 28)
        fecha = f"2026-{mes:02d}-{dia:02d}"
        hora = f"{random.randint(8, 18):02d}:{random.choice(['00', '30'])}"
        estado = random.choices(estados, weights=pesos_estados)[0]
        
        num_id = db.get_next_id('citas')
        data = {
            'paciente_id': paciente_id,
            'medico_id': medico_id,
            'fecha': fecha,
            'hora': hora,
            'estado': estado,
            'id_num': num_id,
            'id_display': f"CIT-{num_id}"  # PREFIJO PARA CITAS
        }
        result = db.citas.insert_one(data)
        citas_ids.append(result.inserted_id)
    
    print(f"  ✅ {len(citas_ids)} citas creadas")
    
    # ========================================================================
    # 4. CONSULTAS (60 consultas)
    # ========================================================================
    
    sintomas_list = [
        'Fiebre y dolor de cabeza', 'Dolor en el pecho', 'Dificultad para respirar',
        'Dolor abdominal intenso', 'Mareos y vomitos', 'Dolor de espalda cronico',
        'Erupciones en la piel', 'Tos persistente con flema', 'Dolor en articulaciones',
        'Fatiga extrema y debilidad', 'Palpitaciones', 'Perdida de peso involuntaria'
    ]
    
    consultas_ids = []
    
    citas_completadas = list(db.citas.find({'estado': 'Completada'}))
    
    for i in range(min(60, len(citas_completadas))):
        cita = random.choice(citas_completadas)
        sintoma = random.choice(sintomas_list)
        
        temp = round(random.uniform(36.0, 39.5), 1)
        presion_sys = random.randint(110, 160)
        presion_dia = random.randint(70, 100)
        signos = f"Temp: {temp}°C, Presion: {presion_sys}/{presion_dia}, FC: {random.randint(60, 100)} bpm"
        notas = f"Paciente presenta {sintoma.lower()}. Se recomienda seguimiento en {random.randint(3, 7)} dias."
        
        num_id = db.get_next_id('consultas')
        data = {
            'cita_id': cita['_id'],
            'sintomas': sintoma,
            'signos_vitales': signos,
            'notas': notas,
            'id_num': num_id,
            'id_display': f"CON-{num_id}"  # PREFIJO PARA CONSULTAS
        }
        result = db.consultas.insert_one(data)
        consultas_ids.append(result.inserted_id)
    
    print(f"  ✅ {len(consultas_ids)} consultas creadas")
    
    # ========================================================================
    # 5. DIAGNOSTICOS (40 diagnosticos)
    # ========================================================================
    
    diagnosticos_cie10 = {
        'I10': ['Hipertension esencial', 'Alta'],
        'E11': ['Diabetes tipo 2', 'Media'],
        'J06': ['Infeccion respiratoria aguda', 'Baja'],
        'K29': ['Gastritis', 'Baja'],
        'M54': ['Dolor lumbar', 'Media'],
        'I50': ['Insuficiencia cardiaca', 'Alta'],
        'J45': ['Asma bronquial', 'Media'],
        'F32': ['Episodio depresivo', 'Media'],
        'L20': ['Dermatitis atopica', 'Baja'],
        'G40': ['Epilepsia', 'Alta']
    }
    
    diagnosticos_ids = []
    
    for i in range(min(40, len(consultas_ids))):
        consulta_id = random.choice(consultas_ids)
        codigo = random.choice(list(diagnosticos_cie10.keys()))
        descripcion, gravedad = diagnosticos_cie10[codigo]
        
        num_id = db.get_next_id('diagnosticos')
        data = {
            'consulta_id': consulta_id,
            'codigo_cie10': codigo,
            'descripcion': descripcion,
            'gravedad': gravedad,
            'id_num': num_id,
            'id_display': f"DIA-{num_id}"  # PREFIJO PARA DIAGNOSTICOS
        }
        result = db.diagnosticos.insert_one(data)
        diagnosticos_ids.append(result.inserted_id)
    
    print(f"  ✅ {len(diagnosticos_ids)} diagnosticos creados")
    
    # ========================================================================
    # 6. TRATAMIENTOS (30 tratamientos)
    # ========================================================================
    
    medicamentos = [
        'Paracetamol', 'Ibuprofeno', 'Amoxicilina', 'Omeprazol', 'Loratadina',
        'Metformina', 'Losartan', 'Atorvastatina', 'Salbutamol', 'Diclofenaco',
        'Metronidazol', 'Clonazepam', 'Sertralina', 'Levotiroxina'
    ]
    
    tratamientos_ids = []
    
    for i in range(min(30, len(diagnosticos_ids))):
        diagnostico_id = random.choice(diagnosticos_ids)
        
        num_id = db.get_next_id('tratamientos')
        data = {
            'diagnostico_id': diagnostico_id,
            'medicamento': random.choice(medicamentos),
            'dosis': random.choice(['1 comprimido', '2 comprimidos', '1 cucharada']),
            'frecuencia': random.choice(['Cada 8 horas', 'Cada 12 horas', 'Cada 24 horas']),
            'duracion': random.choice(['3 dias', '5 dias', '7 dias', '14 dias']),
            'id_num': num_id,
            'id_display': f"TRA-{num_id}"  # PREFIJO PARA TRATAMIENTOS
        }
        result = db.tratamientos.insert_one(data)
        tratamientos_ids.append(result.inserted_id)
    
    print(f"  ✅ {len(tratamientos_ids)} tratamientos creados")
    
    # ========================================================================
    # 7. HOSPITALIZACIONES (20 hospitalizaciones)
    # ========================================================================
    
    motivos = ['Cirugia programada', 'Emergencia', 'Observacion', 
               'Tratamiento intensivo', 'Parto', 'Rehabilitacion']
    
    hospitalizaciones_ids = []
    
    pacientes_hosp = random.sample(pacientes_ids, min(20, len(pacientes_ids)))
    
    for i, paciente_id in enumerate(pacientes_hosp):
        fecha_ingreso = f"2026-{random.randint(1, 12):02d}-{random.randint(1, 25):02d}"
        ingreso_dt = datetime.strptime(fecha_ingreso, '%Y-%m-%d')
        dias_estancia = random.randint(1, 10)
        alta_dt = ingreso_dt + timedelta(days=dias_estancia)
        fecha_alta = alta_dt.strftime('%Y-%m-%d')
        cama = f"{random.choice(['A', 'B', 'C', 'D'])}{random.randint(101, 250)}"
        motivo = random.choice(motivos)
        
        num_id = db.get_next_id('hospitalizaciones')
        data = {
            'paciente_id': paciente_id,
            'fecha_ingreso': fecha_ingreso,
            'fecha_alta': fecha_alta,
            'cama': cama,
            'motivo': motivo,
            'id_num': num_id,
            'id_display': f"HOS-{num_id}"  # PREFIJO PARA HOSPITALIZACIONES
        }
        result = db.hospitalizaciones.insert_one(data)
        hospitalizaciones_ids.append(result.inserted_id)
    
    print(f"  ✅ {len(hospitalizaciones_ids)} hospitalizaciones creadas")
    
    print("\n" + "="*50)
    print("DATOS CARGADOS EXITOSAMENTE")
    print("="*50)
    print(f"Pacientes:        {len(pacientes_ids)}")
    print(f"Medicos:          {len(medicos_ids)}")
    print(f"Citas:            {len(citas_ids)}")
    print(f"Consultas:        {len(consultas_ids)}")
    print(f"Diagnosticos:     {len(diagnosticos_ids)}")
    print(f"Tratamientos:     {len(tratamientos_ids)}")
    print(f"Hospitalizaciones: {len(hospitalizaciones_ids)}")
    print("="*50)

if __name__ == "__main__":
    seed_database()