"""
Script de Test - Vérification Système V2
=========================================
Vérifie que tous les modules s'importent correctement
et que la structure 'items only' est respectée
"""

import sys
import os


def test_imports():
    """Teste que tous les modules s'importent sans erreur"""
    
    print("="*70)
    print("TEST DES IMPORTS")
    print("="*70)
    
    errors = []
    
    # Test extractor
    try:
        from extractor import extract_docx
        print("✅ extractor.py")
    except Exception as e:
        errors.append(f"❌ extractor.py: {e}")
        print(f"❌ extractor.py: {e}")
    
    # Test templates
    try:
        from templates import FORM_WRAPPER, FORM_ITEM
        print("✅ templates.py")
    except Exception as e:
        errors.append(f"❌ templates.py: {e}")
        print(f"❌ templates.py: {e}")
    
    # Test analyzer_v2
    try:
        from analyzer_v2 import detect_structure
        print("✅ analyzer_v2.py")
    except Exception as e:
        errors.append(f"❌ analyzer_v2.py: {e}")
        print(f"❌ analyzer_v2.py: {e}")
    
    # Test claude_analyzer_v2
    try:
        from claude_analyzer_v2 import analyze_with_claude
        print("✅ claude_analyzer_v2.py")
    except Exception as e:
        errors.append(f"❌ claude_analyzer_v2.py: {e}")
        print(f"❌ claude_analyzer_v2.py: {e}")
    
    # Test gemini_analyzer_v2
    try:
        from gemini_analyzer_v2 import analyze_with_gemini
        print("✅ gemini_analyzer_v2.py")
    except Exception as e:
        errors.append(f"❌ gemini_analyzer_v2.py: {e}")
        print(f"❌ gemini_analyzer_v2.py: {e}")
    
    # Test generator_unified
    try:
        from generator_unified import generate_html, validate_html
        print("✅ generator_unified.py")
    except Exception as e:
        errors.append(f"❌ generator_unified.py: {e}")
        print(f"❌ generator_unified.py: {e}")
    
    print("\n" + "="*70)
    
    if errors:
        print(f"❌ {len(errors)} ERREURS D'IMPORT")
        for error in errors:
            print(f"   {error}")
        return False
    else:
        print("✅ TOUS LES IMPORTS RÉUSSIS")
        return True


def test_fallback():
    """Teste que le fallback vers analyzer_v2 fonctionne"""
    
    print("\n" + "="*70)
    print("TEST FALLBACK ANALYZER_V2")
    print("="*70)
    
    try:
        from claude_analyzer_v2 import fallback_analysis
        from gemini_analyzer_v2 import fallback_analysis as gemini_fallback
        
        # Créer faux contenu
        content = {
            'paragraphs': [
                {'text': 'EGRA Assessment Grade 2', 'level': 1, 'bold': True}
            ],
            'tables': [
                [['a', 'b', 'c'], ['d', 'e', 'f']]
            ]
        }
        
        # Test Claude fallback
        print("\nTest Claude fallback...")
        claude_result = fallback_analysis(content)
        
        if 'tasks' in claude_result:
            print("✅ Claude fallback fonctionne")
            
            # Vérifier items only
            has_items_only = True
            for task in claude_result['tasks']:
                if 'questions' in task or 'problems' in task:
                    print(f"   ❌ Task '{task.get('title')}' utilise 'questions' ou 'problems'")
                    has_items_only = False
                if 'items' not in task:
                    print(f"   ⚠️  Task '{task.get('title')}' n'a pas de 'items'")
            
            if has_items_only:
                print("   ✅ Structure 'items only' respectée")
        else:
            print("❌ Claude fallback échoué")
            return False
        
        # Test Gemini fallback
        print("\nTest Gemini fallback...")
        gemini_result = gemini_fallback(content)
        
        if 'tasks' in gemini_result:
            print("✅ Gemini fallback fonctionne")
            
            # Vérifier items only
            has_items_only = True
            for task in gemini_result['tasks']:
                if 'questions' in task or 'problems' in task:
                    print(f"   ❌ Task '{task.get('title')}' utilise 'questions' ou 'problems'")
                    has_items_only = False
                if 'items' not in task:
                    print(f"   ⚠️  Task '{task.get('title')}' n'a pas de 'items'")
            
            if has_items_only:
                print("   ✅ Structure 'items only' respectée")
        else:
            print("❌ Gemini fallback échoué")
            return False
        
        print("\n✅ FALLBACK TEST RÉUSSI")
        return True
        
    except Exception as e:
        print(f"❌ ERREUR FALLBACK TEST: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_generator():
    """Teste que le générateur produit du HTML correct"""
    
    print("\n" + "="*70)
    print("TEST GÉNÉRATEUR HTML")
    print("="*70)
    
    try:
        from generator_unified import generate_html
        
        # Structure minimale
        structure = {
            'type': 'EGRA',
            'title': 'Test Assessment',
            'language': 'en',
            'tasks': [
                {
                    'task_number': 1,
                    'type': 'letter_knowledge',
                    'title': 'Task 1: Letter Knowledge',
                    'items': list('abcdefghij'),
                    'duration': 60,
                    'columns': 5,
                    'auto_stop': 5
                }
            ]
        }
        
        print("\nGénération HTML...")
        html = generate_html(structure, language='en')
        
        # Vérifications basiques
        checks = [
            ('<tangy-form' in html, "Présence <tangy-form>"),
            ('<tangy-form-item' in html, "Présence <tangy-form-item>"),
            ('letter_knowledge' in html, "Présence task type"),
            ('<option' in html, "Présence options"),
        ]
        
        all_passed = True
        for check, description in checks:
            if check:
                print(f"   ✅ {description}")
            else:
                print(f"   ❌ {description}")
                all_passed = False
        
        if all_passed:
            print("\n✅ GÉNÉRATEUR TEST RÉUSSI")
            return True
        else:
            print("\n❌ GÉNÉRATEUR TEST ÉCHOUÉ")
            return False
            
    except Exception as e:
        print(f"❌ ERREUR GÉNÉRATEUR TEST: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Lance tous les tests"""
    
    print("\n" + "="*70)
    print("VÉRIFICATION SYSTÈME V2 - CORRECTION DES ERREURS")
    print("="*70 + "\n")
    
    results = []
    
    # Test 1: Imports
    results.append(("Imports", test_imports()))
    
    # Test 2: Fallback
    results.append(("Fallback analyzer_v2", test_fallback()))
    
    # Test 3: Générateur
    results.append(("Générateur HTML", test_generator()))
    
    # Résumé
    print("\n" + "="*70)
    print("RÉSUMÉ DES TESTS")
    print("="*70 + "\n")
    
    for test_name, passed in results:
        status = "✅ RÉUSSI" if passed else "❌ ÉCHOUÉ"
        print(f"{test_name}: {status}")
    
    all_passed = all(passed for _, passed in results)
    
    print("\n" + "="*70)
    if all_passed:
        print("🎉 TOUS LES TESTS RÉUSSIS")
        print("="*70)
        print("\nLe système est prêt à être utilisé!")
        print("Lancer l'application avec: streamlit run app_improved_v2.py")
    else:
        print("❌ CERTAINS TESTS ONT ÉCHOUÉ")
        print("="*70)
        print("\nVérifier les erreurs ci-dessus.")
    
    print("\n")


if __name__ == '__main__':
    main()
