from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)
app.secret_key = "examen_veterinaria"

def get_db_connection():
    conn = sqlite3.connect('citas.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS pacientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mascota TEXT NOT NULL,
            propietario TEXT NOT NULL,
            especie TEXT,
            fecha TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    conn = get_db_connection()
    pacientes = conn.execute('SELECT * FROM pacientes').fetchall()
    conn.close()
    return render_template('index.html', pacientes=pacientes)

@app.route('/agendar', methods=('GET', 'POST'))
def agendar():
    if request.method == 'POST':
        mascota = request.form['mascota']
        propietario = request.form['propietario']
        especie = request.form['especie']
        fecha = request.form['fecha']
        conn = get_db_connection()
        conn.execute('INSERT INTO pacientes (mascota, propietario, especie, fecha) VALUES (?, ?, ?, ?)',
                     (mascota, propietario, especie, fecha))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
    return render_template('agendar.html')

@app.route('/<int:id>/editar', methods=('GET', 'POST'))
def editar(id):
    conn = get_db_connection()
    paciente = conn.execute('SELECT * FROM pacientes WHERE id = ?', (id,)).fetchone()
    if request.method == 'POST':
        conn.execute('UPDATE pacientes SET mascota=?, propietario=?, especie=?, fecha=? WHERE id=?',
                     (request.form['mascota'], request.form['propietario'], 
                      request.form['especie'], request.form['fecha'], id))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
    conn.close()
    return render_template('editar.html', paciente=paciente)

@app.route('/<int:id>/eliminar', methods=('POST',))
def eliminar(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM pacientes WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)