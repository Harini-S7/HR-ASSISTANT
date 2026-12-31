
import json

from agent.llm import ask_qwen
from agent.response_formatter import format_response

from tools.employee_tool import get_employee_details
from tools.leave_tool import check_leave_balance
from tools.policy_tool import search_hr_policy
from tools.request_tool import submit_leave_request


def identify_intent(user_message):

    prompt = f"""
You are an HR assistant.

Identify what the employee wants.

Return ONLY valid JSON. Do not include markdown or explanations.

For employee details:
{{"action": "employee_details", "employee_id": "E001"}}

For leave balance:
{{"action": "leave_balance", "employee_id": "E001", "leave_type": "annual", "days": 1}}

For HR policy:
{{"action": "hr_policy", "keyword": "annual leave"}}

For leave application:
{{"action": "submit_leave", "employee_id": "E001", "leave_type": "annual", "start_date": "2027-01-05", "end_date": "2027-01-07", "reason": "Family function"}}

If information is missing:
{{"action": "clarify"}}

Employee request: {user_message}
"""

    response = ask_qwen(prompt)

    print("\nDEBUG - Raw Qwen Response:")
    print(response)

    try:
        start = response.find("{")
        end = response.rfind("}") + 1

        if start == -1 or end == 0:
            return {"action": "clarify"}

        json_text = response[start:end]

        return json.loads(json_text)

    except (json.JSONDecodeError, TypeError):
        return {"action": "clarify"}


def run_hr_agent(user_message):

    intent = identify_intent(user_message)

    action = intent.get("action")

    if action == "employee_details":

        return get_employee_details(
            intent["employee_id"]
        )

    elif action == "leave_balance":

        return check_leave_balance(
            intent["employee_id"],
            intent["leave_type"],
            intent["days"]
        )

    elif action == "hr_policy":

        return search_hr_policy(
            intent["keyword"]
        )

    elif action == "submit_leave":

        return submit_leave_request(
            intent["employee_id"],
            intent["leave_type"],
            intent["start_date"],
            intent["end_date"],
            intent["reason"]
        )

    else:

        return "Please provide more information about your HR request."


if __name__ == "__main__":

    print("\n================================")
    print("       AI HR ASSISTANT")
    print("================================")

    print("Welcome! How can I help you?")
    print("Type 'exit' to close the assistant.\n")

    while True:

        message = input("Employee: ")

        if message.lower() == "exit":
            print("HR Assistant: Goodbye!")
            break

        result = run_hr_agent(message)

        formatted_result = format_response(result)

        print("\nHR Assistant:")
        print(formatted_result)

        print("\n------------------------------")
