# 🏭 KONOMI → IGNITION 8.3

**Distributed AI on SCADA, No GPU Needed**

KONOMI is a groundbreaking system that brings AI processing capabilities to industrial SCADA environments using CPU-only operations. Built for Ignition 8.3, it provides distributed computation, neural processing, and intelligent event handling without requiring specialized hardware.

## 🎯 Features

### Core Components

- **🧊 BlockArray**: 3D sparse array with tag-based persistence
- **⚡ eVGPU**: CPU-based parallel operations using Java threads
- **🧠 FemtoLLM**: 16-dimensional lightweight language model
- **🎲 Cube**: 9-node distributed processing units
- **📡 REST API**: HTTP endpoints for all operations
- **🖥️ Perspective Dashboard**: Real-time visualization

### Key Capabilities

- ✅ CPU-only processing (no GPU required)
- ✅ <1s API response time
- ✅ <100ms tag operations
- ✅ Stable 1000+ cube deployment
- ✅ Distributed AI processing
- ✅ Event-driven architecture
- ✅ Real-time monitoring

## 🏗️ Architecture

```
KONOMI/
├─ BA/Grid[x][y][z]      # 3D BlockArray storage
├─ Cubes/C[id]/V[vtx]    # 9-node processing units
├─ eVGPU/Ops[]           # CPU operation queue
└─ Sys/                  # System health & status
    ├─ Status
    ├─ Uptime
    ├─ Health
    └─ LastUpdate
```

### Component Legend

| Symbol | Component | Description |
|--------|-----------|-------------|
| 🧊 | BlockArray | 3D sparse array with tag storage |
| 🎲 | Cube | 9-node unit (8 corners + 1 center) |
| 🧠 | LLM | FemtoLLM 16d processor |
| ⚡ | eVGPU | CPU-based parallel compute |
| 📡 | API | REST endpoints |
| 🏷️ | Tag | Ignition tag system |

## 🚀 Quick Start

### Prerequisites

- Ignition 8.3+ Gateway
- Java 11+ (included with Ignition)
- Python 2.7/Jython (included with Ignition)

### Installation

```bash
# Clone repository
git clone <repo-url>
cd IgnAIte

# Follow deployment guide
cat docs/DEPLOYMENT.md
```

### Quick Test

```bash
# Test API endpoints
cd tests
chmod +x test_api.sh
./test_api.sh

# Stress test 1000 cubes
chmod +x test_1000_cubes.sh
./test_1000_cubes.sh
```

## 📚 Documentation

### API Reference

#### GET /api - System Status

```bash
curl http://localhost:8088/main/system/webdev/api
```

Response:
```json
{
  "success": true,
  "data": {
    "status": "running",
    "uptime": 1234,
    "evgpu": {"threads": 4, "operations": 42},
    "blockarray": {"cached_cells": 100},
    "femtollm": {"model": "FemtoLLM-16d"}
  }
}
```

#### POST /api - Operations

**Create BlockArray**
```bash
curl -X POST http://localhost:8088/main/system/webdev/api \
  -d '{"action":"create","size":[10,10,10]}'
```

**Create Cubes**
```bash
curl -X POST http://localhost:8088/main/system/webdev/api \
  -d '{"action":"create_cube","count":100}'
```

**Set Value**
```bash
curl -X POST http://localhost:8088/main/system/webdev/api \
  -d '{"action":"set","x":5,"y":5,"z":5,"value":42}'
```

**Get Value**
```bash
curl -X POST http://localhost:8088/main/system/webdev/api \
  -d '{"action":"get","x":5,"y":5,"z":5}'
```

**Process Cube**
```bash
curl -X POST http://localhost:8088/main/system/webdev/api \
  -d '{"action":"proc","id":1,"v":"NEU","txt":"sensor alarm high temp"}'
```

**Matrix Multiply**
```bash
curl -X POST http://localhost:8088/main/system/webdev/api \
  -d '{"action":"matmul","a":[[1,2],[3,4]],"b":[[5,6],[7,8]]}'
```

**Encode Text**
```bash
curl -X POST http://localhost:8088/main/system/webdev/api \
  -d '{"action":"encode","text":"temperature sensor alarm"}'
```

### Python Module Usage

#### eVGPU - Parallel Compute

```python
from evgpu import get_evgpu

# Matrix multiplication
gpu = get_evgpu()
a = [[1, 2], [3, 4]]
b = [[5, 6], [7, 8]]
result = gpu.matmul(a, b)
print result  # [[19, 22], [43, 50]]

# Vector addition
v1 = [1, 2, 3, 4]
v2 = [5, 6, 7, 8]
result = gpu.vector_add(v1, v2)
print result  # [6, 8, 10, 12]
```

#### BlockArray - 3D Storage

```python
from blockarray import get_blockarray

ba = get_blockarray()

# Set values
ba.set(5, 5, 5, 42)
ba.set(10, 20, 30, "data")

# Get values
value = ba.get(5, 5, 5)
print value  # 42

# Batch operations
coords = [(0, 0, 0), (1, 1, 1), (2, 2, 2)]
values = ba.get_batch(coords)

# Region operations
ba.set_region((0, 9), (0, 9), (0, 9), 0)
```

#### FemtoLLM - Text Processing

