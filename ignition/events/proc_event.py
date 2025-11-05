"""
Tag Change Event Handler
Monitors KONOMI/Cubes/*/Processing tags and triggers processing

Configure as Tag Change Event:
    Source: Tag([default]KONOMI/Cubes/*/Processing)
    Event: Value Change
    Handler: This script
"""

import cube


def handle(event):
    """
    Handle processing tag change event

    Args:
        event: Tag change event object
    """
    try:
        # Get the tag that triggered the event
        tag_path = str(event.getSource())
        new_value = event.getCurrentValue().getValue()

        # Only process when flag changes to True
        if not new_value:
            return

        # Extract cube ID from tag path
        # Path format: [default]KONOMI/Cubes/C123/Processing
        cube_id = extract_cube_id(tag_path)
        if cube_id is None:
            return

        # Log event
        logger = system.util.getLogger("KONOMI.Events")
        logger.info("Processing triggered for cube %d" % cube_id)

        # Auto-process at NEU vertex
        result = cube.proc(cube_id, 'NEU', 'auto')

        if result.get('success'):
            logger.info("Cube %d processed successfully" % cube_id)
        else:
            logger.warn("Cube %d processing failed: %s" % (cube_id, result.get('error', 'unknown')))

    except Exception as e:
        logger = system.util.getLogger("KONOMI.Events")
        logger.error("Event handler error: %s" % str(e))


def extract_cube_id(tag_path):
    """
    Extract cube ID from tag path

    Args:
        tag_path: Full tag path

    Returns:
        Cube ID or None
    """
    try:
        # Find /C<id>/ pattern
        parts = tag_path.split('/')
        for part in parts:
            if part.startswith('C') and len(part) > 1:
                # Extract numeric ID
                id_str = part[1:]
                return int(id_str)
    except:
        pass

    return None


def valueChanged(tag, tagPath, previousValue, currentValue, initialChange, missedEvents):
    """
    Alternative handler signature for tag change scripts

    This is the standard Ignition tag change event signature
    """
    if currentValue.getValue():
        # Create mock event object
        class MockEvent:
            def __init__(self, path, value):
                self.path = path
                self.value = value

            def getSource(self):
                return self.path

            def getCurrentValue(self):
                class ValueHolder:
                    def __init__(self, v):
                        self.v = v

                    def getValue(self):
                        return self.v

                return ValueHolder(self.value)

        mock_event = MockEvent(tagPath.toStringFull(), currentValue)
        handle(mock_event)
