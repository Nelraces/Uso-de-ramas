from flask import Blueprint, request, jsonify
from app import db
from app.models.proyecto import Proyecto, Hito, Avance, Persona
from datetime import datetime

bp_milestones = Blueprint('api_milestones', __name__)

def parse_dt(v):
    if not v:
        return None
    try:
        return datetime.fromisoformat(v)
    except Exception:
        return None

# --- Hitos por proyecto ---
@bp_milestones.route('/projects/<int:project_id>/milestones', methods=['GET'])
def list_milestones(project_id):
    proj = Proyecto.query.get_or_404(project_id)
    items = [h.a_diccionario(with_nested=False) for h in proj.hitos.order_by(Hito.orden).all()]
    return jsonify(items), 200

@bp_milestones.route('/projects/<int:project_id>/milestones', methods=['POST'])
def create_milestone(project_id):
    proj = Proyecto.query.get_or_404(project_id)
    data = request.get_json() or {}
    print('DEBUG create_milestone payload:', data)   # <--- temporal para ver qué llega
    titulo = (data.get('titulo') or data.get('title') or '').strip()
    if not titulo:
        return jsonify({"error":"El campo 'titulo' es obligatorio."}), 400
    h = Hito(
        proyecto_id=proj.id,
        titulo=titulo,
        descripcion=data.get('descripcion') or data.get('description'),
        estado=data.get('estado') or data.get('state') or 'Pendiente',
        orden = data.get('orden') or 0,
        fecha_inicio = parse_dt(data.get('fecha_inicio')),
        fecha_fin = parse_dt(data.get('fecha_fin'))
    )
    db.session.add(h)
    db.session.commit()
    return jsonify(h.a_diccionario()), 201

@bp_milestones.route('/milestones/<int:hito_id>', methods=['GET'])
def get_milestone(hito_id):
    h = Hito.query.get_or_404(hito_id)
    return jsonify(h.a_diccionario(with_nested=True)), 200

@bp_milestones.route('/milestones/<int:hito_id>', methods=['PUT'])
def update_milestone(hito_id):
    h = Hito.query.get_or_404(hito_id)
    data = request.get_json() or {}
    if 'titulo' in data or 'title' in data:
        h.titulo = (data.get('titulo') or data.get('title')).strip()
    if 'descripcion' in data or 'description' in data:
        h.descripcion = data.get('descripcion') or data.get('description')
    if 'estado' in data or 'state' in data:
        h.estado = data.get('estado') or data.get('state')
    if 'orden' in data:
        try:
            h.orden = int(data.get('orden'))
        except Exception:
            pass
    if 'fecha_inicio' in data:
        h.fecha_inicio = parse_dt(data.get('fecha_inicio'))
    if 'fecha_fin' in data:
        h.fecha_fin = parse_dt(data.get('fecha_fin'))
    db.session.commit()
    return jsonify(h.a_diccionario(with_nested=True)), 200

@bp_milestones.route('/milestones/<int:hito_id>', methods=['DELETE'])
def delete_milestone(hito_id):
    h = Hito.query.get_or_404(hito_id)
    db.session.delete(h)
    db.session.commit()
    return '', 204

# --- Avances (progresos) por hito ---
@bp_milestones.route('/milestones/<int:hito_id>/progress', methods=['GET'])
def list_progress(hito_id):
    h = Hito.query.get_or_404(hito_id)
    items = [a.a_diccionario() for a in h.avances.order_by(Avance.fecha_creacion.desc()).all()]
    return jsonify(items), 200

@bp_milestones.route('/milestones/<int:hito_id>/progress', methods=['POST'])
def create_progress(hito_id):
    h = Hito.query.get_or_404(hito_id)
    data = request.get_json() or {}
    contenido = (data.get('contenido') or data.get('content') or '').strip()
    if not contenido:
        return jsonify({"error":"El campo 'contenido' es obligatorio."}), 400
    autor_id = data.get('autor_id') or data.get('author_id')
    if autor_id:
        autor = Persona.query.get(autor_id)
        if not autor:
            return jsonify({"error":"Autor no encontrado."}), 400
    av = Avance(
        hito_id=h.id,
        autor_id=autor_id,
        contenido=contenido,
        metadata_json = data.get('metadata')
    )
    db.session.add(av)
    db.session.commit()
    return jsonify(av.a_diccionario()), 201

@bp_milestones.route('/progress/<int:avance_id>', methods=['DELETE'])
def delete_progress(avance_id):
    a = Avance.query.get_or_404(avance_id)
    db.session.delete(a)
    db.session.commit()
    return '', 204

# --- Colaboradores en proyecto ---
@bp_milestones.route('/projects/<int:project_id>/collaborators', methods=['POST'])
def add_collaborator(project_id):
    proj = Proyecto.query.get_or_404(project_id)
    data = request.get_json() or {}
    persona_id = data.get('persona_id') or data.get('id')
    if persona_id:
        p = Persona.query.get(persona_id)
        if not p:
            return jsonify({"error":"Persona no encontrada."}), 400
    else:
        email = (data.get('email') or '').strip()
        nombre = (data.get('nombre') or data.get('name') or '').strip()
        if not email or not nombre:
            return jsonify({"error":"Se requiere 'email' y 'nombre' para crear colaborador."}), 400
        p = Persona.query.filter_by(email=email).first()
        if not p:
            p = Persona(nombre=nombre, email=email, role=data.get('role'))
            db.session.add(p)
            db.session.flush()
    if p not in proj.colaboradores:
        proj.colaboradores.append(p)
        db.session.commit()
    return jsonify(p.a_diccionario()), 201

@bp_milestones.route('/projects/<int:project_id>/collaborators/<int:persona_id>', methods=['DELETE'])
def remove_collaborator(project_id, persona_id):
    proj = Proyecto.query.get_or_404(project_id)
    p = Persona.query.get_or_404(persona_id)
    if p in proj.colaboradores:
        proj.colaboradores.remove(p)
        db.session.commit()
    return '', 204