
def format_response(result):

    if not isinstance(result, dict):
        return str(result)

    # Handle errors
    if result.get("success") is False:
        return result.get("message", "Request failed.")

    # Employee details
    if "name" in result and "department" in result:

        return f"""
### Employee Details

**Employee ID:** {result['employee_id']}

**Name:** {result['name']}

**Department:** {result['department']}

**Email:** {result['email']}

### Leave Balance

- Annual Leave: {result['annual_leave']} days
- Sick Leave: {result['sick_leave']} days
- Casual Leave: {result['casual_leave']} days
"""

    # Leave balance
    if "available_days" in result:

        return f"""
### Leave Balance Result

- Available Days: {result['available_days']}
- Requested Days: {result['requested_days']}
- Remaining Days: {result['remaining_days']}

**Status:** {result['message']}
"""

    # HR policy
    if "results" in result:

        policies = result["results"]

        if not policies:
            return "No matching HR policies found."

        response = "### HR Policy Details\n"

        for policy in policies:
            response += (
                f"\n**{policy['policy_name']}**\n\n"
                f"{policy['description']}\n"
            )

        return response

    # Leave request
    if "requested_days" in result and "status" in result:

        return f"""
### Leave Application Result

- Employee ID: {result['employee_id']}
- Leave Type: {result['leave_type']}
- Requested Days: {result['requested_days']}
- Status: {result['status']}

**{result['message']}**
"""

    return str(result)
