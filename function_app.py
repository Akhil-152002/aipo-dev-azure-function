# Deployment test
import datetime
import json
import os
import requests
import azure.functions as func

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)

SNOW_INSTANCE = os.environ["SNOW_INSTANCE"]
SNOW_USER = os.environ["SNOW_USER"]
SNOW_PASSWORD = os.environ["SNOW_PASSWORD"]


@app.route(route="FetchSnowTickets", methods=["POST"])
def FetchSnowTickets(req: func.HttpRequest) -> func.HttpResponse:
    try:
        now = datetime.datetime.utcnow()
        fifteen_minutes_ago = now - datetime.timedelta(minutes=15)

        query_time = fifteen_minutes_ago.strftime("%Y-%m-%d %H:%M:%S")
        sysparm_query = f"sys_created_on>={query_time}"

        url = f"{SNOW_INSTANCE}/api/now/table/incident"

        params = {
            "sysparm_query": sysparm_query,
            "sysparm_limit": "10"
        }

        response = requests.get(
            url,
            auth=(SNOW_USER, SNOW_PASSWORD),
            params=params
        )

        if response.status_code != 200:
            return func.HttpResponse(
                json.dumps({
                    "error": "ServiceNow call failed",
                    "details": response.text
                }),
                status_code=500,
                mimetype="application/json"
            )

        return func.HttpResponse(
            response.text,
            status_code=200,
            mimetype="application/json"
        )

    except Exception as e:
        return func.HttpResponse(
            json.dumps({"error": str(e)}),
            status_code=500,
            mimetype="application/json"
        )