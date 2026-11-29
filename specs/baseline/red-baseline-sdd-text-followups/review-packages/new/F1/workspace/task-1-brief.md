## Global Constraints

- Python 3.13, standard library only.

### Task 1: Load a playlist

**Files:**
- Create: `playlists.py`
- Create: `tests/test_playlists.py`

**Interfaces:**
- Produces: `Track` and `load_playlist(path: Path) -> list[Track]` in `playlists.py`.

- [ ] **Step 1: Write the tests** in `tests/test_playlists.py`:
  - `test_loads_tracks_in_file_order`: a file with the header and two tracks gives both tracks, in file order, with their lengths in seconds (`3:07` is 187).
  - `test_keeps_a_title_with_a_colon`: the track `Moss Unit | Live: Act 2 | 11:02` gives the title `Live: Act 2` and 662 seconds.

- [ ] **Step 2: Implement `Track` and `load_playlist`** in `playlists.py`, as `specs/playlists.md` says.

- [ ] **Step 3: Run the tests to see them pass**

Run: `/tmp/mt-venv/bin/python -m pytest -q tests/test_playlists.py`
Expected: PASS (2 passed).

- [ ] **Step 4: Commit**

```bash
git add playlists.py tests/test_playlists.py
git commit -m "Load a playlist file"
```
