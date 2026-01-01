import pygame
import sys
import heapq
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
COLOR_SMOOTH_PATH = (230, 126, 34)
COLOR_VISITED = (52, 152, 219)
COLOR_EXPLORING = (155, 89, 182)
COLOR_OPEN_SET = (26, 188, 156)
COLOR_WEIGHTED = (230, 126, 34)
COLOR_LOS_CHECK = (142, 68, 173)
COLOR_TEXT = (240, 240, 250)
COLOR_TEXT_DIM = (150, 150, 170)
COLOR_BUTTON = (52, 73, 94)
COLOR_BUTTON_HOVER = (71, 96, 120)
COLOR_BUTTON_ACTIVE = (41, 128, 185)
COLOR_PANEL = (25, 25, 40)

# Node class for Theta*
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
        
        # Theta* specific attributes
        self.g_score = float('inf')  # Cost from start
        self.h_score = 0  # Heuristic to goal
        self.f_score = float('inf')  # Total (g + h)
        self.parent = None
        self.in_open_set = False
        self.in_closed_set = False
        
        # Visualization
        self.los_checked = False
        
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
        elif self.in_closed_set:
            self.color = COLOR_VISITED
        elif self.in_open_set:
            self.color = COLOR_OPEN_SET
        elif self.los_checked:
            self.color = COLOR_LOS_CHECK
        elif self.weight > 1:
            self.color = COLOR_WEIGHTED
        else:
            self.color = COLOR_CELL_DEFAULT
    
    def reset(self):
        self.g_score = float('inf')
        self.h_score = 0
        self.f_score = float('inf')
        self.parent = None
        self.in_open_set = False
        self.in_closed_set = False
        self.los_checked = False
        self.update_color()
    
    def add_neighbors(self, grid):
        self.neighbors = []
        # 8-directional movement (including diagonals)
        directions = [
            (-1, 0), (1, 0), (0, -1), (0, 1),  # Cardinal
            (-1, -1), (-1, 1), (1, -1), (1, 1)  # Diagonal
        ]
        
        for dr, dc in directions:
            new_row, new_col = self.row + dr, self.col + dc
            if 0 <= new_row < GRID_SIZE and 0 <= new_col < GRID_SIZE:
                neighbor = grid[new_row][new_col]
                if not neighbor.is_wall:
                    # For diagonal movement, check if path is not blocked
                    if abs(dr) + abs(dc) == 2:  # Diagonal
                        if not grid[self.row][new_col].is_wall and not grid[new_row][self.col].is_wall:
                            self.neighbors.append(neighbor)
                    else:
                        self.neighbors.append(neighbor)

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

