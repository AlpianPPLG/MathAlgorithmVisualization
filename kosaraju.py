import pygame
import sys
import time
import random
from collections import defaultdict

# Initialize Pygame
pygame.init()

# Constants
WINDOW_WIDTH = 1400
WINDOW_HEIGHT = 900
GRID_SIZE = 8  # Smaller grid for graph nodes
CELL_SIZE = 60
GRID_OFFSET_X = 100
GRID_OFFSET_Y = 200
PANEL_HEIGHT = 140

# Colors - Modern palette
COLOR_BG = (15, 15, 25)
COLOR_GRID = (30, 30, 45)
COLOR_NODE_DEFAULT = (52, 73, 94)
COLOR_NODE_HOVER = (71, 96, 120)
COLOR_NODE_ACTIVE = (41, 128, 185)
COLOR_NODE_VISITED = (52, 152, 219)
COLOR_NODE_FINISHED = (46, 204, 113)
COLOR_EDGE = (149, 165, 166)
COLOR_EDGE_ACTIVE = (241, 196, 15)
COLOR_EDGE_REVERSED = (231, 76, 60)
COLOR_TEXT = (240, 240, 250)
COLOR_TEXT_DIM = (150, 150, 170)
COLOR_BUTTON = (52, 73, 94)
COLOR_BUTTON_HOVER = (71, 96, 120)
COLOR_BUTTON_ACTIVE = (41, 128, 185)
COLOR_PANEL = (25, 25, 40)

# SCC Colors - Vibrant palette for different components
SCC_COLORS = [
    (231, 76, 60),   # Red
    (52, 152, 219),  # Blue
    (46, 204, 113),  # Green
    (155, 89, 182),  # Purple
    (241, 196, 15),  # Yellow
    (230, 126, 34),  # Orange
    (26, 188, 156),  # Turquoise
    (236, 240, 241), # Light Gray
    (192, 57, 43),   # Dark Red
    (142, 68, 173),  # Dark Purple
]

# Node class for Graph
class GraphNode:
    def __init__(self, row, col, node_id):
        self.row = row
        self.col = col
        self.node_id = node_id
        self.x = GRID_OFFSET_X + col * CELL_SIZE * 1.5
        self.y = GRID_OFFSET_Y + row * CELL_SIZE * 1.5
        self.color = COLOR_NODE_DEFAULT
        self.radius = 25
        
        # Graph properties
        self.edges = []  # Outgoing edges (directed)
        self.visited = False
        self.finished = False
        self.finish_time = 0
        self.scc_id = -1  # Which SCC this node belongs to
        
    def draw(self, screen):
        # Draw node circle
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(screen, COLOR_TEXT_DIM, (int(self.x), int(self.y)), self.radius, 2)
        
        # Draw node ID
        font = pygame.font.Font(None, 32)
        text = font.render(str(self.node_id), True, COLOR_TEXT)
        text_rect = text.get_rect(center=(int(self.x), int(self.y)))
        screen.blit(text, text_rect)
    
    def add_edge(self, target_node):
        if target_node not in self.edges:
            self.edges.append(target_node)
    
    def remove_edge(self, target_node):
        if target_node in self.edges:
            self.edges.remove(target_node)
    
    def reset(self):
        self.visited = False
        self.finished = False
        self.finish_time = 0
        self.scc_id = -1
        self.color = COLOR_NODE_DEFAULT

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

