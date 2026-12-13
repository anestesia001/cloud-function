import json
import os
import math
import logging


logging.getLogger().setLevel(logging.INFO)

TOTAL_MINUTES = 1440
SLO = float(os.getenv("SLO", "99.9"))


def response(status_code, data):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json"
        },
        "isBase64Encoded": False,
        "body": json.dumps(data)
    }


def handler(event, context):
    params = event.get("queryStringParameters") or {}

    try:
        downtime = float(params.get("downtime", 0))

        if not math.isfinite(downtime):
            raise ValueError("Invalid number")

        if downtime < 0 or downtime > TOTAL_MINUTES:
            raise ValueError("Invalid downtime")

    except (ValueError, TypeError):
        logging.warning("Invalid downtime parameter")

        return response(400, {
            "error": "Downtime must be between 0 and 1440"
        })

    availability = (
        (TOTAL_MINUTES - downtime) / TOTAL_MINUTES
    ) * 100

    result = {
        "period_minutes": TOTAL_MINUTES,
        "downtime_minutes": downtime,
        "availability": round(availability, 4),
        "slo": SLO,
        "slo_met": availability >= SLO
    }

    logging.info(
        "Downtime: %s, availability: %.4f",
        downtime,
        availability
    )

    return response(200, result)
