"""
Perspective View Startup Script
Configure this as the onStartup event for the dash view
"""


def onStartup(self, event):
    """
    View startup handler

    Args:
        self: View component reference
        event: Startup event
    """
    try:
        # Read system status
        status_path = "[default]KONOMI/Sys/Status"
        uptime_path = "[default]KONOMI/Sys/Uptime"

        qv_status = system.tag.readBlocking([status_path])[0]
        qv_uptime = system.tag.readBlocking([uptime_path])[0]

        # Store in custom properties
        if qv_status.quality.isGood():
            self.custom.status = qv_status.value
        else:
            self.custom.status = "unknown"

        if qv_uptime.quality.isGood():
            self.custom.uptime = qv_uptime.value
        else:
            self.custom.uptime = 0

        # Initialize cube count
        self.custom.cubeCount = 0

        # Log startup
        logger = system.util.getLogger("KONOMI.Perspective")
        logger.info("Dashboard view started. Status: %s, Uptime: %ds" %
                    (self.custom.status, self.custom.uptime))

    except Exception as e:
        logger = system.util.getLogger("KONOMI.Perspective")
        logger.error("Dashboard startup error: %s" % str(e))


def run(self, event):
    """
    Alternative entry point
    """
    onStartup(self, event)
