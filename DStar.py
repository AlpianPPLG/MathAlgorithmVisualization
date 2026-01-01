import pygame
import sys
import heapq
from collections import defaultdict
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
COLOR_EXPLORING = (155, 89, 182)
COLOR_OPEN_SET = (26, 188, 156)
COLOR_WEIGHTED = (230, 126, 34)
COLOR_REPLANNING = (231, 76, 60)
COLOR_DYNAMIC_WALL = (192, 57, 43)
COLOR_AGENT = (46, 204, 113)
COLOR_TEXT = (240, 240, 250)
COLOR_TEXT_DIM = (150, 150, 170)
COLOR_BUTTON = (52, 73, 94)
COLOR_BUTTON_HOVER = (71, 96, 120)
COLOR_BUTTON_ACTIVE = (41, 128, 185)
COLOR_PANEL = (25, 25, 40)

# State constants
STATE_NEW = 0
STATE_OPEN = 1
STATE_CLOSED = 2
STATE_RAISE = 3
STATE_LOWER = 4

# Node class for D*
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
        
        # D* specific attributes
        self.h = float('inf')  # Cost-to-goal estimate
        self.k = float('inf')  # Key value for priority queue
        self.state = STATE_NEW
        self.parent = None
        self.cost_map = {}  # Cost to each neighbor
        
        # Visualization
        self.in_path = False
        self.is_dynamic_wall = False
        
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
            if self.is_dynamic_wall:
                self.color = COLOR_DYNAMIC_WALL
            else:
                self.color = COLOR_WALL
        elif self.in_path:
            self.color = COLOR_PATH
        elif self.state == STATE_OPEN:
            self.color = COLOR_OPEN_SET
        elif self.state == STATE_CLOSED:
            self.color = COLOR_VISITED
        elif self.weight > 1:
            self.color = COLOR_WEIGHTED
        else:
            self.color = COLOR_CELL_DEFAULT
    
    def reset(self):
        self.h = float('inf')
        self.k = float('inf')
        self.state = STATE_NEW
        self.parent = None
        self.cost_map = {}
        self.in_path = False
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
                # For diagonal movement, check if path is not blocked
                if abs(dr) + abs(dc) == 2:  # Diagonal
                    if not grid[self.row][new_col].is_wall and not grid[new_row][self.col].is_wall:
                        self.neighbors.append(neighbor)
                else:
                    self.neighbors.append(neighbor)
    
    def get_cost_to(self, neighbor):
        """Get cost to move to neighbor"""
        if neighbor.is_wall:
            return float('inf')
        
        # Calculate base cost
        dx = abs(self.col - neighbor.col)
        dy = abs(self.row - neighbor.row)
        
        if dx + dy == 2:  # Diagonal
            base_cost = math.sqrt(2)
        else:
            base_cost = 1
        
        return base_cost * neighbor.weight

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

