
from tools.employee_tool import get_employee_details
from tools.leave_tool import check_leave_balance
from tools.policy_tool import search_hr_policy


HR_TOOLS = {

    "employee_details": get_employee_details,

    "leave_balance": check_leave_balance,

    "hr_policy": search_hr_policy

}


if __name__ == "__main__":

    print("Available HR Agent Tools:")

    for tool_name in HR_TOOLS:
        print("-", tool_name)
