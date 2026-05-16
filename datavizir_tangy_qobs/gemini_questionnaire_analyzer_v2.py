"""
Analyseur Gemini AI v2.2 - Intégration Google GenAI
"""
import os
import json
from typing import Dict, Any

# Même prompt par défaut que Claude pour consistance
DEFAULT_PROMPT = """
You are TANGY-FORM-AGENT. Convert document to Tangerine JSON.
Format: {"type": "QUESTIONNAIRE", "tasks": [...]}
Rules: Detect input types (radio, checkbox, number, text).
Return ONLY valid JSON.
"""

def analyze_with_gemini(content: Dict, api_key: str = None, force_type: str = None) -> Dict[str, Any]:
    """
    Analyse le contenu avec Google Gemini 1.5 Flash/Pro
    """
    try:
        import google.generativeai as genai
    except ImportError:
        print("❌ Google GenAI library missing. Install with: pip install google-generativeai")
        return {"tasks": [], "error": "Library missing"}
    
    # 1. Configuration API
    key = api_key or os.getenv('GOOGLE_API_KEY')
    if not key:
        print("⚠️ No API Key provided for Gemini")
        return {"tasks": [], "error": "No API Key"}
        
    genai.configure(api_key=key)
    
    # 2. Modèle
    model = genai.GenerativeModel('gemini-1.5-flash') # Rapide et efficace pour JSON
    
    # 3. Prompt
    try:
        with open('claude_questionnaire_prompt.txt', 'r', encoding='utf-8') as f:
            base_prompt = f.read()
    except FileNotFoundError:
        base_prompt = DEFAULT_PROMPT
        
    data_context = _prepare_context_string(content)
    full_prompt = base_prompt.replace('{DOCUMENT_CONTENT}', data_context)
    
    if force_type:
        full_prompt += f"\n\nIMPORTANT: The output type MUST be '{force_type}'."
        
    # 4. Appel API
    try:
        print("🚀 Sending request to Gemini...")
        response = model.generate_content(
            full_prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=0.0,
                response_mime_type="application/json" # Force JSON output natively
            )
        )
        
        # 5. Parsing
        return _clean_and_parse_json(response.text)
        
    except Exception as e:
        print(f"❌ Gemini API Error: {e}")
        return {"tasks": [], "error": str(e)}


def _prepare_context_string(content: Dict) -> str:
    """Helper identique à celui de Claude"""
    lines = []
    if content.get('tables'):
        lines.append("--- TABLES ---")
        for t in content['tables'][:5]:
            for r in t[:50]:
                lines.append(" | ".join(str(c) for c in r))
    if content.get('paragraphs'):
        lines.append("--- TEXT ---")
        for p in content['paragraphs'][:100]:
            lines.append(p.get('text', ''))
    return "\n".join(lines)


def _clean_and_parse_json(text: str) -> Dict:
    """Nettoie le JSON (Gemini ajoute parfois des backticks même en mode JSON)"""
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.startswith("json"):
            text = text[4:]
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"tasks": [], "error": "Invalid JSON response"}