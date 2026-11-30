from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

@app.route("/")
def inicio():
    return "¡Hola, Flask!"

@app.route("/saludo/<nombre>")
def saludo(nombre):
    return f"Hola, {nombre}"

@app.route("/api/suma", methods=["POST"])
def suma():
    datos = request.get_json()
    return jsonify(resultado=datos["a"] + datos["b"])
