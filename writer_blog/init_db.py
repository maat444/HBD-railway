from app import app, db, User
from werkzeug.security import generate_password_hash

def init_database():
    with app.app_context():
        # Crear todas las tablas
        db.create_all()
        
        # Crear usuario administrador si no existe
        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin',
                password=generate_password_hash('tu_contraseña_segura')
            )
            db.session.add(admin)
            db.session.commit()
            print("Usuario administrador creado exitosamente!")
        else:
            print("El usuario administrador ya existe.")

if __name__ == '__main__':
    print("Iniciando configuración de la base de datos...")
    init_database()
    print("Base de datos configurada correctamente!")
