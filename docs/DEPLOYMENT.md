# KONOMI Deployment Guide

## Prerequisites

- Ignition 8.3+ Gateway
- Java 11+ (included with Ignition)
- Python/Jython 2.7 (included with Ignition)
- Tag provider named "default"

## Installation Steps

### 1. Import Tag Structure

1. Open Ignition Designer
2. Navigate to Tag Browser
3. Right-click on `[default]` provider
4. Select "Import Tags" → "JSON"
5. Import `ignition/tags/tag_structure.json`
6. Verify the KONOMI folder structure is created

### 2. Add Project Scripts

1. In Designer, open Project Browser
2. Navigate to Scripts → Project Library
3. Create folder: `konomi`
4. Add the following modules:
   - `evgpu` → Copy from `ignition/scripts/evgpu.py`
   - `blockarray` → Copy from `ignition/scripts/blockarray.py`
   - `femtollm` → Copy from `ignition/scripts/femtollm.py`
   - `cube` → Copy from `ignition/scripts/cube.py`

### 3. Configure WebDev API

1. In Gateway webpage, navigate to: Config → Web Dev
2. Create new resource: `api`
3. Set Type: `Python`
4. Copy code from `ignition/webdev/api.py`
5. Enable GET and POST methods
6. Save and restart Web Dev module

### 4. Add Gateway Timer Script

1. In Gateway webpage: Config → Scripting → Gateway Timer Scripts
2. Create new timer: `KONOMI_Uptime`
3. Set timing:
   - Type: Fixed Rate
   - Delay: 10000ms (10 seconds)
4. Copy code from `ignition/timers/uptime_timer.py`
5. Enable and save

### 5. Configure Tag Change Event

1. In Designer: Project Browser → Gateway Events
2. Create new Tag Change Script
3. Configure:
   - Name: `KONOMI_Processing`
   - Tag Paths: `[default]KONOMI/Cubes/*/Processing`
   - Event Type: Value Change
4. Copy code from `ignition/events/proc_event.py`
5. Save

### 6. Create Perspective Dashboard (Optional)

1. In Designer: Perspective → Views
2. Create new view: `dash`
3. Import structure from `ignition/perspective/dash_view.json`
4. Add onStartup script from `ignition/perspective/dash_startup.py`
5. Save and publish

## Verification

### 1. Check Tags

```python
# In Designer Script Console
path = "[default]KONOMI/Sys/Status"
qv = system.tag.readBlocking([path])[0]
print qv.value  # Should print "idle" or "running"
```

### 2. Test API

```bash
# Get status
curl http://localhost:8088/main/system/webdev/api

# Create array
curl -X POST http://localhost:8088/main/system/webdev/api \
  -d '{"action":"create","size":[10,10,10]}'
```

### 3. Run Test Suite

```bash
cd tests
chmod +x test_api.sh
./test_api.sh
```

## Configuration

### Adjust Thread Count

Edit `evgpu.py`:
```python
def __init__(self, num_threads=None):
    if num_threads is None:
        num_threads = 4  # Change this value
```

### Change Tag Provider

Edit each module:
```python
def __init__(self, tag_provider="default"):  # Change "default"
```

### Modify Timer Interval

In Gateway Timer configuration, change Delay from 10000ms to desired value.

## Troubleshooting

### Tags Not Found

- Verify tag provider name is "default"
- Check tag paths in Tag Browser
- Restart Gateway if needed

### API Returns 404

- Check WebDev resource is named "api"
- Verify Web Dev module is enabled
- Check Gateway logs for errors

### Scripts Not Running

- Verify Jython is enabled in Gateway
- Check script console for syntax errors
- Review Gateway logs

### Performance Issues

- Reduce thread count in eVGPU
- Enable tag history only for needed tags
- Use batch operations where possible

## Post-Installation

1. Monitor `KONOMI/Sys/Health` tag
2. Check Gateway logs regularly
3. Run stress tests to validate performance
4. Set up alarming on critical tags

## Uninstall

1. Delete tag folder: `[default]KONOMI`
2. Remove WebDev resource: `api`
3. Delete Gateway Timer: `KONOMI_Uptime`
4. Remove project scripts in `konomi` folder
5. Delete tag change event: `KONOMI_Processing`
6. Remove Perspective view: `dash`
