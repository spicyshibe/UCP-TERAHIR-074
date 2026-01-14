import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
DB_NAME = "song.db"

def connectdb():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = connectdb()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS lagu (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            judul VARCHAR(100) NOT NULL,
            tanggal_rilis DATE NOT NULL
        )
    """)

    conn.execute("""CREATE TABLE IF NOT EXISTS Penyanyi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            Nama_Penyanyi VARCHAR(100) NOT NULL,
            Genre_Musik VARCHAR(20) NOT NULL
        )
    """)
    conn.commit()
    conn.close()

@app.route('/')
def index():
    conn = connectdb()
    lagu = conn.execute("SELECT * FROM lagu").fetchall()
    penyanyi = conn.execute("SELECT * FROM Penyanyi").fetchall()
    conn.close()
    return render_template('index.html', lagu=lagu, penyanyi=penyanyi)

@app.route('/search')
def search():
    keyword = request.args.get('keyword', '')
    conn = connectdb()
    table = "SELECT * FROM lagu WHERE judul LIKE ? or tanggal_rilis LIKE ?" \
    "SELECT * FROM penyanyi WHERE Nama_Penyanyi LIKE ? or Genre_Musik LIKE ?"
    values = (f'%{keyword}%', f'%{keyword}%', f'%{keyword}%', f'%{keyword}')
    lagu = conn.execute(table, values).fetchall()
    penyanyi = conn.execute(table, values).fetchall()
    conn.close()
    return render_template('index.html', lagu=lagu, penyanyi=penyanyi)

@app.route('/add_song', methods=['GET', 'POST'])
def add_song():
    if request.method == 'POST':
        judul = request.form['judul']
        tanggal_rilis = request.form['tanggal_rilis']
        conn = connectdb()
        conn.execute(
            "INSERT INTO lagu (judul, tanggal_rilis) VALUES (?, ?)",
            (judul, tanggal_rilis)
        )
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
    return render_template('add_song.html')

@app.route('/add_singer', methods=['GET', 'POST'])
def add_singer():
    if request.method == 'POST':
        Nama_Penyanyi = request.form['Nama_Penyanyi']
        Genre_Musik = request.form['Genre_Musik']
        conn = connectdb()
        conn.execute(
            "INSERT INTO Penyanyi (Nama_Penyanyi, Genre_Musik) VALUES (?, ?)",
            (Nama_Penyanyi, Genre_Musik)
        )
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
    return render_template('add_singer.html')

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    conn = connectdb()
    lagu = conn.execute(
        "SELECT * FROM lagu WHERE id = ?", (id,)
    ).fetchone()

    if not lagu:
        return "Lagu tidak ditemukan", 404

    if request.method == 'POST':
        judul = request.form['judul']
        tanggal_rilis = request.form['tanggal_rilis']
        conn.execute(
            "UPDATE lagu SET judul = ?, tanggal_rilis, WHERE id = ?",
            (judul, tanggal_rilis, id)
        )
        conn.commit()
        conn.close()
        return redirect(url_for('index'))

    conn.close()
    return render_template('edit.html', lagu=lagu)

@app.route('/delete/<int:id>')
def delete(id):
    conn = connectdb()
    conn.execute("DELETE FROM lagu WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=6001, debug=True)

