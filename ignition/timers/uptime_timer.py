"""
Gateway Timer Script - Uptime Monitor
Runs every 10 seconds to update system uptime

Configure as Gateway Timer Script:
    Name: KONOMI_Uptime
    Timing: Fixed Rate
    Delay: 10000ms (10 seconds)
"""


def execute():
    """
    Execute timer - update system uptime

    This function is called every 10 seconds by the gateway
    """
    try:
        # Tag paths
        uptime_path = "[default]KONOMI/Sys/Uptime"
        status_path = "[default]KONOMI/Sys/Status"
        last_update_path = "[default]KONOMI/Sys/LastUpdate"

        # Read current uptime
        qv_uptime = system.tag.readBlocking([uptime_path])[0]

        if qv_uptime.quality.isGood():
            current_uptime = qv_uptime.value
        else:
            current_uptime = 0

        # Increment uptime by 10 seconds
        new_uptime = current_uptime + 10

        # Update tags
        paths = [uptime_path, status_path, last_update_path]
        values = [
            new_uptime,
            "running",
            system.date.now()
        ]

        system.tag.writeBlocking(paths, values)

        # Periodic health checks
        if new_uptime % 60 == 0:  # Every minute
            perform_health_check()

    except Exception as e:
        logger = system.util.getLogger("KONOMI.Timer")
        logger.error("Uptime timer error: %s" % str(e))


def perform_health_check():
    """
    Perform periodic health check of system components
    """
    try:
        health_path = "[default]KONOMI/Sys/Health"

        # Check tag read/write performance
        test_path = "[default]KONOMI/Sys/HealthTest"
        test_value = system.date.now().getTime()

        start_time = system.date.now().getTime()
        system.tag.writeBlocking([test_path], [test_value])
        qv = system.tag.readBlocking([test_path])[0]
        end_time = system.date.now().getTime()

        response_time = end_time - start_time

        # Determine health status
        if response_time < 100:
            health_status = "excellent"
        elif response_time < 500:
            health_status = "good"
        elif response_time < 1000:
            health_status = "degraded"
        else:
            health_status = "poor"

        # Write health status
        health_data = {
            "status": health_status,
            "response_time_ms": response_time,
            "timestamp": str(system.date.now())
        }

        system.tag.writeBlocking([health_path], [str(health_data)])

    except Exception as e:
        logger = system.util.getLogger("KONOMI.Timer")
        logger.error("Health check error: %s" % str(e))


def gateway_timer_script():
    """
    Alternative entry point for gateway timer
    Some Ignition versions use this function name
    """
    execute()
