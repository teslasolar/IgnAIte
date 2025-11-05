"""
Cube Module - 9-node cube units for distributed processing
Each cube has 8 corner vertices plus 1 center node
"""

# Import other modules
import femtollm


# 9 vertex positions
VERTICES = ['NEU', 'NED', 'NWU', 'NWD', 'SEU', 'SED', 'SWU', 'SWD', 'CTR']

# Vertex coordinates in 3D space (normalized -1 to 1)
VERTEX_COORDS = {
    'NEU': (1, 1, 1),    # North-East-Up
    'NED': (1, 1, -1),   # North-East-Down
    'NWU': (-1, 1, 1),   # North-West-Up
    'NWD': (-1, 1, -1),  # North-West-Down
    'SEU': (1, -1, 1),   # South-East-Up
    'SED': (1, -1, -1),  # South-East-Down
    'SWU': (-1, -1, 1),  # South-West-Up
    'SWD': (-1, -1, -1), # South-West-Down
    'CTR': (0, 0, 0)     # Center
}


class Cube:
    """9-node cube unit for distributed AI processing"""

    def __init__(self, cube_id, tag_provider="default"):
        """
        Initialize Cube

        Args:
            cube_id: Unique cube identifier
            tag_provider: Tag provider name
        """
        self.cube_id = cube_id
        self.tag_provider = tag_provider
        self.base_path = "KONOMI/Cubes/C%d" % cube_id
        self.vertices = {}
        self.llm = femtollm.get_femtollm()

    def _get_vertex_path(self, vertex):
        """Get tag path for vertex"""
        return "[%s]%s/V%s" % (self.tag_provider, self.base_path, vertex)

    def _get_processing_path(self):
        """Get processing flag path"""
        return "[%s]%s/Processing" % (self.tag_provider, self.base_path)

    def _get_status_path(self):
        """Get status path"""
        return "[%s]%s/Status" % (self.tag_provider, self.base_path)

    def create(self):
        """
        Create cube tags in Ignition

        Returns:
            bool: Success status
        """
        try:
            paths = []
            values = []

            # Create vertex tags
            for vertex in VERTICES:
                paths.append(self._get_vertex_path(vertex))
                values.append(None)

            # Create processing flag
            paths.append(self._get_processing_path())
            values.append(False)

            # Create status
            paths.append(self._get_status_path())
            values.append("idle")

            # Write all tags
            system.tag.writeBlocking(paths, values)
            return True

        except Exception as e:
            print("Cube.create error: %s" % str(e))
            return False

    def set_vertex(self, vertex, value):
        """
        Set value at vertex

        Args:
            vertex: Vertex name (e.g., 'NEU', 'CTR')
            value: Value to set

        Returns:
            bool: Success status
        """
        if vertex not in VERTICES:
            return False

        try:
            path = self._get_vertex_path(vertex)
            system.tag.writeBlocking([path], [value])
            self.vertices[vertex] = value
            return True
        except:
            return False

    def get_vertex(self, vertex):
        """
        Get value at vertex

        Args:
            vertex: Vertex name

        Returns:
            Value at vertex or None
        """
        if vertex not in VERTICES:
            return None

        try:
            path = self._get_vertex_path(vertex)
            qv = system.tag.readBlocking([path])[0]
            if qv.quality.isGood():
                return qv.value
        except:
            pass

        return None

    def get_all_vertices(self):
        """
        Get all vertex values

        Returns:
            Dict of {vertex: value}
        """
        paths = [self._get_vertex_path(v) for v in VERTICES]

        try:
            qvs = system.tag.readBlocking(paths)
            result = {}
            for i, vertex in enumerate(VERTICES):
                if qvs[i].quality.isGood():
                    result[vertex] = qvs[i].value
            return result
        except:
            return {}

    def set_processing(self, is_processing):
        """Set processing flag"""
        try:
            path = self._get_processing_path()
            system.tag.writeBlocking([path], [is_processing])
            return True
        except:
            return False

    def is_processing(self):
        """Check if cube is processing"""
        try:
            path = self._get_processing_path()
            qv = system.tag.readBlocking([path])[0]
            if qv.quality.isGood():
                return qv.value
        except:
            pass
        return False

    def set_status(self, status):
        """Set cube status"""
        try:
            path = self._get_status_path()
            system.tag.writeBlocking([path], [status])
            return True
        except:
            return False

    def proc(self, vertex, text):
        """
        Process text at vertex using LLM

        Args:
            vertex: Vertex to process
            text: Input text

        Returns:
            Processing result
        """
        if vertex not in VERTICES:
            return {"error": "Invalid vertex"}

        try:
            # Set processing flag
            self.set_processing(True)
            self.set_status("processing")

            # Process with LLM
            result = self.llm._run(text)

            # Store result at vertex
            self.set_vertex(vertex, result)

            # Clear processing flag
            self.set_processing(False)
            self.set_status("idle")

            return {
                "cube_id": self.cube_id,
                "vertex": vertex,
                "result": result,
                "success": True
            }

        except Exception as e:
            self.set_processing(False)
            self.set_status("error")
            return {
                "cube_id": self.cube_id,
                "vertex": vertex,
                "error": str(e),
                "success": False
            }

    def proc_async(self, vertex, text):
        """
        Process text asynchronously

        Args:
            vertex: Vertex to process
            text: Input text

        Returns:
            Future for async result
        """
        def _run():
            return self.proc(vertex, text)

        return system.util.invokeAsynchronous(_run)

    def proc_all_vertices(self, text):
        """
        Process same text at all vertices

        Args:
            text: Input text

        Returns:
            Dict of {vertex: result}
        """
        results = {}
        for vertex in VERTICES:
            result = self.proc(vertex, text)
            results[vertex] = result

        return results

    def get_neighbors(self, vertex):
        """
        Get neighboring vertices

        Args:
            vertex: Source vertex

        Returns:
            List of neighboring vertices
        """
        if vertex == 'CTR':
            # Center connects to all corners
            return [v for v in VERTICES if v != 'CTR']

        # Corner vertices
        neighbors = ['CTR']  # All corners connect to center

        # Add adjacent corners (share edge)
        x, y, z = VERTEX_COORDS[vertex]
        for other_vertex in VERTICES:
            if other_vertex == vertex or other_vertex == 'CTR':
                continue

            ox, oy, oz = VERTEX_COORDS[other_vertex]

            # Count matching coordinates (adjacent = 2 matches)
            matches = sum([x == ox, y == oy, z == oz])
            if matches == 2:
                neighbors.append(other_vertex)

        return neighbors

    def propagate(self, source_vertex, hops=1):
        """
        Propagate processing from source vertex

        Args:
            source_vertex: Starting vertex
            hops: Number of propagation hops

        Returns:
            Vertices reached
        """
        if source_vertex not in VERTICES:
            return []

        reached = {source_vertex}
        current_wave = [source_vertex]

        for _ in range(hops):
            next_wave = []
            for vertex in current_wave:
                neighbors = self.get_neighbors(vertex)
                for neighbor in neighbors:
                    if neighbor not in reached:
                        reached.add(neighbor)
                        next_wave.append(neighbor)

            current_wave = next_wave
            if not current_wave:
                break

        return list(reached)

    def get_stats(self):
        """Get cube statistics"""
        vertices = self.get_all_vertices()
        return {
            "cube_id": self.cube_id,
            "vertices": len(vertices),
            "processing": self.is_processing(),
            "status": self.get_vertex("CTR")
        }


# Cube registry
_cube_registry = {}


def get_cube(cube_id):
    """
    Get or create cube instance

    Args:
        cube_id: Cube identifier

    Returns:
        Cube instance
    """
    global _cube_registry
    if cube_id not in _cube_registry:
        _cube_registry[cube_id] = Cube(cube_id)
    return _cube_registry[cube_id]


def create(cube_id):
    """
    Create cube tags

    Args:
        cube_id: Cube identifier

    Returns:
        Success status
    """
    cube = get_cube(cube_id)
    return cube.create()


def proc(cube_id, vertex, text):
    """
    Process text at cube vertex

    Args:
        cube_id: Cube identifier
        vertex: Vertex name
        text: Input text

    Returns:
        Processing result
    """
    cube = get_cube(cube_id)
    return cube.proc(vertex, text)