# Kosaraju Visualizer class
class KosarajuVisualizer:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Kosaraju's Algorithm - Strongly Connected Components")
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Graph nodes
        self.nodes = []
        self.create_sample_graph()
        
        # UI state
        self.mode = "add_edge"  # add_edge, remove_edge
        self.selected_node = None
        self.is_running = False
        self.is_complete = False
        self.speed = 500  # milliseconds between steps
        
        # Algorithm state
        self.current_phase = "idle"  # idle, dfs1, dfs2, complete
        self.stack = []  # For storing finish times
        self.sccs = []  # List of SCCs (each is a list of nodes)
        self.current_node = None
        self.reversed_graph = False
        
        # Statistics
        self.num_sccs = 0
        self.nodes_processed = 0
        self.elapsed_time = 0
        self.start_time = 0
        
        # Buttons
        self.buttons = []
        button_y = 20
        button_spacing = 130
        
        self.buttons.append(Button(50, button_y, 120, 40, "Run Kosaraju", self.start_algorithm))
        self.buttons.append(Button(50 + button_spacing, button_y, 120, 40, "Reset", self.reset_algorithm))
        self.buttons.append(Button(50 + button_spacing * 2, button_y, 120, 40, "Clear Graph", self.clear_graph))
        self.buttons.append(Button(50 + button_spacing * 3, button_y, 120, 40, "Random Graph", self.create_random_graph))
        
        # Mode buttons
        mode_y = 70
        self.mode_buttons = []
        self.mode_buttons.append(Button(50, mode_y, 120, 35, "Add Edge", lambda: self.set_mode("add_edge")))
        self.mode_buttons.append(Button(180, mode_y, 120, 35, "Remove Edge", lambda: self.set_mode("remove_edge")))
        self.mode_buttons.append(Button(310, mode_y, 120, 35, "Add Node", self.add_node))
        
        # Speed buttons
        self.speed_buttons = []
        speed_x = 480
        self.speed_buttons.append(Button(speed_x, mode_y, 80, 35, "Slow", lambda: self.set_speed(1000)))
        self.speed_buttons.append(Button(speed_x + 90, mode_y, 80, 35, "Medium", lambda: self.set_speed(500)))
        self.speed_buttons.append(Button(speed_x + 180, mode_y, 80, 35, "Fast", lambda: self.set_speed(200)))
        
        self.set_mode("add_edge")
        self.set_speed(500)
    
    def create_sample_graph(self):
        """Create a sample directed graph with SCCs"""
        self.nodes = []
        
        # Create nodes in a grid pattern
        node_id = 0
        positions = [
            (0, 0), (0, 2), (0, 4),
            (2, 1), (2, 3),
            (4, 0), (4, 2), (4, 4)
        ]
        
        for row, col in positions:
            node = GraphNode(row, col, node_id)
            self.nodes.append(node)
            node_id += 1
        
        # Create edges to form SCCs
        # SCC 1: 0 -> 1 -> 2 -> 0
        self.nodes[0].add_edge(self.nodes[1])
        self.nodes[1].add_edge(self.nodes[2])
        self.nodes[2].add_edge(self.nodes[0])
        
        # SCC 2: 3 -> 4 -> 3
        self.nodes[3].add_edge(self.nodes[4])
        self.nodes[4].add_edge(self.nodes[3])
        
        # SCC 3: 5, 6, 7 (individual nodes)
        self.nodes[5].add_edge(self.nodes[6])
        self.nodes[6].add_edge(self.nodes[7])
        
        # Cross-SCC edges
        self.nodes[2].add_edge(self.nodes[3])
        self.nodes[4].add_edge(self.nodes[5])
    
    def create_random_graph(self):
        """Create a random directed graph"""
        self.clear_graph()
        
        # Create 6-10 nodes
        num_nodes = random.randint(6, 10)
        self.nodes = []
        
        for i in range(num_nodes):
            row = i // 4
            col = i % 4
            node = GraphNode(row, col * 1.5, i)
            self.nodes.append(node)
        
        # Add random edges (ensure some cycles for SCCs)
        for node in self.nodes:
            num_edges = random.randint(1, 3)
            for _ in range(num_edges):
                target = random.choice(self.nodes)
                if target != node:
                    node.add_edge(target)
    
    def add_node(self):
        """Add a new node to the graph"""
        if len(self.nodes) >= 20:
            return
        
        node_id = len(self.nodes)
        row = node_id // 5
        col = node_id % 5
        node = GraphNode(row, col, node_id)
        self.nodes.append(node)
    
    def clear_graph(self):
        """Clear all nodes and edges"""
        self.nodes = []
        self.reset_algorithm()
    
    def set_mode(self, mode):
        self.mode = mode
        for btn in self.mode_buttons:
            btn.active = (btn.text.lower().replace(" ", "_") == mode)
    
    def set_speed(self, speed):
        self.speed = speed
        speed_map = {1000: "Slow", 500: "Medium", 200: "Fast"}
        for btn in self.speed_buttons:
            btn.active = (btn.text == speed_map.get(speed, ""))
    
    def start_algorithm(self):
        """Start Kosaraju's algorithm"""
        if not self.is_running and not self.is_complete and len(self.nodes) > 0:
            self.is_running = True
            self.start_time = time.time()
            self.run_kosaraju()
    
    def reset_algorithm(self):
        """Reset algorithm state"""
        self.is_running = False
        self.is_complete = False
        self.current_phase = "idle"
        self.stack = []
        self.sccs = []
        self.current_node = None
        self.reversed_graph = False
        self.num_sccs = 0
        self.nodes_processed = 0
        self.elapsed_time = 0
        
        for node in self.nodes:
            node.reset()
    
    def run_kosaraju(self):
        """Run Kosaraju's algorithm to find SCCs"""
        # Phase 1: DFS on original graph to get finish times
        self.current_phase = "dfs1"
        self.stack = []
        
        for node in self.nodes:
            node.visited = False
        
        for node in self.nodes:
            if not node.visited:
                self.dfs_phase1(node)
        
        # Phase 2: DFS on reversed graph in order of decreasing finish time
        self.current_phase = "dfs2"
        self.reversed_graph = True
        
        for node in self.nodes:
            node.visited = False
        
        scc_id = 0
        while self.stack and self.is_running:
            node = self.stack.pop()
            if not node.visited:
                current_scc = []
                self.dfs_phase2(node, current_scc, scc_id)
                self.sccs.append(current_scc)
                scc_id += 1
        
        self.num_sccs = len(self.sccs)
        self.current_phase = "complete"
        self.is_complete = True
        self.is_running = False
        self.elapsed_time = time.time() - self.start_time
        
        # Color nodes by SCC
        self.color_sccs()
    
    def dfs_phase1(self, node):
        """DFS to compute finish times"""
        if not self.is_running:
            return
        
        node.visited = True
        node.color = COLOR_NODE_VISITED
        self.current_node = node
        self.nodes_processed += 1
        
        # Visualize
        self.draw()
        pygame.display.flip()
        pygame.time.delay(self.speed)
        
        # Process events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                self.is_running = False
                return
        
        # Visit neighbors
        for neighbor in node.edges:
            if not neighbor.visited:
                self.dfs_phase1(neighbor)
        
        # Mark as finished and add to stack
        node.finished = True
        node.color = COLOR_NODE_FINISHED
        self.stack.append(node)
        
        # Visualize
        self.draw()
        pygame.display.flip()
        pygame.time.delay(self.speed // 2)
    
    def dfs_phase2(self, node, current_scc, scc_id):
        """DFS on reversed graph to find SCC"""
        if not self.is_running:
            return
        
        node.visited = True
        node.scc_id = scc_id
        current_scc.append(node)
        self.current_node = node
        
        # Visualize
        self.draw()
        pygame.display.flip()
        pygame.time.delay(self.speed)
        
        # Process events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                self.is_running = False
                return
        
        # Visit neighbors in reversed graph
        for other_node in self.nodes:
            if node in other_node.edges and not other_node.visited:
                self.dfs_phase2(other_node, current_scc, scc_id)
    
    def color_sccs(self):
        """Color nodes based on their SCC"""
        for node in self.nodes:
            if node.scc_id >= 0:
                node.color = SCC_COLORS[node.scc_id % len(SCC_COLORS)]
    
    def handle_mouse_click(self, pos):
        """Handle mouse clicks on nodes"""
        clicked_node = None
        
        for node in self.nodes:
            dist = ((pos[0] - node.x) ** 2 + (pos[1] - node.y) ** 2) ** 0.5
            if dist <= node.radius:
                clicked_node = node
                break
        
        if self.mode == "add_edge":
            if clicked_node:
                if self.selected_node is None:
                    self.selected_node = clicked_node
                    clicked_node.color = COLOR_NODE_ACTIVE
                else:
                    if clicked_node != self.selected_node:
                        self.selected_node.add_edge(clicked_node)
                    self.selected_node.color = COLOR_NODE_DEFAULT
                    self.selected_node = None
        
        elif self.mode == "remove_edge":
            if clicked_node:
                if self.selected_node is None:
                    self.selected_node = clicked_node
                    clicked_node.color = COLOR_NODE_ACTIVE
                else:
                    if clicked_node != self.selected_node:
                        self.selected_node.remove_edge(clicked_node)
                    self.selected_node.color = COLOR_NODE_DEFAULT
                    self.selected_node = None
    
    def draw_edges(self):
        """Draw all edges between nodes"""
        for node in self.nodes:
            for target in node.edges:
                # Determine edge color
                if self.reversed_graph and self.current_phase == "dfs2":
                    edge_color = COLOR_EDGE_REVERSED
                else:
                    edge_color = COLOR_EDGE
                
                # Draw arrow
                self.draw_arrow(node.x, node.y, target.x, target.y, edge_color)
    
    def draw_arrow(self, x1, y1, x2, y2, color):
        """Draw an arrow from (x1, y1) to (x2, y2)"""
        import math
        
        # Calculate angle
        dx = x2 - x1
        dy = y2 - y1
        angle = math.atan2(dy, dx)
        
        # Shorten line to not overlap with nodes
        length = math.sqrt(dx * dx + dy * dy)
        if length == 0:
            return
        
        start_offset = 25
        end_offset = 25
        
        start_x = x1 + (dx / length) * start_offset
        start_y = y1 + (dy / length) * start_offset
        end_x = x2 - (dx / length) * end_offset
        end_y = y2 - (dy / length) * end_offset
        
        # Draw line
        pygame.draw.line(self.screen, color, (start_x, start_y), (end_x, end_y), 3)
        
        # Draw arrowhead
        arrow_size = 10
        arrow_angle = math.pi / 6
        
        arrow_x1 = end_x - arrow_size * math.cos(angle - arrow_angle)
        arrow_y1 = end_y - arrow_size * math.sin(angle - arrow_angle)
        arrow_x2 = end_x - arrow_size * math.cos(angle + arrow_angle)
        arrow_y2 = end_y - arrow_size * math.sin(angle + arrow_angle)
        
        pygame.draw.polygon(self.screen, color, [
            (end_x, end_y),
            (arrow_x1, arrow_y1),
            (arrow_x2, arrow_y2)
        ])
    
    def draw_panel(self):
        """Draw top panel with buttons and statistics"""
        pygame.draw.rect(self.screen, COLOR_PANEL, (0, 0, WINDOW_WIDTH, PANEL_HEIGHT))
        
        # Draw buttons
        for button in self.buttons:
            button.draw(self.screen)
        
        for button in self.mode_buttons:
            button.draw(self.screen)
        
        for button in self.speed_buttons:
            button.draw(self.screen)
        
        # Draw statistics
        stats_x = 850
        font_title = pygame.font.Font(None, 28)
        font_stat = pygame.font.Font(None, 24)
        
        title = font_title.render("Statistics", True, COLOR_TEXT)
        self.screen.blit(title, (stats_x, 20))
        
        stats = [
            f"Phase: {self.current_phase.upper()}",
            f"SCCs Found: {self.num_sccs}",
            f"Nodes: {len(self.nodes)}",
            f"Processed: {self.nodes_processed}",
            f"Time: {self.elapsed_time:.2f}s" if self.elapsed_time > 0 else "Time: 0.00s"
        ]
        
        y_offset = 50
        for stat in stats:
            text = font_stat.render(stat, True, COLOR_TEXT_DIM)
            self.screen.blit(text, (stats_x, y_offset))
            y_offset += 25
    
    def draw_legend(self):
        """Draw legend and instructions"""
        legend_x = 50
        legend_y = WINDOW_HEIGHT - 180
        
        font_title = pygame.font.Font(None, 28)
        font_text = pygame.font.Font(None, 22)
        
        title = font_title.render("Kosaraju's Algorithm", True, COLOR_TEXT)
        self.screen.blit(title, (legend_x, legend_y))
        
        instructions = [
            "1. First DFS: Compute finish times (green when done)",
            "2. Reverse Graph: Transpose all edges",
            "3. Second DFS: Find SCCs in finish time order",
            "4. Each SCC gets a unique color",
            "",
            "Controls:",
            "• Add Edge: Click source, then target node",
            "• Remove Edge: Click source, then target to remove",
            "• Add Node: Creates new node in graph"
        ]
        
        y_offset = legend_y + 35
        for instruction in instructions:
            text = font_text.render(instruction, True, COLOR_TEXT_DIM)
            self.screen.blit(text, (legend_x, y_offset))
            y_offset += 25
    
    def draw_scc_info(self):
        """Draw SCC information"""
        if not self.sccs:
            return
        
        info_x = 850
        info_y = WINDOW_HEIGHT - 250
        
        font_title = pygame.font.Font(None, 28)
        font_text = pygame.font.Font(None, 22)
        
        title = font_title.render("Strongly Connected Components", True, COLOR_TEXT)
        self.screen.blit(title, (info_x, info_y))
        
        y_offset = info_y + 35
        for i, scc in enumerate(self.sccs):
            color = SCC_COLORS[i % len(SCC_COLORS)]
            node_ids = [str(node.node_id) for node in scc]
            text_str = f"SCC {i + 1}: {{{', '.join(node_ids)}}}"
            
            # Draw color indicator
            pygame.draw.circle(self.screen, color, (info_x, y_offset + 10), 8)
            
            # Draw text
            text = font_text.render(text_str, True, COLOR_TEXT_DIM)
            self.screen.blit(text, (info_x + 20, y_offset))
            y_offset += 28
    
    def draw(self):
        """Draw everything"""
        self.screen.fill(COLOR_BG)
        
        # Draw edges first (behind nodes)
        self.draw_edges()
        
        # Draw nodes
        for node in self.nodes:
            node.draw(self.screen)
        
        # Draw UI
        self.draw_panel()
        self.draw_legend()
        self.draw_scc_info()
        
        # Draw title
        title_font = pygame.font.Font(None, 52)
        title = title_font.render("Kosaraju's Algorithm Visualizer", True, COLOR_TEXT)
        title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, PANEL_HEIGHT + 25))
        self.screen.blit(title, title_rect)
    
    def run(self):
        """Main loop"""
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                
                # Handle button events
                if not self.is_running:
                    for button in self.buttons + self.mode_buttons + self.speed_buttons:
                        button.handle_event(event)
                    
                    # Handle mouse clicks on graph
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        self.handle_mouse_click(event.pos)
            
            self.draw()
            pygame.display.flip()
            self.clock.tick(60)
        
        pygame.quit()
        sys.exit()

# Main
if __name__ == "__main__":
    visualizer = KosarajuVisualizer()
    visualizer.run()
