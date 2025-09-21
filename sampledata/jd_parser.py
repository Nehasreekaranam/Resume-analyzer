import re
import json

def parse_jd(jd_text: str):
    jd_text = jd_text.lower()

    # Sample skill lists (expand as needed)
    must_have_keywords = ["python", "sql", "excel", "java", "aws", "machine learning"]
    nice_to_have_keywords = ["tableau", "power bi", "hadoop", "spark"]

    must_have = [skill for skill in must_have_keywords if skill in jd_text]
    nice_to_have = [skill for skill in nice_to_have_keywords if skill in jd_text]

    # Extract role (simplest: first matching keyword)
    role_match = re.search(r"(data analyst|data scientist|software engineer)", jd_text)
    role = role_match.group(0) if role_match else "Unknown"

    return {
        "role": role,
        "must_have": must_have,
        "nice_to_have": nice_to_have
    }

# Example usage
if __name__ == "__main__":
    jd_text = """
    We are hiring Data Analysts. 
    Requirements: Strong in Python, SQL, Excel.
    Good to have: Tableau, Power BI.
    Qualification: B.Tech or equivalent.
    """
    
    jd_data = parse_jd(jd_text)
    
    # Print output
    print(jd_data)
    
    # Save output as JSON for later
    with open("parsed_jd.json", "w") as f:
        json.dump(jd_data, f, indent=4)