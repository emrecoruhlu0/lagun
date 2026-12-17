import numpy as np
import random
import config

class EvolvableBrain:
    rounds = 3  # synchronous updates per decision, reset activations on each call
    _gpu_available = None
    _device = None
    
    @classmethod
    def _init_gpu(cls):
        """Initialize GPU if available"""
        if cls._gpu_available is None:
            if config.USE_GPU:
                try:
                    import torch
                    cls._gpu_available = torch.cuda.is_available()
                    if cls._gpu_available:
                        cls._device = torch.device('cuda')
                except ImportError:
                    cls._gpu_available = False
            else:
                cls._gpu_available = False
        return cls._gpu_available
    def __init__(self, input_size=None, output_size=None):
        if input_size:
            # Init random simple structure
            self.input_size = input_size
            self.output_size = output_size
            self.nodes = list(range(input_size + output_size)) # 0..in-1 are inputs, in..in+out-1 are outputs
            
            # Connections: (in_node, out_node) -> weight
            self.connections = {} 
            
            # Sparse initial connections
            for out_node in range(input_size, input_size + output_size):
                for in_node in range(input_size):
                    if random.random() < 0.5:
                        self.connections[(in_node, out_node)] = random.uniform(-1, 1)
        else:
            # Copy constructor helper
            self.input_size = 0
            self.output_size = 0
            self.nodes = []
            self.connections = {}

    def compile_edges(self):
        """Compile immutable match genomes. Copies start without this cache."""
        edges = list(self.connections)
        self._edges = (np.array([i for i,j in edges],dtype=np.intp),
                       np.array([j for i,j in edges],dtype=np.intp),
                       np.array(list(self.connections.values()),dtype=float),
                       max(self.nodes)+1)

    def forward(self, inputs):
        if getattr(self, '_edges', None) is not None:
            src, dst, weights, size = self._edges
            n = self.input_size
            values = np.zeros(size)
            values[:n] = inputs
            for _ in range(self.rounds):
                total = np.bincount(dst, weights=values[src]*weights, minlength=size)
                values[n:] = np.tanh(total[n:].astype(float, copy=False))
            return values[n:n+self.output_size].tolist()

        # 1. Reset node values
        # Initialize with 0
        node_values = {n: 0.0 for n in self.nodes}
        
        # 2. Set Input values
        # Inputs are guaranteed to match config input size
        # Safety check length
        limit = min(len(inputs), self.input_size)
        for i in range(limit):
            if inputs[i] is None:
                raise ValueError(f"Input {i} is None! Full inputs: {inputs}")
            node_values[i] = inputs[i]
                
        # 3. Propagate (Strict Feed Forward approximation by iteration)
        # We loop a few times to let signals propagate through hidden layers
        # For a DAG, topological sort is best, but for arbitrary mutation (cycles possible), fixed steps suffice.
        
        # 3. Propagate
        steps = self.rounds
        temp_values = node_values.copy()
        
        for _ in range(steps): 
            for n in self.nodes:
                if n >= self.input_size:
                    temp_values[n] = 0.0
            
            for (source, target), weight in self.connections.items():
                if weight is None:
                    raise ValueError(f"Weight is None for connection {source}->{target}")
                    
                val = node_values.get(source, 0.0)
                if val is None:
                    # Critical debug
                    raise ValueError(f"Node {source} has None value! Inputs logic? Source in nodes: {source in self.nodes}")
                
                temp_values[target] += val * weight
                
            # Apply activation to updated nodes and store
            for n in self.nodes:
                if n >= self.input_size:
                    temp_values[n] = np.tanh(temp_values[n])
            
            node_values = temp_values.copy()
            
        # Get Outputs
        # Outputs are the nodes range [input_size : input_size+output_size]
        outs = []
        start_out = self.input_size
        for i in range(self.output_size):
            nid = start_out + i
            val = node_values.get(nid, 0.0)
            outs.append(val)
            
        return outs
    
    @staticmethod
    def forward_batch_gpu(brains, inputs_batch):
        """
        GPU-accelerated batch forward pass for multiple brains.
        Groups brains by structure for efficient batching.
        
        Args:
            brains: List of EvolvableBrain objects
            inputs_batch: numpy array of shape (N, input_size)
        Returns:
            numpy array of shape (N, output_size)
        """
        if not brains or len(brains) == 0:
            return np.array([])
        
        # Check GPU availability
        if any(b.rounds!=3 for b in brains) or not EvolvableBrain._init_gpu():
            # Fallback to CPU batch processing
            return np.array([brain.forward(inp) for brain, inp in zip(brains, inputs_batch)])
        
        import torch
        device = EvolvableBrain._device
        n_batch = len(brains)
        
        # Group brains by structure (same nodes and connections)
        # For now, process all together if they have same input/output size
        # Otherwise fall back to individual processing
        template = brains[0]
        same_structure = all(
            b.input_size == template.input_size and 
            b.output_size == template.output_size and
            len(b.nodes) == len(template.nodes) and
            len(b.connections) == len(template.connections)
            for b in brains
        )
        
        if not same_structure:
            # Heterogeneous brains - fallback to individual processing
            # Still faster than pure Python loop due to vectorized operations
            return np.array([brain.forward(inp) for brain, inp in zip(brains, inputs_batch)])
        
        # Convert inputs to tensor
        inputs_tensor = torch.from_numpy(inputs_batch).float().to(device)  # (N, input_size)
        
        # Build connection matrix on GPU
        max_node = max(template.nodes) if template.nodes else 0
        n_nodes = max_node + 1
        
        # Build weight matrix: W[i,j] = weight from node i to node j
        weight_matrix = torch.zeros((n_nodes, n_nodes), device=device)
        for (source, target), weight in template.connections.items():
            weight_matrix[source, target] = weight
        
        # Forward pass
        node_values = torch.zeros((n_batch, n_nodes), device=device)
        
        # Set inputs
        node_values[:, :template.input_size] = inputs_tensor
        
        # Propagate
        steps = 3
        for _ in range(steps):
            # Reset non-input nodes
            node_values[:, template.input_size:] = 0.0
            
            # Matrix multiplication: (N, nodes) @ (nodes, nodes) -> (N, nodes)
            node_values = torch.matmul(node_values, weight_matrix)
            
            # Apply activation to non-input nodes
            node_values[:, template.input_size:] = torch.tanh(node_values[:, template.input_size:])
        
        # Extract outputs
        output_start = template.input_size
        output_end = template.input_size + template.output_size
        outputs = node_values[:, output_start:output_end]
        
        return outputs.cpu().numpy()

    def copy(self):
        new_brain = EvolvableBrain()
        new_brain.rounds = self.rounds
        new_brain.input_size = self.input_size
        new_brain.output_size = self.output_size
        new_brain.nodes = list(self.nodes)[:]
        new_brain.connections = self.connections.copy()
        return new_brain

    def mutate(self, rate=None, sigma=0.1):
        """
        Mutate the brain structure and weights.
        rate: Scaling factor for mutation probabilities (default: config values if None/1.0)
        sigma: Standard deviation for weight changes
        """
        self._edges = None
        if rate is None:
            rate = 1.0 # Multiplier
            
        # 1. Modify Weights
        # Base prob * rate? Or uses 'rate' as the prob? 
        # Usually mutation_rate in config is the baseline. 
        # In agents.py, mutation_rate is ~0.1.
        # So we should use rate directly?
        # NO, rate in Agents is "Mutation Rate" gene.
        # Let's say we treat rate as a probability multiplier.
        
        # Actually, standard NEAT uses fixed probabilities.
        # But for 'Meta Evolution', we want an encoded rate to control HOW OFTEN changes happen.
        # Let's multiply config probs by (rate / config.MUTATION_RATE) ?
        # Or simpler:
        # Just use valid probabilities derived from config * rate.
        
        # Let's treat 'rate' as a multiplier relative to 1.0 being "Standard Config Rate"?
        # Caller passes 'self.mutation_rate'. Default 0.1.
        # If I pass 0.5 (5x higher), I want 5x more mutations?
        # Config has separate rates for AddNode(0.2), AddConn(0.3).
        # Let's scale them by (rate / 0.1).
        
        scale = rate / 0.1 # Normalize against baseline
        
        # 1. Modify Weights
        if random.random() < config.MUTATE_WEIGHT * scale:
             # Which weights? All? NEAT usually mutates ALL weights with probability...
             # Here we iterate all? No, usually iterate all and chance to change each.
            for key in self.connections:
                if random.random() < 0.5: # 50% of weights if this mutation triggers?
                    pass
        
        # Re-implementation: Iterate connections and Mutate based on rate?
        for key in self.connections:
             if random.random() < (config.MUTATE_WEIGHT * scale):
                self.connections[key] += random.gauss(0, sigma)
                self.connections[key] = max(-5, min(5, self.connections[key]))

        # 2. Add Connection
        if random.random() < (config.MUTATE_ADD_CONN * scale):
            if len(self.nodes) > 1:
                n1 = random.choice(self.nodes)
                n2 = random.choice(self.nodes)
                if n2 >= self.input_size and n1 != n2:
                    if (n1, n2) not in self.connections:
                        self.connections[(n1, n2)] = random.uniform(-1, 1)

        # 3. Remove Connection
        if random.random() < (config.MUTATE_REMOVE_CONN * scale):
            if self.connections:
                keys = list(self.connections.keys())
                if keys:
                    del self.connections[random.choice(keys)]

        # 4. Add Node (Split connection)
        if random.random() < (config.MUTATE_ADD_NODE * scale):
            if self.connections:
                keys = list(self.connections.keys())
                conn_key = random.choice(keys)
                n1, n2 = conn_key
                w = self.connections[conn_key]
                del self.connections[conn_key]
                
                new_node_id = max(self.nodes) + 1
                self.nodes.append(new_node_id)
                self.connections[(n1, new_node_id)] = 1.0
                self.connections[(new_node_id, n2)] = w
            else:
                 # Fallback for empty brain
                 if self.input_size > 0 and self.output_size > 0:
                    i = random.choice(range(self.input_size))
                    o = random.choice(range(self.input_size, self.input_size+self.output_size))
                    new_node_id = max(self.nodes) + 1 if self.nodes else self.input_size + self.output_size
                    self.nodes.append(new_node_id)
                    self.connections[(i, new_node_id)] = random.uniform(-1, 1)
                    self.connections[(new_node_id, o)] = random.uniform(-1, 1)

        # 5. Remove Node
        if random.random() < config.MUTATE_REMOVE_NODE:
            # Only remove hidden nodes
            inputs = list(range(self.input_size))
            outputs = list(range(self.input_size, self.input_size + self.output_size))
            hidden_nodes = [n for n in self.nodes if n not in inputs and n not in outputs]
            
            if hidden_nodes:
                node_to_remove = random.choice(hidden_nodes)
                self.nodes.remove(node_to_remove)
                
                # Remove associated connections
                to_delete = []
                for k in self.connections:
                    if k[0] == node_to_remove or k[1] == node_to_remove:
                        to_delete.append(k)
                for k in to_delete:
                    del self.connections[k]
