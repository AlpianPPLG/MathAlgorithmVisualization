import pygame
import sys
import heapq
from collections import defaultdict
import time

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
COLOR_START = (76, 209, 55)
COLOR_END = (255, 71, 87)
COLOR_PATH = (255, 234, 0)
COLOR_VISITED = (52, 152, 219)
COLOR_EXPLORING = (155, 89, 182)
COLOR_WEIGHTED = (230, 126, 34)
COLOR_TEXT = (240, 240, 250)
COLOR_TEXT_DIM = (150, 150, 170)
COLOR_BUTTON = (52, 73, 94)
COLOR_BUTTON_HOVER = (71, 96, 120)
COLOR_BUTTON_ACTIVE = (41, 128, 185)
COLOR_PANEL = (25, 25, 40)

# Node class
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
        self.distance = float('inf')
        self.previous = None
        self.visited = False
        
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
        elif self.visited:
            self.color = COLOR_VISITED
        elif self.weight > 1:
            self.color = COLOR_WEIGHTED
        else:
            self.color = COLOR_CELL_DEFAULT
    
    def reset(self):
        self.distance = float('inf')
        self.previous = None
        self.visited = False
        self.update_color()
    
    def add_neighbors(self, grid):
        self.neighbors = []
        # Up, Down, Left, Right
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        
        for dr, dc in directions:
            new_row, new_col = self.row + dr, self.col + dc
            if 0 <= new_row < GRID_SIZE and 0 <= new_col < GRID_SIZE:
                neighbor = grid[new_row][new_col]
                if not neighbor.is_wall:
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

# Dijkstra Visualizer class
class DijkstraVisualizer:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Dijkstra's Algorithm Visualizer")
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
        
        # Statistics
        self.nodes_visited = 0
        self.path_length = 0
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
    
    def start_algorithm(self):
        if not self.is_running and not self.is_complete:
            self.is_running = True
            self.algorithm_running = True
            self.start_time = time.time()
            self.run_dijkstra()
    
    def reset_grid(self):
        self.is_running = False
        self.is_complete = False
        self.algorithm_running = False
        self.nodes_visited = 0
        self.path_length = 0
        self.elapsed_time = 0
        
        for row in self.grid:
            for node in row:
                node.reset()
    
    def clear_path(self):
        self.is_running = False
        self.is_complete = False
        self.algorithm_running = False
        self.nodes_visited = 0
        self.path_length = 0
        self.elapsed_time = 0
        
        for row in self.grid:
            for node in row:
                if not node.is_wall and not node.is_start and not node.is_end:
                    node.reset()
    
    def clear_all(self):
        self.is_running = False
        self.is_complete = False
        self.algorithm_running = False
        self.nodes_visited = 0
        self.path_length = 0
        self.elapsed_time = 0
        
        for row in self.grid:
            for node in row:
                node.is_wall = False
                node.weight = 1
                node.reset()
        
        # Reset neighbors
        for row in self.grid:
            for node in row:
                node.add_neighbors(self.grid)
    
    def run_dijkstra(self):
        # Reset all nodes
        for row in self.grid:
            for node in row:
                node.distance = float('inf')
                node.previous = None
                node.visited = False
        
        # Initialize
        self.start_node.distance = 0
        pq = [(0, id(self.start_node), self.start_node)]
        
        while pq and self.is_running:
            current_dist, _, current_node = heapq.heappop(pq)
            
            if current_node.visited:
                continue
            
            current_node.visited = True
            self.nodes_visited += 1
            
            if not current_node.is_start and not current_node.is_end:
                current_node.color = COLOR_EXPLORING
            
            # Visualize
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
            
            if current_node == self.end_node:
                self.reconstruct_path()
                self.is_complete = True
                self.is_running = False
                self.elapsed_time = time.time() - self.start_time
                return
            
            # Update color to visited
            if not current_node.is_start and not current_node.is_end:
                current_node.color = COLOR_VISITED
            
            # Check neighbors
            for neighbor in current_node.neighbors:
                if not neighbor.visited:
                    new_dist = current_dist + neighbor.weight
                    
                    if new_dist < neighbor.distance:
                        neighbor.distance = new_dist
                        neighbor.previous = current_node
                        heapq.heappush(pq, (new_dist, id(neighbor), neighbor))
        
        self.is_running = False
        self.elapsed_time = time.time() - self.start_time
    
    def reconstruct_path(self):
        current = self.end_node
        path_nodes = []
        
        while current and current != self.start_node:
            if current != self.end_node:
                path_nodes.append(current)
            current = current.previous
        
        # Animate path
        for node in reversed(path_nodes):
            node.color = COLOR_PATH
            self.path_length += 1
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
        stats_x = 1000
        font_title = pygame.font.Font(None, 28)
        font_stat = pygame.font.Font(None, 24)
        
        title = font_title.render("Statistics", True, COLOR_TEXT)
        self.screen.blit(title, (stats_x, 20))
        
        stats = [
            f"Nodes Visited: {self.nodes_visited}",
            f"Path Length: {self.path_length}",
            f"Time: {self.elapsed_time:.3f}s" if self.elapsed_time > 0 else "Time: 0.000s"
        ]
        
        y_offset = 50
        for stat in stats:
            text = font_stat.render(stat, True, COLOR_TEXT_DIM)
            self.screen.blit(text, (stats_x, y_offset))
            y_offset += 25
    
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
            (COLOR_EXPLORING, "Exploring"),
            (COLOR_VISITED, "Visited"),
            (COLOR_PATH, "Shortest Path"),
        ]
        
        y_offset = legend_y + 35
        for color, label in legend_items:
            pygame.draw.rect(self.screen, color, (legend_x, y_offset, 25, 25))
            text = font.render(label, True, COLOR_TEXT_DIM)
            self.screen.blit(text, (legend_x + 35, y_offset + 3))
            y_offset += 35
        
        # Instructions
        inst_y = y_offset + 30
        inst_font = pygame.font.Font(None, 22)
        instructions = [
            "Instructions:",
            "• Select mode and click grid",
            "• Click walls to toggle",
            "• Click weights to cycle 1-5",
            "• Press Start to visualize",
            "• Drag to draw multiple walls"
        ]
        
        for instruction in instructions:
            text = inst_font.render(instruction, True, COLOR_TEXT_DIM)
            self.screen.blit(text, (legend_x, inst_y))
            inst_y += 28
    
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
        self.draw_legend()
        
        # Draw title
        title_font = pygame.font.Font(None, 48)
        title = title_font.render("Dijkstra's Algorithm Visualizer", True, COLOR_TEXT)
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
    visualizer = DijkstraVisualizer()
    visualizer.run()
