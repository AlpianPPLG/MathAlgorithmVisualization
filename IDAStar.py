import pygame
import sys
import time
import math

# Initialize Pygame
pygame.init()

# Constants
WINDOW_WIDTH = 1400
WINDOW_HEIGHT = 900
GRID_SIZE = 25
CELL_SIZE = 20
GRID_OFFSET_X = 50
GRID_OFFSET_Y = 150
PANEL_HEIGHT = 120

# Colors - Modern palette
COLOR_BG = (15, 15, 25)
COLOR_GRID = (30, 30, 45)
COLOR_CELL_DEFAULT = (45, 45, 65)
COLOR_CELL_HOVER = (65, 65, 95)
COLOR_WALL = (40, 40, 50)
COLOR_START = (46, 204, 113)
COLOR_END = (231, 76, 60)
COLOR_PATH = (241, 196, 15)
COLOR_VISITED = (52, 152, 219)
COLOR_CURRENT_PATH = (155, 89, 182)
COLOR_EXPLORING = (142, 68, 173)
COLOR_WEIGHTED = (230, 126, 34)
COLOR_DEPTH_LIMIT = (231, 76, 60)
COLOR_ITERATION = (26, 188, 156)
COLOR_TEXT = (240, 240, 250)
COLOR_TEXT_DIM = (150, 150, 170)
COLOR_BUTTON = (52, 73, 94)
COLOR_BUTTON_HOVER = (71, 96, 120)
COLOR_BUTTON_ACTIVE = (41, 128, 185)
COLOR_PANEL = (25, 25, 40)

