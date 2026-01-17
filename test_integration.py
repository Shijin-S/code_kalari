import json
import unittest
from app import app, DEFAULT_GRID

class TestWarehouseApp(unittest.TestCase): # Create a testWarehouseApp that inherits from unittest.TestCase
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_get_grid(self):
        """Test that we can fetch the grid."""
        response = self.app.get('/api/grid')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data), 10)
        self.assertEqual(len(data[0]), 10)

    def test_plan_path_success(self):
        """Test planning a path between two valid points."""
        start = (0, 0)
        end = (0, 5) # Should be a straight line or simple path
        payload = {
            "start": start,
            "end": end,
            "grid": DEFAULT_GRID
        }
        response = self.app.post('/api/plan', 
                                 data=json.dumps(payload),
                                 content_type='application/json')
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'success')
        self.assertIsInstance(data['path'], list)
        self.assertIn(list(end), data['path']) # End point should be in path

        # Check Robot Endpoint immediately after
        robot_response = self.app.get('/api/robot/path')
        robot_data = json.loads(robot_response.data)
        self.assertEqual(robot_data['path'], data['path'])

    def test_plan_path_failure_obstacle(self):
        """Test planning a path to an obstacle (should likely fail or find nearest? A* usually fails if end is obstacle unless we handle it)."""
        # (1, 2) is an obstacle in DEFAULT_GRID
        start = (0, 0)
        end = (1, 2)
        payload = {
            "start": start,
            "end": end,
            "grid": DEFAULT_GRID
        }
        # My implementation of A* returns None if node is obstacle? 
        # Actually my implementation checks: if maze[node_position] != 0: continue
        # So it will never generate the End Node if it is an obstacle.
        # Thus the open list will empty and it returns None.
        
        response = self.app.post('/api/plan', 
                                 data=json.dumps(payload),
                                 content_type='application/json')
        
        # My app.py returns 400 if path is None
        self.assertEqual(response.status_code, 400)

if __name__ == '__main__':
    unittest.main()
