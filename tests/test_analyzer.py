"""Tests for the analyzer module."""
import os
import sys
import tempfile
import shutil

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from analyzer import analyze_repo, detect_languages, get_file_tree, detect_license


class TestAnalyzeRepo:
    """Test repository analysis."""

    def setup_method(self):
        """Create a temp directory with sample files."""
        self.tmpdir = tempfile.mkdtemp()
        # Create sample files
        with open(os.path.join(self.tmpdir, 'main.py'), 'w') as f:
            f.write('print("hello")\n')
        with open(os.path.join(self.tmpdir, 'utils.js'), 'w') as f:
            f.write('console.log("hi")\n')
        with open(os.path.join(self.tmpdir, 'README.md'), 'w') as f:
            f.write('# Test\n')
        with open(os.path.join(self.tmpdir, 'LICENSE'), 'w') as f:
            f.write('MIT License\n\nPermission is hereby granted...\n')
        os.makedirs(os.path.join(self.tmpdir, 'src'))
        with open(os.path.join(self.tmpdir, 'src', 'app.ts'), 'w') as f:
            f.write('const x = 1;\n')

    def teardown_method(self):
        """Clean up temp directory."""
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_analyze_basic(self):
        result = analyze_repo(self.tmpdir)
        assert result['project_name'] == os.path.basename(self.tmpdir)
        assert 'Python' in result['languages']
        assert 'JavaScript' in result['languages']
        assert result['license'] == 'MIT'
        assert result['total_files'] >= 4

    def test_detect_languages(self):
        langs = detect_languages(self.tmpdir)
        assert 'Python' in langs
        assert 'JavaScript' in langs
        assert 'TypeScript' in langs

    def test_file_tree(self):
        tree = get_file_tree(self.tmpdir, max_depth=2)
        assert 'main.py' in tree
        assert 'src/' in tree

    def test_detect_license(self):
        assert detect_license(self.tmpdir) == 'MIT'

    def test_nonexistent_path(self):
        try:
            analyze_repo('/nonexistent/path')
            assert False, "Should have raised FileNotFoundError"
        except FileNotFoundError:
            pass


class TestGenerator:
    """Test generator prompt building."""

    def test_build_prompt(self):
        from generator import build_prompt
        analysis = {
            'project_name': 'test-project',
            'description': 'A test project',
            'languages': {'Python': 5, 'JavaScript': 3},
            'primary_language': 'Python',
            'build_tools': ['Python', 'Node.js'],
            'license': 'MIT',
            'total_files': 15,
            'file_tree': '├── main.py\n├── utils.js\n└── README.md',
            'key_files': {'package.json': '{"name": "test"}'},
        }
        prompt = build_prompt(analysis)
        assert 'test-project' in prompt
        assert 'Python' in prompt
        assert 'README.md' in prompt

    def test_clean_readme(self):
        from generator import clean_readme
        # With code fences
        input1 = '```markdown\n# Title\nContent\n```'
        assert clean_readme(input1) == '# Title\nContent'
        # Without code fences
        input2 = '# Title\nContent'
        assert clean_readme(input2) == '# Title\nContent'


if __name__ == '__main__':
    import pytest
    pytest.main([__file__, '-v'])
