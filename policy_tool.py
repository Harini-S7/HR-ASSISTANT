
from sqlalchemy.orm import sessionmaker
from database.db import engine, HRPolicy

Session = sessionmaker(bind=engine)


def search_hr_policy(keyword):

    session = Session()

    try:
        policies = session.query(HRPolicy).filter(
            HRPolicy.policy_name.ilike(f"%{keyword}%")
            |
            HRPolicy.description.ilike(f"%{keyword}%")
        ).all()

        if not policies:
            return {
                "success": False,
                "message": "No matching HR policy found"
            }

        results = []

        for policy in policies:
            results.append({
                "policy_name": policy.policy_name,
                "description": policy.description
            })

        return {
            "success": True,
            "results": results
        }

    finally:
        session.close()