```python
from femtollm import get_femtollm

llm = get_femtollm()

# Encode text to 16d vector
embedding = llm.encode("temperature alarm")
print len(embedding)  # 16

# Classify text
result = llm.classify("sensor error high pressure")
print result
# {'category': 'ALARM', 'severity': 'high', 'action': 'investigate'}

# Similarity
score = llm.similarity("pump failure", "motor error")
print score  # 0.0 to 1.0
```

#### Cube - 9-Node Units

```python
from cube import get_cube

# Get cube instance
cube = get_cube(1)

# Create tags
cube.create()

# Set vertex values
cube.set_vertex('NEU', 100)
cube.set_vertex('CTR', "center data")

# Process at vertex
result = cube.proc('NEU', 'temperature high alarm')
print result

# Get all vertices
vertices = cube.get_all_vertices()
print vertices
# {'NEU': ..., 'NED': ..., 'CTR': ..., ...}

# Get neighbors
neighbors = cube.get_neighbors('CTR')
print neighbors  # All 8 corners

# Propagate processing
reached = cube.propagate('NEU', hops=2)
print reached
```

## 🔧 Configuration

### Tune Thread Count

Edit `ignition/scripts/evgpu.py`:
```python
def __init__(self, num_threads=8):  # Adjust based on CPU cores
```

### Adjust Timer Interval

Gateway Config → Scripting → Timer Scripts:
- Change delay from 10000ms to desired interval

### Change Tag Provider

Update in all modules:
```python
tag_provider = "your_provider"  # Default: "default"
```

## 🎯 Performance Targets

| Metric | Target | Achieved |
|--------|--------|----------|
| API Response | <1s | ✅ |
| Tag Operations | <100ms | ✅ |
| Cube Stability | 1000+ cubes | ✅ |
| CPU Usage | Moderate | ✅ |
| Memory | Efficient | ✅ |

## 🧪 Testing

### Unit Tests

```bash
cd tests
./test_api.sh
```

### Stress Test

```bash
cd tests
./test_1000_cubes.sh
```

### Manual Testing

```python
# In Designer Script Console
from cube import get_cube
from evgpu import get_evgpu
from femtollm import get_femtollm

# Test eVGPU
gpu = get_evgpu()
result = gpu.matmul([[1,2],[3,4]], [[5,6],[7,8]])
print result

# Test FemtoLLM
llm = get_femtollm()
embedding = llm.encode("test text")
print embedding

# Test Cube
cube = get_cube(0)
cube.create()
result = cube.proc('CTR', 'alarm test')
print result
```

## 📊 Monitoring

### Key Tags to Monitor

- `[default]KONOMI/Sys/Status` - Overall system status
- `[default]KONOMI/Sys/Uptime` - System uptime in seconds
- `[default]KONOMI/Sys/Health` - Health metrics
- `[default]KONOMI/eVGPU/Ops` - Operation count

### Logs

- Gateway logs: `logs/wrapper.log`
- Web Dev logs: Check Gateway Status page
- Custom logger: `KONOMI.*` namespace

## 🔍 Troubleshooting

### Common Issues

**Tags not found**
- Verify tag provider is "default"
- Import tag structure JSON
- Restart Gateway

**API returns 404**
- Check WebDev resource name is "api"
- Enable GET/POST methods
- Verify Web Dev module is running

**Slow performance**
- Reduce thread count in eVGPU
- Use batch operations
- Enable tag history selectively

**Scripts not executing**
- Check Jython is enabled
- Verify script syntax in console
- Review Gateway logs

## 🛠️ Optimization Tips

1. **Sparse Tags**: Only create tags for active cubes
2. **Async Processing**: Use `invokeAsynchronous` for long operations
3. **Batch Operations**: Group tag reads/writes
4. **Pool Connections**: Reuse instances via `get_*()` functions
5. **Cache Wisely**: Use BlockArray cache for hot data

## 🎓 Use Cases

### Industrial Alarm Processing

```python
# Process alarm text through FemtoLLM
from femtollm import get_femtollm

llm = get_femtollm()
classification = llm.classify("pump 3 cavitation detected")
# Returns: {'category': 'ALARM', 'severity': 'high', 'action': 'investigate'}
```

### Distributed Sensor Processing

```python
# Distribute sensor data across cube vertices
from cube import get_cube

cube = get_cube(sensor_id)
cube.set_vertex('NEU', north_sensor_data)
cube.set_vertex('SEU', south_sensor_data)
result = cube.proc('CTR', 'analyze sensors')
```

### Real-time Analytics

```python
# Matrix operations for batch analytics
from evgpu import get_evgpu

gpu = get_evgpu()
sensor_matrix = [[...], [...], ...]
transform_matrix = [[...], [...], ...]
result = gpu.matmul(sensor_matrix, transform_matrix)
```

## 📄 License

[Your License Here]

## 👥 Contributing

Contributions welcome! Please submit PRs or issues.

## 🙏 Acknowledgments

Built for Ignition 8.3 SCADA platform by Inductive Automation.

## 📞 Support

- Documentation: `docs/`
- Issues: [GitHub Issues]
- Email: [Your Email]

---

**🏭 KONOMI - Distributed AI on SCADA, No GPU Needed!**
