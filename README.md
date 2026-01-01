# 🎯 AlgoVisual - Advanced Algorithm Visualization Suite

A comprehensive collection of interactive algorithm visualizations built with Python and Pygame. This project provides visual, step-by-step demonstrations of pathfinding and graph algorithms with mathematical explanations.

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![Pygame](https://img.shields.io/badge/Pygame-2.5.2-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 📚 Table of Contents

- [Overview](#overview)
- [Algorithms Implemented](#algorithms-implemented)
- [Mathematical Foundations](#mathematical-foundations)
- [Installation](#installation)
- [Usage](#usage)
- [Algorithm Comparisons](#algorithm-comparisons)
- [Features](#features)
- [Screenshots](#screenshots)
- [Contributing](#contributing)
- [License](#license)

---

## 🌟 Overview

AlgoVisual is an educational tool designed to help students, developers, and researchers understand complex algorithms through interactive visualization. Each algorithm is implemented with:

- **Real-time visualization** of algorithm execution
- **Interactive controls** for speed and parameters
- **Statistical tracking** of performance metrics
- **Modern UI design** with intuitive controls
- **Mathematical accuracy** in implementation

---

## 🧮 Algorithms Implemented

### 1. Pathfinding Algorithms

#### 1.1 Dijkstra's Algorithm (`dijkstra.py`)
#### 1.2 A* (A-Star) Algorithm (`AStar.py`)
#### 1.3 D* (D-Star) Algorithm (`DStar.py`)
#### 1.4 IDA* (Iterative Deepening A*) (`IDAStar.py`)
#### 1.5 Theta* Algorithm (`ThetaStar.py`)

### 2. Graph Algorithms

#### 2.1 Kosaraju's Algorithm (`kosaraju.py`)

---

## 📐 Mathematical Foundations

### 1. Dijkstra's Algorithm

**Purpose:** Find the shortest path from a source node to all other nodes in a weighted graph.

**Mathematical Formulation:**

Given a graph G = (V, E) with non-negative edge weights w: E → ℝ⁺, find the shortest path from source s to all vertices v ∈ V.

**Algorithm:**
```
Initialize:
  d[s] = 0                    // Distance to source
  d[v] = ∞ for all v ≠ s     // Distance to other nodes
  Q = V                       // Priority queue of all vertices

While Q is not empty:
  u = extract_min(Q)          // Node with minimum distance
  For each neighbor v of u:
    if d[u] + w(u,v) < d[v]:  // Relaxation step
      d[v] = d[u] + w(u,v)
      parent[v] = u
```

**Time Complexity:** 
- With binary heap: O((V + E) log V)
- With Fibonacci heap: O(E + V log V)

**Space Complexity:** O(V)

**Optimality:** Guarantees shortest path for non-negative weights.

**Key Properties:**
- **Greedy approach:** Always selects the closest unvisited node
- **No heuristic:** Explores uniformly in all directions
- **Complete:** Will find a path if one exists

---

### 2. A* (A-Star) Algorithm

**Purpose:** Find the shortest path using a heuristic function to guide the search.

**Mathematical Formulation:**

For each node n, maintain:
- **g(n):** Actual cost from start to n
- **h(n):** Heuristic estimated cost from n to goal
- **f(n) = g(n) + h(n):** Total estimated cost

**Algorithm:**
```
Initialize:
  g[start] = 0
  h[start] = heuristic(start, goal)
  f[start] = g[start] + h[start]
  openSet = {start}

While openSet is not empty:
  current = node in openSet with lowest f score
  
  if current == goal:
    return reconstruct_path()
  
  openSet.remove(current)
  closedSet.add(current)
  
  For each neighbor of current:
    if neighbor in closedSet:
      continue
    
    tentative_g = g[current] + distance(current, neighbor)
    
    if tentative_g < g[neighbor]:
      parent[neighbor] = current
      g[neighbor] = tentative_g
      h[neighbor] = heuristic(neighbor, goal)
      f[neighbor] = g[neighbor] + h[neighbor]
      
      if neighbor not in openSet:
        openSet.add(neighbor)
```

**Heuristic Functions:**

1. **Manhattan Distance (L₁ norm):**
   ```
   h(n) = |n.x - goal.x| + |n.y - goal.y|
   ```
   - Admissible for 4-directional movement
   - Never overestimates

2. **Euclidean Distance (L₂ norm):**
   ```
   h(n) = √[(n.x - goal.x)² + (n.y - goal.y)²]
   ```
   - Admissible for any movement
   - Straight-line distance

3. **Diagonal Distance (Chebyshev):**
   ```
   h(n) = max(|n.x - goal.x|, |n.y - goal.y|) + (√2 - 1) × min(|n.x - goal.x|, |n.y - goal.y|)
   ```
   - Optimal for 8-directional movement

**Admissibility Condition:**
```
h(n) ≤ h*(n)  ∀n
```
where h*(n) is the true cost from n to goal.

**Consistency (Monotonicity):**
```
h(n) ≤ c(n, n') + h(n')
```
for every edge (n, n') with cost c(n, n').

**Time Complexity:** O(b^d) where b is branching factor, d is depth

**Space Complexity:** O(b^d)

**Optimality:** Optimal if h(n) is admissible and consistent.

---

### 3. D* (D-Star) Algorithm

**Purpose:** Dynamic pathfinding with efficient replanning when the environment changes.

**Mathematical Formulation:**

D* maintains for each node n:
- **h(n):** Cost-to-goal estimate
- **k(n):** Key value for priority queue
- **state(n):** NEW, OPEN, CLOSED, RAISE, or LOWER

**State Transitions:**
```
NEW:    Node never processed
OPEN:   Node in priority queue
CLOSED: Node processed
RAISE:  Cost increased, needs propagation
LOWER:  Cost decreased, needs propagation
```

**Algorithm (Simplified):**
```
Phase 1 - Initial Planning:
  Initialize goal with h = 0
  While start not processed:
    X = node with minimum k value
    Process_State(X)

Phase 2 - Dynamic Replanning:
  When edge cost changes:
    Modify_Cost(edge)
    While affected nodes exist:
      X = node with minimum k value
      Process_State(X)
```

**Process_State Function:**
```
Process_State(X):
  k_old = get_kmin()
  
  if k_old < h(X):  // RAISE state
    For each neighbor Y of X:
      if h(Y) ≤ k_old and h(X) > h(Y) + c(Y,X):
        parent(X) = Y
        h(X) = h(Y) + c(Y,X)
  
  if k_old == h(X):  // LOWER state
    For each neighbor Y of X:
      if Y is NEW or 
         (parent(Y) == X and h(Y) ≠ h(X) + c(X,Y)) or
         (parent(Y) ≠ X and h(Y) > h(X) + c(X,Y)):
        parent(Y) = X
        INSERT(Y, h(X) + c(X,Y))
```

**Time Complexity:** 
- Initial: O(E + V log V)
- Replan: O(E_affected + V_affected log V_affected)

**Space Complexity:** O(V)

**Key Advantage:** Only replans affected portions of the graph.

---

### 4. IDA* (Iterative Deepening A*) Algorithm

**Purpose:** Memory-efficient pathfinding using iterative deepening with A* heuristic.

**Mathematical Formulation:**

IDA* performs depth-first search with an f-cost threshold that increases iteratively.

**Algorithm:**
```
IDA*(start, goal):
  threshold = h(start)
  
  While true:
    result = DFS(start, 0, threshold)
    
    if result == FOUND:
      return path
    
    if result == ∞:
      return NO_PATH
    
    threshold = result  // Next threshold

DFS(node, g, threshold):
  f = g + h(node)
  
  if f > threshold:
    return f  // Exceeded threshold
  
  if node == goal:
    return FOUND
  
  min_threshold = ∞
  
  For each neighbor of node:
    result = DFS(neighbor, g + cost(node, neighbor), threshold)
    
    if result == FOUND:
      return FOUND
    
    if result < min_threshold:
      min_threshold = result
  
  return min_threshold
```

**Threshold Growth:**
```
t₀ = h(start)
t₁ = min{f(n) : f(n) > t₀}
t₂ = min{f(n) : f(n) > t₁}
...
```

**Memory Complexity:** O(d) where d is solution depth
- Only stores current path
- No open/closed lists needed

**Time Complexity:** O(b^d) but with overhead from revisiting nodes

**Node Revisits:**
```
Total nodes expanded ≈ b^d × (number of iterations)
```

**Optimality:** Optimal if h(n) is admissible.

**Key Trade-off:** Trades time (revisiting nodes) for space (no open list).

---

### 5. Theta* Algorithm

**Purpose:** Any-angle pathfinding that produces smoother, more natural paths than grid-based algorithms.

**Mathematical Formulation:**

Theta* extends A* with line-of-sight checks to create any-angle paths.

**Algorithm:**
```
Theta*(start, goal):
  Initialize like A*
  
  While openSet not empty:
    current = node with minimum f score
    
    if current == goal:
      return path
    
    For each neighbor of current:
      if LineOfSight(parent(current), neighbor):
        // Path 2: Direct path from parent
        g_new = g[parent(current)] + distance(parent(current), neighbor)
        
        if g_new < g[neighbor]:
          parent[neighbor] = parent[current]  // Skip current!
          g[neighbor] = g_new
          f[neighbor] = g[neighbor] + h[neighbor]
      else:
        // Path 1: Standard grid path
        g_new = g[current] + distance(current, neighbor)
        
        if g_new < g[neighbor]:
          parent[neighbor] = current
          g[neighbor] = g_new
          f[neighbor] = g[neighbor] + h[neighbor]
```

**Line-of-Sight Check (Bresenham's Algorithm):**
```
LineOfSight(s, s'):
  x₀ = s.x, y₀ = s.y
  x₁ = s'.x, y₁ = s'.y
  
  dx = |x₁ - x₀|
  dy = |y₁ - y₀|
  
  For each point (x, y) on line from (x₀, y₀) to (x₁, y₁):
    if grid[x][y] is blocked:
      return false
  
  return true
```

**Path Cost Calculation:**
```
Euclidean distance: d(s, s') = √[(s.x - s'.x)² + (s.y - s'.y)²]
```

**Key Difference from A*:**
- A* parent: Always the previous node in grid
- Theta* parent: Can be any ancestor with clear line-of-sight

**Path Smoothness:**
```
Grid-based turns: O(n) where n is path length
Any-angle turns: O(k) where k << n (only at obstacles)
```

**Time Complexity:** O(b^d × L) where L is average LOS check cost

**Space Complexity:** O(b^d) (same as A*)

**Optimality:** Optimal in continuous space, near-optimal in grid space.

---

### 6. Kosaraju's Algorithm

**Purpose:** Find all Strongly Connected Components (SCCs) in a directed graph.

**Mathematical Definition:**

A **Strongly Connected Component** is a maximal set of vertices C ⊆ V such that for every pair of vertices u, v ∈ C, there exists a path from u to v and from v to u.

**Mathematical Formulation:**

Given directed graph G = (V, E), find partition of V into SCCs.

**Algorithm:**
```
Kosaraju(G):
  // Phase 1: Compute finish times
  Stack S = ∅
  For each vertex v ∈ V:
    if v not visited:
      DFS1(v, S)
  
  // Phase 2: Find SCCs in reversed graph
  Compute G^T (transpose of G)
  SCCs = []
  
  While S not empty:
    v = S.pop()
    if v not visited in G^T:
      SCC = ∅
      DFS2(v, SCC, G^T)
      SCCs.append(SCC)
  
  return SCCs

DFS1(v, S):
  visited[v] = true
  For each edge (v, u) ∈ E:
    if not visited[u]:
      DFS1(u, S)
  S.push(v)  // Add to stack when finished

DFS2(v, SCC, G^T):
  visited[v] = true
  SCC.add(v)
  For each edge (u, v) ∈ E^T:  // Reversed edges
    if not visited[u]:
      DFS2(u, SCC, G^T)
```

**Graph Transpose:**
```
G^T = (V, E^T) where E^T = {(v, u) : (u, v) ∈ E}
```

**Finish Time Ordering:**
```
For vertices u, v in different SCCs:
  If there's a path from SCC(u) to SCC(v),
  then finish_time(u) > finish_time(v)
```

**Time Complexity:** O(V + E)
- First DFS: O(V + E)
- Transpose: O(V + E)
- Second DFS: O(V + E)
- Total: O(V + E)

**Space Complexity:** O(V + E)

**Correctness Proof:**

1. **Lemma 1:** If there's a path from u to v, then finish_time(u) > finish_time(v) or they're in the same SCC.

2. **Lemma 2:** The vertex with the highest finish time in an SCC can reach all other vertices in that SCC.

3. **Theorem:** Processing vertices in decreasing finish time order on G^T identifies exactly the SCCs.

**SCC Properties:**
```
1. Reflexive: v → v (every vertex reaches itself)
2. Symmetric: u → v ⟹ v → u (in same SCC)
3. Transitive: u → v and v → w ⟹ u → w (in same SCC)
```

**Applications:**
- Social network analysis (communities)
- Web graph analysis (link structures)
- Compiler optimization (dependency analysis)
- Circuit design (component identification)

---

## 🔧 Installation

### Prerequisites

- Python 3.11 or higher
- pip (Python package manager)

### Install Dependencies

```bash
# Clone the repository
git clone https://github.com/yourusername/AlgoVisual.git
cd AlgoVisual

# Install required packages
pip install pygame numpy
```

### Verify Installation

```bash
python --version  # Should be 3.11+
pip list | grep pygame  # Should show pygame 2.5.2+
```

---

## 🚀 Usage

### Running Individual Algorithms

```bash
# Dijkstra's Algorithm
python dijkstra.py

# A* Algorithm
python AStar.py

# D* Algorithm
python DStar.py

# IDA* Algorithm
python IDAStar.py

# Theta* Algorithm
python ThetaStar.py

# Kosaraju's Algorithm
python kosaraju.py
```

### Basic Controls

**All Pathfinding Algorithms:**
- **Left Click:** Place/remove walls (Wall mode)
- **Drag:** Draw multiple walls
- **Start Button:** Run the algorithm
- **Reset:** Clear path but keep obstacles
- **Clear All:** Reset everything
- **Speed Controls:** Adjust visualization speed (Slow/Medium/Fast/Instant)

**Mode Selection:**
- **Wall Mode:** Add/remove obstacles
- **Start Mode:** Set starting position
- **End Mode:** Set goal position
- **Weight Mode:** Add weighted terrain (cost 1-5)

**Kosaraju Specific:**
- **Add Edge:** Click source node, then target node
- **Remove Edge:** Same as add edge, but removes
- **Add Node:** Create new graph node
- **Random Graph:** Generate random directed graph

---

## 📊 Algorithm Comparisons

### Performance Comparison

| Algorithm | Time Complexity | Space Complexity | Path Type | Optimality | Best Use Case |
|-----------|----------------|------------------|-----------|------------|---------------|
| **Dijkstra** | O((V+E) log V) | O(V) | Grid | Optimal | Guaranteed shortest path |
| **A*** | O(b^d) | O(b^d) | Grid | Optimal* | Fast pathfinding |
| **D*** | O(E + V log V) | O(V) | Grid | Optimal | Dynamic environments |
| **IDA*** | O(b^d) | O(d) | Grid | Optimal* | Memory-constrained |
| **Theta*** | O(b^d × L) | O(b^d) | Any-angle | Near-optimal | Smooth paths |
| **Kosaraju** | O(V + E) | O(V + E) | Graph | N/A | SCC detection |

*Optimal if heuristic is admissible

### When to Use Each Algorithm

**Dijkstra:**
- ✅ Need guaranteed shortest path
- ✅ No good heuristic available
- ✅ Small to medium graphs
- ❌ Large graphs (too slow)

**A*:**
- ✅ Good heuristic available
- ✅ Need fast pathfinding
- ✅ Static environment
- ❌ Memory-constrained systems

**D*:**
- ✅ Dynamic obstacles
- ✅ Robot navigation
- ✅ Real-time replanning needed
- ❌ Static environments (overkill)

**IDA*:**
- ✅ Very limited memory
- ✅ Deep search spaces
- ✅ Optimal solution required
- ❌ Time-critical applications

**Theta*:**
- ✅ Need smooth, natural paths
- ✅ Robotics applications
- ✅ Game AI movement
- ❌ Pure grid-based movement

**Kosaraju:**
- ✅ Directed graph analysis
- ✅ Finding communities/clusters
- ✅ Dependency analysis
- ❌ Undirected graphs

---

## ✨ Features

### Visual Features
- 🎨 **Modern UI Design** with dark theme
- 🌈 **Color-coded visualization** for different states
- 📊 **Real-time statistics** display
- 🎬 **Smooth animations** for algorithm steps
- 📈 **Path visualization** with cost information

### Interactive Features
- 🖱️ **Click and drag** to create obstacles
- ⚡ **Speed control** for visualization
- 🔄 **Reset and clear** functions
- 🎯 **Multiple editing modes**
- 🎲 **Random graph generation** (Kosaraju)

### Educational Features
- 📚 **Detailed legends** explaining colors
- 📝 **Step-by-step instructions**
- 🔢 **Performance metrics** tracking
- 💡 **Algorithm-specific information**
- 🎓 **Mathematical accuracy**

---

## 🎯 Key Concepts

### Heuristic Functions

**Admissibility:**
A heuristic h(n) is admissible if it never overestimates the true cost:
```
h(n) ≤ h*(n)  ∀n
```

**Consistency (Monotonicity):**
A heuristic is consistent if:
```
h(n) ≤ c(n, n') + h(n')
```
for every edge (n, n').

### Path Optimality

**Grid-based Optimal:**
- Dijkstra: Always optimal
- A*: Optimal if h is admissible
- IDA*: Optimal if h is admissible

**Any-angle Near-optimal:**
- Theta*: Optimal in continuous space, near-optimal in discretized grid

### Complexity Analysis

**Time Complexity Factors:**
- V: Number of vertices
- E: Number of edges
- b: Branching factor
- d: Solution depth
- L: Line-of-sight check cost

**Space Complexity Factors:**
- Open list size
- Closed list size
- Path storage
- Graph representation

---

## 🎓 Learning Outcomes

After using AlgoVisual, you will understand:

1. **Pathfinding Fundamentals**
   - Graph representation
   - Search strategies (BFS, DFS, Best-First)
   - Heuristic functions
   - Path reconstruction

2. **Algorithm Trade-offs**
   - Time vs Space complexity
   - Optimality vs Speed
   - Grid-based vs Any-angle paths
   - Static vs Dynamic planning

3. **Advanced Concepts**
   - Line-of-sight algorithms
   - Iterative deepening
   - Dynamic replanning
   - Strongly connected components

4. **Practical Applications**
   - Robot navigation
   - Game AI
   - Network analysis
   - Route planning

---

## 📸 Screenshots

*(Add screenshots of each algorithm here)*

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

### Areas for Contribution
- Additional algorithms (BFS, DFS, Bellman-Ford, etc.)
- Performance optimizations
- UI improvements
- Documentation enhancements
- Bug fixes

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 🙏 Acknowledgments

- Pygame community for the excellent game development library
- Algorithm researchers and educators
- Open source contributors

---

## 📚 References

### Academic Papers
1. Hart, P. E., Nilsson, N. J., & Raphael, B. (1968). "A Formal Basis for the Heuristic Determination of Minimum Cost Paths"
2. Stentz, A. (1994). "Optimal and Efficient Path Planning for Partially-Known Environments"
3. Korf, R. E. (1985). "Depth-First Iterative-Deepening: An Optimal Admissible Tree Search"
4. Nash, A., et al. (2007). "Theta*: Any-Angle Path Planning on Grids"
5. Kosaraju, S. R. (1978). "Strong Components and Computational Complexity"

### Books
- "Artificial Intelligence: A Modern Approach" by Russell & Norvig
- "Introduction to Algorithms" by Cormen, Leiserson, Rivest & Stein
- "Algorithm Design" by Kleinberg & Tardos

### Online Resources
- [Wikipedia - Pathfinding](https://en.wikipedia.org/wiki/Pathfinding)
- [Red Blob Games - A* Tutorial](https://www.redblobgames.com/pathfinding/a-star/)
- [GeeksforGeeks - Graph Algorithms](https://www.geeksforgeeks.org/graph-data-structure-and-algorithms/)

---

## 📧 Contact

For questions, suggestions, or issues, please open an issue on GitHub.

---

**Made with ❤️ for algorithm education and visualization**
