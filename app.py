from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# In-memory data store
tokens_data = []
logs_data = []
next_token_number = 1

# Service constants
SERVICE_TYPES = ['deposits', 'withdrawals', 'loans', 'accounts']
TOKEN_STATUSES = ['waiting', 'current', 'served', 'skipped']

def get_next_token_number():
    """Get next available token number"""
    global next_token_number
    num = next_token_number
    next_token_number += 1
    return num

def log_action(token_number, action, counter_number=None):
    """Log an action to the queue logs"""
    log_entry = {
        'id': len(logs_data) + 1,
        'token_number': token_number,
        'action': action,
        'counter_number': counter_number,
        'timestamp': datetime.utcnow().isoformat(),
    }
    logs_data.append(log_entry)

# API Routes

@app.route('/api/tokens', methods=['GET'])
def get_all_tokens():
    """Get all tokens and current serving token"""
    try:
        current_serving = next((t['token_number'] for t in tokens_data if t['status'] == 'current'), None)
        
        return jsonify({
            'tokens': tokens_data,
            'current_serving': current_serving,
            'total': len(tokens_data),
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/tokens', methods=['POST'])
def create_token():
    """Create a new token for a customer"""
    try:
        data = request.get_json()
        
        # Validate input
        if not data.get('customer_name') or not data.get('service_type'):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Generate new token number
        token_number = get_next_token_number()
        
        # Create new token
        new_token = {
            'id': len(tokens_data) + 1,
            'token_number': token_number,
            'customer_name': data['customer_name'],
            'service_type': data['service_type'],
            'status': 'waiting',
            'counter_number': None,
            'created_at': datetime.utcnow().isoformat(),
            'served_at': None,
        }
        
        tokens_data.append(new_token)
        log_action(token_number, 'created')
        
        return jsonify({
            'token_number': token_number,
            'formatted_token': f'T-{str(token_number).zfill(4)}',
            'message': 'Token created successfully'
        }), 201
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/tokens/<int:token_number>', methods=['DELETE'])
def delete_token(token_number):
    """Cancel/Delete a token"""
    try:
        global tokens_data
        
        token = next((t for t in tokens_data if t['token_number'] == token_number), None)
        
        if not token:
            return jsonify({'error': 'Token not found'}), 404
        
        if token['status'] != 'waiting':
            return jsonify({'error': 'Cannot cancel a token that is not in waiting status'}), 400
        
        tokens_data = [t for t in tokens_data if t['token_number'] != token_number]
        log_action(token_number, 'cancelled')
        
        return jsonify({'message': 'Token cancelled successfully'}), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/tokens/call-next', methods=['POST'])
def call_next_token():
    """Call the next token in queue (Staff function)"""
    try:
        global tokens_data
        
        data = request.get_json()
        counter_number = data.get('counter_number')
        
        # Get the first waiting token
        next_token = next((t for t in tokens_data if t['status'] == 'waiting'), None)
        
        if not next_token:
            return jsonify({'error': 'No tokens in queue'}), 404
        
        # Update any previous current token to served
        for token in tokens_data:
            if token['status'] == 'current':
                token['status'] = 'served'
                token['served_at'] = datetime.utcnow().isoformat()
                log_action(token['token_number'], 'served', counter_number)
                break
        
        # Update the next token to current
        next_token['status'] = 'current'
        next_token['counter_number'] = counter_number
        
        return jsonify({
            'token_number': next_token['token_number'],
            'formatted_token': f'T-{str(next_token["token_number"]).zfill(4)}',
            'counter_number': counter_number,
            'customer_name': next_token['customer_name'],
            'message': 'Token called successfully'
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/tokens/skip', methods=['POST'])
def skip_token():
    """Skip the current token (Staff function)"""
    try:
        global tokens_data
        
        data = request.get_json()
        counter_number = data.get('counter_number')
        
        # Get the current token
        current_token = next((t for t in tokens_data if t['status'] == 'current'), None)
        
        if not current_token:
            return jsonify({'error': 'No current token to skip'}), 404
        
        # Update token status to skipped
        current_token['status'] = 'skipped'
        current_token['served_at'] = datetime.utcnow().isoformat()
        log_action(current_token['token_number'], 'skipped', counter_number)
        
        # Auto-call next token
        next_token = next((t for t in tokens_data if t['status'] == 'waiting'), None)
        if next_token:
            next_token['status'] = 'current'
            next_token['counter_number'] = counter_number
        
        return jsonify({
            'skipped_token': current_token['token_number'],
            'next_token': next_token['token_number'] if next_token else None,
            'message': 'Token skipped successfully'
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/tokens/reset', methods=['POST'])
def reset_all_tokens():
    """Reset all tokens (Admin function)"""
    try:
        global tokens_data, logs_data, next_token_number
        
        tokens_data = []
        logs_data = []
        next_token_number = 1
        
        return jsonify({'message': 'All tokens have been reset successfully'}), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def get_statistics():
    """Get queue statistics"""
    try:
        total_tokens = len(tokens_data)
        served_tokens = len([t for t in tokens_data if t['status'] == 'served'])
        waiting_tokens = len([t for t in tokens_data if t['status'] == 'waiting'])
        skipped_tokens = len([t for t in tokens_data if t['status'] == 'skipped'])
        current_token = next((t['token_number'] for t in tokens_data if t['status'] == 'current'), None)
        
        return jsonify({
            'total_tokens': total_tokens,
            'served': served_tokens,
            'waiting': waiting_tokens,
            'skipped': skipped_tokens,
            'current_serving': current_token,
            'average_wait_time': max(0, waiting_tokens * 3),
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/logs', methods=['GET'])
def get_logs():
    """Get queue logs/history"""
    try:
        return jsonify({
            'logs': logs_data[-100:] if len(logs_data) > 100 else logs_data,
            'total': len(logs_data),
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'Bank Token Queue System API is running',
    }), 200

@app.route('/', methods=['GET'])
def index():
    """Root endpoint"""
    return jsonify({
        'name': 'Bank Token Queue System API',
        'version': '1.0.0',
        'endpoints': {
            'GET /api/tokens': 'Get all tokens',
            'POST /api/tokens': 'Create a new token',
            'DELETE /api/tokens/<token_number>': 'Cancel a token',
            'POST /api/tokens/call-next': 'Call next token (Staff)',
            'POST /api/tokens/skip': 'Skip current token (Staff)',
            'POST /api/tokens/reset': 'Reset all tokens (Admin)',
            'GET /api/stats': 'Get statistics',
            'GET /api/logs': 'Get queue logs',
            'GET /api/health': 'Health check',
        }
    }), 200

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
