"""
ai_explainer.py — Groq API integration for AI-powered move explanations.

Uses the LLaMA 3.3 70B model (llama-3.3-70b-versatile) via Groq's free API.
Falls back to a template explanation if the API call fails for any reason.
"""

import os
import json
import requests
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "llama-3.3-70b-versatile"
REQUEST_TIMEOUT = 5  # seconds


def _build_prompt(old_pos, new_pos, prey_pos, obstacles, algorithm_name, grid_size=10):
    """Build the prompt for the Groq API."""
    obstacle_str = ', '.join([f'({r},{c})' for r, c in obstacles]) if obstacles else 'None'

    return (
        f"You are analyzing a move in a grid-based pursuit game called Tactical Maze Capture. "
        f"The grid is {grid_size}×{grid_size}. "
        f"The Hunter (AI agent) moved from {old_pos} to {new_pos}. "
        f"The Prey (human player) is currently at {prey_pos}. "
        f"Obstacles are located at: {obstacle_str}. "
        f"The pathfinding algorithm used was {algorithm_name}. "
        f"In 1-2 sentences, explain why this move is strategically good for the Hunter. "
        f"Focus on distance change, cutting off escape routes, or strategic positioning."
    )


def _fallback_explanation(old_pos, new_pos, old_distance, new_distance):
    """Generate a template explanation when the API is unavailable."""
    direction = ""
    dr = new_pos[0] - old_pos[0]
    dc = new_pos[1] - old_pos[1]
    if dr == -1:
        direction = "up"
    elif dr == 1:
        direction = "down"
    elif dc == -1:
        direction = "left"
    elif dc == 1:
        direction = "right"

    change = ""
    if new_distance < old_distance:
        change = f"reducing the distance from {old_distance} to {new_distance}"
    elif new_distance > old_distance:
        change = f"increasing the distance from {old_distance} to {new_distance} (positioning move)"
    else:
        change = f"maintaining the same distance of {old_distance}"

    return (
        f"Hunter moved {direction} from {old_pos} to {new_pos}, {change}. "
        f"This move was selected by Minimax with Alpha-Beta pruning as the optimal strategy."
    )


def explain_move(old_pos, new_pos, prey_pos, obstacles, algorithm_name,
                  old_distance, new_distance):
    """
    Get an AI-generated explanation of the Hunter's last move.

    Args:
        old_pos: Hunter's previous position (row, col)
        new_pos: Hunter's new position (row, col)
        prey_pos: Prey's current position (row, col)
        obstacles: set or list of obstacle positions
        algorithm_name: name of the pathfinding algorithm used
        old_distance: distance before the move
        new_distance: distance after the move

    Returns:
        A string explanation (AI-generated or fallback template).
    """
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        print("[AI Explainer] No GROQ_API_KEY found in .env — using fallback.")
        return _fallback_explanation(old_pos, new_pos, old_distance, new_distance)

    prompt = _build_prompt(old_pos, new_pos, prey_pos, obstacles, algorithm_name)

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": GROQ_MODEL,
        "messages": [
            {
                "role": "system",
                "content": "You are a concise game strategy analyst. Respond in 1-2 sentences only."
            },
            {
                "role": "user",
                "content": prompt,
            }
        ],
        "temperature": 0.5,
        "max_tokens": 100,
    }

    try:
        response = requests.post(
            GROQ_API_URL,
            headers=headers,
            json=payload,
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()

        data = response.json()
        explanation = data["choices"][0]["message"]["content"].strip()
        return explanation

    except requests.exceptions.Timeout:
        print("[AI Explainer] Request timed out — using fallback.")
    except requests.exceptions.ConnectionError:
        print("[AI Explainer] Connection error — using fallback.")
    except requests.exceptions.HTTPError as e:
        print(f"[AI Explainer] HTTP error {e.response.status_code} — using fallback.")
    except (KeyError, IndexError, json.JSONDecodeError) as e:
        print(f"[AI Explainer] Response parse error: {e} — using fallback.")
    except Exception as e:
        print(f"[AI Explainer] Unexpected error: {e} — using fallback.")

    return _fallback_explanation(old_pos, new_pos, old_distance, new_distance)
