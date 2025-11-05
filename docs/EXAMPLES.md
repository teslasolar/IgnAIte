# KONOMI Examples

## Example 1: Sensor Alarm Processing

Process industrial sensor alarms using FemtoLLM classification.

```python
# ignition/scripts/examples/alarm_processor.py

from femtollm import get_femtollm
from cube import get_cube

def process_sensor_alarm(sensor_id, alarm_text):
    """
    Process sensor alarm through KONOMI

    Args:
        sensor_id: Sensor identifier (maps to cube ID)
        alarm_text: Alarm message text

    Returns:
        Classification result
    """
    # Get or create cube for this sensor
    cube = get_cube(sensor_id)
    cube.create()

    # Get FemtoLLM instance
    llm = get_femtollm()

    # Classify alarm
    classification = llm.classify(alarm_text)

    # Store at center vertex
    cube.set_vertex('CTR', alarm_text)

    # Store classification at appropriate corner based on severity
    if classification['severity'] == 'high':
        cube.set_vertex('NEU', classification)  # North-East-Up for high priority
    elif classification['severity'] == 'medium':
        cube.set_vertex('CTR', classification)  # Center for medium
    else:
        cube.set_vertex('SWD', classification)  # South-West-Down for low

    return classification


# Usage in tag change script
def valueChanged(tag, tagPath, previousValue, currentValue, initialChange, missedEvents):
    sensor_id = extractSensorId(tagPath)
    alarm_text = str(currentValue.getValue())

    result = process_sensor_alarm(sensor_id, alarm_text)

    if result['category'] == 'ALARM':
        # Trigger alarm pipeline
        system.alarm.acknowledge([tagPath])
```

## Example 2: Batch Sensor Data Processing

Process multiple sensors in parallel using eVGPU.

```python
# ignition/scripts/examples/batch_processor.py

from evgpu import get_evgpu
from blockarray import get_blockarray

def process_sensor_batch(sensor_data):
    """
    Process batch of sensor readings

    Args:
        sensor_data: List of (x, y, z, value) tuples

    Returns:
        Processed results
    """
    gpu = get_evgpu()
    ba = get_blockarray()

    # Store raw data in BlockArray
    coords_values = [((x, y, z), value) for x, y, z, value in sensor_data]
    ba.set_batch(coords_values)

    # Extract values for processing
    values = [value for _, _, _, value in sensor_data]

    # Apply transformation in parallel
    def normalize(value):
        # Normalize sensor reading
        return (value - min_val) / (max_val - min_val)

    min_val = min(values)
    max_val = max(values)

    normalized = gpu.apply_function(values, normalize)

    # Store processed data back
    processed_coords = [((x, y, z), norm_val)
                       for (x, y, z, _), norm_val
                       in zip(coords_values, normalized)]
    ba.set_batch(processed_coords)

    return normalized


# Usage in gateway timer script
def execute():
    # Read 100 sensors
    sensor_data = []
    for i in range(100):
        path = "[default]Sensors/Sensor_%d" % i
        qv = system.tag.readBlocking([path])[0]
        if qv.quality.isGood():
            x, y, z = i % 10, (i // 10) % 10, i // 100
            sensor_data.append((x, y, z, qv.value))

    # Process batch
    results = process_sensor_batch(sensor_data)
    print "Processed %d sensors" % len(results)
```

## Example 3: Multi-Zone Temperature Analysis

Analyze temperature distribution across zones using cube topology.

