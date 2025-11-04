"""Weather checking tools."""

import random
from langchain_core.tools import tool


@tool
def check_weather(location: str) -> str:
    """Check the current weather for a given location.

    Args:
        location: City name or location (e.g., 'New York', 'London', 'Tokyo')

    Returns:
        Current weather information as a string with mock data.
    """
    # Mock weather conditions
    conditions = ["Sunny", "Partly Cloudy", "Cloudy", "Rainy", "Foggy", "Clear"]
    temperatures = [65, 68, 72, 75, 78, 82, 85]

    # Generate consistent mock data based on location
    # Use hash of location name for pseudo-random but consistent results
    location_hash = sum(ord(c) for c in location.lower())
    condition = conditions[location_hash % len(conditions)]
    temp = temperatures[location_hash % len(temperatures)]

    return f"Weather in {location}: {temp}°F, {condition} (mock data)"
