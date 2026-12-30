"""Azure Functions entry points for the UK Automotive load pipeline.

- scheduled_load: timer trigger; schedule comes from the LOAD_SCHEDULE app setting (NCRONTAB, UTC).
- run_now: HTTP trigger protected by a function key, used for the documented manual test runs.
"""
import json
import logging

import azure.functions as func

from pipeline.loader import run

app = func.FunctionApp()


@app.timer_trigger(schedule="%LOAD_SCHEDULE%", arg_name="timer", run_on_startup=False, use_monitor=True)
def scheduled_load(timer: func.TimerRequest) -> None:
    if timer.past_due:
        logging.warning("Timer is past due; running now.")
    summary = run(trigger_type="timer")
    logging.info("scheduled_load finished: %s", json.dumps(summary))


@app.route(route="run_now", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
def run_now(req: func.HttpRequest) -> func.HttpResponse:
    summary = run(trigger_type="manual")
    return func.HttpResponse(json.dumps(summary, indent=2), mimetype="application/json")
