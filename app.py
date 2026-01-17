from flask import Flask, render_template, jsonify, request
from pathfinding import astar
import copy

app = Flask(__name__) # helps to locate template files and static files

# Default Grid Map (0 = Empty, 1 = Obstacle)
# 10x10 Grid
DEFAULT_GRID = [
    [0, 0, 0, 0, 0, 0, 1, 0, 0, 0],
    [0, 0, 1, 1, 0, 0, 1, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 1, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 1, 1, 1, 1, 1, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 1, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 1, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 1, 0, 0, 0, 1, 1, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
]

# Store path for Robot to fetch
current_path = []

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/grid', methods=['GET'])
def get_grid():
    return jsonify(DEFAULT_GRID)

@app.route('/api/plan', methods=['POST'])
def plan_path():
    global current_path
    data = request.json
    start = tuple(data.get('start')) # [row, col]
    end = tuple(data.get('end'))     # [row, col]
    grid_data = data.get('grid', DEFAULT_GRID)

    path = astar(grid_data, start, end)
    
    if path:
        current_path = path # Update global path for robot to fetch
        return jsonify({"status": "success", "path": path})
    else:
        current_path = []
        return jsonify({"status": "error", "message": "No path found"}), 400

@app.route('/api/robot/path', methods=['GET'])
def get_robot_path():
    """Endpoint for Raspberry Pi to fetch the latest calculated path"""
    return jsonify({"path": current_path})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')
