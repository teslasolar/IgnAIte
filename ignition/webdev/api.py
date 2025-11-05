"""
KONOMI REST API - WebDev Module
Provides HTTP endpoints for cube operations and array management

Endpoints:
    GET  /main/system/webdev/api - Get system status
    POST /main/system/webdev/api - Execute operations
"""

# Import KONOMI modules (these should be in project.scripts)
try:
    import cube
    import blockarray
    import evgpu
    import femtollm
except:
    # Fallback for testing
    pass


def doGet(request, session):
    """
    Handle GET requests - return system status

    Args:
        request: HTTP request object
        session: Session object

    Returns:
        Response dict
    """
    try:
        # Read system status
        status_path = "[default]KONOMI/Sys/Status"
        uptime_path = "[default]KONOMI/Sys/Uptime"

        qv_status = system.tag.readBlocking([status_path])[0]
        qv_uptime = system.tag.readBlocking([uptime_path])[0]

        status = qv_status.value if qv_status.quality.isGood() else "unknown"
        uptime = qv_uptime.value if qv_uptime.quality.isGood() else 0

        # Get component stats
        stats = {
            "status": status,
            "uptime": uptime,
            "timestamp": str(system.date.now()),
            "version": "KONOMI-8.3"
        }

        # Try to get module stats
        try:
            stats["evgpu"] = evgpu.get_evgpu().get_stats()
        except:
            stats["evgpu"] = {"status": "not_initialized"}

        try:
            stats["blockarray"] = blockarray.get_blockarray().get_stats()
        except:
            stats["blockarray"] = {"status": "not_initialized"}

        try:
            stats["femtollm"] = femtollm.get_femtollm().get_stats()
        except:
            stats["femtollm"] = {"status": "not_initialized"}

        return {
            "success": True,
            "data": stats
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


def doPost(request, session):
    """
    Handle POST requests - execute operations

    Args:
        request: HTTP request object
        session: Session object

    Returns:
        Response dict
    """
    try:
        # Parse request body
        body = system.util.jsonDecode(request['postData'])
        action = body.get('action')

        if not action:
            return {"success": False, "error": "Missing 'action' field"}

        # Route to appropriate handler
        if action == 'create':
            return create_array(body)
        elif action == 'create_cube':
            return create_cube_handler(body)
        elif action == 'set':
            return set_val(body)
        elif action == 'get':
            return get_val(body)
        elif action == 'proc':
            return proc_cube(body)
        elif action == 'proc_async':
            return proc_cube_async(body)
        elif action == 'matmul':
            return matmul_handler(body)
        elif action == 'encode':
            return encode_handler(body)
        elif action == 'status':
            return get_status(body)
        else:
            return {"success": False, "error": "Unknown action: %s" % action}

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


def create_array(body):
    """
    Create BlockArray with specified size

    Body params:
        size: [x, y, z] dimensions

    Returns:
        Response dict
    """
    try:
        size = body.get('size', [10, 10, 10])

        if len(size) != 3:
            return {"success": False, "error": "Size must be [x, y, z]"}

        x_size, y_size, z_size = size

        # Initialize array region
        ba = blockarray.get_blockarray()
        count = ba.set_region((0, x_size - 1), (0, y_size - 1), (0, z_size - 1), 0)

        return {
            "success": True,
            "data": {
                "size": size,
                "cells_created": count,
                "total_volume": x_size * y_size * z_size
            }
        }

    except Exception as e:
        return {"success": False, "error": str(e)}


def create_cube_handler(body):
    """
    Create cube with tags

    Body params:
        id: Cube ID
        count: Number of cubes to create (optional)

    Returns:
        Response dict
    """
    try:
        cube_id = body.get('id')
        count = body.get('count', 1)

        if cube_id is not None:
            # Create single cube
            success = cube.create(cube_id)
            return {
                "success": success,
                "data": {"cube_id": cube_id}
            }
        else:
            # Create multiple cubes
            results = []
            for i in range(count):
                success = cube.create(i)
                results.append({"id": i, "success": success})

            return {
                "success": True,
                "data": {
                    "cubes_created": count,
                    "results": results
                }
            }

    except Exception as e:
        return {"success": False, "error": str(e)}


def set_val(body):
    """
    Set value in BlockArray

    Body params:
        x, y, z: Coordinates
        value: Value to set

    Returns:
        Response dict
    """
    try:
        x = body.get('x')
        y = body.get('y')
        z = body.get('z')
        value = body.get('value')

        if None in [x, y, z, value]:
            return {"success": False, "error": "Missing required params: x, y, z, value"}

        ba = blockarray.get_blockarray()
        success = ba.set(x, y, z, value)

        return {
            "success": success,
            "data": {"x": x, "y": y, "z": z, "value": value}
        }

    except Exception as e:
        return {"success": False, "error": str(e)}


def get_val(body):
    """
    Get value from BlockArray

    Body params:
        x, y, z: Coordinates

    Returns:
        Response dict
    """
    try:
        x = body.get('x')
        y = body.get('y')
        z = body.get('z')

        if None in [x, y, z]:
            return {"success": False, "error": "Missing required params: x, y, z"}

        ba = blockarray.get_blockarray()
        value = ba.get(x, y, z)

        return {
            "success": True,
            "data": {"x": x, "y": y, "z": z, "value": value}
        }

    except Exception as e:
        return {"success": False, "error": str(e)}


def proc_cube(body):
    """
    Process text at cube vertex (synchronous)

    Body params:
        id: Cube ID
        v: Vertex name
        txt: Text to process

    Returns:
        Response dict
    """
    try:
        cube_id = body.get('id')
        vertex = body.get('v', 'CTR')
        text = body.get('txt', '')

        if cube_id is None:
            return {"success": False, "error": "Missing cube id"}

        result = cube.proc(cube_id, vertex, text)

        return {
            "success": result.get('success', True),
            "data": result
        }

    except Exception as e:
        return {"success": False, "error": str(e)}


def proc_cube_async(body):
    """
    Process text at cube vertex (asynchronous)

    Body params:
        id: Cube ID
        v: Vertex name
        txt: Text to process

    Returns:
        Response dict with job ID
    """
    try:
        cube_id = body.get('id')
        vertex = body.get('v', 'CTR')
        text = body.get('txt', '')

        if cube_id is None:
            return {"success": False, "error": "Missing cube id"}

        # Get cube and start async processing
        c = cube.get_cube(cube_id)
        future = c.proc_async(vertex, text)

        return {
            "success": True,
            "data": {
                "cube_id": cube_id,
                "vertex": vertex,
                "status": "processing",
                "message": "Processing started asynchronously"
            }
        }

    except Exception as e:
        return {"success": False, "error": str(e)}


def matmul_handler(body):
    """
    Perform matrix multiplication using eVGPU

    Body params:
        a: Matrix A (2D array)
        b: Matrix B (2D array)

    Returns:
        Response dict with result matrix
    """
    try:
        matrix_a = body.get('a')
        matrix_b = body.get('b')

        if not matrix_a or not matrix_b:
            return {"success": False, "error": "Missing matrix a or b"}

        gpu = evgpu.get_evgpu()
        result = gpu.matmul(matrix_a, matrix_b)

        return {
            "success": True,
            "data": {
                "result": result,
                "shape": [len(result), len(result[0]) if result else 0]
            }
        }

    except Exception as e:
        return {"success": False, "error": str(e)}


def encode_handler(body):
    """
    Encode text using FemtoLLM

    Body params:
        text: Text to encode

    Returns:
        Response dict with embedding
    """
    try:
        text = body.get('text', '')

        llm = femtollm.get_femtollm()
        embedding = llm.encode(text)

        return {
            "success": True,
            "data": {
                "text": text,
                "embedding": embedding,
                "dim": len(embedding)
            }
        }

    except Exception as e:
        return {"success": False, "error": str(e)}


def get_status(body):
    """
    Get detailed system status

    Returns:
        Response dict with all component stats
    """
    try:
        stats = {
            "timestamp": str(system.date.now())
        }

        # Get all component stats
        try:
            stats["evgpu"] = evgpu.get_evgpu().get_stats()
        except:
            stats["evgpu"] = {"error": "Not available"}

        try:
            stats["blockarray"] = blockarray.get_blockarray().get_stats()
        except:
            stats["blockarray"] = {"error": "Not available"}

        try:
            stats["femtollm"] = femtollm.get_femtollm().get_stats()
        except:
            stats["femtollm"] = {"error": "Not available"}

        # Get cube count
        try:
            cube_count = len(cube._cube_registry)
            stats["cubes"] = {"count": cube_count}
        except:
            stats["cubes"] = {"count": 0}

        return {
            "success": True,
            "data": stats
        }

    except Exception as e:
        return {"success": False, "error": str(e)}
