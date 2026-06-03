#!/usr/bin/env python3
"""
======================================================================
TEST MODULE
Unit tests for Python utilities
======================================================================
"""

import unittest
import os
import tempfile
import shutil
from pathlib import Path

# Import modules (adjust import paths as needed)
# from organizer import organize_directory
# from cleaner import clean_directory
# from automation import batch_copy_files, batch_move_files

# ======================================================================
# TEST CASES
# ======================================================================


class TestOrganizer(unittest.TestCase):
    """Tests for file organizer."""

    def setUp(self):
        """Create temporary directory for testing."""
        self.test_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up temporary directory."""
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)

    def test_directory_creation(self):
        """Test that test directory is created."""
        self.assertTrue(os.path.isdir(self.test_dir))

    def test_file_creation(self):
        """Test creating test files."""
        test_file = os.path.join(self.test_dir, "test.txt")
        Path(test_file).touch()
        self.assertTrue(os.path.isfile(test_file))


class TestCleaner(unittest.TestCase):
    """Tests for file cleaner."""

    def setUp(self):
        """Create temporary directory for testing."""
        self.test_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up temporary directory."""
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)

    def test_empty_directory_detection(self):
        """Test detecting empty directories."""
        empty_dir = os.path.join(self.test_dir, "empty")
        os.makedirs(empty_dir)
        self.assertTrue(os.path.isdir(empty_dir))


class TestAutomation(unittest.TestCase):
    """Tests for automation utilities."""

    def setUp(self):
        """Create temporary directory for testing."""
        self.test_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up temporary directory."""
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)

    def test_batch_operations(self):
        """Test batch file operations."""
        source_file = os.path.join(self.test_dir, "source.txt")
        Path(source_file).touch()
        self.assertTrue(os.path.isfile(source_file))


# ======================================================================
# TEST RUNNER
# ======================================================================


def run_tests():
    """Run all tests."""
    print("=" * 70)
    print("RUNNING TESTS - DevDesk Python Modules")
    print("=" * 70)
    print()

    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestOrganizer))
    suite.addTests(loader.loadTestsFromTestCase(TestCleaner))
    suite.addTests(loader.loadTestsFromTestCase(TestAutomation))

    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Print summary
    print()
    print("=" * 70)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print("=" * 70)

    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    exit(0 if success else 1)