```python
# ignition/scripts/examples/temperature_analyzer.py

from cube import get_cube
import blockarray

def analyze_zone_temperatures(zone_id, temp_readings):
    """
    Analyze temperature distribution in a zone

    Args:
        zone_id: Zone identifier
        temp_readings: Dict of {location: temperature}

    Returns:
        Analysis result
    """
    cube = get_cube(zone_id)
    cube.create()

    # Map locations to vertices
    location_map = {
        'north_east_top': 'NEU',
        'north_east_bottom': 'NED',
        'north_west_top': 'NWU',
        'north_west_bottom': 'NWD',
        'south_east_top': 'SEU',
        'south_east_bottom': 'SED',
        'south_west_top': 'SWU',
        'south_west_bottom': 'SWD',
        'center': 'CTR'
    }

    # Store readings at vertices
    for location, temp in temp_readings.items():
        vertex = location_map.get(location)
        if vertex:
            cube.set_vertex(vertex, temp)

    # Calculate center (average)
    all_vertices = cube.get_all_vertices()
    temps = [v for v in all_vertices.values() if isinstance(v, (int, float))]

    if temps:
        avg_temp = sum(temps) / len(temps)
        max_temp = max(temps)
        min_temp = min(temps)

        # Store analysis at center
        analysis = {
            'avg': avg_temp,
            'max': max_temp,
            'min': min_temp,
            'variance': max_temp - min_temp
        }

        cube.set_vertex('CTR', str(analysis))

        # Check for anomalies
        if analysis['variance'] > 10:
            cube.set_status('WARNING: High temperature variance')
        else:
            cube.set_status('OK')

        return analysis

    return None


# Usage
temp_readings = {
    'north_east_top': 72.5,
    'north_east_bottom': 71.2,
    'north_west_top': 73.1,
    'north_west_bottom': 70.8,
    'south_east_top': 74.2,
    'south_east_bottom': 72.9,
    'south_west_top': 73.5,
    'south_west_bottom': 71.7,
    'center': 72.4
}

result = analyze_zone_temperatures(1, temp_readings)
print "Zone 1 analysis:", result
```

## Example 4: Predictive Maintenance Scoring

Use matrix operations for predictive maintenance scoring.

```python
# ignition/scripts/examples/predictive_maintenance.py

from evgpu import get_evgpu

def calculate_maintenance_scores(sensor_history):
    """
    Calculate maintenance scores using matrix operations

    Args:
        sensor_history: 2D array [time_steps][sensors]

    Returns:
        Maintenance scores for each sensor
    """
    gpu = get_evgpu()

    # Weight matrix (feature importance)
    # Rows: sensors, Cols: factors (vibration, temp, age, runtime)
    weights = [
        [0.4, 0.3, 0.2, 0.1],  # Sensor 1: vibration-critical
        [0.2, 0.5, 0.2, 0.1],  # Sensor 2: temperature-critical
        [0.3, 0.3, 0.3, 0.1],  # Sensor 3: balanced
        [0.1, 0.2, 0.4, 0.3],  # Sensor 4: age-critical
    ]

    # Feature matrix [time_steps][factors]
    features = []
    for readings in sensor_history:
        vibration = readings[0]
        temp = readings[1]
        age = readings[2]
        runtime = readings[3]
        features.append([vibration, temp, age, runtime])

    # Calculate scores: history × weights^T
    # This gives [time_steps][sensors] scores
    scores = gpu.matmul(features, transpose(weights))

    # Get latest scores (last row)
    latest_scores = scores[-1] if scores else []

    return latest_scores


def transpose(matrix):
    """Transpose matrix"""
    if not matrix:
        return []
    return [[matrix[j][i] for j in range(len(matrix))]
            for i in range(len(matrix[0]))]


# Usage in scheduled script
def execute():
    # Read last 100 data points
    history = []
    for i in range(100):
        readings = [
            system.tag.readBlocking(["[default]Machine/Vibration"])[0].value,
            system.tag.readBlocking(["[default]Machine/Temperature"])[0].value,
            system.tag.readBlocking(["[default]Machine/Age"])[0].value,
            system.tag.readBlocking(["[default]Machine/Runtime"])[0].value,
        ]
        history.append(readings)

    scores = calculate_maintenance_scores(history)

    # Write scores
    for i, score in enumerate(scores):
        path = "[default]Maintenance/Sensor_%d/Score" % i
        system.tag.writeBlocking([path], [score])

        # Alert if score exceeds threshold
        if score > 0.8:
            print "ALERT: Sensor %d maintenance recommended (score: %.2f)" % (i, score)
```

## Example 5: Event Correlation

Correlate events across multiple cubes.

