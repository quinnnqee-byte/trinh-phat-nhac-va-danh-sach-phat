from algorithms.bst import build_from_playlist

from algorithms.sorting import merge_sort_array, normalize_text

def artist_durations(bst):

    result = []

    for node in bst.inorder():

        result.append((node.artist, node.total_duration))

    return result

def artist_durations_from_playlist(playlist):

    return artist_durations(build_from_playlist(playlist))

def _by_duration_desc(pair):

    return (-pair[1], normalize_text(pair[0]))

def top_artists(bst, k=None):

    if k is not None and k < 0:
        raise ValueError("k phải >= 0")
    ranked = merge_sort_array(artist_durations(bst), _by_duration_desc)

    if k is None:

        return ranked
    return ranked[:k]