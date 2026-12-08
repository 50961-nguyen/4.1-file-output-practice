import pytest
from file_o_practice import main
from datetime import datetime

file_contents = []
opened_files = []


class MockFile:
    def __init__(self):
        self.data = ["1\n", "2\n", "3\n"]
    
    def read(self):
        assert False, "Plaese don't use read() function"

    def readline(self):
        assert False, "Please don't use readline() function"

    def readlines(self):
        assert False, "Please don't use readlines() function"
    
    def write(self, text):
        file_contents.append(text)
      
        
    def writelines(self, lst):
        assert False, "Please don't use the writelines() function"

class MockReader:
    def __init__(self, file_name, mode):
        opened_files.append((file_name, mode))

    def __enter__(self):
        return MockFile()

    def __exit__(self, *args, **kwargs):
        pass


@pytest.fixture
def run_program(monkeypatch):
    """Run main() once with scripted inputs; return what was opened, written, and raised."""
    file_contents.clear()
    opened_files.clear()
    remaining = ["practice", "filename", "Author", "One sentence"]

    def mock_open(*args, **kwargs):
        assert len(args) >= 1, "open() must include a filename"
        file_name = args[0]
        mode = args[1] if len(args) >= 2 else kwargs.get("mode")
        return MockReader(file_name, mode)

    monkeypatch.setattr("builtins.open", mock_open)
    monkeypatch.setattr("builtins.input", lambda _: remaining.pop(0))
    error = None
    try:
        main()
    except Exception as e:
        error = e
    return {"opened": list(opened_files), "text": "".join(file_contents), "error": error}


def test_runs_without_errors(run_program):
    assert run_program["error"] is None, f"Your program raised an error: {run_program['error']}"


def test_file_name_ends_with_py(run_program):
    assert run_program["opened"], "Your program must write to a file"
    file_name, _ = run_program["opened"][0]
    assert file_name.endswith(".py"), "Please ensure you add .py to the end of your filename"


def test_file_saved_in_eipm_folder(run_program):
    assert run_program["opened"], "Your program must write to a file"
    file_name, _ = run_program["opened"][0]
    assert any(folder in file_name for folder in ("explore", "investigate", "practice", "make")), \
        "Your file placed in one of the EIPM folders"


def test_file_opened_in_write_mode(run_program):
    assert run_program["opened"], "Your program must write to a file"
    _, mode = run_program["opened"][0]
    assert mode == "w", "Please open the file in write mode ('w')"


def test_docstring_has_author_and_description(run_program):
    user_file = run_program["text"]
    assert '"""\n' in user_file
    assert "author: Author\n" in user_file
    assert "One sentence\n" in user_file


def test_docstring_has_todays_date(run_program):
    today_date = datetime.today().strftime("%B %d, %Y")
    assert f"date: {today_date}\n" in run_program["text"]


def test_main_function_and_entry_point(run_program):
    user_file = run_program["text"]
    assert "def main():\n" in user_file
    assert 'if __name__ == "__main__":\n' in user_file


def test_input_processing_output_comments(run_program):
    user_file = run_program["text"].lower().replace(" ", "")
    assert "#input" in user_file
    assert "#processing" in user_file
    assert "#output" in user_file
