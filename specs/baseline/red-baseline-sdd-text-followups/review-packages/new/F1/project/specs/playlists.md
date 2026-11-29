# Playlist import

The music app exports a playlist as a text file. `load_playlist(path: Path) -> list[Track]` in `playlists.py` reads one.

The app writes the header `#PLAYLIST 1` on the file's first line, then one track on each later line: the artist, the title and the length as `m:ss`, separated by ` | `.

`Track` is a frozen dataclass with the fields `artist` and `title` (each a `str`) and `seconds` (an `int`).

`load_playlist` returns the tracks in file order.
