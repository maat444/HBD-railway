from db import SiteDB

def init_database():
    print("Inicializando base de datos...")
    db = SiteDB()
    
    # Datos iniciales de ejemplo
    initial_content = {
        'hero': {
            'title': 'Fredy López Pérez',
            'subtitle': 'Escritor de humanidades',
            'description': 'Ensayista sobre problemáticas sociales'
        }
    }
    
    # Guardar contenido inicial
    db.save_content('hero', initial_content['hero'])
    print("Base de datos inicializada correctamente")

if __name__ == '__main__':
    init_database()
