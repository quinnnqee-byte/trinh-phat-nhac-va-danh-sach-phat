from algorithms.sorting import normalize_text

def linear_search(playlist,keyword,exact=False):
    results =[]
    if keyword is None:
        return results
    kw = normalize_text(keyword.strip())
    if kw=="" or playlist.head is None:
        return results
    start=playlist.head
    node=start
    while node is not None:
        name=normalize_text(node.song.name)
        if (name==kw) if exact else (kw in name):
            results.append(node)
        node=node.next
        if node is start:
            break
    return results