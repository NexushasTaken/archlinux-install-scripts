# vi: tabstop=4 shiftwidth=4 softtabstop=4 expandtab
from pathlib import Path
from typing import List, Optional, Union, Tuple, Callable


class ConfObj:
    """
    A simple `.conf` file editor that preserves comments, empty lines, and structure.

    Features:
    - Reads and parses `.conf` files into memory.
    - Supports sections and keys (with or without values).
    - Allows adding, updating, retrieving, and deleting keys.
    - Allows commenting/uncommenting keys and whole sections safely.
    - Validates section and key names.
    - Writes changes back to the file.
    """

    lines: List[str]
    path: Path

    def __init__(self, filename: str) -> None:
        """
        Initialize with a given filename.
        """
        self.path = Path(filename)
        self.parse()

    def readfile(self) -> str:
        """
        Read the file contents.
        """
        return self.path.read_text() if self.path.is_file() else ""

    def parse(self) -> None:
        """
        Parse the file into a list of lines.
        """
        self.lines = self.readfile().splitlines()

    # -------------------------------
    # Validation helpers
    # -------------------------------
    def is_key_name_valid(self, key: str) -> bool:
        """
        Validate a key name.

        Rules:
        - Must contain only letters, digits, and underscores.
        - Cannot start with underscore, dash, or digit.
        - Cannot be empty.
        - Dashes are not allowed.
        """
        if not key:
            return False
        if key[0] in "_-" or key[0].isdigit():
            return False
        return all(c.isalpha() or c.isdigit() or c == "_" for c in key)

    def is_section_name_valid(self, section: str) -> bool:
        """
        Validate a section name.

        Rules:
        - Must contain only letters, digits, underscores, or dashes.
        - Cannot start with underscore, dash, or digit.
        - Cannot be empty.
        """
        if not section:
            return False
        if section[0] in "_-" or section[0].isdigit():
            return False
        return all(c.isalpha() or c.isdigit() or c in "_-" for c in section)

    # -------------------------------
    # Internal helpers
    # -------------------------------
    def _find_section_bounds(self, section: str) -> Optional[Tuple[int, int]]:
        """
        Return (start_index, end_index) of a section block.
        The end index is one past the last valid key line in the section,
        not including trailing comments or blank lines.
        """
        sec_line = f"[{section}]"
        try:
            start = next(i for i, line in enumerate(self.lines) if line.strip() == sec_line)
        except StopIteration:
            return None

        # Default end is just after the header
        end = start + 1
        last_key_idx = start

        # Scan until next section header or EOF
        for i in range(start + 1, len(self.lines)):
            stripped = self.lines[i].strip()
            if stripped.startswith("[") and stripped.endswith("]"):
                break  # stop at next section header
            if self._is_valid_conf_line(stripped) and not (stripped.startswith("[") and stripped.endswith("]")):
                last_key_idx = i
            elif self.is_key_name_valid(stripped):
                last_key_idx = i
        # end is one past the last key line
        end = last_key_idx + 1 if last_key_idx > start else start + 1

        return start, end

    def _iter_section_keys(self, section: str) -> List[Tuple[int, str]]:
        """
        Return list of (line_index, key_name) for UNCOMMENTED key lines in a section.
        """
        bounds = self._find_section_bounds(section)
        if not bounds:
            return []
        start, end = bounds
        keys: List[Tuple[int, str]] = []
        for i in range(start + 1, end):
            raw = self.lines[i]
            stripped = raw.strip()
            if not stripped or stripped.startswith("#"):
                continue
            # Only consider valid key lines
            if self._is_valid_conf_line(stripped) and not (stripped.startswith("[") and stripped.endswith("]")):
                key = stripped.split("=", 1)[0].strip()
                keys.append((i, key))
            elif self.is_key_name_valid(stripped):
                keys.append((i, stripped))
        return keys

    def _is_valid_conf_line(self, line: str) -> bool:
        """
        Check if a line is valid conf syntax (section header or key line).
        """
        stripped = line.strip()
        if not stripped:
            return False
        if stripped.startswith("[") and stripped.endswith("]"):
            return True
        if "=" in stripped:
            key = stripped.split("=", 1)[0].strip()
            return self.is_key_name_valid(key)
        return self.is_key_name_valid(stripped)

    def _find_commented_key_line(self, section: str, key: str) -> Optional[int]:
        """
        Find the line index of a COMMENTED key inside a section.

        Logic:
        - Consider lines where, after removing leading whitespace, the first non-space is '#'.
        - Remove that single '#' and any spaces immediately following it to form a candidate.
        - If the candidate is valid conf syntax and its key name matches, return the index.
        """
        bounds = self._find_section_bounds(section)
        if not bounds:
            return None
        start, end = bounds
        for i in range(start + 1, end):
            raw = self.lines[i]
            stripped_leading = raw.lstrip()
            if not stripped_leading.startswith("#"):
                continue
            candidate = stripped_leading[1:].lstrip()  # simulate a single uncomment for validation
            if not self._is_valid_conf_line(candidate):
                continue
            k = candidate.split("=", 1)[0].strip() if "=" in candidate else candidate.strip()
            if k == key:
                return i
        return None

    def _uncomment_line_once(self, raw: str) -> str:
        """
        Remove the first '#' in the raw line and the spaces immediately following it.
        Preserves any indentation before the '#'.
        """
        pos = raw.find("#")
        if pos == -1:
            return raw
        # Remove '#' and then strip spaces immediately following it in the remainder
        return raw[:pos] + raw[pos + 1:].lstrip(" ")

    def _match_section_header(self, line: str, section: str) -> bool:
        """
        True if line is a header for `section`, whether commented or not.
        Examples: "[section]" or "#   [section]".
        """
        s = line.strip()
        if s == f"[{section}]":
            return True
        if s.startswith("#"):
            cand = s[1:].lstrip()
            return cand == f"[{section}]"
        return False

    def _is_any_section_header(self, line: str) -> bool:
        """
        True if line is any section header, commented or not.
        """
        s = line.strip()
        if s.startswith("[") and s.endswith("]"):
            return True
        if s.startswith("#"):
            cand = s[1:].lstrip()
            return cand.startswith("[") and cand.endswith("]")
        return False

    # -------------------------------
    # Public API
    # -------------------------------
    def find_key_line(self, section: str, key: str) -> Optional[int]:
        """
        Find the line index of an UNCOMMENTED key inside a section.
        """
        bounds = self._find_section_bounds(section)
        if not bounds:
            return None
        start, end = bounds
        for i in range(start + 1, end):
            raw = self.lines[i]
            stripped = raw.strip()
            if not stripped or stripped.startswith("#"):
                continue  # ignore commented lines entirely
            if not self._is_valid_conf_line(stripped):
                continue
            # Extract key name
            k = stripped.split("=", 1)[0].strip() if "=" in stripped else stripped
            if k == key:
                return i
        return None

    def insert_line(self, line: str, line_number: Optional[int] = None) -> bool:
        """
        Insert a line into the configuration if it is valid conf syntax.

        Valid lines:
        - Comment (starts with '#')
        - Section header ([section])
        - Key line (key or key = value)

        Parameters
        ----------
        line : str
            The line to insert.
        line_number : Optional[int], default=None
            The index at which to insert the line.
            If None, the line is appended at the end.

        Returns
        -------
        bool
            True if the line was inserted, False if invalid.
        """
        stripped = line.strip()
        if not stripped:
            return False

        valid = False

        # Comment line
        if stripped.startswith("#"):
            valid = True

        # Section header
        elif stripped.startswith("[") and stripped.endswith("]"):
            section_name = stripped[1:-1].strip()
            if self.is_section_name_valid(section_name):
                valid = True

        # Key line
        elif "=" in stripped:
            key = stripped.split("=", 1)[0].strip()
            if self.is_key_name_valid(key):
                valid = True
        else:
            # bare key (no value)
            if self.is_key_name_valid(stripped):
                valid = True

        if not valid:
            return False

        # Insert at specified line_number or append
        if line_number is None or line_number >= len(self.lines):
            self.lines.append(line)
        else:
            self.lines.insert(line_number, line)

        return True

    def has_section(self, section: str) -> bool:
        """
        Check if a section exists.
        """
        assert self.is_section_name_valid(section)
        return self._find_section_bounds(section) is not None

    def add_section(self, section: str) -> None:
        """
        Add a new section if it does not exist.
        """
        assert self.is_section_name_valid(section)
        if not self.has_section(section):
            self.lines.append(f"[{section}]")

    def del_section(self, section: str) -> None:
        """
        Delete a section and all its keys.
        """
        assert self.is_section_name_valid(section)
        bounds = self._find_section_bounds(section)
        if bounds:
            start, end = bounds
            del self.lines[start:end]

    def has_key(self, key: str) -> bool:
        """
        Check if an UNCOMMENTED key exists in a given section.
        """
        assert key.count(".") == 1
        section, k = key.split(".")
        return self.find_key_line(section, k) is not None

    def get_key(self, key: str) -> Optional[str]:
        """
        Retrieve the value of an UNCOMMENTED key.
        Returns None if the key is commented, missing, or has no value.
        """
        assert key.count(".") == 1
        section, k = key.split(".")
        idx = self.find_key_line(section, k)
        if idx is None:
            return None
        line = self.lines[idx]
        if "=" in line:
            return line.split("=", 1)[1].strip()
        return None

    def set_key(self, key: str, value: Optional[Union[int, float, str, bool]]) -> None:
        """
        Set or update an UNCOMMENTED key in a section.
        If an uncommented key exists, update it. Otherwise append a new uncommented key.
        Commented lines are ignored and left as-is.
        """
        assert key.count(".") == 1
        section, k = key.split(".")
        assert self.is_section_name_valid(section)
        assert self.is_key_name_valid(k)

        if not self.has_section(section):
            self.add_section(section)

        bounds = self._find_section_bounds(section)
        assert bounds is not None
        _, end = bounds

        idx = self.find_key_line(section, k)
        new_text = k if value is None else f"{k} = {value}"
        if idx is not None:
            self.lines[idx] = new_text
            return

        # Append at end of section as a new uncommented key
        self.lines.insert(end, new_text)

    def del_key(self, key: str) -> None:
        """
        Delete an UNCOMMENTED key from a section.
        Commented lines are ignored.
        """
        assert key.count(".") == 1
        section, k = key.split(".")
        idx = self.find_key_line(section, k)
        if idx is not None:
            self.lines.pop(idx)

    def comment_section(self, section: str) -> None:
        """
        Comment out an entire section (header + keys) until the next section.
        Only valid conf lines are commented. Does not double-comment existing comments.
        """
        bounds = self._find_section_bounds(section)
        if not bounds:
            return
        start, end = bounds
        for i in range(start, end):
            line = self.lines[i]
            if self._is_valid_conf_line(line) and not line.lstrip().startswith("#"):
                self.lines[i] = "#" + line

    def uncomment_section(self, section: str) -> None:
        """
        Uncomment an entire section (header + keys) until the next section.
        Works even if the section header itself is commented.
        Only valid conf lines are uncommented.
        Removes the first '#' and strips leading spaces after it.
        """
        # find start: match commented or uncommented header
        try:
            start = next(i for i, line in enumerate(self.lines) if self._match_section_header(line, section))
        except StopIteration:
            return

        # find end: next header (commented or uncommented), or EOF
        try:
            end = next(
                i for i, line in enumerate(self.lines[start + 1:], start=start + 1)
                if self._is_any_section_header(line)
            )
        except StopIteration:
            end = len(self.lines)

        # process block
        for i in range(start, end):
            line = self.lines[i]
            if line.lstrip().startswith("#"):
                # Remove first '#' then strip leading spaces
                new_line = line.lstrip()[1:].lstrip()
                if self._is_valid_conf_line(new_line):
                    self.lines[i] = new_line

    def comment_key(self, key: str) -> None:
        """
        Comment out a specific key line in a section.
        Only valid conf lines are commented. Does not double-comment.
        """
        assert key.count(".") == 1
        section, k = key.split(".")
        idx = self.find_key_line(section, k)
        if idx is None:
            return
        line = self.lines[idx]
        if self._is_valid_conf_line(line) and not line.lstrip().startswith("#"):
            self.lines[idx] = "#" + line

    def uncomment_key(self, key: str) -> None:
        """
        Uncomment a specific key line in a section.
        Only valid conf lines are uncommented.
        Removes the first '#' and strips the spaces immediately after it.
        """
        assert key.count(".") == 1
        section, k = key.split(".")
        idx = self._find_commented_key_line(section, k)
        if idx is None:
            return
        raw = self.lines[idx]
        # Build candidate for validation (as if uncommented)
        candidate = raw.lstrip()[1:].lstrip()
        if self._is_valid_conf_line(candidate):
            self.lines[idx] = self._uncomment_line_once(raw)

    def write(self, writer: Optional[Callable[[str, str], None]] = None) -> None:
        """
        Write the current configuration back to the file.

        Parameters
        ----------
        writer : Optional[Callable[[str, str], None]], default=None
            A callable that accepts two arguments:
              1. The destination file path as a string.
              2. The file contents as a string.
            If not provided, defaults to using `Path.write_text` on `self.path`.

        Notes
        -----
        - Ensures the file ends with a newline.
        - If `writer` is None, the configuration is written directly to `self.path`.
        """
        contents = "\n".join(self.lines) + "\n"

        if writer is None:
            # Default to Path.write_text, which only takes contents
            self.path.write_text(contents)
        else:
            # Custom writer must accept (file, contents)
            writer(str(self.path), contents)
