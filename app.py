import secrets
import sqlite3
import string
from contextlib import closing
from urllib.parse import urlparse

from flask import Flask, abort, redirect, render_template, request

app = Flask(__name__)
BANCO = "links.db"
ALFABETO = string.ascii_letters + string.digits


def conectar():
    return sqlite3.connect(BANCO)


def criar_tabela():
    with closing(conectar()) as con, con:
        con.execute("CREATE TABLE IF NOT EXISTS links "
                    "(codigo TEXT PRIMARY KEY, url TEXT NOT NULL)")


def salvar(url):
    while True:
        codigo = "".join(secrets.choice(ALFABETO) for _ in range(6))
        try:
            with closing(conectar()) as con, con:
                con.execute("INSERT INTO links VALUES (?, ?)", (codigo, url))
            return codigo
        except sqlite3.IntegrityError:
            pass  # código repetido: tenta outro


def buscar(codigo):
    with closing(conectar()) as con:
        linha = con.execute("SELECT url FROM links WHERE codigo = ?",
                            (codigo,)).fetchone()
    return linha[0] if linha else None


def ultimos_links():
    with closing(conectar()) as con:
        return con.execute("SELECT codigo, url FROM links "
                           "ORDER BY rowid DESC LIMIT 10").fetchall()


def url_valida(url):
    try:
        partes = urlparse(url)
    except ValueError:
        return False
    return partes.scheme in ("http", "https") and bool(partes.netloc)


@app.route("/", methods=["GET", "POST"])
def inicio():
    curto = erro = None
    if request.method == "POST":
        url = request.form.get("url", "").strip()
        if url_valida(url):
            curto = request.host_url + salvar(url)
        else:
            erro = "Digite um endereço que comece com http:// ou https://"
    return render_template("index.html", curto=curto, erro=erro,
                           links=ultimos_links())


@app.route("/<codigo>")
def redirecionar(codigo):
    url = buscar(codigo)
    if url is None:
        abort(404)
    return redirect(url)


criar_tabela()

if __name__ == "__main__":
    app.run()
