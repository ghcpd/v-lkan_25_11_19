from flask import Blueprint, render_template, jsonify, request, abort
from .events import store
from . import socketio

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    return render_template('index.html')

@bp.route('/api/events')
def api_events():
    category = request.args.get('category')
    e_type = request.args.get('type')
    events = store.list_events({'category': category, 'type': e_type})
    return jsonify(events)

@bp.route('/api/events/<int:event_id>')
def api_event(event_id):
    e = store.get(event_id)
    if not e:
        abort(404)
    remaining = e['capacity'] - e['registered']
    out = dict(e)
    out['remaining'] = remaining
    return jsonify(out)

@bp.route('/api/events/<int:event_id>/register', methods=['POST'])
def api_register(event_id):
    data = request.json or {}
    name = data.get('name')
    email = data.get('email')
    if not name or not email:
        return jsonify({'error': 'Missing name or email'}), 400
    res = store.register(event_id, {'name': name, 'email': email})
    if res is None:
        abort(404)
    if res is False:
        return jsonify({'error': 'Event full'}), 409
    # broadcast using socketio
    try:
        socketio.emit('registration', {'event_id': event_id, 'name': name})
    except TypeError:
        # older server bindings may not accept extra kwargs
        socketio.emit('registration', {'event_id': event_id, 'name': name})
    return jsonify({'status': 'ok'})