# D* Visualizer class
class DStarVisualizer:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("D* (D-Star) Algorithm Visualizer - Dynamic Replanning")
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Grid
        self.grid = [[Node(row, col) for col in range(GRID_SIZE)] for row in range(GRID_SIZE)]
        
        # Start and end nodes
        self.start_node = self.grid[GRID_SIZE // 2][2]
        self.end_node = self.grid[GRID_SIZE // 2][GRID_SIZE - 3]
        self.start_node.is_start = True
        self.end_node.is_end = True
        
        # Agent position (for dynamic mode)
        self.agent_pos = self.start_node
        self.path = []
        
        # Settings
        self.diagonal_movement = True
        
        # Update neighbors
        self.update_all_neighbors()
        for row in self.grid:
            for node in row:
                node.update_color()
        
        # UI state
        self.mode = "wall"  # wall, start, end, weight, dynamic_wall
        self.is_running = False
        self.is_complete = False
        self.is_dynamic_mode = False
        self.speed = 50  # milliseconds between steps
        self.dragging = False
        
        # D* algorithm state
        self.open_list = []
        self.open_hash = set()
        
        # Statistics
        self.nodes_visited = 0
        self.nodes_in_open = 0
        self.path_length = 0
        self.path_cost = 0
        self.replanning_count = 0
        self.algorithm_running = False
        self.start_time = 0
        self.elapsed_time = 0
        
        # Buttons
        self.buttons = []
        button_y = 20
        button_spacing = 120
        
        self.buttons.append(Button(50, button_y, 100, 40, "Plan", self.start_algorithm))
        self.buttons.append(Button(50 + button_spacing, button_y, 100, 40, "Execute", self.execute_path))
        self.buttons.append(Button(50 + button_spacing * 2, button_y, 100, 40, "Clear Path", self.clear_path))
        self.buttons.append(Button(50 + button_spacing * 3, button_y, 100, 40, "Clear All", self.clear_all))
        
        # Mode buttons
        mode_y = 70
        self.mode_buttons = []
        self.mode_buttons.append(Button(50, mode_y, 90, 35, "Wall", lambda: self.set_mode("wall")))
        self.mode_buttons.append(Button(150, mode_y, 90, 35, "Start", lambda: self.set_mode("start")))
        self.mode_buttons.append(Button(250, mode_y, 90, 35, "End", lambda: self.set_mode("end")))
        self.mode_buttons.append(Button(350, mode_y, 90, 35, "Weight", lambda: self.set_mode("weight")))
        self.mode_buttons.append(Button(450, mode_y, 110, 35, "Dyn Wall", lambda: self.set_mode("dynamic_wall")))
        
        # Speed buttons
        self.speed_buttons = []
        speed_x = 600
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
            btn.active = (btn.text.lower().replace(" ", "_") == mode)
    
    def set_speed(self, speed):
        self.speed = speed
        speed_map = {100: "Slow", 50: "Medium", 10: "Fast", 0: "Instant"}
        for btn in self.speed_buttons:
            btn.active = (btn.text == speed_map.get(speed, ""))
    
    def toggle_diagonal(self):
        self.diagonal_movement = not self.diagonal_movement
        self.update_all_neighbors()
    
    def min_state(self):
        """Get node with minimum k value from open list"""
        if not self.open_list:
            return None
        return min(self.open_list, key=lambda n: n.k)
    
    def get_kmin(self):
        """Get minimum k value in open list"""
        if not self.open_list:
            return -1
        return min(node.k for node in self.open_list)
    
    def insert(self, node, h_new):
        """Insert node into open list"""
        if node.state == STATE_NEW:
            node.k = h_new
        elif node.state == STATE_OPEN:
            node.k = min(node.k, h_new)
        elif node.state == STATE_CLOSED:
            node.k = min(node.h, h_new)
        
        node.h = h_new
        node.state = STATE_OPEN
        
        if node not in self.open_hash:
            self.open_list.append(node)
            self.open_hash.add(node)
    
    def delete(self, node):
        """Remove node from open list"""
        if node in self.open_hash:
            self.open_list.remove(node)
            self.open_hash.discard(node)
        node.state = STATE_CLOSED
    
    def process_state(self):
        """Process one state from open list"""
        x = self.min_state()
        if x is None:
            return -1
        
        k_old = self.get_kmin()
        self.delete(x)
        
        self.nodes_visited += 1
        
        # Visualize
        if not x.is_start and not x.is_end:
            x.color = COLOR_EXPLORING
        
        self.draw()
        pygame.display.flip()
        
        if self.speed > 0:
            pygame.time.delay(self.speed)
        
        # Process events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                self.is_running = False
                return -1
        
        # Update color to visited
        if not x.is_start and not x.is_end and not x.in_path:
            x.color = COLOR_VISITED
            x.update_color()
        
        # RAISE state
        if k_old < x.h:
            for y in x.neighbors:
                if y.h <= k_old and x.h > y.h + x.get_cost_to(y):
                    x.parent = y
                    x.h = y.h + x.get_cost_to(y)
        
        # LOWER state
        if k_old == x.h:
            for y in x.neighbors:
                if y.state == STATE_NEW or \
                   (y.parent == x and y.h != x.h + y.get_cost_to(x)) or \
                   (y.parent != x and y.h > x.h + y.get_cost_to(x)):
                    y.parent = x
                    self.insert(y, x.h + y.get_cost_to(x))
        else:
            for y in x.neighbors:
                if y.state == STATE_NEW or \
                   (y.parent == x and y.h != x.h + y.get_cost_to(x)):
                    y.parent = x
                    self.insert(y, x.h + y.get_cost_to(x))
                else:
                    if y.parent != x and y.h > x.h + y.get_cost_to(x):
                        self.insert(x, x.h)
                    else:
                        if y.parent != x and x.h > y.h + y.get_cost_to(x) and \
                           y.state == STATE_CLOSED and y.h > k_old:
                            self.insert(y, y.h)
        
        return self.get_kmin()
    
    def start_algorithm(self):
        """Initialize and run D* algorithm"""
        if not self.is_running:
            self.is_running = True
            self.algorithm_running = True
            self.start_time = time.time()
            self.run_dstar()
    
    def run_dstar(self):
        """Run D* planning algorithm"""
        # Reset
        for row in self.grid:
            for node in row:
                node.reset()
        
        self.open_list = []
        self.open_hash = set()
        self.nodes_visited = 0
        
        # Initialize goal node
        self.end_node.h = 0
        self.insert(self.end_node, 0)
        
        # Process states until start is reached
        while self.is_running:
            if self.process_state() == -1:
                break
            
            if self.start_node.state == STATE_CLOSED:
                break
        
        # Build path
        self.build_path()
        
        self.is_running = False
        self.is_complete = True
        self.elapsed_time = time.time() - self.start_time
    
    def build_path(self):
        """Build path from start to goal"""
        self.path = []
        current = self.start_node
        
        while current and current != self.end_node:
            if current != self.start_node:
                current.in_path = True
                current.color = COLOR_PATH
                self.path.append(current)
                self.path_length += 1
            
            if current.parent:
                current = current.parent
            else:
                break
            
            # Visualize path building
            self.draw()
            pygame.display.flip()
            if self.speed > 0:
                pygame.time.delay(self.speed // 2)
        
        # Calculate path cost
        if self.path:
            self.path_cost = self.start_node.h
    
    def execute_path(self):
        """Execute the planned path with dynamic replanning"""
        if not self.path and not self.is_complete:
            return
        
        self.is_dynamic_mode = True
        self.agent_pos = self.start_node
        
        # Execute path step by step
        for i, next_node in enumerate(self.path):
            # Move agent
            self.agent_pos = next_node
            
            # Check for dynamic obstacles
            changed = False
            for row in self.grid:
                for node in row:
                    if node.is_dynamic_wall and not node.is_wall:
                        # New obstacle detected!
                        node.is_wall = True
                        changed = True
                        self.replanning_count += 1
            
            # If environment changed, replan
            if changed:
                self.update_all_neighbors()
                self.replan_from_current()
                
                # Rebuild path from current position
                self.build_path_from_agent()
            
            # Visualize agent movement
            self.draw()
            pygame.display.flip()
            pygame.time.delay(max(100, self.speed * 2))
            
            # Process events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    return
            
            if self.agent_pos == self.end_node:
                break
        
        self.is_dynamic_mode = False
    
    def replan_from_current(self):
        """Replan path when environment changes"""
        # Modify costs for changed edges
        for row in self.grid:
            for node in row:
                if node.is_wall:
                    for neighbor in node.neighbors:
                        if neighbor.parent == node:
                            self.insert(neighbor, float('inf'))
        
        # Process states to update path
        while self.open_list:
            if self.process_state() == -1:
                break
            if self.start_node.h <= self.get_kmin():
                break
    
    def build_path_from_agent(self):
        """Rebuild path from current agent position"""
        # Clear old path
        for node in self.path:
            node.in_path = False
            node.update_color()
        
        self.path = []
        current = self.agent_pos
        
        while current and current != self.end_node:
            if current != self.agent_pos and current != self.start_node:
                current.in_path = True
                current.color = COLOR_PATH
                self.path.append(current)
            
            if current.parent:
                current = current.parent
            else:
                break
    
    def reset_grid(self):
        self.is_running = False
        self.is_complete = False
        self.is_dynamic_mode = False
        self.algorithm_running = False
        self.nodes_visited = 0
        self.nodes_in_open = 0
        self.path_length = 0
        self.path_cost = 0
        self.replanning_count = 0
        self.elapsed_time = 0
        self.path = []
        self.agent_pos = self.start_node
        
        for row in self.grid:
            for node in row:
                node.reset()
    
    def clear_path(self):
        self.is_running = False
        self.is_complete = False
        self.is_dynamic_mode = False
        self.algorithm_running = False
        self.nodes_visited = 0
        self.nodes_in_open = 0
        self.path_length = 0
        self.path_cost = 0
        self.replanning_count = 0
        self.elapsed_time = 0
        self.path = []
        self.agent_pos = self.start_node
        
        for row in self.grid:
            for node in row:
                if not node.is_wall and not node.is_start and not node.is_end:
                    node.reset()
    
    def clear_all(self):
        self.is_running = False
        self.is_complete = False
        self.is_dynamic_mode = False
        self.algorithm_running = False
        self.nodes_visited = 0
        self.nodes_in_open = 0
        self.path_length = 0
        self.path_cost = 0
        self.replanning_count = 0
        self.elapsed_time = 0
        self.path = []
        self.agent_pos = self.start_node
        
        for row in self.grid:
            for node in row:
                node.is_wall = False
                node.is_dynamic_wall = False
                node.weight = 1
                node.reset()
        
        self.update_all_neighbors()
    
    def handle_mouse_click(self, pos):
        # Check if clicking on grid
        grid_x = (pos[0] - GRID_OFFSET_X) // CELL_SIZE
        grid_y = (pos[1] - GRID_OFFSET_Y) // CELL_SIZE
        
        if 0 <= grid_x < GRID_SIZE and 0 <= grid_y < GRID_SIZE:
            node = self.grid[grid_y][grid_x]
            
            if self.mode == "wall":
                if not node.is_start and not node.is_end:
                    node.is_wall = not node.is_wall
                    node.is_dynamic_wall = False
                    node.weight = 1
                    node.update_color()
                    self.update_all_neighbors()
            
            elif self.mode == "dynamic_wall":
                if not node.is_start and not node.is_end and not node.is_wall:
                    node.is_dynamic_wall = not node.is_dynamic_wall
                    node.update_color()
            
            elif self.mode == "start":
                if not node.is_wall and not node.is_end:
                    self.start_node.is_start = False
                    self.start_node.update_color()
                    node.is_start = True
                    self.start_node = node
                    self.agent_pos = node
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
        stats_x = 950
        font_title = pygame.font.Font(None, 28)
        font_stat = pygame.font.Font(None, 22)
        
        title = font_title.render("Statistics", True, COLOR_TEXT)
        self.screen.blit(title, (stats_x, 20))
        
        stats = [
            f"Nodes Processed: {self.nodes_visited}",
            f"Path Length: {self.path_length}",
            f"Path Cost: {self.path_cost:.2f}",
            f"Replannings: {self.replanning_count}",
            f"Time: {self.elapsed_time:.3f}s" if self.elapsed_time > 0 else "Time: 0.000s"
        ]
        
        y_offset = 48
        for stat in stats:
            text = font_stat.render(stat, True, COLOR_TEXT_DIM)
            self.screen.blit(text, (stats_x, y_offset))
            y_offset += 22
    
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
        
        # Dynamic mode indicator
        mode_text = f"Mode: {'DYNAMIC' if self.is_dynamic_mode else 'PLANNING'}"
        mode_color = COLOR_REPLANNING if self.is_dynamic_mode else COLOR_OPEN_SET
        text = font_setting.render(mode_text, True, mode_color)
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
            (COLOR_WALL, "Static Wall"),
            (COLOR_DYNAMIC_WALL, "Dynamic Wall"),
            (COLOR_WEIGHTED, "Weighted (1-5)"),
            (COLOR_OPEN_SET, "Open List"),
            (COLOR_EXPLORING, "Processing"),
            (COLOR_VISITED, "Closed List"),
            (COLOR_PATH, "Planned Path"),
        ]
        
        y_offset = legend_y + 35
        for color, label in legend_items:
            pygame.draw.rect(self.screen, color, (legend_x, y_offset, 25, 25))
            text = font.render(label, True, COLOR_TEXT_DIM)
            self.screen.blit(text, (legend_x + 35, y_offset + 3))
            y_offset += 32
        
        # Instructions
        inst_y = y_offset + 20
        inst_font = pygame.font.Font(None, 21)
        instructions = [
            "D* Algorithm Instructions:",
            "1. Draw walls (static obstacles)",
            "2. Mark dynamic walls (red)",
            "3. Click 'Plan' to compute path",
            "4. Click 'Execute' to simulate",
            "5. Watch replanning in action!",
            "",
            "Dynamic Walls:",
            "• Appear during execution",
            "• Trigger automatic replanning",
            "• Show D* adaptive power",
            "",
            "Tips:",
            "• Use weights for terrain cost",
            "• Toggle diagonal movement",
            "• Try different scenarios"
        ]
        
        for instruction in instructions:
            text = inst_font.render(instruction, True, COLOR_TEXT_DIM)
            self.screen.blit(text, (legend_x, inst_y))
            inst_y += 24
    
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
        
        # Draw agent position in dynamic mode
        if self.is_dynamic_mode and self.agent_pos:
            pygame.draw.circle(
                self.screen,
                COLOR_AGENT,
                (self.agent_pos.x + CELL_SIZE // 2, self.agent_pos.y + CELL_SIZE // 2),
                CELL_SIZE // 3
            )
        
        # Draw UI
        self.draw_panel()
        self.draw_settings()
        self.draw_legend()
        
        # Draw title
        title_font = pygame.font.Font(None, 48)
        title = title_font.render("D* (D-Star) Algorithm - Dynamic Replanning", True, COLOR_TEXT)
        title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, PANEL_HEIGHT + 20))
        self.screen.blit(title, title_rect)
    
    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                
                # Handle button events
                if not self.is_running and not self.is_dynamic_mode:
                    for button in self.buttons + self.mode_buttons + self.speed_buttons:
                        button.handle_event(event)
                    
                    # Handle settings clicks
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        if hasattr(self, 'diag_rect') and self.diag_rect.collidepoint(event.pos):
                            self.toggle_diagonal()
                
                # Handle mouse events for grid
                if event.type == pygame.MOUSEBUTTONDOWN and not self.is_running and not self.is_dynamic_mode:
                    self.dragging = True
                    self.handle_mouse_click(event.pos)
                
                elif event.type == pygame.MOUSEBUTTONUP:
                    self.dragging = False
                
                elif event.type == pygame.MOUSEMOTION and self.dragging and not self.is_running and not self.is_dynamic_mode:
                    if self.mode in ["wall", "dynamic_wall"]:
                        self.handle_mouse_click(event.pos)
            
            self.draw()
            pygame.display.flip()
            self.clock.tick(60)
        
        pygame.quit()
        sys.exit()

# Main
if __name__ == "__main__":
    visualizer = DStarVisualizer()
    visualizer.run()
