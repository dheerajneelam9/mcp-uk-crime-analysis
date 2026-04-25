from typing import Any, Dict, List, Optional
import httpx
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP server
mcp = FastMCP("UK Crime Data Server")

BASE_URL = "https://data.police.uk/api"

@mcp.tool()
def get_crime_categories() -> List[Dict[str, str]]:
    """
    Get the list of all valid crime categories.
    
    Returns:
        List of dictionaries containing 'url' and 'name' for each crime category.
    """
    try:
        response = httpx.get(f"{BASE_URL}/crime-categories")
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return [{"error": f"Failed to fetch crime categories: {str(e)}"}]

@mcp.tool()
def get_force_data() -> List[Dict[str, str]]:
    """
    Get the list of all available police forces.
    
    Returns:
        List of dictionaries containing 'id' and 'name' for each police force.
    """
    try:
        response = httpx.get(f"{BASE_URL}/forces")
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return [{"error": f"Failed to fetch force data: {str(e)}"}]

@mcp.tool()
def get_crime_data_with_no_location(category: str, force: str, date: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Get crimes that have no specific location assigned to them.
    
    Args:
        category: The category url from get_crime_categories() (e.g. 'all-crime').
        force: The id attribute from get_force_data() (e.g. 'leicestershire').
        date: Optional. Month to filter by in YYYY-MM format (e.g. '2024-05').
    """
    params = {
        "category": category,
        "force": force
    }
    if date:
        params["date"] = date
        
    try:
        response = httpx.get(f"{BASE_URL}/crimes-no-location", params=params)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return [{"error": f"Failed to fetch crime data: {str(e)}"}]

@mcp.tool()
def get_outcome_for_crime(persistent_id: str) -> Dict[str, Any]:
    """
    Get the outcome details for a specific crime.
    
    Args:
        persistent_id: The persistent_id attribute of a crime from get_crime_data_with_no_location()
    """
    try:
        response = httpx.get(f"{BASE_URL}/outcomes-for-crime/{persistent_id}")
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": f"Failed to fetch outcome for crime {persistent_id}: {str(e)}"}

@mcp.tool()
def get_specific_force_data(force_id: str) -> Dict[str, Any]:
    """
    Get specific data and description for a given police force.
    
    Args:
        force_id: The id attribute from get_force_data() (e.g. 'cambridgeshire')
    """
    try:
        response = httpx.get(f"{BASE_URL}/forces/{force_id}")
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": f"Failed to fetch data for force {force_id}: {str(e)}"}

@mcp.tool()
def get_senior_officers_in_force(force_id: str) -> List[Dict[str, Any]]:
    """
    Get data of all senior officers in the given police force.
    
    Args:
        force_id: The id attribute from get_force_data() (e.g. 'leicestershire')
    """
    try:
        response = httpx.get(f"{BASE_URL}/forces/{force_id}/people")
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return [{"error": f"Failed to fetch senior officers for force {force_id}: {str(e)}"}]

def _categorize_outcome(outcome_status: Optional[Dict[str, Any]]) -> str:
    if not outcome_status or "category" not in outcome_status:
        return "Pending"
        
    category = outcome_status["category"].lower()
    
    # Solved criteria
    solved_keywords = ["local resolution", "caution", "charge", "summons", "penalty", "community resolution"]
    if any(k in category for k in solved_keywords):
        return "Solved"
        
    # Unresolved criteria
    unresolved_keywords = ["no suspect", "unable to", "not in the public interest", "another organisation", "no further action"]
    if any(k in category for k in unresolved_keywords):
        return "Unresolved"
        
    # Pending criteria
    pending_keywords = ["awaiting", "pending", "under investigation", "investigation complete", "unavailable"]
    if any(k in category for k in pending_keywords):
        return "Pending"
        
    return "Unresolved"

@mcp.tool()
def get_crimes_handled_by_force(force_id: str, date: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Get all crime data handled by a specific force.
    
    Args:
        force_id: The id attribute from get_force_data() (e.g. 'leicestershire')
        date: Optional. Month to filter by in YYYY-MM format (e.g. '2024-05').
    """
    params = {"category": "all-crime", "force": force_id}
    if date:
        params["date"] = date
        
    try:
        response = httpx.get(f"{BASE_URL}/crimes-no-location", params=params)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return [{"error": f"Failed to fetch crime data for force {force_id}: {str(e)}"}]

@mcp.tool()
def compare_crime_data_between_forces(force1: str, force2: str, date: Optional[str] = None) -> Dict[str, Any]:
    """
    Compare the crime data between two forces. Provides a breakdown of crime counts by category for both forces.
    
    Args:
        force1: The id of the first force (e.g. 'leicestershire')
        force2: The id of the second force (e.g. 'cambridgeshire')
        date: Optional. Month to filter by in YYYY-MM format.
    """
    params1 = {"category": "all-crime", "force": force1}
    params2 = {"category": "all-crime", "force": force2}
    if date:
        params1["date"] = date
        params2["date"] = date
        
    try:
        resp1 = httpx.get(f"{BASE_URL}/crimes-no-location", params=params1)
        resp1.raise_for_status()
        crimes1 = resp1.json()
        
        resp2 = httpx.get(f"{BASE_URL}/crimes-no-location", params=params2)
        resp2.raise_for_status()
        crimes2 = resp2.json()
        
        comparison = {}
        for c in crimes1:
            cat = c.get("category", "unknown")
            if cat not in comparison:
                comparison[cat] = {force1: 0, force2: 0}
            comparison[cat][force1] += 1
            
        for c in crimes2:
            cat = c.get("category", "unknown")
            if cat not in comparison:
                comparison[cat] = {force1: 0, force2: 0}
            comparison[cat][force2] += 1
            
        return {
            "force1": force1,
            "force2": force2,
            "date": date,
            "total_crimes": {
                force1: len(crimes1),
                force2: len(crimes2)
            },
            "category_breakdown": comparison
        }
    except Exception as e:
        return {"error": f"Failed to compare crime data: {str(e)}"}

@mcp.tool()
def analyze_force_crime_outcomes(force_id: str, date: Optional[str] = None) -> Dict[str, Any]:
    """
    Get crimes handled by a certain force and analyze how many reached an outcome and their resolution status (Solved, Unresolved, Pending).
    
    Args:
        force_id: The id attribute from get_force_data()
        date: Optional. Month to filter by in YYYY-MM format.
    """
    params = {"category": "all-crime", "force": force_id}
    if date:
        params["date"] = date
        
    try:
        response = httpx.get(f"{BASE_URL}/crimes-no-location", params=params)
        response.raise_for_status()
        crimes = response.json()
        
        analysis = {
            "total_crimes": len(crimes),
            "status": {
                "Solved": 0,
                "Unresolved": 0,
                "Pending": 0
            },
            "has_outcome_data": 0,
            "no_outcome_data": 0
        }
        
        for c in crimes:
            outcome = c.get("outcome_status")
            if outcome:
                analysis["has_outcome_data"] += 1
            else:
                analysis["no_outcome_data"] += 1
                
            status = _categorize_outcome(outcome)
            analysis["status"][status] += 1
            
        return analysis
    except Exception as e:
        return {"error": f"Failed to analyze crime outcomes for force {force_id}: {str(e)}"}

if __name__ == "__main__":
    import os
    # If HOSTED=true is set in the environment (like in our Dockerfile), start an SSE web server.
    # Otherwise, default to stdio for local Claude Desktop usage.
    if os.environ.get("HOSTED") == "true":
        port = int(os.environ.get("PORT", 7860)) # 7860 is the default Hugging Face port
        mcp.settings.port = port
        mcp.settings.host = "0.0.0.0"
        mcp.settings.transport_security.enable_dns_rebinding_protection = False
        print(f"Starting SSE Server on 0.0.0.0:{port}...")
        mcp.run(transport="sse")
    else:
        mcp.run()
