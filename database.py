from pymongo import MongoClient

class Database:
    def __init__(self):
        self.client = MongoClient('mongodb://localhost:27017/')
        self.db = self.client['hospital_db']
        
        self.pacientes = self.db['pacientes']
        self.medicos = self.db['medicos']
        self.citas = self.db['citas']
        self.consultas = self.db['consultas']
        self.diagnosticos = self.db['diagnosticos']
        self.tratamientos = self.db['tratamientos']
        self.hospitalizaciones = self.db['hospitalizaciones']
        
        self.init_counters()
    
    def init_counters(self):
        """Inicializar los contadores para cada coleccion"""
        counters = self.db['counters']
        collections = ['pacientes', 'medicos', 'citas', 'consultas', 
                       'diagnosticos', 'tratamientos', 'hospitalizaciones']
        for coll in collections:
            if not counters.find_one({'_id': coll}):
                counters.insert_one({'_id': coll, 'seq': 0})
    
    def get_next_id(self, collection_name):
        """Obtener el siguiente ID numerico para una coleccion"""
        counters = self.db['counters']
        result = counters.find_one_and_update(
            {'_id': collection_name},
            {'$inc': {'seq': 1}},
            return_document=True
        )
        return result['seq']

db = Database()