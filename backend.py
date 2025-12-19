from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import csv
import os
import json
from datetime import datetime

app = Flask(__name__)
CORS(app)

# File paths
TEAMS_FILE = 'teams.csv'
MEMBERS_FILE = 'members.csv'
TASKS_FILE = 'tasks.csv'
BACKUP_FILE = 'data_backup.json'

def create_initial_test_data():
    """Create some test data if files are empty"""
    teams = read_csv(TEAMS_FILE)
    if len(teams) == 0:
        print("\nCreating initial test data...")
        # Create a sample team
        sample_team = {
            'team_id': '1',
            'team_name': 'Development Team',
            'description': 'Software development team',
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        teams.append(sample_team)
        write_csv(TEAMS_FILE, ['team_id', 'team_name', 'description', 'created_at'], teams)
        
        # Create sample members
        sample_members = [
            {
                'member_id': '1',
                'team_id': '1',
                'member_name': 'John Developer',
                'email': 'john@example.com',
                'role': 'Lead Developer',
                'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            },
            {
                'member_id': '2',
                'team_id': '1',
                'member_name': 'Jane Designer',
                'email': 'jane@example.com',
                'role': 'UI/UX Designer',
                'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
        ]
        write_csv(MEMBERS_FILE, ['member_id', 'team_id', 'member_name', 'email', 'role', 'created_at'], sample_members)
        
        # Create sample tasks
        sample_tasks = [
            {
                'task_id': '1',
                'team_id': '1',
                'member_id': '1',
                'task_name': 'Implement user authentication',
                'description': 'Create login and registration system',
                'status': 'completed',
                'priority': 'high',
                'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'completed_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'due_date': ''
            },
            {
                'task_id': '2',
                'team_id': '1',
                'member_id': '2',
                'task_name': 'Design dashboard UI',
                'description': 'Create wireframes and mockups',
                'status': 'in_progress',
                'priority': 'medium',
                'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'completed_at': '',
                'due_date': (datetime.now().replace(day=datetime.now().day + 7)).strftime('%Y-%m-%d')
            }
        ]
        write_csv(TASKS_FILE, ['task_id', 'team_id', 'member_id', 'task_name', 'description', 'status', 'priority', 'created_at', 'completed_at', 'due_date'], sample_tasks)
        
        backup_data()
        print("Test data created successfully!")

# Initialize CSV files
def init_csv_files():
    # Teams file
    if not os.path.exists(TEAMS_FILE):
        with open(TEAMS_FILE, 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(['team_id', 'team_name', 'description', 'created_at'])
        print(f"Created {TEAMS_FILE}")
    
    # Members file
    if not os.path.exists(MEMBERS_FILE):
        with open(MEMBERS_FILE, 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(['member_id', 'team_id', 'member_name', 'email', 'role', 'created_at'])
        print(f"Created {MEMBERS_FILE}")
    
    # Tasks file
    if not os.path.exists(TASKS_FILE):
        with open(TASKS_FILE, 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(['task_id', 'team_id', 'member_id', 'task_name', 'description', 'status', 'priority', 'created_at', 'completed_at', 'due_date'])
        print(f"Created {TASKS_FILE}")

# Generate ID
def generate_id(filename):
    if not os.path.exists(filename):
        return 1
    
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            rows = list(reader)
            if not rows:
                return 1
            
            id_field = 'member_id' if 'members' in filename else ('team_id' if 'teams' in filename else 'task_id')
            ids = []
            for row in rows:
                if row.get(id_field) and row[id_field].isdigit():
                    ids.append(int(row[id_field]))
            
            return max(ids) + 1 if ids else 1
    except Exception as e:
        print(f"Error generating ID for {filename}: {e}")
        return 1

# Read CSV helper
def read_csv(filename):
    data = []
    if not os.path.exists(filename):
        return data
    
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                # Ensure all fields are present
                data.append(row)
        return data
    except Exception as e:
        print(f"Error reading {filename}: {e}")
        return []

# Write CSV helper
def write_csv(filename, fieldnames, data):
    try:
        with open(filename, 'w', newline='', encoding='utf-8') as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)
        return True
    except Exception as e:
        print(f"Error writing to {filename}: {e}")
        return False

# Backup data
def backup_data():
    try:
        data = {
            'teams': read_csv(TEAMS_FILE),
            'members': read_csv(MEMBERS_FILE),
            'tasks': read_csv(TASKS_FILE)
        }
        with open(BACKUP_FILE, 'w', encoding='utf-8') as file:
            json.dump(data, file, indent=2)
        return True
    except Exception as e:
        print(f"Error backing up data: {e}")
        return False

# --- TEAMS ENDPOINTS ---
@app.route('/api/teams', methods=['GET'])
def get_teams():
    try:
        teams = read_csv(TEAMS_FILE)
        return jsonify(teams)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/teams', methods=['POST'])
def create_team():
    try:
        data = request.json
        if not data or 'team_name' not in data:
            return jsonify({'error': 'Team name is required'}), 400
        
        teams = read_csv(TEAMS_FILE)
        
        new_team = {
            'team_id': str(generate_id(TEAMS_FILE)),
            'team_name': data['team_name'],
            'description': data.get('description', ''),
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        teams.append(new_team)
        if write_csv(TEAMS_FILE, ['team_id', 'team_name', 'description', 'created_at'], teams):
            backup_data()
            return jsonify({'message': 'Team created successfully', 'team': new_team})
        else:
            return jsonify({'error': 'Failed to save team'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/teams/<team_id>', methods=['DELETE'])
def delete_team(team_id):
    try:
        teams = read_csv(TEAMS_FILE)
        members = read_csv(MEMBERS_FILE)
        tasks = read_csv(TASKS_FILE)
        
        # Check if team exists
        team_exists = any(team.get('team_id') == team_id for team in teams)
        if not team_exists:
            return jsonify({'error': 'Team not found'}), 404
        
        # Remove team
        updated_teams = [team for team in teams if team.get('team_id') != team_id]
        
        # Remove team's members
        updated_members = [member for member in members if member.get('team_id') != team_id]
        
        # Remove team's tasks
        updated_tasks = [task for task in tasks if task.get('team_id') != team_id]
        
        # Write all changes
        write_csv(TEAMS_FILE, ['team_id', 'team_name', 'description', 'created_at'], updated_teams)
        write_csv(MEMBERS_FILE, ['member_id', 'team_id', 'member_name', 'email', 'role', 'created_at'], updated_members)
        write_csv(TASKS_FILE, ['task_id', 'team_id', 'member_id', 'task_name', 'description', 'status', 'priority', 'created_at', 'completed_at', 'due_date'], updated_tasks)
        backup_data()
        
        return jsonify({'message': 'Team and all associated members/tasks deleted successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# --- MEMBERS ENDPOINTS ---
@app.route('/api/members', methods=['GET'])  # Fixed: Added this endpoint
def get_all_members():
    try:
        members = read_csv(MEMBERS_FILE)
        return jsonify(members)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/teams/<team_id>/members', methods=['GET'])
def get_team_members(team_id):
    try:
        members = read_csv(MEMBERS_FILE)
        team_members = [member for member in members if member.get('team_id') == team_id]
        return jsonify(team_members)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/members', methods=['POST'])
def add_member():
    try:
        data = request.json
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        if 'team_id' not in data or 'member_name' not in data:
            return jsonify({'error': 'Team ID and member name are required'}), 400
        
        # Check if team exists
        teams = read_csv(TEAMS_FILE)
        team_exists = any(team.get('team_id') == data['team_id'] for team in teams)
        if not team_exists:
            return jsonify({'error': 'Team not found'}), 404
        
        members = read_csv(MEMBERS_FILE)
        
        new_member = {
            'member_id': str(generate_id(MEMBERS_FILE)),
            'team_id': data['team_id'],
            'member_name': data['member_name'],
            'email': data.get('email', ''),
            'role': data.get('role', 'Member'),
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        members.append(new_member)
        if write_csv(MEMBERS_FILE, ['member_id', 'team_id', 'member_name', 'email', 'role', 'created_at'], members):
            backup_data()
            return jsonify({'message': 'Member added successfully', 'member': new_member})
        else:
            return jsonify({'error': 'Failed to save member'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/members/<member_id>', methods=['DELETE'])
def delete_member(member_id):
    try:
        members = read_csv(MEMBERS_FILE)
        tasks = read_csv(TASKS_FILE)
        
        member_exists = any(member.get('member_id') == member_id for member in members)
        if not member_exists:
            return jsonify({'error': 'Member not found'}), 404
        
        # Remove member
        updated_members = [member for member in members if member.get('member_id') != member_id]
        
        # Remove member's tasks
        updated_tasks = [task for task in tasks if task.get('member_id') != member_id]
        
        # Write changes
        write_csv(MEMBERS_FILE, ['member_id', 'team_id', 'member_name', 'email', 'role', 'created_at'], updated_members)
        write_csv(TASKS_FILE, ['task_id', 'team_id', 'member_id', 'task_name', 'description', 'status', 'priority', 'created_at', 'completed_at', 'due_date'], updated_tasks)
        backup_data()
        
        return jsonify({'message': 'Member and all associated tasks deleted successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# --- TASKS ENDPOINTS ---
@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    try:
        tasks = read_csv(TASKS_FILE)
        
        # Join with teams and members data
        teams = read_csv(TEAMS_FILE)
        members = read_csv(MEMBERS_FILE)
        
        for task in tasks:
            # Add team name
            team = next((t for t in teams if t.get('team_id') == task.get('team_id')), {})
            task['team_name'] = team.get('team_name', 'Unknown Team')
            
            # Add member name
            member = next((m for m in members if m.get('member_id') == task.get('member_id')), {})
            task['assigned_to'] = member.get('member_name', 'Unassigned')
        
        return jsonify(tasks)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/tasks/team/<team_id>', methods=['GET'])
def get_team_tasks(team_id):
    try:
        tasks = read_csv(TASKS_FILE)
        team_tasks = [task for task in tasks if task.get('team_id') == team_id]
        
        # Add member names
        members = read_csv(MEMBERS_FILE)
        for task in team_tasks:
            member = next((m for m in members if m.get('member_id') == task.get('member_id')), {})
            task['assigned_to'] = member.get('member_name', 'Unassigned')
        
        return jsonify(team_tasks)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/tasks', methods=['POST'])
def create_task():
    try:
        data = request.json
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        required_fields = ['team_id', 'member_id', 'task_name']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'{field} is required'}), 400
        
        # Check if team exists
        teams = read_csv(TEAMS_FILE)
        team_exists = any(team.get('team_id') == data['team_id'] for team in teams)
        if not team_exists:
            return jsonify({'error': 'Team not found'}), 404
        
        # Check if member exists
        members = read_csv(MEMBERS_FILE)
        member_exists = any(member.get('member_id') == data['member_id'] for member in members)
        if not member_exists:
            return jsonify({'error': 'Member not found'}), 404
        
        tasks = read_csv(TASKS_FILE)
        
        new_task = {
            'task_id': str(generate_id(TASKS_FILE)),
            'team_id': data['team_id'],
            'member_id': data['member_id'],
            'task_name': data['task_name'],
            'description': data.get('description', ''),
            'status': 'pending',
            'priority': data.get('priority', 'medium'),
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'completed_at': '',
            'due_date': data.get('due_date', '')
        }
        
        tasks.append(new_task)
        if write_csv(TASKS_FILE, ['task_id', 'team_id', 'member_id', 'task_name', 'description', 'status', 'priority', 'created_at', 'completed_at', 'due_date'], tasks):
            backup_data()
            return jsonify({'message': 'Task created successfully', 'task': new_task})
        else:
            return jsonify({'error': 'Failed to save task'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/tasks/<task_id>/status', methods=['PUT'])
def update_task_status(task_id):
    try:
        data = request.json
        if not data or 'status' not in data:
            return jsonify({'error': 'Status is required'}), 400
        
        tasks = read_csv(TASKS_FILE)
        
        for task in tasks:
            if task.get('task_id') == task_id:
                task['status'] = data['status']
                if data['status'] == 'completed':
                    task['completed_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                else:
                    task['completed_at'] = ''
                
                if write_csv(TASKS_FILE, ['task_id', 'team_id', 'member_id', 'task_name', 'description', 'status', 'priority', 'created_at', 'completed_at', 'due_date'], tasks):
                    backup_data()
                    return jsonify({'message': 'Task status updated successfully', 'task': task})
                else:
                    return jsonify({'error': 'Failed to update task'}), 500
        
        return jsonify({'error': 'Task not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/tasks/<task_id>', methods=['DELETE'])
def delete_task(task_id):
    try:
        tasks = read_csv(TASKS_FILE)
        updated_tasks = [task for task in tasks if task.get('task_id') != task_id]
        
        if len(updated_tasks) == len(tasks):
            return jsonify({'error': 'Task not found'}), 404
        
        if write_csv(TASKS_FILE, ['task_id', 'team_id', 'member_id', 'task_name', 'description', 'status', 'priority', 'created_at', 'completed_at', 'due_date'], updated_tasks):
            backup_data()
            return jsonify({'message': 'Task deleted successfully'})
        else:
            return jsonify({'error': 'Failed to delete task'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# --- STATISTICS ENDPOINTS ---
@app.route('/api/stats', methods=['GET'])
def get_stats():
    try:
        teams = read_csv(TEAMS_FILE)
        members = read_csv(MEMBERS_FILE)
        tasks = read_csv(TASKS_FILE)
        
        stats = {
            'total_teams': len(teams),
            'total_members': len(members),
            'total_tasks': len(tasks),
            'pending_tasks': len([t for t in tasks if t.get('status') == 'pending']),
            'in_progress_tasks': len([t for t in tasks if t.get('status') == 'in_progress']),
            'completed_tasks': len([t for t in tasks if t.get('status') == 'completed']),
            'teams': []
        }
        
        # Team-wise stats
        for team in teams:
            team_id = team.get('team_id')
            team_members = [m for m in members if m.get('team_id') == team_id]
            team_tasks = [t for t in tasks if t.get('team_id') == team_id]
            
            stats['teams'].append({
                'team_id': team_id,
                'team_name': team.get('team_name', 'Unknown'),
                'member_count': len(team_members),
                'task_count': len(team_tasks),
                'completed_tasks': len([t for t in team_tasks if t.get('status') == 'completed'])
            })
        
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# --- EXPORT ENDPOINTS ---
@app.route('/api/export/csv', methods=['GET'])
def export_all_csv():
    try:
        backup_data()
        if os.path.exists(BACKUP_FILE):
            return send_file(BACKUP_FILE, as_attachment=True)
        else:
            return jsonify({'error': 'Backup file not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# --- TEST ENDPOINTS ---
@app.route('/api/test', methods=['GET'])
def test_api():
    return jsonify({
        'status': 'OK',
        'message': 'API is working',
        'files': {
            'teams_exists': os.path.exists(TEAMS_FILE),
            'members_exists': os.path.exists(MEMBERS_FILE),
            'tasks_exists': os.path.exists(TASKS_FILE)
        }
    })

@app.route('/api/reset', methods=['POST'])
def reset_data():
    try:
        # Create empty files
        with open(TEAMS_FILE, 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(['team_id', 'team_name', 'description', 'created_at'])
        
        with open(MEMBERS_FILE, 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(['member_id', 'team_id', 'member_name', 'email', 'role', 'created_at'])
        
        with open(TASKS_FILE, 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(['task_id', 'team_id', 'member_id', 'task_name', 'description', 'status', 'priority', 'created_at', 'completed_at', 'due_date'])
        
        backup_data()
        return jsonify({'message': 'Data reset successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/')
def index():
    return send_file('frontend.html')

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    init_csv_files()
    print("=" * 50)
    print("Team Task Tracker Backend Started!")
    print("=" * 50)
    print("Access the application at: http://localhost:5000")
    print("\nAPI Endpoints:")
    print("  GET  /api/test         - Test API connection")
    print("  GET  /api/teams        - Get all teams")
    print("  POST /api/teams        - Create new team")
    print("  DELETE /api/teams/<id> - Delete team")
    print("  GET  /api/members      - Get all members")
    print("  GET  /api/teams/<id>/members - Get team members")
    print("  POST /api/members      - Add member")
    print("  DELETE /api/members/<id> - Delete member")
    print("  GET  /api/tasks        - Get all tasks")
    print("  POST /api/tasks        - Create task")
    print("  PUT  /api/tasks/<id>/status - Update task status")
    print("  DELETE /api/tasks/<id> - Delete task")
    print("  GET  /api/stats        - Get statistics")
    print("  POST /api/reset        - Reset all data (for testing)")
    print("=" * 50)
    
    # Create initial test data
    create_initial_test_data()
    
    app.run(debug=True, port=5000)