# Theta* Visualizer class
class ThetaStarVisualizer:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Theta* Algorithm Visualizer - Any-Angle Pathfinding")
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Grid
        self.grid = [[Node(row, col) for col in range(GRID_SIZE)] for row in range(GRID_SIZE)]
        
        # Start and end nodes
        self.start_node = self.grid[GRID_SIZE // 2][2]
        self.end_node = self.grid[GRID_SIZE // 2][GRID_SIZE - 3]
        self.start_node.is_start = True
        self.end_node.is_end = True
        
        # Update neighbors
        for row in self.grid:
            for node in row:
                node.add_neighbors(self.grid)
                node.update_color()
        
        # UI state
        self.mode = "wall"  # wall, start, end, weight
        self.is_running = False
        self.is_complete = False
        self.speed = 50  # milliseconds between steps
        self.dragging = False
        
        # Algorithm state
        self.path = []
        self.smooth_path = []
        
        # Statistics
        self.nodes_visited = 0
        self.nodes_in_open = 0
        self.path_length = 0
        self.path_cost = 0
        self.smooth_path_cost = 0
        self.los_checks = 0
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
    
    def set_mode(self, mode):
        self.mode = mode
        for btn in self.mode_buttons:
            btn.active = (btn.text.lower() == mode)
    
    def set_speed(self, speed):
        self.speed = speed
        speed_map = {100: "Slow", 50: "Medium", 10: "Fast", 0: "Instant"}
        for btn in self.speed_buttons:
            btn.active = (btn.text == speed_map.get(speed, ""))
    
    def calculate_heuristic(self, node1, node2):
        """Euclidean distance heuristic"""
        dx = abs(node1.col - node2.col)
        dy = abs(node1.row - node2.row)
        return math.sqrt(dx * dx + dy * dy)
    
    def line_of_sight(self, node1, node2):
        """Check if there's a clear line of sight between two nodes"""
        self.los_checks += 1
        
        x0, y0 = node1.col, node1.row
        x1, y1 = node2.col, node2.row
        
        # Bresenham's line algorithm
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        
        x, y = x0, y0
        
        x_inc = 1 if x1 > x0 else -1
        y_inc = 1 if y1 > y0 else -1
        
        if dx > dy:
            error = dx / 2
            while x != x1:
                if 0 <= y < GRID_SIZE and 0 <= x < GRID_SIZE:
                    if self.grid[y][x].is_wall:
                        return False
                
                error -= dy
                if error < 0:
                    y += y_inc
                    error += dx
                x += x_inc
        else:
            error = dy / 2
            while y != y1:
                if 0 <= y < GRID_SIZE and 0 <= x < GRID_SIZE:
                    if self.grid[y][x].is_wall:
                        return False
                
                error -= dx
                if error < 0:
                    x += x_inc
                    error += dy
                y += y_inc
        
        return True
    
    def euclidean_distance(self, node1, node2):
        """Calculate Euclidean distance between two nodes"""
        dx = node1.col - node2.col
        dy = node1.row - node2.row
        return math.sqrt(dx * dx + dy * dy)
    
    def start_algorithm(self):
        if not self.is_running and not self.is_complete:
            self.is_running = True
            self.algorithm_running = True
            self.start_time = time.time()
            self.run_theta_star()
    
    def reset_grid(self):
        self.is_running = False
        self.is_complete = False
        self.algorithm_running = False
        self.nodes_visited = 0
        self.nodes_in_open = 0
        self.path_length = 0
        self.path_cost = 0
        self.smooth_path_cost = 0
        self.los_checks = 0
        self.elapsed_time = 0
        self.path = []
        self.smooth_path = []
        
        for row in self.grid:
            for node in row:
                node.reset()
    
    def clear_path(self):
        self.is_running = False
        self.is_complete = False
        self.algorithm_running = False
        self.nodes_visited = 0
        self.nodes_in_open = 0
        self.path_length = 0
        self.path_cost = 0
        self.smooth_path_cost = 0
        self.los_checks = 0
        self.elapsed_time = 0
        self.path = []
        self.smooth_path = []
        
        for row in self.grid:
            for node in row:
                if not node.is_wall and not node.is_start and not node.is_end:
                    node.reset()
    
    def clear_all(self):
        self.is_running = False
        self.is_complete = False
        self.algorithm_running = False
        self.nodes_visited = 0
        self.nodes_in_open = 0
        self.path_length = 0
        self.path_cost = 0
        self.smooth_path_cost = 0
        self.los_checks = 0
        self.elapsed_time = 0
        self.path = []
        self.smooth_path = []
        
        for row in self.grid:
            for node in row:
                node.is_wall = False
                node.weight = 1
                node.reset()
        
        # Reset neighbors
        for row in self.grid:
            for node in row:
                node.add_neighbors(self.grid)
    
    def run_theta_star(self):
        """Run Theta* algorithm"""
        # Reset all nodes
        for row in self.grid:
            for node in row:
                node.reset()
        
        # Initialize
        self.start_node.g_score = 0
        self.start_node.h_score = self.calculate_heuristic(self.start_node, self.end_node)
        self.start_node.f_score = self.start_node.h_score
        self.start_node.parent = self.start_node  # Parent of start is itself
        
        # Priority queue: (f_score, counter, node)
        counter = 0
        open_set = [(self.start_node.f_score, counter, self.start_node)]
        open_set_hash = {self.start_node}
        
        while open_set and self.is_running:
            current_f, _, current_node = heapq.heappop(open_set)
            open_set_hash.discard(current_node)
            
            # Mark as visited (closed set)
            current_node.in_open_set = False
            current_node.in_closed_set = True
            self.nodes_visited += 1
            
            if not current_node.is_start and not current_node.is_end:
                current_node.color = COLOR_EXPLORING
            
            # Visualize
            self.nodes_in_open = len(open_set)
            self.draw()
            pygame.display.flip()
            
            if self.speed > 0:
                pygame.time.delay(self.speed)
            
            # Process events to keep window responsive
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    self.is_running = False
                    return
            
            # Check if we reached the goal
            if current_node == self.end_node:
                self.reconstruct_path()
                self.is_complete = True
                self.is_running = False
                self.elapsed_time = time.time() - self.start_time
                return
            
            # Update color to visited
            if not current_node.is_start and not current_node.is_end:
                current_node.color = COLOR_VISITED
            
            # Check neighbors - THIS IS WHERE THETA* DIFFERS FROM A*
            for neighbor in current_node.neighbors:
                if neighbor.in_closed_set:
                    continue
                
                # THETA* KEY DIFFERENCE: Check line of sight to parent
                if current_node.parent and self.line_of_sight(current_node.parent, neighbor):
                    # Path 2: Direct path from parent to neighbor
                    tentative_g = current_node.parent.g_score + self.euclidean_distance(current_node.parent, neighbor)
                    
                    # Visualize LOS check
                    if not neighbor.is_start and not neighbor.is_end:
                        neighbor.los_checked = True
                        neighbor.update_color()
                    
                    if tentative_g < neighbor.g_score:
                        # This is a better path through parent (any-angle!)
                        neighbor.parent = current_node.parent
                        neighbor.g_score = tentative_g
                        neighbor.h_score = self.calculate_heuristic(neighbor, self.end_node)
                        neighbor.f_score = neighbor.g_score + neighbor.h_score
                        
                        if neighbor not in open_set_hash:
                            counter += 1
                            heapq.heappush(open_set, (neighbor.f_score, counter, neighbor))
                            open_set_hash.add(neighbor)
                            neighbor.in_open_set = True
                            
                            if not neighbor.is_start and not neighbor.is_end:
                                neighbor.color = COLOR_OPEN_SET
                else:
                    # Path 1: Standard path through current node (like A*)
                    tentative_g = current_node.g_score + self.euclidean_distance(current_node, neighbor)
                    
                    if tentative_g < neighbor.g_score:
                        # This path is better
                        neighbor.parent = current_node
                        neighbor.g_score = tentative_g
                        neighbor.h_score = self.calculate_heuristic(neighbor, self.end_node)
                        neighbor.f_score = neighbor.g_score + neighbor.h_score
                        
                        if neighbor not in open_set_hash:
                            counter += 1
                            heapq.heappush(open_set, (neighbor.f_score, counter, neighbor))
                            open_set_hash.add(neighbor)
                            neighbor.in_open_set = True
                            
                            if not neighbor.is_start and not neighbor.is_end:
                                neighbor.color = COLOR_OPEN_SET
        
        # No path found
        self.is_running = False
        self.elapsed_time = time.time() - self.start_time
    
    def reconstruct_path(self):
        """Reconstruct and visualize the path"""
        current = self.end_node
        path_nodes = []
        
        while current and current != self.start_node:
            if current != self.end_node:
                path_nodes.append(current)
            current = current.parent
        
        # Calculate path cost
        self.path_cost = self.end_node.g_score
        self.path_length = len(path_nodes)
        
        # Store path for drawing
        self.path = [self.start_node] + list(reversed(path_nodes)) + [self.end_node]
        
        # Animate path
        for node in reversed(path_nodes):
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
                    # Update neighbors
                    for row in self.grid:
                        for n in row:
                            n.add_neighbors(self.grid)
            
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
            f"Closed Set: {self.nodes_visited}",
            f"Open Set: {self.nodes_in_open}",
            f"Path Length: {self.path_length}",
            f"Path Cost: {self.path_cost:.2f}",
            f"LOS Checks: {self.los_checks}",
            f"Time: {self.elapsed_time:.3f}s" if self.elapsed_time > 0 else "Time: 0.000s"
        ]
        
        y_offset = 48
        for stat in stats:
            text = font_stat.render(stat, True, COLOR_TEXT_DIM)
            self.screen.blit(text, (stats_x, y_offset))
            y_offset += 20
    
    def draw_path_lines(self):
        """Draw smooth any-angle path lines"""
        if len(self.path) < 2:
            return
        
        # Draw the actual path with smooth lines
        for i in range(len(self.path) - 1):
            node1 = self.path[i]
            node2 = self.path[i + 1]
            
            x1 = node1.x + CELL_SIZE // 2
            y1 = node1.y + CELL_SIZE // 2
            x2 = node2.x + CELL_SIZE // 2
            y2 = node2.y + CELL_SIZE // 2
            
            # Draw thick line for path
            pygame.draw.line(self.screen, COLOR_SMOOTH_PATH, (x1, y1), (x2, y2), 4)
            
            # Draw circles at waypoints
            pygame.draw.circle(self.screen, COLOR_SMOOTH_PATH, (x1, y1), 6)
        
        # Draw final waypoint
        if self.path:
            last_node = self.path[-1]
            x = last_node.x + CELL_SIZE // 2
            y = last_node.y + CELL_SIZE // 2
            pygame.draw.circle(self.screen, COLOR_SMOOTH_PATH, (x, y), 6)
    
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
            (COLOR_OPEN_SET, "Open Set"),
            (COLOR_EXPLORING, "Exploring"),
            (COLOR_VISITED, "Closed Set"),
            (COLOR_LOS_CHECK, "LOS Checked"),
            (COLOR_PATH, "Path Nodes"),
            (COLOR_SMOOTH_PATH, "Any-Angle Path"),
        ]
        
        y_offset = legend_y + 35
        for color, label in legend_items:
            pygame.draw.rect(self.screen, color, (legend_x, y_offset, 25, 25))
            text = font.render(label, True, COLOR_TEXT_DIM)
            self.screen.blit(text, (legend_x + 35, y_offset + 3))
            y_offset += 30
        
        # Instructions
        inst_y = y_offset + 20
        inst_font = pygame.font.Font(None, 20)
        instructions = [
            "Theta* Algorithm:",
            "• Any-angle pathfinding",
            "• Smoother paths than A*",
            "• Uses Line-of-Sight checks",
            "",
            "Key Feature:",
            "• Checks LOS to parent node",
            "• Creates direct paths when clear",
            "• Avoids grid-constrained paths",
            "",
            "Advantages:",
            "• More natural paths",
            "• Shorter distances",
            "• Better for robotics",
            "",
            "Watch:",
            "• Purple nodes = LOS checked",
            "• Orange line = smooth path",
            "• Path cuts corners!",
            "",
            "Controls:",
            "• Draw walls and obstacles",
            "• Compare with A* results",
            "• Notice smoother paths!"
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
        
        # Draw smooth path lines on top
        self.draw_path_lines()
        
        # Draw UI
        self.draw_panel()
        self.draw_legend()
        
        # Draw title
        title_font = pygame.font.Font(None, 48)
        title = title_font.render("Theta* Algorithm - Any-Angle Pathfinding", True, COLOR_TEXT)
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
    visualizer = ThetaStarVisualizer()
    visualizer.run()
