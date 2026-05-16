# test_converter.py
# Script de test pour valider le convertisseur Stata/SPSS to Excel v2.0

import unittest
import tempfile
import pandas as pd
import numpy as np
from pathlib import Path
import io
import logging

# Import des modules à tester
from convert import (
    detect_file_type,
    extract_labels,
    validate_file,
    clean_dataframe,
    UnsupportedFileError,
    ConversionError
)

# Configuration du logging pour les tests
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)


class TestFileTypeDetection(unittest.TestCase):
    """Tests pour la détection du type de fichier"""
    
    def test_spss_detection(self):
        """Test détection fichiers SPSS"""
        self.assertEqual(detect_file_type("data.sav"), "spss")
        self.assertEqual(detect_file_type("data.zsav"), "spss")
        self.assertEqual(detect_file_type("data.por"), "spss")
        
    def test_stata_detection(self):
        """Test détection fichiers Stata"""
        self.assertEqual(detect_file_type("data.dta"), "stata")
        
    def test_unsupported_format(self):
        """Test format non supporté"""
        with self.assertRaises(UnsupportedFileError):
            detect_file_type("data.xlsx")
        with self.assertRaises(UnsupportedFileError):
            detect_file_type("data.csv")


class TestDataCleaning(unittest.TestCase):
    """Tests pour le nettoyage des données"""
    
    def test_clean_inf_values(self):
        """Test nettoyage valeurs infinies"""
        df = pd.DataFrame({
            'col1': [1, 2, np.inf, 4],
            'col2': [5, -np.inf, 7, 8]
        })
        cleaned = clean_dataframe(df)
        self.assertFalse(np.isinf(cleaned.values).any())
        
    def test_preserve_valid_data(self):
        """Test préservation données valides"""
        df = pd.DataFrame({
            'col1': [1, 2, 3, 4],
            'col2': ['a', 'b', 'c', 'd']
        })
        cleaned = clean_dataframe(df)
        pd.testing.assert_frame_equal(df, cleaned)


class TestLabelExtraction(unittest.TestCase):
    """Tests pour l'extraction des labels"""
    
    def test_extract_dict_labels(self):
        """Test extraction labels format dictionnaire"""
        # Mock metadata object
        class MockMeta:
            column_labels = {'var1': 'Variable 1', 'var2': 'Variable 2'}
            value_labels = {'var1': {1: 'Yes', 0: 'No'}}
            
        meta = MockMeta()
        labels = extract_labels(meta)
        
        self.assertEqual(labels['variable_labels'], meta.column_labels)
        self.assertEqual(labels['value_labels'], meta.value_labels)
        
    def test_extract_list_labels(self):
        """Test extraction labels format liste"""
        class MockMeta:
            column_labels = ['Variable 1', 'Variable 2']
            column_names = ['var1', 'var2']
            value_labels = None
            
        meta = MockMeta()
        labels = extract_labels(meta)
        
        expected = {'var1': 'Variable 1', 'var2': 'Variable 2'}
        self.assertEqual(labels['variable_labels'], expected)
        
    def test_extract_empty_labels(self):
        """Test extraction sans labels"""
        class MockMeta:
            column_labels = None
            value_labels = None
            
        meta = MockMeta()
        labels = extract_labels(meta)
        
        self.assertEqual(labels['variable_labels'], {})
        self.assertEqual(labels['value_labels'], {})


class TestFileValidation(unittest.TestCase):
    """Tests pour la validation des fichiers"""
    
    def test_validate_existing_file(self):
        """Test validation fichier existant"""
        with tempfile.NamedTemporaryFile(suffix='.sav', delete=False) as tmp:
            tmp.write(b"test content")
            tmp_path = tmp.name
            
        try:
            info = validate_file(tmp_path, "test.sav")
            self.assertTrue(info['valid'])
            self.assertEqual(info['file_type'], 'spss')
            self.assertGreater(info['file_size'], 0)
        finally:
            Path(tmp_path).unlink()
            
    def test_validate_nonexistent_file(self):
        """Test validation fichier inexistant"""
        info = validate_file("/nonexistent/file.sav", "file.sav")
        self.assertFalse(info['valid'])
        self.assertIsNotNone(info['error'])
        
    def test_validate_unsupported_file(self):
        """Test validation format non supporté"""
        with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as tmp:
            tmp_path = tmp.name
            
        try:
            info = validate_file(tmp_path, "test.txt")
            self.assertFalse(info['valid'])
            self.assertIn("non supporté", info['error'])
        finally:
            Path(tmp_path).unlink()


class TestIntegration(unittest.TestCase):
    """Tests d'intégration complets"""
    
    @classmethod
    def setUpClass(cls):
        """Création de données de test"""
        cls.test_df = pd.DataFrame({
            'id': range(1, 101),
            'name': [f'Person_{i}' for i in range(1, 101)],
            'age': np.random.randint(18, 80, 100),
            'score': np.random.randn(100) * 15 + 50
        })
        
    def test_dataframe_to_excel_conversion(self):
        """Test conversion DataFrame vers Excel"""
        from convert import dataframe_to_excel_with_labels
        
        labels = {
            'variable_labels': {
                'id': 'Identifiant',
                'name': 'Nom',
                'age': 'Âge',
                'score': 'Score'
            },
            'value_labels': {}
        }
        
        excel_buffer = dataframe_to_excel_with_labels(
            self.test_df, 
            labels,
            include_stats=True
        )
        
        # Vérifier que le buffer n'est pas vide
        self.assertGreater(len(excel_buffer.getvalue()), 0)
        
        # Vérifier qu'on peut lire le fichier Excel
        excel_buffer.seek(0)
        with pd.ExcelFile(excel_buffer) as xls:
            sheets = xls.sheet_names
            self.assertIn('Données', sheets)
            self.assertIn('Variable_Labels', sheets)
            self.assertIn('Statistics', sheets)


class TestErrorHandling(unittest.TestCase):
    """Tests de gestion d'erreur"""
    
    def test_conversion_error_handling(self):
        """Test gestion des erreurs de conversion"""
        with self.assertRaises(ConversionError):
            from convert import convert_file_to_excel
            # Tenter de convertir un fichier invalide
            convert_file_to_excel("/invalid/path.sav", "test.sav")
            
    def test_unsupported_file_error(self):
        """Test erreur format non supporté"""
        with self.assertRaises(UnsupportedFileError):
            detect_file_type("file.unknown")


def run_tests():
    """Fonction principale pour exécuter tous les tests"""
    # Créer le test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Ajouter tous les tests
    suite.addTests(loader.loadTestsFromTestCase(TestFileTypeDetection))
    suite.addTests(loader.loadTestsFromTestCase(TestDataCleaning))
    suite.addTests(loader.loadTestsFromTestCase(TestLabelExtraction))
    suite.addTests(loader.loadTestsFromTestCase(TestFileValidation))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    suite.addTests(loader.loadTestsFromTestCase(TestErrorHandling))
    
    # Runner avec verbosité
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Résumé
    print("\n" + "="*70)
    print("RÉSUMÉ DES TESTS")
    print("="*70)
    print(f"Tests exécutés: {result.testsRun}")
    print(f"Succès: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Échecs: {len(result.failures)}")
    print(f"Erreurs: {len(result.errors)}")
    
    if result.wasSuccessful():
        print("\n✅ TOUS LES TESTS SONT PASSÉS AVEC SUCCÈS!")
    else:
        print("\n❌ CERTAINS TESTS ONT ÉCHOUÉ")
        
    return result.wasSuccessful()


if __name__ == "__main__":
    import sys
    success = run_tests()
    sys.exit(0 if success else 1)
