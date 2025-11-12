from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import json
import os

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# In-memory data store (for demo purposes)
tokens_data = []
logs_data = []
next_token_number = 1

# Enums
class ServiceType:
    DEPOSITS = 'deposits'
    WITHDRAWALS = 'withdrawals'
    LOANS = 'loans'
    ACCOUNTS = 'accounts'

class TokenStatus:
    WAITING = 'waiting'
    CURRENT = 'current'
    SERVED = 'served'
    SKIPPED = 'skipped'

# Helper function to get next token number
def get_next_token_number():
    global next_token_number
    num = next_token_number
    next_token_number += 1
    return num

# API Routes

@app.route('/api/tokens', methods=['GET'])
def get_all_tokens():
    """Get all tokens and current serving token"""
    try:
        tokens = Token.query.order_by(Token.token_number).all()
        current_serving = Token.query.filter_by(status='current').first()
        
        return jsonify({
            'tokens': [token.to_dict() for token in tokens],
            'current_serving': current_serving.token_number if current_serving else None,
            'total': len(tokens),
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
        new_token = Token(
            token_number=token_number,
            customer_name=data['customer_name'],
            service_type=data['service_type'],
            status='waiting'
        )
        
        db.session.add(new_token)
        db.session.commit()
        
        # Log the action
        log_entry = QueueLog(
            token_number=token_number,
            action='created'
        )
        db.session.add(log_entry)
        db.session.commit()
        
        return jsonify({
            'token_number': token_number,
            'formatted_token': f'T-{str(token_number).zfill(4)}',
            'message': 'Token created successfully'
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/tokens/<int:token_number>', methods=['DELETE'])
def delete_token(token_number):
    """Cancel/Delete a token"""
    try:
        token = Token.query.filter_by(token_number=token_number).first()
        
        if not token:
            return jsonify({'error': 'Token not found'}), 404
        
        if token.status != 'waiting':
            return jsonify({'error': 'Cannot cancel a token that is not in waiting status'}), 400
        
        db.session.delete(token)
        db.session.commit()
        
        # Log the action
        log_entry = QueueLog(
            token_number=token_number,
            action='cancelled'
        )
        db.session.add(log_entry)
        db.session.commit()
        
        return jsonify({'message': 'Token cancelled successfully'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/tokens/call-next', methods=['POST'])
def call_next_token():
    """Call the next token in queue (Staff function)"""
    try:
        data = request.get_json()
        counter_number = data.get('counter_number')
        
        # Get the first waiting token
        next_token = Token.query.filter_by(status='waiting').order_by(Token.token_number).first()
        
        if not next_token:
            return jsonify({'error': 'No tokens in queue'}), 404
        
        # Update any previous current token to served
        previous_current = Token.query.filter_by(status='current').first()
        if previous_current:
            previous_current.status = 'served'
            previous_current.served_at = datetime.utcnow()
            
            log_entry = QueueLog(
                token_number=previous_current.token_number,
                action='served',
                counter_number=counter_number
            )
            db.session.add(log_entry)
        
        # Update the next token to current
        next_token.status = 'current'
        next_token.counter_number = counter_number
        
        db.session.commit()
        
        return jsonify({
            'token_number': next_token.token_number,
            'formatted_token': f'T-{str(next_token.token_number).zfill(4)}',
            'counter_number': counter_number,
            'customer_name': next_token.customer_name,
            'message': 'Token called successfully'
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/tokens/skip', methods=['POST'])
def skip_token():
    """Skip the current token (Staff function)"""
    try:
        data = request.get_json()
        counter_number = data.get('counter_number')
        
        # Get the current token
        current_token = Token.query.filter_by(status='current').first()
        
        if not current_token:
            return jsonify({'error': 'No current token to skip'}), 404
        
        # Update token status to skipped
        current_token.status = 'skipped'
        current_token.served_at = datetime.utcnow()
        
        db.session.commit()
        
        # Log the action
        log_entry = QueueLog(
            token_number=current_token.token_number,
            action='skipped',
            counter_number=counter_number
        )
        db.session.add(log_entry)
        db.session.commit()
        
        # Auto-call next token
        next_token = Token.query.filter_by(status='waiting').order_by(Token.token_number).first()
        if next_token:
            next_token.status = 'current'
            next_token.counter_number = counter_number
            db.session.commit()
        
        return jsonify({
            'skipped_token': current_token.token_number,
            'next_token': next_token.token_number if next_token else None,
            'message': 'Token skipped successfully'
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/tokens/reset', methods=['POST'])
def reset_all_tokens():
    """Reset all tokens (Admin function)"""
    try:
        # Delete all tokens
        Token.query.delete()
        
        # Log the reset action
        log_entry = QueueLog(
            token_number=0,
            action='reset'
        )
        db.session.add(log_entry)
        db.session.commit()
        
        return jsonify({'message': 'All tokens have been reset successfully'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def get_statistics():
    """Get queue statistics"""
    try:
        total_tokens = Token.query.count()
        served_tokens = Token.query.filter_by(status='served').count()
        waiting_tokens = Token.query.filter_by(status='waiting').count()
        skipped_tokens = Token.query.filter_by(status='skipped').count()
        current_token = Token.query.filter_by(status='current').first()
        
        return jsonify({
            'total_tokens': total_tokens,
            'served': served_tokens,
            'waiting': waiting_tokens,
            'skipped': skipped_tokens,
            'current_serving': current_token.token_number if current_token else None,
            'average_wait_time': max(0, waiting_tokens * 3),  # Estimate 3 mins per token
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/logs', methods=['GET'])
def get_logs():
    """Get queue logs/history"""
    try:
        logs = QueueLog.query.order_by(QueueLog.timestamp.desc()).limit(100).all()
        return jsonify({
            'logs': [log.to_dict() for log in logs],
            'total': len(logs),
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
    db.session.rollback()
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Initialize database
    init_db()
    
    # Run the app
    app.run(debug=True, host='0.0.0.0', port=5000)