```python
# ignition/scripts/examples/event_correlator.py

from cube import get_cube
from femtollm import get_femtollm

def correlate_events(event_list):
    """
    Correlate multiple events to find patterns

    Args:
        event_list: List of (cube_id, vertex, event_text)

    Returns:
        Correlation results
    """
    llm = get_femtollm()

    # Encode all events
    embeddings = []
    for cube_id, vertex, event_text in event_list:
        embedding = llm.encode(event_text)
        embeddings.append({
            'cube_id': cube_id,
            'vertex': vertex,
            'text': event_text,
            'embedding': embedding
        })

    # Find correlations (high similarity)
    correlations = []
    for i in range(len(embeddings)):
        for j in range(i + 1, len(embeddings)):
            similarity = llm.similarity(
                embeddings[i]['text'],
                embeddings[j]['text']
            )

            if similarity > 0.7:  # Threshold
                correlations.append({
                    'event1': embeddings[i],
                    'event2': embeddings[j],
                    'similarity': similarity
                })

    # Group correlated events
    event_groups = []
    processed = set()

    for corr in sorted(correlations, key=lambda x: -x['similarity']):
        e1_id = corr['event1']['cube_id']
        e2_id = corr['event2']['cube_id']

        if e1_id not in processed or e2_id not in processed:
            event_groups.append(corr)
            processed.add(e1_id)
            processed.add(e2_id)

    return event_groups


# Usage
events = [
    (1, 'NEU', 'pump pressure high'),
    (2, 'CTR', 'motor temperature elevated'),
    (3, 'SEU', 'pump flow reduced'),
    (4, 'NWU', 'vibration detected'),
    (5, 'CTR', 'pump cavitation possible')
]

correlations = correlate_events(events)

for corr in correlations:
    print "Correlated events (%.2f similarity):" % corr['similarity']
    print "  1. Cube %d: %s" % (corr['event1']['cube_id'], corr['event1']['text'])
    print "  2. Cube %d: %s" % (corr['event2']['cube_id'], corr['event2']['text'])
```

## Example 6: REST API Client

Python client for KONOMI REST API.

```python
# client/konomi_client.py

import requests
import json

class KonomiClient:
    """Client for KONOMI REST API"""

    def __init__(self, base_url="http://localhost:8088/main/system/webdev/api"):
        self.base_url = base_url

    def get_status(self):
        """Get system status"""
        response = requests.get(self.base_url)
        return response.json()

    def create_array(self, size=[10, 10, 10]):
        """Create BlockArray"""
        payload = {"action": "create", "size": size}
        response = requests.post(self.base_url, json=payload)
        return response.json()

    def create_cubes(self, count):
        """Create cubes"""
        payload = {"action": "create_cube", "count": count}
        response = requests.post(self.base_url, json=payload)
        return response.json()

    def set_value(self, x, y, z, value):
        """Set BlockArray value"""
        payload = {"action": "set", "x": x, "y": y, "z": z, "value": value}
        response = requests.post(self.base_url, json=payload)
        return response.json()

    def get_value(self, x, y, z):
        """Get BlockArray value"""
        payload = {"action": "get", "x": x, "y": y, "z": z}
        response = requests.post(self.base_url, json=payload)
        return response.json()

    def process_cube(self, cube_id, vertex, text):
        """Process text at cube vertex"""
        payload = {
            "action": "proc",
            "id": cube_id,
            "v": vertex,
            "txt": text
        }
        response = requests.post(self.base_url, json=payload)
        return response.json()

    def encode_text(self, text):
        """Encode text with FemtoLLM"""
        payload = {"action": "encode", "text": text}
        response = requests.post(self.base_url, json=payload)
        return response.json()

    def matrix_multiply(self, a, b):
        """Multiply matrices"""
        payload = {"action": "matmul", "a": a, "b": b}
        response = requests.post(self.base_url, json=payload)
        return response.json()


# Usage example
if __name__ == "__main__":
    client = KonomiClient()

    # Get status
    status = client.get_status()
    print("Status:", json.dumps(status, indent=2))

    # Create 100 cubes
    result = client.create_cubes(100)
    print("Created cubes:", result)

    # Process alarm
    result = client.process_cube(1, "NEU", "pump pressure alarm high")
    print("Processing result:", json.dumps(result, indent=2))

    # Encode text
    result = client.encode_text("temperature sensor warning")
    print("Embedding:", result['data']['embedding'])
```

## Example 7: Real-time Dashboard Updates

JavaScript for real-time dashboard updates.

```javascript
// perspective/dash_updates.js
// Use this in a Perspective view script

// Poll API for updates
function pollStatus() {
    const url = 'http://localhost:8088/main/system/webdev/api';

    fetch(url)
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                // Update view properties
                this.custom.status = data.data.status;
                this.custom.uptime = data.data.uptime;
                this.custom.evgpu_ops = data.data.evgpu.operations;

                // Update timestamp
                this.custom.lastUpdate = new Date().toLocaleString();
            }
        })
        .catch(error => {
            console.error('Error fetching status:', error);
        });
}

// Call every 5 seconds
setInterval(pollStatus.bind(this), 5000);

// Initial call
pollStatus.call(this);
```

---

For more examples, see the test scripts in `tests/` directory.
