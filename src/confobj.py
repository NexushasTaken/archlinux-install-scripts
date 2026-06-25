# vi: tabstop=4 shiftwidth=4 softtabstop=4 expandtab
from pathlib import Path
from typing import List, Optional, Union, Tuple, Callable, NamedTuple


class _LineInfo(NamedTuple):
    """Parsed structural info about a single line, commented or not."""
    kind: str  # "section" | "key" | "other"
    name: str  # section name or key name (meaningless if kind == "other")
    commented: bool  # True if hidden behind one or more leading '#'
    hash_count: int  # number of leading '#' layers stripped to reveal it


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
    def _strip_comment_layers(self, raw: str) -> Tuple[str, int]:
        """
        Strip ALL leading comment layers from a line.

        A "layer" is a leading '#' plus any whitespace immediately after it.
        Returns (revealed_content, number_of_layers_stripped).

        Leading whitespace before the first '#' is ignored (not counted as
        a layer, just ambient indentation) but is naturally dropped since we
        work on the lstripped content.

        Examples:
            "key = 1"            -> ("key = 1", 0)
            "#key = 1"           -> ("key = 1", 1)
            "#  key = 1"         -> ("key = 1", 1)
            "##key = 1"          -> ("key = 1", 2)
            "#  #  key = 1"      -> ("key = 1", 2)
        """
        content = raw.lstrip()
        layers = 0
        while content.startswith("#"):
            content = content[1:].lstrip()
            layers += 1
        return content, layers

    def _classify_line(self, raw: str) -> _LineInfo:
        """
        Classify a raw line, looking through any number of comment layers.

        This is the SINGLE source of truth for "what is this line". Every
        other method (section bounds, key lookup, commenting) is built on
        top of this so behavior can't drift between methods.
        """
        content, layers = self._strip_comment_layers(raw)

        if not content:
            return _LineInfo("other", "", layers > 0, layers)

        if content.startswith("[") and content.endswith("]"):
            name = content[1:-1].strip()
            if self.is_section_name_valid(name):
                return _LineInfo("section", name, layers > 0, layers)
            return _LineInfo("other", "", layers > 0, layers)

        if "=" in content:
            key = content.split("=", 1)[0].strip()
        else:
            key = content.strip()

        if self.is_key_name_valid(key):
            return _LineInfo("key", key, layers > 0, layers)

        return _LineInfo("other", "", layers > 0, layers)

    def _is_valid_conf_line(self, line: str) -> bool:
        """
        Check if a line is valid conf syntax (section header or key line),
        ignoring any comment layer it may be hidden behind.
        """
        info = self._classify_line(line)
        return info.kind in ("section", "key")

    def _find_section_bounds(self,
                             section: str,
                             include_commented_header: bool = True
                             ) -> Optional[Tuple[int, int]]:
        """
        Return (start_index, end_index) of a section block.

        `start` is the line index of the section header (commented or not,
        when `include_commented_header` is True; only uncommented headers
        are matched when it is False).

        `end` is one past the LAST line that belongs to this section, i.e.
        the index of the next section header (commented or not), or
        len(self.lines) if this is the last section. This means trailing
        blank lines and trailing comments that belong "under" this section
        are included in its bounds -- which is what every caller actually
        wants (set_key should append after trailing comments, del_section
        should remove them, comment/uncomment should cover them).
        """
        start = None
        for i, line in enumerate(self.lines):
            info = self._classify_line(line)
            if info.kind == "section" and info.name == section:
                if info.commented and not include_commented_header:
                    continue
                start = i
                break
        if start is None:
            return None

        end = len(self.lines)
        for i in range(start + 1, len(self.lines)):
            info = self._classify_line(self.lines[i])
            if info.kind == "section":
                end = i
                break

        return start, end

    def _iter_section_keys(self, section: str) -> List[Tuple[int, str]]:
        """
        Return list of (line_index, key_name) for UNCOMMENTED key lines in a section.
        """
        bounds = self._find_section_bounds(section,
                                           include_commented_header=False)
        if not bounds:
            return []
        start, end = bounds
        keys: List[Tuple[int, str]] = []
        for i in range(start + 1, end):
            info = self._classify_line(self.lines[i])
            if info.kind == "key" and not info.commented:
                keys.append((i, info.name))
        return keys

    def _find_commented_key_line(self, section: str,
                                 key: str) -> Optional[int]:
        """
        Find the line index of a COMMENTED key inside a section.

        A key is considered "inside" the section if it falls within the
        section's bounds, even if the section's own header is itself
        commented out (e.g. uncommenting a single key inside a fully
        commented-out section must still work).
        """
        bounds = self._find_section_bounds(section,
                                           include_commented_header=True)
        if not bounds:
            return None
        start, end = bounds
        for i in range(start + 1, end):
            info = self._classify_line(self.lines[i])
            if info.kind == "key" and info.commented and info.name == key:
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
        True if line is a header for `section`, whether commented
        (any number of layers) or not.
        """
        info = self._classify_line(line)
        return info.kind == "section" and info.name == section

    def _is_any_section_header(self, line: str) -> bool:
        """
        True if line is any section header, commented (any number of
        layers) or not.
        """
        return self._classify_line(line).kind == "section"

    # -------------------------------
    # Public API
    # -------------------------------
    def find_key_line(self, section: str, key: str) -> Optional[int]:
        """
        Find the line index of an UNCOMMENTED key inside a section.
        """
        bounds = self._find_section_bounds(section,
                                           include_commented_header=False)
        if not bounds:
            return None
        start, end = bounds
        for i in range(start + 1, end):
            info = self._classify_line(self.lines[i])
            if info.kind == "key" and not info.commented and info.name == key:
                return i
        return None

    def insert_line(self,
                    line: str,
                    line_number: Optional[int] = None) -> bool:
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
        Check if an UNCOMMENTED section exists.
        """
        assert self.is_section_name_valid(section)
        bounds = self._find_section_bounds(section,
                                           include_commented_header=False)
        return bounds is not None

    def add_section(self, section: str) -> None:
        """
        Add a new section if it does not exist (as an uncommented section).
        """
        assert self.is_section_name_valid(section)
        if not self.has_section(section):
            self.lines.append(f"[{section}]")

    def del_section(self, section: str) -> None:
        """
        Delete a section and all its keys, including any trailing
        comments/blank lines that belong to it (i.e. everything up to
        the next section header or EOF). Matches the section whether
        its header is commented or not.
        """
        assert self.is_section_name_valid(section)
        bounds = self._find_section_bounds(section,
                                           include_commented_header=True)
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

    def set_key(self, key: str, value: Optional[Union[int, float, str,
                                                      bool]]) -> None:
        """
        Set or update an UNCOMMENTED key in a section.
        If an uncommented key exists, update it in place. Otherwise append
        a new uncommented key at the true end of the section (after any
        trailing comments/blank lines belonging to it).
        Commented lines are ignored and left as-is.
        """
        assert key.count(".") == 1
        section, k = key.split(".")
        assert self.is_section_name_valid(section)
        assert self.is_key_name_valid(k)

        if not self.has_section(section):
            self.add_section(section)

        idx = self.find_key_line(section, k)
        new_text = k if value is None else f"{k} = {value}"
        if idx is not None:
            self.lines[idx] = new_text
            return

        bounds = self._find_section_bounds(section,
                                           include_commented_header=False)
        assert bounds is not None
        _, end = bounds

        # Append right after the last non-blank line in the section so we
        # don't wedge the new key in the middle of trailing comments, but
        # still land it inside the section's bounds (before the next header).
        insert_at = end
        while insert_at > 0 and self.lines[insert_at - 1].strip() == "":
            insert_at -= 1

        self.lines.insert(insert_at, new_text)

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
        Comment out an entire section (header + keys + trailing
        comments/blank lines belonging to it) until the next section.
        Only valid conf lines are commented. Does not double-comment
        lines that are already commented.
        """
        bounds = self._find_section_bounds(section,
                                           include_commented_header=True)
        if not bounds:
            return
        start, end = bounds
        for i in range(start, end):
            line = self.lines[i]
            if self._is_valid_conf_line(
                    line) and not line.lstrip().startswith("#"):
                self.lines[i] = "#" + line

    def uncomment_section(self, section: str) -> None:
        """
        Uncomment an entire section (header + keys + trailing
        comments/blank lines belonging to it) until the next section.
        Works even if the section header itself is commented, and even
        if it is commented behind multiple '#' layers.
        Only valid conf lines are uncommented.
        Removes one '#' layer (and the spaces immediately after it) per
        call, same as uncomment_key.
        """
        bounds = self._find_section_bounds(section,
                                           include_commented_header=True)
        if not bounds:
            return
        start, end = bounds

        for i in range(start, end):
            line = self.lines[i]
            if not line.lstrip().startswith("#"):
                continue
            candidate = self._uncomment_line_once(line)
            if self._is_valid_conf_line(candidate):
                self.lines[i] = candidate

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
        if self._is_valid_conf_line(
                line) and not line.lstrip().startswith("#"):
            self.lines[idx] = "#" + line

    def uncomment_key(self, key: str) -> None:
        """
        Uncomment a specific key line in a section.
        Works even if the section itself (its header) is commented out.
        Only valid conf lines are uncommented.
        Removes the first '#' and strips the spaces immediately after it.
        """
        assert key.count(".") == 1
        section, k = key.split(".")
        idx = self._find_commented_key_line(section, k)
        if idx is None:
            return
        raw = self.lines[idx]
        candidate = self._uncomment_line_once(raw)
        if self._is_valid_conf_line(candidate):
            self.lines[idx] = candidate

    def write(self,
              writer: Optional[Callable[[str, str], None]] = None) -> None:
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
