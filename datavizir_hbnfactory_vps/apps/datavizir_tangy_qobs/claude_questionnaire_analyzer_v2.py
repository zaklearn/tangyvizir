"""
Analyseur Claude AI v2.2 - Intégration Anthropic
"""
import os
import json
from typing import Dict, Any

# Template de prompt par défaut (au cas où le fichier .txt manque)
DEFAULT_PROMPT = """
You are TANGY-FORM-AGENT. Convert the provided document content into Tangerine-compatible JSON.
OUTPUT FORMAT:
{
  "type": "QUESTIONNAIRE|OBSERVATION",
  "title": "Document Title",
  "language": "fr",
  "tasks": [
    {
      "id": "section_1",
      "title": "Section Title",
      "type": "questionnaire_section",
      "items": [
        {
          "id": "q1",
          "label": "Question text",
          "input_type": "text|number|radio|checkbox|instruction",
          "options": ["Opt1", "Opt2"]
        }
      ]
    }
  ]
}
RULES:
1. Detect input_type based on options (Yes/No -> radio, Multiple -> checkbox).
2. Use placeholder keywords (nombre, number, combien) -> number.
3. Return ONLY valid JSON.
"""

def analyze_with_claude(content: Dict, api_key: str = None, force_type: str = None) -> Dict[str, Any]:
    """
    Analyse le contenu avec Claude 3.5 Sonnet
    """
    try:
        import anthropic
    except ImportError:
        print("❌ Anthropic library missing. Install with: pip install anthropic")
        return {"tasks": [], "error": "Library missing"}
    
    # 1. Configuration API
    key = api_key or os.getenv('ANTHROPIC_API_KEY')
    if not key:
        print("⚠️ No API Key provided for Claude")
        return {"tasks": [], "error": "No API Key"}
    
    client = anthropic.Anthropic(api_key=key)
    
    # 2. Chargement du Prompt
    try:
        with open('claude_questionnaire_prompt.txt', 'r', encoding='utf-8') as f:
            template = f.read()
    except FileNotFoundError:
        print("⚠️ Prompt file not found, using default.")
        template = DEFAULT_PROMPT
    
    # 3. Préparation des données (Contexte)
    data_context = _prepare_context_string(content)
    full_prompt = template.replace('{DOCUMENT_CONTENT}', data_context)
    
    if force_type:
        full_prompt += f"\n\nIMPORTANT: The output type MUST be '{force_type}'."

    # 4. Appel API
    try:
        print("🚀 Sending request to Claude 3.5 Sonnet...")
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=8192,
            temperature=0,
            system="You are a strict JSON data extraction engine. Output only valid JSON.",
            messages=[
                {"role": "user", "content": full_prompt}
            ]
        )
        
        # 5. Parsing réponse
        raw_response = message.content[0].text
        return _clean_and_parse_json(raw_response)
        
    except Exception as e:
        print(f"❌ Claude API Error: {e}")
        return {"tasks": [], "error": str(e)}


def _prepare_context_string(content: Dict) -> str:
    """Transforme le contenu brut (dict) en chaîne lisible pour l'IA"""
    lines = []
    
    # Priorité aux tables
    if content.get('tables'):
        lines.append("--- TABLES CONTENT ---")
        for i, table in enumerate(content['tables'][:5]): # Max 5 tables pour limiter tokens
            lines.append(f"Table {i+1}:")
            for row in table[:50]: # Max 50 lignes par table
                lines.append(" | ".join(str(c) for c in row))
            lines.append("")
            
    # Puis paragraphes
    if content.get('paragraphs'):
        lines.append("--- TEXT CONTENT ---")
        for p in content['paragraphs'][:100]: # Max 100 paragraphes
            lines.append(p.get('text', ''))
            
    return "\n".join(lines)


def _clean_and_parse_json(text: str) -> Dict:
    """Nettoie le Markdown (```json ... ```) et parse"""
    text = text.strip()
    
    # Retirer les balises markdown code block
    if "```" in text:
        # Trouver le premier { et le dernier }
        start = text.find('{')
        end = text.rfind('}') + 1
        if start != -1 and end != -1:
            text = text[start:end]
            
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        print(f"❌ JSON Decode Error: {e}")
        print(f"Received text prefix: {text[:100]}")
        return {"tasks": [], "error": "Invalid JSON response"}