import math
import heapq

class Node:
    def __init__(self, symbol, probability, left=None, right=None):
        self.symbol = symbol
        self.probability = probability
        self.left = left
        self.right = right
        self.code = ""

    def __lt__(self, other):
        return self.probability < other.probability

def calculate_entropy(probabilities):
    entropy = 0
    for p in probabilities:
        if p > 0:
            entropy -= p * math.log2(p)
    return entropy

def calculate_avg_length(probabilities, codes):
    avg_length = 0
    for p, code in zip(probabilities, codes):
        avg_length += p * len(code)
    return avg_length

def calculate_efficiency(entropy, avg_length):
    if avg_length == 0:
        return 0
    return (entropy / avg_length) * 100

def get_huffman_coding(data):
    """
    data: list of (symbol, probability)
    returns: (root_node, codes_dict)
    """
    if not data:
        return None, {}
    
    heap = [Node(symbol, prob) for symbol, prob in data]
    heapq.heapify(heap)
    
    while len(heap) > 1:
        left = heapq.heappop(heap)
        right = heapq.heappop(heap)
        
        parent = Node(None, left.probability + right.probability, left, right)
        heapq.heappush(heap, parent)
    
    root = heap[0]
    codes = {}
    
    def assign_codes(node, current_code):
        if node is None:
            return
        node.code = current_code
        if node.symbol is not None:
            codes[node.symbol] = current_code
        assign_codes(node.left, current_code + "0")
        assign_codes(node.right, current_code + "1")
        
    assign_codes(root, "")
    return root, codes

def get_shannon_fano_coding(data):
    """
    data: list of (symbol, probability)
    returns: (root_node, codes_dict)
    """
    if not data:
        return None, {}
    
    # Sort by probability descending
    sorted_data = sorted(data, key=lambda x: x[1], reverse=True)
    
    codes = {}
    
    def build_tree(items):
        if not items:
            return None
        if len(items) == 1:
            node = Node(items[0][0], items[0][1])
            return node
        
        # Find split point
        total = sum(item[1] for item in items)
        prefix_sum = 0
        split_idx = 1
        min_diff = float('inf')
        
        for i in range(len(items)):
            prefix_sum += items[i][1]
            diff = abs((total - prefix_sum) - prefix_sum)
            if diff < min_diff:
                min_diff = diff
                split_idx = i + 1
            else:
                # If diff starts increasing, we found the best split
                break
        
        left_items = items[:split_idx]
        right_items = items[split_idx:]
        
        node = Node(None, total)
        node.left = build_tree(left_items)
        node.right = build_tree(right_items)
        return node

    root = build_tree(sorted_data)
    
    def assign_codes(node, current_code):
        if node is None:
            return
        node.code = current_code
        if node.symbol is not None:
            codes[node.symbol] = current_code
        assign_codes(node.left, current_code + "0")
        assign_codes(node.right, current_code + "1")
        
    assign_codes(root, "")
    return root, codes