# Node class for IDA*
class Node:
    def __init__(self, row, col):
        self.row = row
        self.col = col
        self.x = GRID_OFFSET_X + col * CELL_SIZE
        self.y = GRID_OFFSET_Y + row * CELL_SIZE
        self.color = COLOR_CELL_DEFAULT
        self.neighbors = []
        self.is_wall = False
        self.is_start = False
        self.is_end = False
        self.weight = 1
        
        # IDA* specific attributes
        self.g_score = 0  # Cost from start
        self.h_score = 0  # Heuristic to goal
        self.f_score = 0  # Total (g + h)
        self.parent = None
        
        # Visualization
        self.visited_count = 0
        self.in_current_path = False
        self.in_solution = False
        
    def draw(self, screen):
        pygame.draw.rect(screen, self.color, (self.x, self.y, CELL_SIZE - 1, CELL_SIZE - 1))
        
        # Draw weight indicator for weighted nodes
        if self.weight > 1 and not self.is_wall and not self.is_start and not self.is_end:
            font = pygame.font.Font(None, 16)
            text = font.render(str(self.weight), True, COLOR_TEXT)
            text_rect = text.get_rect(center=(self.x + CELL_SIZE // 2, self.y + CELL_SIZE // 2))
            screen.blit(text, text_rect)
    
    def update_color(self):
        if self.is_start:
            self.color = COLOR_START
        elif self.is_end:
            self.color = COLOR_END
        elif self.is_wall:
            self.color = COLOR_WALL
        elif self.in_solution:
            self.color = COLOR_PATH
        elif self.in_current_path:
            self.color = COLOR_CURRENT_PATH
        elif self.visited_count > 0:
            # Gradient based on visit count
            intensity = min(255, 50 + self.visited_count * 20)
            self.color = (52, min(152, intensity), 219)
        elif self.weight > 1:
            self.color = COLOR_WEIGHTED
        else:
            self.color = COLOR_CELL_DEFAULT
    
    def reset(self):
        self.g_score = 0
        self.h_score = 0
        self.f_score = 0
        self.parent = None
        self.visited_count = 0
        self.in_current_path = False
        self.in_solution = False
        self.update_color()
    
    def add_neighbors(self, grid, diagonal=True):
        self.neighbors = []
        # Up, Down, Left, Right
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        
        # Add diagonal neighbors if enabled
        if diagonal:
            directions += [(-1, -1), (-1, 1), (1, -1), (1, 1)]
        
        for dr, dc in directions:
            new_row, new_col = self.row + dr, self.col + dc
            if 0 <= new_row < GRID_SIZE and 0 <= new_col < GRID_SIZE:
                neighbor = grid[new_row][new_col]
                if not neighbor.is_wall:
                    # For diagonal movement, check if path is not blocked
                    if abs(dr) + abs(dc) == 2:  # Diagonal
                        if not grid[self.row][new_col].is_wall and not grid[new_row][self.col].is_wall:
                            self.neighbors.append((neighbor, math.sqrt(2)))
                    else:
                        self.neighbors.append((neighbor, 1))

# Button class
class Button:
    def __init__(self, x, y, width, height, text, action=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.action = action
        self.color = COLOR_BUTTON
        self.hover = False
        self.active = False
        
    def draw(self, screen):
        color = COLOR_BUTTON_ACTIVE if self.active else (COLOR_BUTTON_HOVER if self.hover else COLOR_BUTTON)
        pygame.draw.rect(screen, color, self.rect, border_radius=5)
        pygame.draw.rect(screen, COLOR_TEXT_DIM, self.rect, 2, border_radius=5)
        
        font = pygame.font.Font(None, 24)
        text = font.render(self.text, True, COLOR_TEXT)
        text_rect = text.get_rect(center=self.rect.center)
        screen.blit(text, text_rect)
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos) and self.action:
                self.action()
                return True
        return False

# IDA* Visualizer class
class IDAStarVisualizer:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("IDA* (Iterative Deepening A*) Algorithm Visualizer")
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Grid
        self.grid = [[Node(row, col) for col in range(GRID_SIZE)] for row in range(GRID_SIZE)]
        
        # Start and end nodes
        self.start_node = self.grid[GRID_SIZE // 2][2]
        self.end_node = self.grid[GRID_SIZE // 2][GRID_SIZE - 3]
        self.start_node.is_start = True
        self.end_node.is_end = True
        
        # Settings
        self.diagonal_movement = True
        self.heuristic_type = "euclidean"  # euclidean, manhattan, diagonal
        
        # Update neighbors
        self.update_all_neighbors()
        for row in self.grid:
            for node in row:
                node.update_color()
        
        # UI state
        self.mode = "wall"  # wall, start, end, weight
        self.is_running = False
        self.is_complete = False
        self.speed = 50  # milliseconds between steps
        self.dragging = False
        
        # IDA* specific state
        self.current_threshold = 0
        self.next_threshold = float('inf')
        self.current_path = []
        self.solution_path = []
        self.iteration_count = 0
        self.max_depth_reached = 0
        
        # Statistics
        self.nodes_visited = 0
        self.total_nodes_explored = 0
        self.path_length = 0
        self.path_cost = 0
        self.algorithm_running = False
        self.start_time = 0
        self.elapsed_time = 0
        
        # Buttons
        self.buttons = []
        button_y = 20
        button_spacing = 120
        
        self.buttons.append(Button(50, button_y, 100, 40, "Start", self.start_algorithm))
        self.buttons.append(Button(50 + button_spacing, button_y, 100, 40, "Reset", self.reset_grid))
        self.buttons.append(Button(50 + button_spacing * 2, button_y, 100, 40, "Clear Path", self.clear_path))
        self.buttons.append(Button(50 + button_spacing * 3, button_y, 100, 40, "Clear All", self.clear_all))
        
        # Mode buttons
        mode_y = 70
        self.mode_buttons = []
        self.mode_buttons.append(Button(50, mode_y, 100, 35, "Wall", lambda: self.set_mode("wall")))
        self.mode_buttons.append(Button(160, mode_y, 100, 35, "Start", lambda: self.set_mode("start")))
        self.mode_buttons.append(Button(270, mode_y, 100, 35, "End", lambda: self.set_mode("end")))
        self.mode_buttons.append(Button(380, mode_y, 100, 35, "Weight", lambda: self.set_mode("weight")))
        
        # Speed buttons
        self.speed_buttons = []
        speed_x = 550
        self.speed_buttons.append(Button(speed_x, mode_y, 80, 35, "Slow", lambda: self.set_speed(100)))
        self.speed_buttons.append(Button(speed_x + 90, mode_y, 80, 35, "Medium", lambda: self.set_speed(50)))
        self.speed_buttons.append(Button(speed_x + 180, mode_y, 80, 35, "Fast", lambda: self.set_speed(10)))
        self.speed_buttons.append(Button(speed_x + 270, mode_y, 80, 35, "Instant", lambda: self.set_speed(0)))
        
        self.set_mode("wall")
        self.set_speed(50)
    
    def update_all_neighbors(self):
        for row in self.grid:
            for node in row:
                node.add_neighbors(self.grid, self.diagonal_movement)
    
    def set_mode(self, mode):
        self.mode = mode
        for btn in self.mode_buttons:
            btn.active = (btn.text.lower() == mode)
    
    def set_speed(self, speed):
        self.speed = speed
        speed_map = {100: "Slow", 50: "Medium", 10: "Fast", 0: "Instant"}
        for btn in self.speed_buttons:
            btn.active = (btn.text == speed_map.get(speed, ""))
    
    def toggle_diagonal(self):
        self.diagonal_movement = not self.diagonal_movement
        self.update_all_neighbors()
    
    def cycle_heuristic(self):
        heuristics = ["euclidean", "manhattan", "diagonal"]
        current_index = heuristics.index(self.heuristic_type)
        self.heuristic_type = heuristics[(current_index + 1) % len(heuristics)]
    
    def calculate_heuristic(self, node1, node2):
        dx = abs(node1.col - node2.col)
        dy = abs(node1.row - node2.row)
        
        if self.heuristic_type == "manhattan":
            return dx + dy
        elif self.heuristic_type == "euclidean":
            return math.sqrt(dx * dx + dy * dy)
        elif self.heuristic_type == "diagonal":
            return max(dx, dy) + (math.sqrt(2) - 1) * min(dx, dy)
        
        return 0
    
    def start_algorithm(self):
        if not self.is_running and not self.is_complete:
            self.is_running = True
            self.algorithm_running = True
            self.start_time = time.time()
            self.run_ida_star()
    
    def reset_grid(self):
        self.is_running = False
        self.is_complete = False
        self.algorithm_running = False
        self.nodes_visited = 0
        self.total_nodes_explored = 0
        self.path_length = 0
        self.path_cost = 0
        self.elapsed_time = 0
        self.iteration_count = 0
        self.current_threshold = 0
        self.next_threshold = float('inf')
        self.current_path = []
        self.solution_path = []
        self.max_depth_reached = 0
        
        for row in self.grid:
            for node in row:
                node.reset()
    
    def clear_path(self):
        self.is_running = False
        self.is_complete = False
        self.algorithm_running = False
        self.nodes_visited = 0
        self.total_nodes_explored = 0
        self.path_length = 0
        self.path_cost = 0
        self.elapsed_time = 0
        self.iteration_count = 0
        self.current_threshold = 0
        self.next_threshold = float('inf')
        self.current_path = []
        self.solution_path = []
        self.max_depth_reached = 0
        
        for row in self.grid:
            for node in row:
                if not node.is_wall and not node.is_start and not node.is_end:
                    node.reset()
    
    def clear_all(self):
        self.is_running = False
        self.is_complete = False
        self.algorithm_running = False
        self.nodes_visited = 0
        self.total_nodes_explored = 0
        self.path_length = 0
        self.path_cost = 0
        self.elapsed_time = 0
        self.iteration_count = 0
        self.current_threshold = 0
        self.next_threshold = float('inf')
        self.current_path = []
        self.solution_path = []
        self.max_depth_reached = 0
        
        for row in self.grid:
            for node in row:
                node.is_wall = False
                node.weight = 1
                node.reset()
        
        self.update_all_neighbors()
    
    def run_ida_star(self):
        """Run IDA* algorithm"""
        # Initialize threshold with heuristic from start
        self.current_threshold = self.calculate_heuristic(self.start_node, self.end_node)
        
        while self.is_running:
            self.iteration_count += 1
            self.next_threshold = float('inf')
            
            # Clear current path visualization
            for node in self.current_path:
                node.in_current_path = False
                node.update_color()
            self.current_path = []
            
            # Perform depth-limited search
            result = self.depth_limited_search(self.start_node, 0, [self.start_node])
            
            if result == "FOUND":
                # Solution found!
                self.reconstruct_solution()
                self.is_complete = True
                self.is_running = False
                self.elapsed_time = time.time() - self.start_time
                return
            
            if result == float('inf'):
                # No solution exists
                self.is_running = False
                self.elapsed_time = time.time() - self.start_time
                return
            
            # Update threshold for next iteration
            self.current_threshold = self.next_threshold
            
            # Visualize iteration boundary
            self.draw()
            pygame.display.flip()
            
            if self.speed > 0:
                pygame.time.delay(self.speed * 5)  # Pause between iterations
        
        self.elapsed_time = time.time() - self.start_time
    
    def depth_limited_search(self, node, g_score, path):
        """Depth-limited search with f-cost threshold"""
        # Calculate f-score
        h_score = self.calculate_heuristic(node, self.end_node)
        f_score = g_score + h_score
        
        # Check if exceeds threshold
        if f_score > self.current_threshold:
            self.next_threshold = min(self.next_threshold, f_score)
            return f_score
        
        # Goal test
        if node == self.end_node:
            self.solution_path = path.copy()
            return "FOUND"
        
        # Mark as visited
        node.visited_count += 1
        self.nodes_visited += 1
        self.total_nodes_explored += 1
        
        # Update current path visualization
        self.current_path = path.copy()
        for n in self.current_path:
            if not n.is_start and not n.is_end:
                n.in_current_path = True
                n.update_color()
        
        # Track max depth
        self.max_depth_reached = max(self.max_depth_reached, len(path))
        
        # Visualize
        self.draw()
        pygame.display.flip()
        
        if self.speed > 0:
            pygame.time.delay(self.speed)
        
        # Process events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                self.is_running = False
                return float('inf')
        
        # Update visualization
        if not node.is_start and not node.is_end:
            node.update_color()
        
        # Explore neighbors
        min_threshold = float('inf')
        
        # Sort neighbors by heuristic (best-first within depth limit)
        neighbors_with_cost = []
        for idx, (neighbor, move_cost) in enumerate(node.neighbors):
            if neighbor not in path:  # Avoid cycles
                h = self.calculate_heuristic(neighbor, self.end_node)
                neighbors_with_cost.append((h, idx, neighbor, move_cost))
        
        neighbors_with_cost.sort()  # Sort by heuristic, then by index
        
        for _, _, neighbor, move_cost in neighbors_with_cost:
            new_g = g_score + (move_cost * neighbor.weight)
            new_path = path + [neighbor]
            
            result = self.depth_limited_search(neighbor, new_g, new_path)
            
            if result == "FOUND":
                return "FOUND"
            
            if result < min_threshold:
                min_threshold = result
            
            # Clear neighbor from current path
            if neighbor in self.current_path:
                self.current_path.remove(neighbor)
                neighbor.in_current_path = False
                neighbor.update_color()
        
        return min_threshold
    
    def reconstruct_solution(self):
        """Visualize the solution path"""
        self.path_length = len(self.solution_path) - 1
        self.path_cost = 0
        
        # Calculate path cost
        for i in range(len(self.solution_path) - 1):
            current = self.solution_path[i]
            next_node = self.solution_path[i + 1]
            
            # Find cost to neighbor
            for neighbor, cost in current.neighbors:
                if neighbor == next_node:
                    self.path_cost += cost * next_node.weight
                    break
        
        # Visualize path
        for node in self.solution_path:
            if not node.is_start and not node.is_end:
                node.in_solution = True
                node.color = COLOR_PATH
            
            self.draw()
            pygame.display.flip()
            
            if self.speed > 0:
                pygame.time.delay(self.speed // 2)
    
    def handle_mouse_click(self, pos):
        # Check if clicking on grid
        grid_x = (pos[0] - GRID_OFFSET_X) // CELL_SIZE
        grid_y = (pos[1] - GRID_OFFSET_Y) // CELL_SIZE
        
        if 0 <= grid_x < GRID_SIZE and 0 <= grid_y < GRID_SIZE:
            node = self.grid[grid_y][grid_x]
            
            if self.mode == "wall":
                if not node.is_start and not node.is_end:
                    node.is_wall = not node.is_wall
                    node.weight = 1
                    node.update_color()
                    self.update_all_neighbors()
            
            elif self.mode == "start":
                if not node.is_wall and not node.is_end:
                    self.start_node.is_start = False
                    self.start_node.update_color()
                    node.is_start = True
                    self.start_node = node
                    node.update_color()
            
            elif self.mode == "end":
                if not node.is_wall and not node.is_start:
                    self.end_node.is_end = False
                    self.end_node.update_color()
                    node.is_end = True
                    self.end_node = node
                    node.update_color()
            
            elif self.mode == "weight":
                if not node.is_wall and not node.is_start and not node.is_end:
                    node.weight = (node.weight % 5) + 1
                    node.update_color()
    
    def draw_panel(self):
        # Top panel background
        pygame.draw.rect(self.screen, COLOR_PANEL, (0, 0, WINDOW_WIDTH, PANEL_HEIGHT))
        
        # Draw buttons
        for button in self.buttons:
            button.draw(self.screen)
        
        for button in self.mode_buttons:
            button.draw(self.screen)
        
        for button in self.speed_buttons:
            button.draw(self.screen)
        
        # Draw statistics
        stats_x = 920
        font_title = pygame.font.Font(None, 28)
        font_stat = pygame.font.Font(None, 21)
        
        title = font_title.render("Statistics", True, COLOR_TEXT)
        self.screen.blit(title, (stats_x, 20))
        
        stats = [
            f"Iteration: {self.iteration_count}",
            f"Threshold: {self.current_threshold:.2f}",
            f"Max Depth: {self.max_depth_reached}",
            f"Nodes (Current): {self.nodes_visited}",
            f"Nodes (Total): {self.total_nodes_explored}",
            f"Path Length: {self.path_length}",
            f"Path Cost: {self.path_cost:.2f}",
            f"Time: {self.elapsed_time:.3f}s" if self.elapsed_time > 0 else "Time: 0.000s"
        ]
        
        y_offset = 45
        for stat in stats:
            text = font_stat.render(stat, True, COLOR_TEXT_DIM)
            self.screen.blit(text, (stats_x, y_offset))
            y_offset += 20
    
    def draw_settings(self):
        # Settings panel
        settings_x = 1150
        settings_y = 20
        
        font_title = pygame.font.Font(None, 28)
        font_setting = pygame.font.Font(None, 22)
        
        title = font_title.render("Settings", True, COLOR_TEXT)
        self.screen.blit(title, (settings_x, settings_y))
        
        # Diagonal movement
        diag_text = f"Diagonal: {'ON' if self.diagonal_movement else 'OFF'}"
        diag_color = COLOR_BUTTON_ACTIVE if self.diagonal_movement else COLOR_TEXT_DIM
        text = font_setting.render(diag_text, True, diag_color)
        self.diag_rect = pygame.Rect(settings_x, settings_y + 30, 150, 25)
        self.screen.blit(text, (settings_x, settings_y + 30))
        
        # Heuristic type
        heur_text = f"H: {self.heuristic_type.capitalize()}"
        text = font_setting.render(heur_text, True, COLOR_BUTTON_ACTIVE)
        self.heur_rect = pygame.Rect(settings_x, settings_y + 60, 150, 25)
        self.screen.blit(text, (settings_x, settings_y + 60))
    
    def draw_legend(self):
        # Legend
        legend_x = GRID_OFFSET_X + GRID_SIZE * CELL_SIZE + 50
        legend_y = GRID_OFFSET_Y
        
        font = pygame.font.Font(None, 24)
        title = font.render("Legend", True, COLOR_TEXT)
        self.screen.blit(title, (legend_x, legend_y))
        
        legend_items = [
            (COLOR_START, "Start Node"),
            (COLOR_END, "End Node"),
            (COLOR_WALL, "Wall"),
            (COLOR_WEIGHTED, "Weighted (1-5)"),
            (COLOR_CURRENT_PATH, "Current Path"),
            (COLOR_VISITED, "Visited"),
            (COLOR_PATH, "Solution Path"),
        ]
        
        y_offset = legend_y + 35
        for color, label in legend_items:
            pygame.draw.rect(self.screen, color, (legend_x, y_offset, 25, 25))
            text = font.render(label, True, COLOR_TEXT_DIM)
            self.screen.blit(text, (legend_x + 35, y_offset + 3))
            y_offset += 32
        
        # Instructions
        inst_y = y_offset + 20
        inst_font = pygame.font.Font(None, 20)
        instructions = [
            "IDA* Algorithm:",
            "• Iterative Deepening Search",
            "• Memory Efficient (DFS-based)",
            "• Optimal & Complete",
            "",
            "How it works:",
            "1. Start with threshold = h(start)",
            "2. DFS with f-cost limit",
            "3. If not found, increase threshold",
            "4. Repeat until solution found",
            "",
            "Advantages:",
            "• Low memory usage",
            "• Optimal solution guaranteed",
            "• No open list needed",
            "",
            "Watch:",
            "• Iteration count increases",
            "• Threshold grows gradually",
            "• Current path (purple)",
            "• Nodes revisited (darker blue)",
            "",
            "Controls:",
            "• Click 'Diagonal' to toggle",
            "• Click 'H:' for heuristic type"
        ]
        
        for instruction in instructions:
            text = inst_font.render(instruction, True, COLOR_TEXT_DIM)
            self.screen.blit(text, (legend_x, inst_y))
            inst_y += 22
    
    def draw(self):
        self.screen.fill(COLOR_BG)
        
        # Draw grid background
        grid_bg_rect = pygame.Rect(
            GRID_OFFSET_X - 5,
            GRID_OFFSET_Y - 5,
            GRID_SIZE * CELL_SIZE + 10,
            GRID_SIZE * CELL_SIZE + 10
        )
        pygame.draw.rect(self.screen, COLOR_GRID, grid_bg_rect)
        
        # Draw nodes
        for row in self.grid:
            for node in row:
                node.draw(self.screen)
        
        # Draw UI
        self.draw_panel()
        self.draw_settings()
        self.draw_legend()
        
        # Draw title
        title_font = pygame.font.Font(None, 48)
        title = title_font.render("IDA* (Iterative Deepening A*) Visualizer", True, COLOR_TEXT)
        title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, PANEL_HEIGHT + 20))
        self.screen.blit(title, title_rect)
    
    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                
                # Handle button events
                if not self.is_running:
                    for button in self.buttons + self.mode_buttons + self.speed_buttons:
                        button.handle_event(event)
                    
                    # Handle settings clicks
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        if hasattr(self, 'diag_rect') and self.diag_rect.collidepoint(event.pos):
                            self.toggle_diagonal()
                        elif hasattr(self, 'heur_rect') and self.heur_rect.collidepoint(event.pos):
                            self.cycle_heuristic()
                
                # Handle mouse events for grid
                if event.type == pygame.MOUSEBUTTONDOWN and not self.is_running:
                    self.dragging = True
                    self.handle_mouse_click(event.pos)
                
                elif event.type == pygame.MOUSEBUTTONUP:
                    self.dragging = False
                
                elif event.type == pygame.MOUSEMOTION and self.dragging and not self.is_running:
                    if self.mode == "wall":
                        self.handle_mouse_click(event.pos)
            
            self.draw()
            pygame.display.flip()
            self.clock.tick(60)
        
        pygame.quit()
        sys.exit()

# Main
if __name__ == "__main__":
    visualizer = IDAStarVisualizer()
    visualizer.run()
