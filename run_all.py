import subprocess
import threading
import webbrowser
import time
import sys
import signal
import os

# Variable global para controlar los procesos
running = True
processes = []

def signal_handler(signum, frame):
    global running
    print("\nDeteniendo servidores...")
    running = False
    # Terminar procesos
    for process in processes:
        if process.poll() is None:  # Si el proceso sigue vivo
            if sys.platform == 'win32':
                subprocess.run(['taskkill', '/F', '/T', '/PID', str(process.pid)])
            else:
                process.terminate()
    sys.exit(0)

def run_flask():
    try:
        # Cambiar el comando para mostrar más información
        flask_process = subprocess.Popen(
            ['python', 'writer_blog/app.py'],
            cwd='.',
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True
        )
        processes.append(flask_process)
        
        # Imprimir la salida del servidor Flask en tiempo real
        while True:
            output = flask_process.stdout.readline()
            if output:
                print('Flask:', output.strip())
            error = flask_process.stderr.readline()
            if error:
                print('Flask Error:', error.strip())
            if flask_process.poll() is not None:
                break
    except Exception as e:
        print(f"Error iniciando Flask: {str(e)}")

def run_static_server():
    static_process = subprocess.Popen(['python', '-m', 'http.server', '8000'], cwd='writer_site')
    processes.append(static_process)
    try:
        static_process.wait()
    except KeyboardInterrupt:
        pass

def open_browsers():
    # Aumentar el tiempo de espera para que los servidores inicien
    print("Esperando que los servidores estén listos...")
    time.sleep(5)  # Aumentado de 2 a 5 segundos
    
    # Intentar verificar si los servidores están funcionando
    try:
        import requests
        flask_ready = False
        static_ready = False
        
        # Verificar servidor estático
        try:
            static_response = requests.get('http://localhost:8000')
            if static_response.status_code == 200:
                static_ready = True
                print("Servidor estático listo")
        except:
            print("Servidor estático no responde")

        # Verificar servidor Flask
        try:
            flask_response = requests.get('http://localhost:5000/blog')
            if flask_response.status_code == 200:
                flask_ready = True
                print("Servidor Flask listo")
        except:
            print("Servidor Flask no responde")

        if flask_ready and static_ready:
            # Configurar Chrome como navegador predeterminado
            chrome_path = None
            
            # Detectar la ubicación de Chrome según el sistema operativo
            if sys.platform == 'win32':
                chrome_paths = [
                    'C:/Program Files/Google/Chrome/Application/chrome.exe',
                    'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
                    os.environ.get('LOCALAPPDATA', '') + '/Google/Chrome/Application/chrome.exe'
                ]
                for path in chrome_paths:
                    if os.path.exists(path):
                        chrome_path = path
                        break
            
            if chrome_path:
                # Registrar Chrome como navegador
                webbrowser.register('chrome', None, webbrowser.BackgroundBrowser(chrome_path))
                
                # Abrir URLs en Chrome
                webbrowser.get('chrome').open('http://localhost:8000')
                webbrowser.get('chrome').open('http://localhost:5000/blog')
            else:
                print("No se encontró Google Chrome. Usando navegador predeterminado...")
                webbrowser.open('http://localhost:8000')
                webbrowser.open('http://localhost:5000/blog')
        else:
            print("No se pudieron abrir los navegadores porque los servidores no están listos")
    except Exception as e:
        print(f"Error verificando servidores: {str(e)}")

if __name__ == '__main__':
    signal.signal(signal.SIGINT, signal_handler)

    # Crear threads para cada servidor
    flask_thread = threading.Thread(target=run_flask)
    static_thread = threading.Thread(target=run_static_server)
    browser_thread = threading.Thread(target=open_browsers)

    # Iniciar los servidores
    print("Iniciando servidores...")
    flask_thread.start()
    static_thread.start()
    
    # Abrir navegadores
    browser_thread.start()

    print("""
Servidores iniciados:
- Sitio web: http://localhost:8000
- Blog: http://localhost:5000/blog

Presiona Ctrl+C para detener los servidores
""")

    try:
        # Mantener el script corriendo
        flask_thread.join()
        static_thread.join()
    except KeyboardInterrupt:
        print("\nDeteniendo servidores...")
