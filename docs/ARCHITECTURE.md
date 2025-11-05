# KONOMI Architecture

## System Overview

KONOMI is a distributed AI processing system built on Ignition SCADA, designed to run entirely on CPU without GPU requirements. The architecture consists of five core components working together through Ignition's tag system and event framework.

## Component Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Ignition Gateway                        │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │  eVGPU   │  │BlockArray│  │FemtoLLM  │  │  Cube    │   │
│  │          │  │          │  │          │  │          │   │
│  │ Thread   │  │  3D Tag  │  │  16d     │  │ 9-Node   │   │
│  │ Pool     │  │  Storage │  │ Encoder  │  │ Network  │   │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘   │
│       │             │              │             │          │
│       └─────────────┴──────────────┴─────────────┘          │
│                         │                                    │
│                    ┌────┴────┐                              │
│                    │Tag System│                             │
│                    └────┬────┘                              │
│                         │                                    │
│       ┌─────────────────┼─────────────────┐                │
│       │                 │                 │                │
│  ┌────┴────┐      ┌────┴────┐      ┌────┴────┐           │
│  │REST API │      │ Events  │      │ Timers  │           │
│  │         │      │         │      │         │           │
│  └────┬────┘      └────┬────┘      └────┬────┘           │
└───────┼────────────────┼─────────────────┼────────────────┘
        │                │                 │
        ▼                ▼                 ▼
   HTTP Clients    Tag Changes       10s Heartbeat
```

## Core Components

### 1. eVGPU (CPU-based Parallel Compute)

**Purpose**: Provide GPU-like parallel operations using CPU threads

**Implementation**:
- Java `ThreadPoolExecutor` for thread management
- Dynamic thread pool sizing based on CPU cores
- Matrix operations (matmul, vector ops)
- Callable pattern for parallelization

**Key Classes**:
- `eVGPU`: Main compute engine
- `MatrixCallable`: Parallel matrix multiplication task
- `ApplyCallable`: Generic function application

**Performance**:
- Scales with CPU core count
- Thread reuse minimizes overhead
- Lock-free result aggregation

### 2. BlockArray (3D Tag Storage)

**Purpose**: Sparse 3D array with tag-based persistence

**Implementation**:
- Tag path: `[default]KONOMI/BA/Grid/{x}/{y}/{z}`
- Local cache for hot data
- Batch read/write optimization
- Lazy tag creation (sparse)

**Key Features**:
- O(1) coordinate access via tags
- Automatic cache management
- Region operations for bulk updates
- Dirty tracking for synchronization

**Trade-offs**:
- Tag creation overhead for new coordinates
- Network latency for remote tags
- Memory vs persistence balance

### 3. FemtoLLM (16d Text Processor)

**Purpose**: Lightweight language model for text classification

**Implementation**:
- 16-dimensional embeddings
- Hash-based deterministic encoding
- Rule-based classification
- Cosine similarity for comparison

**Capabilities**:
- Text encoding to 16d vectors
- SCADA-optimized vocabulary
- Alarm classification (ALARM, WARNING, NORMAL, INFO)
- Similarity scoring

**Why 16d?**:
- Fast computation (16 floats)
- Sufficient for industrial text
- Fits in single tag value
- Cache-friendly size

### 4. Cube (9-Node Processing Unit)

**Purpose**: Distributed processing topology

**Structure**:
```
      NWU ──────── NEU
      /│          /│
     / │         / │
   SWU─┼───────SEU │
    │  │       │  │
    │ NWD──────┼─NED
    │ /        │ /
    │/         │/
   SWD────────SED
        CTR (center)
```

**9 Vertices**:
- 8 corners: NEU, NED, NWU, NWD, SEU, SED, SWU, SWD
- 1 center: CTR

**Features**:
- Per-vertex data storage
- Neighbor connectivity
- Processing propagation
- Event-driven activation

**Use Cases**:
- Sensor network modeling
- Distributed data aggregation
- Multi-point analysis
- Spatial relationships

## Data Flow

### 1. REST API Request Flow

```
HTTP Request
    │
    ▼
WebDev API (api.py)
    │
    ├─→ create_array() ─→ BlockArray
    ├─→ create_cube() ─→ Cube
    ├─→ set_val() ─→ BlockArray
    ├─→ proc_cube() ─→ Cube ─→ FemtoLLM
    ├─→ matmul() ─→ eVGPU
    └─→ encode() ─→ FemtoLLM
    │
    ▼
Tag System
    │
    ▼
HTTP Response (JSON)
```

### 2. Event-Driven Processing Flow

```
Tag Change: KONOMI/Cubes/C{id}/Processing = True
    │
    ▼
proc_event.py (Tag Change Handler)
    │
    ├─→ Extract cube ID
    ├─→ Get cube instance
    ├─→ cube.proc('NEU', 'auto')
    │       │
    │       ▼
    │   FemtoLLM.proc(text)
    │       │
    │       ▼
    │   Write result to vertex tag
    │
    ▼
