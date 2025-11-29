import sys
import os
from fastapi import FastAPI, Body, HTTPException
from pydantic import BaseModel
from services.setup_workflow import setup_workflow
from repository.db_connection_test import InteractDB


sys.path.append(os.path.abspath(os.path.join(
    os.path.dirname(__file__), "..", "src")))
app = FastAPI()


# Pydantic models for request and response bodies
class RecommendRequest(BaseModel):
    model_name: str
    user_input: dict  # Change to dict to match process_user_request parameter type


class RecommendResponse(BaseModel):
    request: dict
    suggestions: list


def validate_prompt(prompt: dict):
    if not prompt or not isinstance(prompt, dict) or not prompt:
        raise HTTPException(
            status_code=400, detail="Bạn cần nhập yêu cầu về đồ ăn/thức uống!"
        )


def insert_request_to_db(model_name: str, request_data: dict):
    """
    Inserts request data into the database.
    Args:
        model_name (str): The name of the model used.
        request_data (dict): The request data to be inserted.
    Returns:
        bool: True if insertion is successful, False otherwise.
    """
    try:
        request = {"userID": "U001", **request_data, "modelName": model_name}
        print("Insert request data:", request)  # Thêm dòng này để debug
        interact_db = InteractDB()
        success = interact_db.insert_data('request', request)
        print("Insert success:", success)  # Thêm dòng này để debug
        return success
    except Exception as e:
        print("Insert error:", e)  # Thêm dòng này để debug
        raise HTTPException(
            status_code=500, detail=f"Error inserting request data: {e}"
        )


def insert_response_to_db(response_data: dict):
    """
    Inserts response data into the database.
    Args:
        response_data (dict): The response data to be inserted.
    Returns:
        bool: True if insertion is successful, False otherwise.
    """
    try:
        interact_db = InteractDB()
        success = interact_db.insert_data('response', response_data)
        return success
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error inserting response data: {e}"
        )


def query_history_from_db(table: str, column="*"):
    """
    Queries history data from the database.
    Returns:
        list: A list of history records.
    """
    try:
        interact_db = InteractDB()
        results = interact_db.db_query_table(column, table)
        return results
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error querying history data: {e}"
        )


@app.post("/log_request")
def log_request(req: RecommendRequest):
    """
    API endpoint to log user requests to the database.
    Args:
        req (RecommendRequest): The request body containing model name and user input.
    Returns:
        dict: A success message if the request is logged successfully.
    """
    validate_prompt(req.user_input)
    success = insert_request_to_db(req.model_name, req.user_input)
    if not success:
        raise HTTPException(
            status_code=500, detail="Failed to log request to the database."
        )
    return {"status": "success", "message": "Request logged successfully."}


workflow = None


# API endpoint for food/drink recommendation
@app.post("/recommend", response_model=RecommendResponse)
def recommend_food(req: RecommendRequest):
    validate_prompt(req.user_input)
    global workflow
    if workflow is None or getattr(workflow, "model_name", None) != req.model_name:
        workflow = setup_workflow(model_name_or_path=req.model_name)
        if workflow is None:
            raise HTTPException(
                status_code=500, detail="Workflow setup failed.")
    result = workflow.process_user_request(
        req.user_input)  # Now passing a dict
    if result.get("status") != "success":
        raise HTTPException(
            status_code=500,
            detail=result.get("error", "Lỗi không xác định từ workfltow."),
        )
    user_query = result.get("user_query")
    suggestions = result.get("suggestions")
    if user_query is None:
        user_query = {}
    if suggestions is None:
        suggestions = []
    return RecommendResponse(request=user_query, suggestions=suggestions)


@app.post("/history_request")
def history_request():
    try:
        results = query_history_from_db(table='request')
        if not results:
            raise HTTPException(
                status_code=500, detail="Failed to query request history from the database."
            )
        # Change tuple to dict, datetime to string
        columns = ["reqID", "userID", "health",
                   "taste", "context", "modelName", "createAt"]
        data = []
        for row in results:
            item = {}
            for i, col in enumerate(columns):
                value = row[i]
                if hasattr(value, "isoformat"):
                    value = value.isoformat()
                item[col] = value
            data.append(item)
        return {"status": "success", "data": data}
    except Exception as e:
        print("Error in /history_request:", e)  # In log lỗi ra console
        raise HTTPException(
            status_code=500, detail=f"Internal error: {e}"
        )


@app.post("/reset")
def reset_workflow():
    """
    API endpoint to reset the workflow instance.
    Returns:
        dict: A message indicating the workflow has been reset.
    """
    global workflow
    workflow = None
    return {"status": "reset", "message": "Workflow has been reset."}