Processing = False
```

### 3. Timer Update Flow

```
Every 10 seconds
    │
    ▼
uptime_timer.py
    │
    ├─→ Read KONOMI/Sys/Uptime
    ├─→ Increment by 10
    ├─→ Write updated value
    │
    └─→ Every 60s: perform_health_check()
            │
            ├─→ Test tag read/write
            ├─→ Measure response time
            └─→ Update KONOMI/Sys/Health
```

## Tag Structure

### Base Hierarchy

```
[default]KONOMI/
├── BA/
│   └── Grid/
│       ├── {x}/
│       │   ├── {y}/
│       │   │   └── {z} (value)
│
├── Cubes/
│   ├── C0/
│   │   ├── VNEU (value)
│   │   ├── VNED (value)
│   │   ├── VNWU (value)
│   │   ├── VNWD (value)
│   │   ├── VSEU (value)
│   │   ├── VSED (value)
│   │   ├── VSWU (value)
│   │   ├── VSWD (value)
│   │   ├── VCTR (value)
│   │   ├── Processing (bool)
│   │   └── Status (string)
│   ├── C1/
│   │   └── ...
│
├── eVGPU/
│   └── Ops (int - operation counter)
│
└── Sys/
    ├── Status (string)
    ├── Uptime (int - seconds)
    ├── LastUpdate (datetime)
    ├── Health (string)
    └── HealthTest (int)
```

### Tag Naming Convention

- **Folders**: CamelCase (e.g., `BlockArray`, `Cubes`)
- **Values**: CamelCase (e.g., `Status`, `Processing`)
- **Coordinates**: Numeric (e.g., `Grid/5/10/3`)
- **Identifiers**: Prefixed (e.g., `C123` for Cube 123, `VNEU` for Vertex NEU)

## Scaling Considerations

### Horizontal Scaling

**Multiple Gateways**:
- Deploy KONOMI on multiple gateways
- Use remote tag providers for cross-gateway communication
- Distribute cube ranges across gateways
- Load balance API requests

**Cube Distribution**:
- Gateway 1: Cubes 0-999
- Gateway 2: Cubes 1000-1999
- Gateway 3: Cubes 2000-2999

### Vertical Scaling

**Single Gateway Optimization**:
- Increase thread pool size in eVGPU
- Enable tag history for critical tags only
- Use batch operations aggressively
- Implement tag value caching

### Performance Limits

| Component | Soft Limit | Hard Limit | Bottleneck |
|-----------|------------|------------|------------|
| Cubes | 1,000 | 10,000 | Tag count |
| BlockArray | 100³ | 1000³ | Tag creation |
| Threads | 4-16 | 64 | CPU cores |
| API RPS | 100 | 1,000 | Network I/O |

## Fault Tolerance

### Tag Quality Monitoring

All tag reads check quality:
```python
qv = system.tag.readBlocking([path])[0]
if qv.quality.isGood():
    value = qv.value
else:
    # Handle bad quality
```

### Error Recovery

- **eVGPU**: Executor shutdown on error, auto-restart
- **BlockArray**: Cache invalidation on failed writes
- **FemtoLLM**: Graceful degradation to rule-based
- **Cube**: Processing flag reset on error

### Health Monitoring

Timer script continuously monitors:
- Tag read/write latency
- System uptime
- Component availability
- Response time thresholds

## Security

### Access Control

- WebDev API: Configure auth in Ignition Web Dev settings
- Tags: Use Ignition tag security for read/write permissions
- Scripts: Gateway scripts run as system user

### Input Validation

- API validates all parameters
- Tag paths sanitized
- Numeric bounds checked
- String length limited

## Future Extensions

### Possible Enhancements

1. **GPU Support**: Add CUDA backend for eVGPU when available
2. **Distributed Training**: Federated learning across cubes
3. **Advanced LLM**: Integrate larger models via HTTP
4. **Real-time Streaming**: WebSocket push for tag changes
5. **Visualization**: 3D cube network viewer
6. **Analytics**: Built-in time-series analysis

### Integration Points

- **Historians**: Tag history for time-series data
- **Alarming**: Integrate with Ignition alarm pipelines
- **Reporting**: Generate PDF reports via scripting
- **Mobile**: Perspective mobile views
- **External APIs**: Call external services from cubes

## Best Practices

### Development

1. Test in dev environment first
2. Use batch operations for bulk data
3. Monitor tag count growth
4. Profile long-running scripts
5. Log errors appropriately

### Production

1. Enable tag history selectively
2. Set up health monitoring alarms
3. Regular backup of tag export
4. Monitor gateway logs
5. Document custom configurations

### Maintenance

1. Archive old cube data
2. Prune unused tags
3. Review and optimize slow queries
4. Update documentation
5. Test disaster recovery

---

For implementation details, see source code comments in `ignition/scripts/`.
